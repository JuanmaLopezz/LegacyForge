# Privacy and confidentiality checklist

LegacyForge examples and tests must use synthetic data. Never copy employer or customer source code, internal tickets, real operational settings, credentials or identifiable records into this repository.

## Local identity

To keep your personal email private, use the noreply address shown in your GitHub [email settings](https://github.com/settings/emails). In your own clone, configure the public username and that address:

```sh
git config --local user.name "YOUR-GITHUB-USERNAME"
git config --local user.email "YOUR-GITHUB-NOREPLY-ADDRESS"
```

Enable **Keep my email addresses private** and **Block command line pushes that expose my email** in your account settings. These are individual account controls, not repository settings. GitHub's push check does not replace reviewing all commits.

## Before each push

- Review `git status --short`, `git diff --cached --stat` and `git diff --cached` locally. Never post sensitive output publicly.
- Keep local catalogs, project configurations, database files, secrets, exports, backups and real ticket workspaces outside tracked sources. Do not force-add ignored private files.
- Run `uv run python scripts/check_release_hygiene.py` from the repository. It scans reachable Git blobs for selected credential patterns, checks tracked paths for private data files and reports non-noreply commit identities without revealing addresses.
- Maintainers can run the same command with `--strict-email` to require private email identities in the checked history. Contributors may legitimately choose a public email; do not rewrite someone else's attribution without authorization.
- Review names, addresses, identifiers, private paths, attachments and proprietary source manually. Automated rules do not certify confidentiality or ownership.

## Accidental exposure

Stop further publication, rotate any exposed credentials, notify the relevant data owner or security contact when necessary, and assess existing branches, tags, pull-request references, caches and copies. An ordinary deletion commit does not remove earlier copies. Follow GitHub's [sensitive-data removal guidance](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository). History rewriting changes commit identifiers and signatures; coordinate fresh clones. GitHub Support may need to remove cached views and pull-request references, and removal from third-party copies cannot be guaranteed.

Keep provenance and licensing records accurate. Anonymizing a personal identifier or fictional example does not transfer rights or remove contractual restrictions. For external publication, follow [RELEASE.md](RELEASE.md) and [SECURITY.md](../SECURITY.md).
