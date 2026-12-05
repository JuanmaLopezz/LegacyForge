# Security policy

## Supported scope

LegacyForge is an early-development local toolkit for a trusted operator using an authorized project directory. It is not a production-certified IBM i deployment tool or an internet-facing multi-tenant service. The current development line is 0.4.x; no stable package release or guaranteed support window is offered.

## Reporting vulnerabilities

Use the repository's [Security tab](https://github.com/JuanmaLopezz/LegacyForge/security) to report privately if private vulnerability reporting is enabled. Otherwise contact the maintainer privately through a contact method listed on the [GitHub profile](https://github.com/JuanmaLopezz). Do not post exploit details, credentials, customer files or proprietary source in a public issue.

Include affected version, component, impact, reproducible steps with synthetic data, and any proposed fix. Rotate potentially exposed credentials through their issuing service. Maintainers will review reports as capacity permits; no fixed response SLA is promised.

## Dependency security and release status

The December 4, 2026 dependency audit recorded four unresolved advisories in ChromaDB 1.5.9. Version 0.4.2 removes ChromaDB in favor of local SQLite cosine search. The [December 5 CI run](https://github.com/JuanmaLopezz/LegacyForge/actions/runs/47510553221) passed the full locked audit (60 external packages; no known vulnerabilities), 59 tests and packaging checks. Remaining provenance, real-model validation and external distribution checks are documented in the release checklist. Default FTS5 requires no model. See the [security review](docs/SECURITY_REVIEW.md) and [release checklist](docs/RELEASE.md).

Source publication and Apache licensing do not certify the safety of any installation. Model-client cloud transmission requires authorization; protect local catalogs and secrets and review generated outputs.
