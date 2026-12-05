"""Redacted checks for obvious secrets, private paths and commit emails."""

import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES = {
    "private-key": rb"(?m)^-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----$",
    "github-token": rb"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{80,})\b",
    "anthropic-key": rb"\bsk-ant-api03-[A-Za-z0-9_-]{80,}\b",
    "openai-key": rb"\bsk-(?:proj|svcacct)-[A-Za-z0-9_-]{40,}\b",
    "aws-access-key": rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
}


def git(*args, data=None):
    return subprocess.check_output(["git", *args], cwd=ROOT, input=data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--strict-email", action="store_true", help="require private commit email identities"
    )
    args = parser.parse_args()
    if git("rev-parse", "--is-shallow-repository").strip() == b"true":
        raise SystemExit("Full history checkout required")
    findings = []
    for path in git("ls-tree", "-r", "--name-only", "-z", "HEAD").split(b"\0"):
        if not path:
            continue
        name = path.rsplit(b"/", 1)[-1].lower()
        if (
            name == b".env"
            or name.startswith(b".env.")
            or name.endswith(
                (
                    b".local.yaml",
                    b".local.yml",
                    b".local.json",
                    b".pem",
                    b".key",
                    b".p12",
                    b".jks",
                    b".pfx",
                    b".kdbx",
                    b".db",
                    b".sqlite",
                    b".sqlite3",
                    b".db-wal",
                    b".db-shm",
                    b".sqlite-wal",
                    b".sqlite-shm",
                    b".sqlite3-wal",
                    b".sqlite3-shm",
                    b".bundle",
                )
            )
            or any(
                part
                in {
                    b".legacyforge",
                    b"dist",
                    b"secrets",
                    b"credentials",
                    b"private-data",
                    b"customer-data",
                    b"client-data",
                    b"private",
                    b"exports",
                }
                for part in path.lower().split(b"/")[:-1]
            )
            or (path.startswith(b"workspaces/") and path.count(b"/") > 1)
        ):
            findings.append("unexpected tracked private path (name withheld)")
    objects = git("rev-list", "--objects", "--no-object-names", "HEAD")
    rows = git("cat-file", "--batch-check", data=objects).splitlines()
    scanned = 0
    for row in rows:
        oid, kind, size = row.decode("ascii").split()
        if kind != "blob":
            continue
        if int(size) > 10 * 1024 * 1024:
            findings.append(f"oversized unreviewed blob {oid}")
            continue
        blob = git("cat-file", "blob", oid)
        scanned += 1
        for name, pattern in RULES.items():
            if re.search(pattern, blob):
                findings.append(f"{name} pattern in blob {oid} (value withheld)")
    # Inspect raw author/committer emails, not mailmap aliases; never print them.
    identities = git("log", "--format=%ae%n%ce", "HEAD").splitlines()
    exposed = {
        email.lower()
        for email in identities
        if email
        and not email.lower().endswith(b"@users.noreply.github.com")
        and email.lower() not in {b"noreply@github.com", b"codex@localhost"}
    }
    print(f"Commit metadata: {len(exposed)} distinct non-noreply email(s) to review")
    if exposed and args.strict_email:
        findings.append("non-noreply commit email identities (values withheld)")
    print(f"Scanned {scanned} reachable Git blobs; {len(findings)} finding(s)")
    for finding in findings:
        print(finding)
    if findings:
        raise SystemExit("Review findings before distribution")


if __name__ == "__main__":
    main()
