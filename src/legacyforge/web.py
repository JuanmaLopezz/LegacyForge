"""Authenticated single-project HTTP interface for a trusted local operator."""

import os
import secrets
import sqlite3
from pathlib import Path
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.staticfiles import StaticFiles
from pydantic import Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import client
from .contracts import Digest, Document, Hit, Model
from .knowledge import Knowledge
from .workspace import MAX_FILE, InputError, NotFound


class Search(Model):
    strategy: Literal["fts5", "semantic", "hybrid"] = "fts5"
    query: Annotated[str, Field(min_length=1, max_length=1000)]
    limit: Annotated[int, Field(ge=1, le=50)] = 5
    document_id: Digest | None = None


def setting(name):
    file = os.environ.get(name + "_FILE")
    return Path(file).read_text(encoding="utf-8").strip() if file else os.environ.get(name, "")


class BodyLimit:
    """Bounds JSON and uploads even when a client streams without Content-Length."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        limit = (
            MAX_FILE if scope["path"] == "/api/v1/documents" and scope["method"] == "POST" else 8192
        )
        headers = dict(scope["headers"])
        length = headers.get(b"content-length", b"0")
        if not length.isdigit() or len(length) > 15 or int(length) > limit:
            return await JSONResponse({"detail": "request exceeds limit"}, 413)(
                scope, receive, send
            )
        size = 0

        async def bounded():
            nonlocal size
            message = await receive()
            size += len(message.get("body", b""))
            if size > limit:
                raise HTTPException(413, "request exceeds limit")
            return message

        await self.app(scope, bounded, send)


def create_app(
    engine: Knowledge, write_token: str, read_token: str = "", *, vectors=None
) -> FastAPI:
    for token in [write_token] + ([read_token] if read_token else []):
        if not (
            32 <= len(token) <= 256
            and token.isascii()
            and token.isprintable()
            and not any(c.isspace() for c in token)
        ):
            raise InputError("set a random 32–256 character ASCII API token")
    if write_token == read_token:
        raise InputError("use distinct reader and writer tokens")
    with engine.connect(write=True):
        pass
    app = FastAPI(title="LegacyForge local API", version="1", docs_url=None, redoc_url=None)
    app.add_middleware(BodyLimit)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "api"])
    bearer = HTTPBearer(auto_error=False)
    assets = Path(__file__).with_name("static")
    app.mount("/assets", StaticFiles(directory=assets), name="assets")

    @app.middleware("http")
    async def local_headers(request, call_next):
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = (
            "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
            "img-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
        )
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    @app.get("/", include_in_schema=False)
    def interface():
        return FileResponse(assets / "index.html")

    def role(auth: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]):
        supplied = auth.credentials.encode() if auth else b""
        if secrets.compare_digest(supplied, write_token.encode()):
            return "write"
        if read_token and secrets.compare_digest(supplied, read_token.encode()):
            return "read"
        raise HTTPException(401, "API token required", headers={"WWW-Authenticate": "Bearer"})

    def writer(access: Annotated[str, Depends(role)]):
        if access != "write":
            raise HTTPException(403, "writer token required")

    @app.exception_handler(InputError)
    async def invalid(request, exc):
        return JSONResponse({"detail": str(exc)}, 404 if isinstance(exc, NotFound) else 422)

    @app.exception_handler(RequestValidationError)
    async def validation(request, exc):
        return JSONResponse({"detail": "invalid request fields"}, 422)

    @app.exception_handler(sqlite3.Error)
    async def db_error(request, exc):
        return JSONResponse({"detail": "local catalog unavailable"}, 503)

    @app.get("/health")
    def health():
        with engine.connect() as db:
            db.execute("SELECT id FROM documents LIMIT 1").fetchone()
        return {"status": "ok"}

    @app.get("/api/v1/project")
    def project(access: Annotated[str, Depends(role)]):
        return {
            **client.context(engine),
            "access": access,
            "strategies": ["fts5", "semantic", "hybrid"] if vectors is not None else ["fts5"],
        }

    @app.get("/api/v1/documents", dependencies=[Depends(role)])
    def listing(
        limit: Annotated[int, Query(ge=1, le=100)] = 50, offset: Annotated[int, Query(ge=0)] = 0
    ) -> list[Document]:
        return engine.documents(limit, offset)

    @app.post(
        "/api/v1/documents",
        dependencies=[Depends(writer)],
        openapi_extra={
            "requestBody": {
                "required": True,
                "content": {
                    "application/octet-stream": {"schema": {"type": "string", "format": "binary"}}
                },
            }
        },
    )
    async def upload(
        request: Request,
        filename: Annotated[str, Query(min_length=1, max_length=255)],
        encoding: Literal["utf-8-sig", "cp037", "cp500", "cp1140", "latin-1"] = "utf-8-sig",
    ) -> Document:
        """Index the raw file; repeating a name updates its project-scoped revision."""
        if request.headers.get("content-type", "").split(";")[0] != "application/octet-stream":
            raise HTTPException(415, "use application/octet-stream")
        data = await request.body()
        return await run_in_threadpool(engine.upload, filename, data, encoding)

    @app.get("/api/v1/documents/{document_id}", dependencies=[Depends(role)])
    def metadata(document_id: Digest) -> Document:
        return client.document(engine, document_id)

    @app.delete("/api/v1/documents/{document_id}", status_code=204, dependencies=[Depends(writer)])
    def delete(document_id: Digest, confirm: bool = False) -> Response:
        if not confirm:
            raise HTTPException(409, "explicit confirmation required")
        engine.delete(document_id)
        return Response(status_code=204)

    @app.post("/api/v1/search", dependencies=[Depends(role)])
    def search(body: Search) -> list[Hit]:
        return client.retrieve(
            engine, body.query, body.limit, body.document_id, body.strategy, vectors
        )

    @app.get("/api/v1/documents/{document_id}/chunks/{chunk_id}", dependencies=[Depends(role)])
    def excerpt(document_id: Digest, chunk_id: Digest) -> Hit:
        return engine.chunk(document_id, chunk_id)

    return app


def serve(engine, port, container=False, model=None):
    import uvicorn

    if container and not any(
        marker.is_file() for marker in (Path("/.dockerenv"), Path("/run/.containerenv"))
    ):
        raise InputError("--container requires a container runtime")
    vectors = None
    if model is not None:
        from .vectors import Encoder, Vectors

        vectors = Vectors(engine, Encoder(model))
    app = create_app(
        engine, setting("LEGACYFORGE_API_TOKEN"), setting("LEGACYFORGE_READ_TOKEN"), vectors=vectors
    )
    uvicorn.run(
        app,
        host="0.0.0.0" if container else "127.0.0.1",
        port=port,
        access_log=False,
        proxy_headers=False,
    )
