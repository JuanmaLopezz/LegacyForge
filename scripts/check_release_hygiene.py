"""Redacted checks for obvious secrets in Git blobs reachable from HEAD."""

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
    if git("rev-parse", "--is-shallow-repository").strip() == b"true":
        raise SystemExit("Full history checkout required")
    findings = []
    for path in git("ls-tree", "-r", "--name-only", "-z", "HEAD").split(b"\0"):
        if not path:
            continue
        name = path.rsplit(b"/", 1)[-1].lower()
        if (
            name in {b".env", b"project_config.local.yaml"}
            or name.endswith((b".pem", b".key", b".p12", b".jks"))
            or path.startswith((b".legacyforge/", b"dist/", b"secrets/"))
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
    print(f"Scanned {scanned} reachable Git blobs; {len(findings)} finding(s)")
    for finding in findings:
        print(finding)
    if findings:
        raise SystemExit("Review findings before distribution")


if __name__ == "__main__":
    main()
