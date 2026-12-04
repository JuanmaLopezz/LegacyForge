# LegacyForge for IBM i

Trace a proposed COBOL change from a copybook to its callers, then retrieve the source material behind the design. LegacyForge runs locally. The CLI and read-only MCP server share one Python engine. The project kit supplies eighteen Claude Code agent adapters and a sequential Codex workflow. The project is under internal review. [Español](README.es.md) · [Dialect coverage and review tickets](docs/progress/E3.md).

## Try a copybook change

Requires Python 3.11+ with SQLite FTS5. From a checkout, install the locked environment with `uv sync --locked` and run each command below using `uv run legacyforge`. From the local wheel, install it in a fresh environment and use the commands as written. Package installation needs access to its dependencies. The example runs offline and uses synthetic records.

```sh
legacyforge doctor
legacyforge kit demo-kit
legacyforge --root demo-kit index examples/demo/guide.md
legacyforge --root demo-kit search liquidación
legacyforge --root demo-kit analyze examples/demo/src/POSTBATCH.cbl examples/demo/src/UPDATEBAL.cbl examples/demo/src/LEDGER.cpy examples/demo/src/RUNPOST.clle
legacyforge --root demo-kit impact LEDGER
legacyforge --root demo-kit workflow LF-001 LEDGER liquidación
```

POSTBATCH and UPDATEBAL use LEDGER directly. RUNPOST depends on it through POSTBATCH. The ticket under `demo-kit/workspaces/<project-key>/LF-001/` contains the design, source references, graph evidence, checks and review status. A new kit or ticket needs an unused name. Run `legacyforge --root demo-kit mcp` to serve the same index to an approved client. [Client integration](docs/CLIENTS.md).

## Capabilities and limits

- Retrieve text, exported source members, PDFs with text, Word paragraphs, workbook rows and CSV records. Every fragment carries a path, hash, version and location. The optional semantic extra supports local MiniLM ONNX embeddings, Chroma and hybrid ranking. Its distribution is blocked pending advisory review. [Knowledge engine](docs/KNOWLEDGE.md).
- Trace supported literal CALL, COPY, embedded SQL and CL references. Dynamic and ambiguous targets retain their uncertainty. IBM i compilation and deployment require a separately authorized environment. [Platform assumptions](docs/IBM_I.md).
- Open the local web library to upload a document, search it and follow a citation back to its source. Install the optional `web` extra for native use, or run the Docker Compose stack. Its optional n8n webhook searches with a read-only credential. [Setup, REST contract and migration](docs/WEB.md).
- Reproduce the local tests and small labelled evaluation. Model providers and additional dialect coverage are tracked in the roadmap. [Evidence](docs/IMPLEMENTATION_STATUS.md) · [Evaluation](docs/EVALUATION.md) · [Roadmap](docs/ROADMAP.md).

## Project status

Internal use. The owner has reserved decisions on licensing and external distribution. See the [security review](docs/SECURITY_REVIEW.md) and [release checklist](docs/RELEASE.md).
