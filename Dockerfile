FROM ghcr.io/astral-sh/uv:0.13.8@sha256:5cc1805e2426484abca4ad46ea783bab281fdb225fd82d8ce6d66a81254bac85 AS uv
FROM python:3.11-slim-bookworm@sha256:ef56ae98435cc40d8a27020b0b32a9941515acd5840f0fba34858bb34dd362d1 AS build
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_PYTHON_DOWNLOADS=never UV_LINK_MODE=copy
WORKDIR /opt/legacyforge
COPY . .
RUN uv sync --locked --extra web --no-dev --no-editable --python /usr/local/bin/python

FROM python:3.11-slim-bookworm@sha256:ef56ae98435cc40d8a27020b0b32a9941515acd5840f0fba34858bb34dd362d1
ENV PATH="/opt/legacyforge/.venv/bin:${PATH}" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN groupadd --gid 10001 forge && useradd --uid 10001 --gid forge --no-create-home forge && install -d -o forge -g forge -m 0700 /data
COPY --from=build /opt/legacyforge/.venv /opt/legacyforge/.venv
USER 10001:10001
WORKDIR /data
ENTRYPOINT ["legacyforge", "--root", "/data"]
CMD ["serve", "--container"]
