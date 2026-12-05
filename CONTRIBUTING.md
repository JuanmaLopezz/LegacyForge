# Contributing to LegacyForge

Thank you for helping build a practical AI engineering toolkit for the COBOL and IBM i community. Developers, functional analysts, architects, testers, system administrators and technical writers are welcome. English is preferred for shared discussions; Spanish contributions are welcome too.

## Ways to contribute

- Report reproducible bugs or documentation gaps.
- Propose improvements to agent profiles, review workflows, retrieval or source analysis.
- Add small synthetic COBOL, CL, SQL or DDS fixtures for unsupported patterns and dialects.
- Improve accessibility, setup instructions, examples and translations.
- Review security and dependency changes responsibly.

Browse [open issues](https://github.com/JuanmaLopezz/LegacyForge/issues) and [good first issues](https://github.com/JuanmaLopezz/LegacyForge/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22). For a larger change, open an issue before implementation.

## Development setup

Fork the repository, clone your fork and work in a focused branch. Python 3.11+ with SQLite FTS5 and uv are required.

```sh
git clone https://github.com/YOUR-USERNAME/LegacyForge.git
cd LegacyForge
git switch -c feature/short-description
uv sync --locked
uv run ruff format --check src scripts tests benchmarks
uv run ruff check src scripts tests benchmarks
uv run pytest -q
uv run python benchmarks/evaluate.py
```

If changing canonical role profiles, regenerate adapters with `python scripts/sync_agents.py`. Use default FTS5 for basic development. The optional semantic extra uses local ONNX and the proposed SQLite vector backend; use trusted model weights. See [SECURITY.md](SECURITY.md).

## Pull requests

Keep changes focused. Explain the problem, approach and limitations; add a regression test where applicable; include synthetic input, expected result and observed evidence. Update documentation when changing behavior. Do not bypass failing checks. Submit a pull request against main; maintainers review scope, correctness, tests and security before merging. AI-assisted contributions are welcome, but contributors are responsible for checking correctness, provenance and rights.

## Privacy before committing

Configure a public commit identity and your GitHub-provided noreply email in your local clone if you want to keep your personal email private. See the [privacy checklist](docs/PRIVACY.md). Review staged changes and filenames before every push. Do not rely on .gitignore alone: files already tracked or deliberately force-added can still be published.

## Rights, privacy and licensing

By submitting a contribution, you confirm that you have the right to submit it under Apache License 2.0, as set out in [LICENSE](LICENSE), including Section 5. Preserve existing copyright and third-party notices. Do not submit employer/client code, real business data, credentials, private model files, proprietary documentation or material you cannot license. Use synthetic fixtures only. Do not copy external source code without documenting its origin and compatible license. No assignment of copyright is required.

Security issues should be reported privately using [SECURITY.md](SECURITY.md), not in public issues. Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).

Thank you for contributing!
