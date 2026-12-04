"""Optional operator-provisioned ONNX encoder and rebuildable Chroma index."""

import hashlib
from pathlib import Path

from .knowledge import CHUNKS, HITS, Knowledge
from .workspace import InputError


class Encoder:
    """Mean-pooled MiniLM token states. Only trusted, local model directories."""

    def __init__(self, directory: Path):
        import onnxruntime as ort
        from tokenizers import Tokenizer

        model, tokenizer = directory / "model.onnx", directory / "tokenizer.json"
        identity = hashlib.sha256(b"mean-pool-v1:128")
        for path in (model, tokenizer):
            with path.open("rb") as stream:
                identity.update(hashlib.file_digest(stream, "sha256").digest())
        self.identity = identity.hexdigest()
        self.tokenizer = Tokenizer.from_file(str(tokenizer))
        self.tokenizer.enable_truncation(max_length=128)
        self.tokenizer.enable_padding(pad_id=self.tokenizer.token_to_id("[PAD]") or 0)
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 2
        self.session = ort.InferenceSession(str(model), opts, providers=["CPUExecutionProvider"])

    def encode(self, texts):
        import numpy as np

        batch = self.tokenizer.encode_batch(texts)
        arrays = {
            key: np.asarray([getattr(item, attr) for item in batch], dtype=np.int64)
            for key, attr in (
                ("input_ids", "ids"),
                ("attention_mask", "attention_mask"),
                ("token_type_ids", "type_ids"),
            )
        }
        result = self.session.run(
            None, {p.name: arrays[p.name] for p in self.session.get_inputs()}
        )[0]
        if result.ndim != 3:
            raise InputError("expected token-level encoder outputs")
        mask = arrays["attention_mask"][:, :, None]
        pooled = (result * mask).sum(axis=1) / mask.sum(axis=1).clip(min=1)
        return (pooled / np.linalg.norm(pooled, axis=1, keepdims=True).clip(min=1e-12)).tolist()


class Vectors:
    def __init__(self, engine: Knowledge, encoder):
        self.engine = engine
        self.encoder = encoder

    def _client(self):
        import chromadb
        from chromadb.config import Settings

        return chromadb.PersistentClient(
            path=str(self.engine.workspace.state_file("vectors")),
            settings=Settings(anonymized_telemetry=False),
        )

    def rebuild(self):
        with self.engine.connect(write=True) as db:
            client = self._client()
            name = "lf-" + self.encoder.identity[:40]
            collection = client.get_or_create_collection(
                name, embedding_function=None, metadata={"hnsw:space": "cosine"}
            )
            known = set(collection.get(include=[])["ids"])
            cursor = db.execute("SELECT id,text FROM chunks ORDER BY id")
            while batch := cursor.fetchmany(64):
                fresh = [row for row in batch if row["id"] not in known]
                if fresh:
                    collection.upsert(
                        ids=[r["id"] for r in fresh],
                        embeddings=self.encoder.encode([r["text"] for r in fresh]),
                    )
                known.difference_update(row["id"] for row in batch)
            stale = sorted(known)
            for i in range(0, len(stale), 512):
                collection.delete(ids=stale[i : i + 512])
            # Keep the previous model available until replacement embeddings are complete.
            for other in client.list_collections():
                if other.name != name:
                    client.delete_collection(other.name)
            db.execute(
                "UPDATE vector_state SET model=?, synced=generation", (self.encoder.identity,)
            )
            return collection.count()

    def search(self, query, limit=5, *, hybrid=False, document_id=None):
        if not query.strip() or len(query) > 1000 or not 1 <= limit <= 50:
            raise InputError("invalid vector search bounds")
        with self.engine.connect() as db:
            state = db.execute("SELECT * FROM vector_state").fetchone()
            if state["model"] != self.encoder.identity or state["generation"] != state["synced"]:
                raise InputError("vector index requires rebuild")
            collection = self._client().get_collection(
                "lf-" + self.encoder.identity[:40], embedding_function=None
            )
            allowed = None
            if document_id is not None:
                allowed = [
                    r[0]
                    for r in db.execute("SELECT k.id" + CHUNKS + " WHERE d.id=?", (document_id,))
                ]
            count = collection.count() if allowed is None else len(allowed)
            if not count:
                return []
            matches = collection.query(
                query_embeddings=self.encoder.encode([query]),
                ids=allowed,
                n_results=min(count, limit * 2),
                include=["distances"],
            )
            semantic = []
            for cid, dist in zip(matches["ids"][0], matches["distances"][0]):
                row = db.execute(
                    "SELECT "
                    + HITS
                    + CHUNKS
                    + " WHERE k.id=? AND (? IS NULL OR d.id=?) ORDER BY d.path LIMIT 1",
                    (cid, document_id, document_id),
                ).fetchone()
                if row is not None:
                    semantic.append(self.engine._hit(row, "semantic", 1 - dist))
            if hybrid:
                ranked = {}
                for group in (semantic, self.engine.search(query, limit, document_id)):
                    for rank, hit in enumerate(group, 1):
                        cid = hit.reference.chunk_id
                        score = ranked[cid].score if cid in ranked else 0
                        ranked[cid] = hit.model_copy(
                            update={"strategy": "hybrid", "score": score + 1 / (60 + rank)}
                        )
                semantic = sorted(ranked.values(), key=lambda h: (-h.score, h.reference.chunk_id))
            result = []
            budget = 16000
            for hit in semantic[:limit]:
                budget -= len(hit.model_dump_json().encode())
                if budget < 0:
                    break
                result.append(hit)
            return result
