# Release checklist / Publicación de paquetes

**Current development line: 0.4.2.** Source collaboration is open under Apache-2.0 for material the licensors have rights to license. The previous ChromaDB dependency blocker is resolved. See [E5](progress/E5.md) and [community status](COMMUNITY.md).

## Verified build

[CI run 47510553221](https://github.com/JuanmaLopezz/LegacyForge/actions/runs/47510553221) passed 59 tests (3 skipped), the full locked dependency audit, a redacted history scan, strict Twine, package license checks, isolated CLI/MCP smoke and Docker build. The [artifact](https://github.com/JuanmaLopezz/LegacyForge/actions/runs/47510553221/artifacts/15929185762) contains the wheel, source distribution, Claude Code plugin ZIP, CycloneDX SBOM and SHA256SUMS. Review artifacts expire after 30 days and are not published package releases.

## Final release gate

1. Follow the [privacy checklist](PRIVACY.md), check commit metadata and repository history, confirm all source rights, review proprietary or confidential material and any applicable third-party notices. The owner's authorization does not establish rights belonging to other parties.
2. Repeat CI on the exact release commit, verify checksums and review the SBOM. Run real-model semantic and browser tests where available. Do not claim production IBM i validation without an authorized environment.
3. Build from the reviewed checkout. Use a fresh dist directory to avoid mixing historical 0.4.1 files with 0.4.2 artifacts.

```powershell
uv sync --locked --extra web --extra semantic
uv run python scripts/check_release_hygiene.py
uv run pytest -q
uv audit --locked
uv build --out-dir dist
uvx --from twine==7.0.0 twine check --strict dist/legacyforge-0.4.2-py3-none-any.whl dist/legacyforge-0.4.2.tar.gz
uv run python scripts/build_plugin.py
uv export --locked --format cyclonedx1.5 --all-extras --no-dev -o dist/sbom.cdx.json
```

The Python and Claude Code artifacts include Apache license and notices. Model weights are not bundled. Validate their own licenses before redistribution.

## GitHub Releases and PyPI

After completing the release gate, the maintainer may create a GitHub Release from the exact reviewed main commit using tag v0.4.2, and attach the verified artifacts. Do not re-upload old 0.4.1 packages.

The PyPI name must be confirmed at publication time. A PyPI account with two-factor authentication and rights to the package name is required. Prefer [Trusted Publishing](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/) with a dedicated protected GitHub environment and an explicit publish workflow; alternatively, upload only the validated wheel and sdist using Twine with a securely entered PyPI token. Do not put credentials in the repository. No publisher account or deployment workflow has been configured by this change.

## Claude Code plugin

The verified build includes the installable ZIP. Extract it locally, install the matching wheel in an environment on PATH, set LEGACYFORGE_PROJECT_ROOT to an authorized absolute directory, and run `claude --plugin-dir <extracted-directory>`. See [E4](progress/E4.md) for the prior client smoke procedure. The 0.4.2 ZIP has been built and inspected, not yet tested with the real Claude Code client. Public marketplace submission is separate and has not been performed.
