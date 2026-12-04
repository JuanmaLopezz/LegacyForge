"""Create local Compose credentials once. Existing values remain in place."""

import os
import secrets
from pathlib import Path


def main():
    directory = Path(os.environ.get("LEGACYFORGE_SECRETS_DIR", ".legacyforge/secrets"))
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    if os.name != "nt" and directory.stat().st_mode & 0o077:
        raise SystemExit("Use an owner-only secrets directory (mode 0700).")
    for name in ("api_writer", "api_reader", "webhook_key", "n8n_encryption"):
        try:
            # Docker Compose mounts individual files under different non-root UIDs.
            # The private parent directory protects host access.
            fd = os.open(directory / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            continue
        with os.fdopen(fd, "w", encoding="ascii") as output:
            output.write(secrets.token_urlsafe(40))
        if os.name != "nt":
            (directory / name).chmod(0o444)
    print("Local credentials ready in", directory)


if __name__ == "__main__":
    main()
