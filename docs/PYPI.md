# LegacyForge

LegacyForge is a local toolkit for IBM i projects. Index exported source members and documents, trace a COPYBOOK change through COBOL and CL, and resolve document citations by location and version. The CLI and the read-only MCP server share a project-scoped SQLite catalog.

## Try a synthetic project

Install the authorized local wheel in a Python 3.11+ environment. The kit includes a synthetic guide and source members.

```text
legacyforge doctor
legacyforge kit demo-kit
legacyforge --root demo-kit index examples/demo/guide.md
legacyforge --root demo-kit search liquidación
legacyforge --root demo-kit analyze examples/demo/src/POSTBATCH.cbl examples/demo/src/UPDATEBAL.cbl examples/demo/src/LEDGER.cpy examples/demo/src/RUNPOST.clle
legacyforge --root demo-kit impact LEDGER
legacyforge --root demo-kit workflow LF-001 LEDGER liquidación
legacyforge --root demo-kit mcp
```

The `web` extra adds an authenticated REST API and a browser library for loopback use. The `semantic` extra adds optional ONNX and SQLite cosine retrieval with locally supplied weights. This candidate removes ChromaDB; existing installations must rebuild their vector index. Static analysis covers documented language subsets. IBM i compilation and execution require a separately authorized environment.

The original LegacyForge source is licensed under Apache-2.0 to the extent of the licensors' rights. Third-party components retain their own terms. This package is prepared for local review only; public package release remains blocked pending dependency, provenance and privacy checks.
