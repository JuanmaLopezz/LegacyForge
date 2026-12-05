"""Optional local ONNX encoder and transactional SQLite cosine index."""

import hashlib
import heapq
import math
import struct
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


MAX_DIMENSIONS = 4096


def normalized(values):
    vector = tuple(float(value) for value in values)
    if not 1 <= len(vector) <= MAX_DIMENSIONS or not all(map(math.isfinite, vector)):
        raise InputError("invalid embedding values or dimensions")
    length = math.hypot(*vector)
    if not math.isfinite(length) or length == 0:
        raise InputError("embedding must have finite nonzero norm")
    return tuple(value / length for value in vector)


def pack(vector):
    return struct.pack(f"<{len(vector)}f", *vector)


def unpack(blob):
    if not 4 <= len(blob) <= MAX_DIMENSIONS * 4 or len(blob) % 4:
        raise InputError("invalid stored embedding; rebuild required")
    return struct.unpack(f"<{len(blob) // 4}f", blob)


class Vectors:
    """Exact cosine search with a bounded top-k heap, inside the project catalog."""

    def __init__(self, engine: Knowledge, encoder):
        self.engine = engine
        self.encoder = encoder

    @property
    def model(self):
        # Distinguish the old Chroma index state from the new storage format.
        return "sqlite-f32-v1:" + self.encoder.identity

    def rebuild(self):
        with self.engine.connect(write=True) as db:
            state = db.execute("SELECT * FROM vector_state").fetchone()
            if state["model"] != self.model:
                db.execute("DELETE FROM embedding_vectors")
            existing = db.execute("SELECT vector FROM embedding_vectors LIMIT 1").fetchone()
            dimensions = len(unpack(existing[0])) if existing else None
            cursor = db.execute(
                "SELECT id,text FROM chunks WHERE NOT EXISTS "
                "(SELECT 1 FROM embedding_vectors v WHERE v.chunk_id=chunks.id) ORDER BY id"
            )
            while batch := cursor.fetchmany(64):
                vectors = self.encoder.encode([row["text"] for row in batch])
                if len(vectors) != len(batch):
                    raise InputError("encoder returned an unexpected batch size")
                records = []
                for row, values in zip(batch, vectors):
                    vector = normalized(values)
                    if dimensions is None:
                        dimensions = len(vector)
                    if len(vector) != dimensions:
                        raise InputError("inconsistent embedding dimensions")
                    records.append((row["id"], pack(vector)))
                db.executemany("INSERT INTO embedding_vectors VALUES(?,?)", records)
            count = db.execute("SELECT count(*) FROM embedding_vectors").fetchone()[0]
            if count != db.execute("SELECT count(*) FROM chunks").fetchone()[0]:
                raise InputError("incomplete vector index")
            db.execute("UPDATE vector_state SET model=?, synced=generation", (self.model,))
            return count

    def search(self, query, limit=5, *, hybrid=False, document_id=None):
        if not query.strip() or len(query) > 1000 or not 1 <= limit <= 50:
            raise InputError("invalid vector search bounds")
        with self.engine.connect() as db:
            state = db.execute("SELECT * FROM vector_state").fetchone()
            if state["model"] != self.model or state["generation"] != state["synced"]:
                raise InputError("vector index requires rebuild")
            rows = db.execute(
                "SELECT v.chunk_id,v.vector FROM embedding_vectors v JOIN chunks k "
                "ON k.id=v.chunk_id WHERE EXISTS (SELECT 1 FROM documents d WHERE "
                "d.key=k.key AND (? IS NULL OR d.id=?))",
                (document_id, document_id),
            )

            def scores():
                query_vector = None
                for row in rows:
                    if query_vector is None:
                        encoded = self.encoder.encode([query])
                        if len(encoded) != 1:
                            raise InputError("encoder returned an unexpected query batch")
                        query_vector = normalized(encoded[0])
                    vector = unpack(row["vector"])
                    if len(vector) != len(query_vector):
                        raise InputError("embedding dimension mismatch; rebuild required")
                    score = math.fsum(a * b for a, b in zip(vector, query_vector))
                    if not math.isfinite(score):
                        raise InputError("invalid stored embedding; rebuild required")
                    yield (-max(-1.0, min(1.0, score)), row["chunk_id"])

            semantic = []
            for negative_score, cid in heapq.nsmallest(limit * 2, scores()):
                row = db.execute(
                    "SELECT "
                    + HITS
                    + CHUNKS
                    + " WHERE k.id=? AND (? IS NULL OR d.id=?) ORDER BY d.path LIMIT 1",
                    (cid, document_id, document_id),
                ).fetchone()
                if row is not None:
                    semantic.append(self.engine._hit(row, "semantic", -negative_score))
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
