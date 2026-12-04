"""Install a local wheel through a temporary HTTP Simple Repository API index."""

import argparse
import hashlib
import os
import shutil
import subprocess
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def smoke(wheel, python):
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.upper().startswith(("UV_", "PIP_")) and not key.upper().endswith("_PROXY")
    }
    with tempfile.TemporaryDirectory(prefix="lf-index-") as directory:
        root = Path(directory)
        project = root / "simple" / "legacyforge"
        project.mkdir(parents=True)
        digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
        shutil.copyfile(wheel, project / wheel.name)
        (project / "index.html").write_text(
            f'<!doctype html><title>legacyforge</title><a href="{wheel.name}#sha256={digest}">'
            f"{wheel.name}</a>\n",
            encoding="utf-8",
        )
        handler = partial(SimpleHTTPRequestHandler, directory=directory)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            worker = threading.Thread(target=server.serve_forever)
            worker.start()
            try:
                subprocess.run(
                    [
                        "uv",
                        "--no-config",
                        "pip",
                        "install",
                        "--no-cache",
                        "--reinstall-package",
                        "legacyforge",
                        "--no-deps",
                        "--python",
                        str(python),
                        "--default-index",
                        f"http://127.0.0.1:{server.server_port}/simple/",
                        f"legacyforge=={wheel.name.split('-')[1]}",
                    ],
                    env=env,
                    cwd=root,
                    check=True,
                    timeout=40,
                )
            finally:
                server.shutdown()
                worker.join()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    parser.add_argument(
        "python", type=Path, help="Python in the disposable verification environment"
    )
    args = parser.parse_args()
    smoke(args.wheel.resolve(strict=True), args.python.resolve(strict=True))
