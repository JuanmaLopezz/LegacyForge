# LegacyForge — AI Engineering Toolkit for IBM i

**Local-first knowledge retrieval, source-code intelligence and evidence-driven AI engineering for COBOL, CL and Db2 for i.**

[Español](README.es.md) · [Architecture](docs/ARCHITECTURE.md) · [Implementation evidence](docs/IMPLEMENTATION_STATUS.md) · [Roadmap](docs/ROADMAP.md)

![Version](https://img.shields.io/badge/version-0.4.2-blue)
![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![Platform](https://img.shields.io/badge/platform-IBM%20i-555)
![MCP](https://img.shields.io/badge/MCP-read--only-555)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![CI](https://github.com/JuanmaLopezz/LegacyForge/actions/workflows/ci.yml/badge.svg)](https://github.com/JuanmaLopezz/LegacyForge/actions/workflows/ci.yml)
![Status](https://img.shields.io/badge/status-early%20development-orange)

> **Development status:** a working local toolkit, validated on synthetic fixtures and documented integration tests. The source repository welcomes community contributions under Apache 2.0. Packaged releases remain blocked pending the remaining provenance, privacy and final release checks. This is not a production-certified IBM i compiler, runtime or deployment tool.

**Help shape the future of AI-assisted COBOL engineering.** Whether you are a developer, functional analyst, technical analyst or IBM i specialist, your experience matters. [Contribute](#help-build-legacyforge) · [Share feedback or propose an improvement](https://github.com/JuanmaLopezz/LegacyForge/issues/new/choose) · [Star this repository](https://github.com/JuanmaLopezz/LegacyForge)

## What is LegacyForge?

Enterprise legacy systems contain decades of business rules, shared copybooks, batch processes, database dependencies and operational documentation. Understanding the consequences of a small change can require navigating many source members and documents before writing a single line of code.

LegacyForge combines a local document knowledge engine, a static source analyzer, structured review workflows and 18 specialized AI engineering profiles in a single toolkit. It helps engineers answer questions such as:

- Which programs and batch jobs might be affected by changing this copybook?
- Where is the business rule documented, and can I reopen the exact supporting passage?
- What calls, SQL objects, files and interfaces should be reviewed before a change?
- What evidence, tests and approvals are missing before a proposed design is ready?
- How can Claude Code or Codex access relevant project knowledge without repeatedly loading an entire codebase?

The toolkit is designed for IBM i (AS/400) engineering, including banking and other enterprise environments. It also provides limited lexical analysis for GnuCOBOL and Enterprise COBOL. The local retrieval and review facilities can be useful without connecting to a live IBM i system.

## Capabilities at a glance

| Capability | What it provides |
|---|---|
| AI engineering profiles | 18 role definitions, native Claude Code adapters, sequential Codex instructions |
| Local knowledge engine | Document ingestion, versioned citations, SQLite FTS5 search and optional semantic/hybrid ranking |
| Source intelligence | COBOL/CL dependency graph, symbol and reference lookup, direct and transitive impact |
| Evidence-driven workflows | 12 review cases plus the original impact-to-design workflow |
| MCP integration | Read-only access to knowledge, source analysis, validation and ticket evidence |
| CLI | Local indexing, search, analysis, review, kit generation and service management |
| Web library and REST API | Upload, browse, search, resolve citations and confirmed deletion |
| Automation | Optional Docker Compose deployment and authenticated n8n search webhook |
| Optional AI generation | Source-grounded extract selection with Ollama, Anthropic or OpenAI |
| Observability | Optional local Langfuse metrics, without query or source text in the event |
| Distribution tooling | Python wheel and source distribution, Claude Code plugin build, dependency inventory and SBOM |

## Architecture

One Python engine serves the interfaces below. The project root and project identifier define the authorized scope. SQLite is the source of truth for document content and provenance.

```mermaid
flowchart TD
    DOC["Documents and exported source members"] --> K["Knowledge engine"]
    SRC["COBOL / CL / SQL source set"] --> A["Static analyzer"]
    K --> DB["SQLite + FTS5"]
    K -. optional .-> V["Local ONNX embeddings + SQLite"]
    A --> G["Symbol and dependency snapshot"]
    DB --> W["Evidence-driven review workflows"]
    G --> W
    W --> T["Ticket artifacts and review status"]
    C["CLI"] --> K
    C --> A
    C --> W
    M["Read-only MCP server"] --> DB
    M --> G
    M --> T
    CC["Claude Code / Codex"] --> M
    WEB["Web library / REST API"] --> K
    N["Optional n8n webhook"] --> WEB
```

The Python modules separate workspace boundaries, data contracts, readers, retrieval, vector indexing, lexical analysis, workflows, client adapters and optional generation. No cloud model is required for basic indexing, FTS5 retrieval, dependency analysis or MCP evidence access.

[Architecture details](docs/ARCHITECTURE.md) · [Component provenance](docs/MIGRATION.md)

## 1. Specialized AI engineering team

LegacyForge includes 18 canonical profiles under `agents/`, with native Claude Code adapters in `.claude/agents/`. The leader selects the roles relevant to a task instead of treating every role as mandatory for every request.

| Role | Main responsibility |
|---|---|
| Technical Lead | Scope, coordination, risk and handoffs |
| Functional Analyst | Business rules, requirements and acceptance criteria |
| Analyst Programmer | Technical specifications, interfaces and data structures |
| Batch COBOL Developer | ILE COBOL batch logic, files and transaction considerations |
| Interactive COBOL Developer | Display-file-driven interactions and DDS-related interfaces |
| CL Developer | CL/CLLE orchestration, job submission and compilation procedures |
| Db2 Developer | Embedded SQL, database objects and access-path review |
| Architect | IBM i architecture, integrations and technical boundaries |
| Security Reviewer | Authorization, sensitive data and security review |
| QA Engineer | Test plans, regression coverage and verification evidence |
| Standards Reviewer | COBOL, CL and SQL style and review checks |
| SCM Engineer | Version control, release preparation and change management |
| Technical Writer | Documentation, operational guides and runbooks |
| Knowledge Engineer | Source ingestion, retrieval and verifiable citations |
| Impact Analyst | Dependencies, change scope and unresolved references |
| Modernization Engineer | Incremental improvement of legacy systems |
| Incident Investigator | Evidence-led investigation of faults and logs |
| Performance Engineer | Performance review and optimization proposals |

Profiles define inputs, deliverables, permitted retrieval tools, initial context budgets and escalation rules. Claude Code uses the generated adapters; Codex follows the canonical profiles and sequential handoffs described in [AGENTS.md](AGENTS.md). Agent discovery has been tested; full model-driven execution of all 18 roles has not yet been validated.

The project also ships COBOL batch, interactive and copybook templates, CL batch and compilation templates, a Db2 stored procedure template, coding guides, technical specification templates, test plans and runbooks.

## 2. Local knowledge engine

LegacyForge consolidates the document retrieval capabilities explored in DocuSense and AskMyDocs into one engine, with component provenance and migration documented separately. It does not require the original projects to run.

| Input | Citation location |
|---|---|
| Text, Markdown, JSON, YAML and exported logs | Text location |
| COBOL, copybooks, CL/CLLE, SQL, DDS and RPG exports | Source location |
| PDF with an embedded text layer | Page |
| DOCX | Body paragraph |
| XLSX | Worksheet and row |
| CSV | Logical record |

Every retrieved fragment carries document identity, content hash, revision and location. The catalog supports content-based deduplication, separate identities for different paths, transactional updates, reingestion and confirmed removal. Failed reingestion preserves the last successful revision.

**Search modes**

- **FTS5:** local lexical retrieval, with no model or API key.
- **Semantic:** optional local ONNX embeddings and SQLite vector storage.
- **Hybrid:** combines lexical and cosine-similarity rankings.

The semantic index is rebuilt after catalog changes; model changes require rebuilding. Old XLS, OCR and visual interpretation are not supported. XLSX uses cached formula values. Exported EBCDIC text requires an appropriate encoding.

**Semantic backend migration (0.4.2):** LegacyForge removes ChromaDB and uses SQLite exact cosine ranking. Rebuild with the same trusted model directory after upgrading. Default FTS5 remains available without models. The SQLite migration passed remote CI; see the release evidence below. See [knowledge engine](docs/KNOWLEDGE.md) and [security review](docs/SECURITY_REVIEW.md).

## 3. COBOL and IBM i source intelligence

The static analyzer builds a conservative lexical snapshot of an explicitly selected source set. It records source locations and SHA-256 evidence rather than claiming compiler-level certainty.

Supported analysis includes:

- Program identifiers, divisions, sections, paragraphs and hierarchical data declarations.
- COPY dependencies, including supported qualification and REPLACING references.
- Literal CALL targets, dynamic/unresolved calls, PERFORM and THRU.
- SELECT, FD, file operations and supported device/file references.
- Embedded SQL references to tables, views and procedures, basic DDL, COMMIT and ROLLBACK.
- CL relationships with programs and files.
- Direct/transitive dependents, cycles, symbol lookup and source-reference inspection.

Choose `ibmi`, `gnucobol` or `enterprise` dialect rules and automatic, fixed or free source format. Dynamic and ambiguous targets retain uncertainty; COPY REPLACING is not expanded into fully preprocessed source. Complete DDS/RPG analysis, dynamic SQL, complex fixed-format literal continuation and multi-program members are outside the verified subset.

This is an impact-analysis aid, not a substitute for compiler diagnostics or testing on an authorized IBM i partition. [Dialect coverage](docs/progress/E3.md) · [IBM i assumptions](docs/IBM_I.md)

## 4. Review workflows and engineering tickets

A ticket collects relevant sources, dependency evidence, a task-specific brief, checks and review status. The engine verifies citations and snapshot freshness and can block a proposal when required evidence is absent or lint fails. Human approval, standards/QA/security review and IBM i execution remain distinct from preparation of the ticket.

| Review case | Purpose | Required input |
|---|---|---|
| `functional` | Analyze business requirements | Query |
| `new-program` | Prepare new-program requirements | Query |
| `documentation` | Prepare evidence-based documentation | Query |
| `impact` | Examine affected members | Symbol/path |
| `code-review` | Review existing source | Symbol/path |
| `sql` | Review SQL-related changes | Symbol/path |
| `design` | Prepare a technical design | Both |
| `interactive` | Review interactive COBOL changes | Both |
| `incident` | Investigate incidents using evidence | Both |
| `modernization` | Assess incremental modernization | Both |
| `performance` | Prepare performance review | Both |
| `testing` | Prepare verification scope | Both |

The original `workflow` command creates an impact-to-design ticket. Artifacts remain under a project-specific workspace and can be retrieved through MCP for the next engineering role.

## 5. Quick start — local, no cloud API key

Prerequisites: Git, Python 3.11+ with SQLite FTS5, and [uv](https://docs.astral.sh/uv/). Access to the repository and Python dependencies is needed during setup. The synthetic demo runs offline after installation.

```sh
git clone https://github.com/JuanmaLopezz/LegacyForge.git
cd LegacyForge
uv sync --locked
uv run legacyforge doctor
uv run legacyforge kit demo-kit
uv run legacyforge --root demo-kit index examples/demo/guide.md
uv run legacyforge --root demo-kit search liquidación
uv run legacyforge --root demo-kit analyze examples/demo/src/POSTBATCH.cbl examples/demo/src/UPDATEBAL.cbl examples/demo/src/LEDGER.cpy examples/demo/src/RUNPOST.clle
uv run legacyforge --root demo-kit impact LEDGER
uv run legacyforge --root demo-kit workflow LF-001 LEDGER liquidación
```

### What the demo shows

```mermaid
flowchart LR
    RUNPOST["RUNPOST.clle"] --> POSTBATCH["POSTBATCH.cbl"]
    POSTBATCH --> LEDGER["LEDGER.cpy"]
    UPDATEBAL["UPDATEBAL.cbl"] --> LEDGER
```

Changing LEDGER directly affects POSTBATCH and UPDATEBAL; RUNPOST is a transitive dependent. The search retrieves synthetic functional documentation, and the workflow creates a design ticket combining source and graph evidence. Inspect the result in `demo-kit/workspaces/<project-key>/LF-001/`.

Use an unused kit and ticket name when repeating the example. For a read-only impact investigation, stop after `impact`. With a locally installed wheel, omit the `uv run` prefix.
For a separate example of reading a proposed review without treating it as a root-cause finding, see [the synthetic incident walkthrough](docs/SYNTHETIC_INCIDENT.md).

## 6. Command-line reference

Global `--root` and `--project` options select the authorized project. Place them before the subcommand. Use `legacyforge --help` and individual subcommand help for all flags.

| Command | Purpose |
|---|---|
| `doctor` | Check the local environment |
| `kit <directory>` | Generate a project kit with profiles and synthetic demo |
| `index <paths>` | Index explicit project-relative source paths |
| `search <query>` | Retrieve evidence; optional strategy and document filter |
| `vectors --model <directory>` | Build/reconcile the optional local vector index |
| `delete <document-id>` | Preview deletion; use `--confirm` to apply |
| `analyze <paths>` | Replace source graph for an explicit source set |
| `graph <path>` | Inspect member declarations and references |
| `impact <symbol>` | Trace direct and transitive dependents |
| `workflow <ticket> <symbol> <query>` | Create an impact-to-design ticket |
| `review <ticket> --case <case>` | Create a case-specific review with required inputs |
| `answer <query> --provider ... --model ...` | Optional source-grounded extract generation |
| `mcp` | Start a read-only stdio MCP server |
| `serve` | Start the optional local web library and API |

## 7. Connect Claude Code and Codex through MCP

Install LegacyForge in an activated environment with its executable on PATH. Create and index an authorized project directory, then register the server with the chosen client. Use an absolute root path; replace the example with your own.

```sh
claude mcp add --transport stdio --scope local legacyforge -- legacyforge --root "/path/to/project" --project demo mcp
codex mcp add legacyforge -- legacyforge --root "/path/to/project" --project demo mcp
```

In Claude Code, inspect the native adapters with `/agents`. Codex uses [AGENTS.md](AGENTS.md) for role selection and handoffs. A local Claude Code plugin can also be built with `python scripts/build_plugin.py`; see [distribution instructions](docs/progress/E4.md).

The MCP server exposes 13 read-only tools:

| Area | Tools |
|---|---|
| Knowledge | `search_knowledge`, `get_document`, `get_document_excerpt`, `list_documents` |
| Context | `get_project_context`, `get_ticket_context` |
| Source intelligence | `find_symbol`, `find_references`, `get_dependencies`, `analyze_impact`, `inspect_source_graph`, `search_code`, `validate_source` |

Indexing and mutation are explicit CLI/API operations, not MCP tools. MCP evidence access itself needs no model API key. An AI client may transmit retrieved context to its configured provider; only connect authorized material. [Client setup](docs/CLIENTS.md)

## 8. Web library, REST and n8n

The browser interface provides document upload, search, metadata and reopening exact citations. The API and CLI share the same project catalog. Separate reader and writer credentials limit access.

Native launch on Windows PowerShell, from a checkout:

```powershell
uv sync --locked --extra web
python scripts/init_web_secrets.py
$env:LEGACYFORGE_API_TOKEN_FILE = (Resolve-Path .legacyforge/secrets/api_writer).Path
$env:LEGACYFORGE_READ_TOKEN_FILE = (Resolve-Path .legacyforge/secrets/api_reader).Path
uv run --locked --extra web legacyforge --root . --project demo serve
```

Open [http://127.0.0.1:8765/](http://127.0.0.1:8765/) and use the generated reader or writer token. Protect token files; do not commit them.

The REST API exposes health, project information, document upload/list/details, search, citation resolution and confirmed deletion. The OpenAPI schema is at `/openapi.json`.

```powershell
python scripts/init_web_secrets.py
docker compose up --build -d --wait gateway
docker compose --profile n8n up -d --wait n8n
```

Compose publishes the gateway on loopback and keeps API/n8n processes on internal networks. The optional authenticated n8n webhook at `/webhook/legacyforge-search` queries the same catalog with a read-only API credential. Native and container catalogs are separate. See [full setup, endpoint reference, migration and backup notes](docs/WEB.md).

## 9. Optional AI generation and context efficiency

Retrieval and static analysis operate independently of a generative model. The optional `answer` command selects an exact passage from up to five retrieved FTS5 sources and verifies its document, revision and fragment. Invalid selections or missing evidence return `insufficient_evidence`; human review of relevance is still necessary.

```sh
uv run legacyforge --root demo-kit answer "liquidación" --provider ollama --model <installed-model>
```

| Provider | Requirements |
|---|---|
| Ollama | Local service at loopback port 11434 and an installed model |
| Anthropic | Dedicated API key and explicit `--allow-cloud` per request |
| OpenAI | Dedicated API key and explicit `--allow-cloud` per request |

Cloud calls can transmit questions and excerpts and incur separate API costs. A Claude Code subscription is not an API credit balance. The provider contracts were exercised with local simulated servers; actual model inference quality is not yet measured.

Context efficiency is a core design goal:

- Retrieve focused excerpts and graph evidence instead of supplying complete documents.
- Select specialized roles only when relevant; use bounded handoffs and persistent ticket artifacts.
- Limit generation input by a configurable byte budget (8,192 bytes by default) and bound output to 512 tokens.
- Reuse the local catalog across CLI, MCP, REST and workflows.
- Optionally collect local Langfuse metrics such as latency and reported token counts without including prompt/source content.

These are design mechanisms, not a claim of measured provider-token savings. [Generation and metrics evidence](docs/progress/E2.md)

## 10. Repository layout

```text
src/legacyforge/      Python engine, CLI, MCP, REST, web and optional generation
agents/               Canonical role profiles
.claude/agents/       Generated Claude Code adapters
config/               Project configuration
standards/            COBOL, CL and SQL engineering guides
templates/            Source and documentation templates
examples/demo/       Synthetic sample sources and functional guide
tests/                Automated regression and boundary tests
benchmarks/           Reproducible small-corpus evaluation
scripts/              Build, agent sync and smoke-test utilities
deploy/               Local gateway and n8n configuration
docs/                 Architecture, usage, evidence, migration and roadmap
workspaces/           Ticket workspace convention
AGENTS.md             Codex workflow instructions
CLAUDE.md             Claude Code project instructions
```

The development plan uses task-specific modules and persistent progress records to avoid loading all instructions at once.

## 11. Validation and project maturity

### Current development line (0.4.2)

The 0.4.2 release candidate passed [GitHub Actions](https://github.com/JuanmaLopezz/LegacyForge/actions/runs/47510553221) on December 5, 2026: 59 tests passed, 3 skipped, 60 external packages audited with no known vulnerabilities, and 395 reachable Git blobs scanned with no findings for the checked credential patterns. Strict Twine, wheel/sdist/plugin builds, license checks, Docker build and installed CLI/MCP smoke tests also passed. These checks are scoped to the tested revision and are not guarantees of security, confidentiality or production readiness. See [release evidence](docs/progress/E5.md).

### Historical 0.4.1 local evidence (December 4, 2026):

| Check | Recorded result |
|---|---|
| Automated regression suite | 58 local tests passed |
| Python lint and format | Ruff checks passed |
| Package build | Wheel and sdist validated with strict Twine |
| Installation | Isolated wheel/sdist smoke tests and local package index |
| Claude Code plugin | Manifest checked; 18 profiles and connected MCP discovered |
| MCP | Official stdio client negotiation and evidence retrieval |
| Web and automation | Browser, REST, Compose and n8n integration exercised |
| Synthetic evaluation | 4/4 expected citations and dependency edges in the original corpus |
| Dependency inventory | CycloneDX SBOM with 102 components |

These are reported repository test results, not independent certification or production adoption metrics. Real generative-model execution of the agent team, real Langfuse ingestion, GnuCOBOL compilation and IBM i compilation/runtime validation remain outstanding.

Reproduce the core tests:

```sh
uv sync --locked
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
uv run python benchmarks/evaluate.py
```

Optional browser and semantic tests require their documented prerequisites. See [evaluation](docs/EVALUATION.md), [implementation evidence](docs/IMPLEMENTATION_STATUS.md) and [packaging evidence](docs/progress/E4.md).

## 12. Security and responsible use

**Fictional examples:** Bank names, IBM i libraries, programs, database objects, tickets and operational scenarios used in this project's examples are fictional or synthetic. Historical references to internal use, teams and approval processes describe illustrative development scenarios and do not refer to an actual employer, customer or corporate environment.

LegacyForge is designed for a trusted local operator, not an internet-facing multi-tenant service. It confines project paths, uses explicit write operations, separates reader/writer credentials and treats retrieved content as data rather than executable instructions. No IBM i production execution or deployment is provided.

Use authorized source material, protect the local catalog and secrets, and review generated designs and code before use. Backups may contain original documents. Logical deletion is not forensic erasure. Local controls do not establish regulatory compliance.

**Release status:** the historical audit found four advisories in ChromaDB 1.5.9. The current development line replaces ChromaDB with a transactional SQLite vector index, preserving local semantic and hybrid retrieval. Its exact search scans the available vectors; performance on large corpora has not been benchmarked. The migration's full lock audit and packaging checks passed. Provenance/privacy review and validation of final release artifacts remain required.

[Security review](docs/SECURITY_REVIEW.md) · [Security policy](SECURITY.md) · [Release checklist](docs/RELEASE.md)

## 13. Roadmap and contribution

The current goal is to build a useful community-driven toolkit for COBOL developers, analysts and IBM i engineers. Public source collaboration is welcome; production deployment and packaged release validation are ongoing.

Next priorities include validating real model-driven workflows, expanding dialect fixtures and parser coverage, benchmarking semantic search at scale, maintaining remote CI, testing in authorized IBM i environments, completing release reviews and learning from community feedback.

### Help build LegacyForge

LegacyForge is an invitation to the COBOL community to build something useful together. Decades of knowledge accumulated by developers and analysts deserve to be preserved, shared and strengthened with modern tools. The project's direction should be informed by the people who work with legacy systems every day.

**Everyone can contribute, even without writing code.**

- ⭐ **Star the repository** if you find the idea valuable. It helps others discover the project.
- **Share professional feedback:** tell us which recurring engineering problems matter most, what works, what is missing and how the toolkit could fit your daily workflow. [Open an issue](https://github.com/JuanmaLopezz/LegacyForge/issues/new/choose).
- **Try the synthetic demo:** report reproducible results, installation difficulties or unexpected behavior. No cloud API key is required for basic FTS5 retrieval and static analysis.
- **Contribute code, tests or documentation:** improve COBOL/CL/SQL coverage, agent profiles, workflows, examples, usability or translations. Explore [good first issues](https://github.com/JuanmaLopezz/LegacyForge/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) or [fork the project](https://github.com/JuanmaLopezz/LegacyForge/fork) and submit a pull request.
- **Spread the word:** share LegacyForge with colleagues and other COBOL or IBM i communities.

### Contribution and responsible-use conditions

Contribute only material you are entitled to share under Apache-2.0. Use synthetic, reproducible examples; never upload employer or customer source code, confidential documentation, credentials or real business or personal data. Preserve required third-party notices and verify AI-assisted contributions before submitting them. Contributions are reviewed before merging. Report potential vulnerabilities privately according to [SECURITY.md](SECURITY.md).

LegacyForge is under active development and intended for a trusted local operator. The code is provided under the terms of Apache-2.0, without warranties. Review results before relying on them and do not treat them as production approval, regulatory certification or a substitute for testing on an authorized IBM i environment. Remaining provenance, privacy and external release checks are documented in [RELEASE.md](docs/RELEASE.md). The latest CI result does not certify every configuration.

**Let's build a better engineering ecosystem for COBOL developers and analysts, together.**

For development guidelines see [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), [CHANGELOG.md](CHANGELOG.md) and [ROADMAP.md](docs/ROADMAP.md).

## License and availability

LegacyForge's original material is licensed under [Apache License 2.0](LICENSE), to the extent of the rights held by its licensors. See [NOTICE](NOTICE) for attribution and third-party rights. Dependencies retain their own licenses. Remaining provenance and privacy checks are tracked in the [release checklist](docs/RELEASE.md); no rights in employer-owned or other third-party material are granted by this license. CI builds review artifacts under the repository's [Actions](https://github.com/JuanmaLopezz/LegacyForge/actions) tab when all checks pass. No package is published on PyPI or a plugin marketplace.

LegacyForge is an independent project. IBM i, Claude Code, Codex and other named technologies belong to their respective owners; no affiliation or endorsement is implied.
