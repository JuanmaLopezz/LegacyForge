# Walk through a synthetic COBOL incident

Use this example to see what an incident ticket actually establishes. A fictional batch has a reconciliation difference after a copybook precision change. Your goal is to collect the affected source members and the note describing the symptom, **not** to infer that the copybook change caused the difference.

## Prepare the local evidence

From the repository root, after [the Quick start prerequisites](../README.md#5-quick-start--local-no-cloud-api-key), use a fresh kit name. These commands use a POSIX shell and only local synthetic inputs after dependency installation.

```sh
uv sync --locked
uv run legacyforge kit demo-incident
cat > demo-incident/examples/demo/incident.md <<'NOTE'
# Synthetic incident: scale mismatch
A fictional batch run was flagged during reconciliation. Operators observed a difference after a precision change in LEDGER. This is a symptom, not a root-cause finding. Review the direct member usage and compare pre-change and post-change totals before proposing any correction.
NOTE
uv run legacyforge --root demo-incident index examples/demo/incident.md
uv run legacyforge --root demo-incident analyze \
  examples/demo/src/POSTBATCH.cbl examples/demo/src/UPDATEBAL.cbl \
  examples/demo/src/LEDGER.cpy examples/demo/src/RUNPOST.clle
uv run legacyforge --root demo-incident review LF-INC-001 \
  --case incident --symbol LEDGER --query precision
```

The index command reports `indexed` for the note. The analysis returns four symbols and four edges for this fixture. The review command's outer `status` is `ok` (the command ran); its `data.status` is `proposed` (the incident brief is not approved). On a rerun, use a new kit name rather than overwriting your first run.

## Read the evidence

Under `demo-incident/workspaces/<project-key>/LF-INC-001/`:

| File | What it tells you |
| --- | --- |
| `impact.json` | `POSTBATCH.cbl` and `UPDATEBAL.cbl` directly use `LEDGER.cpy`. `RUNPOST.clle` appears as a transitive dependent. Use the evidence entries to locate the COPY and CALL statements. |
| `sources.json` | The note is indexed with a source location and content hash. It documents an observed symptom in the story; it is not evidence that precision caused it. |
| `source-graph.json` and `checks.json` | The static snapshot and its checks. `compiled` is false. |
| `brief.json` and `manifest.json` | The proposed handoff and review state. Technical go, human approval and IBM i execution remain pending. |

A useful follow-up would compare batch totals before and after the change with the same inputs, and check whether the difference also appears with the old copybook. This walkthrough does not execute COBOL, contact IBM i, or establish a cause.
