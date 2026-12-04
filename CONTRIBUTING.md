# Development

Start from an authorized checkout and a feature branch. Install with `uv sync --locked`. Run `uv run ruff format --check src scripts tests benchmarks`, `uv run ruff check src scripts tests benchmarks` and `uv run pytest -q`. Run `uv run python benchmarks/evaluate.py` for the labelled example. Run `python scripts/sync_agents.py` after changing the canonical profile catalogue.

Use synthetic fixtures and include the input, expected result and observed evidence for a change. Work on one module at a time. Keep real customer files, credentials, private models and ticket outputs outside contributions. Review distribution rights with the owner before sharing any changes externally.
