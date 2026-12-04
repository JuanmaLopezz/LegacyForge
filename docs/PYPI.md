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

The `web` extra adds an authenticated REST API and a browser library for loopback use. The `semantic` extra adds optional ONNX and Chroma retrieval with locally supplied weights. Its distribution is subject to dependency review. Static analysis covers documented language subsets. IBM i compilation and execution require a separately authorized environment.

This package is prepared for internal review. Distribution rights and the license remain under owner review.
