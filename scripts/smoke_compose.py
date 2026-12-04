"""Check the real local Compose stack using disposable volumes and synthetic records."""

import argparse
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def http(url, method="GET", token=None, data=None, headers=None):
    fields = dict(headers or {})
    if token:
        fields["Authorization"] = "Bearer " + token
    req = Request(url, data=data, method=method, headers=fields)
    try:
        with urlopen(req, timeout=12) as result:
            return result.status, result.read()
    except HTTPError as exc:
        return exc.code, exc.read()


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return str(sock.getsockname()[1])


def smoke(with_n8n):
    project = "lfcheck" + secrets.token_hex(7)
    with tempfile.TemporaryDirectory(prefix="lf-compose-") as tmp:
        port = free_port()
        env = {
            **os.environ,
            "LEGACYFORGE_SECRETS_DIR": Path(tmp).as_posix(),
            "LEGACYFORGE_PORT": port,
        }
        init = [sys.executable, str(ROOT / "scripts/init_web_secrets.py")]
        subprocess.run(init, env=env, check=True)
        keys = {path.name: path.read_text(encoding="ascii") for path in Path(tmp).iterdir()}
        assert len(set(keys.values())) == 4 and all(len(key) >= 32 for key in keys.values())
        subprocess.run(init, env=env, check=True)
        assert all((Path(tmp) / name).read_text() == value for name, value in keys.items())

        def compose(*args, capture=False):
            return subprocess.run(
                [
                    "docker",
                    "compose",
                    "-p",
                    project,
                    "-f",
                    str(ROOT / "compose.yaml"),
                    *(["--profile", "n8n"] if with_n8n else []),
                    *args,
                ],
                cwd=ROOT,
                env=env,
                check=True,
                timeout=600,
                stdout=subprocess.PIPE if capture else None,
                text=True,
            ).stdout

        url = "http://127.0.0.1:" + port
        try:
            compose("up", "--build", "--wait", "--wait-timeout", "120", "gateway")
            assert json.loads(http(url + "/health")[1]) == {"status": "ok"}
            code, body = http(
                url + "/api/v1/documents?filename=demo.md",
                "POST",
                keys["api_writer"],
                b"COBOL settlement batch",
                {"Content-Type": "application/octet-stream"},
            )
            assert code == 200
            doc = json.loads(body)
            compose("up", "--force-recreate", "--no-build", "--wait", "api")
            code, body = http(
                url + "/api/v1/search",
                "POST",
                keys["api_reader"],
                b'{"query":"settlement"}',
                {"Content-Type": "application/json"},
            )
            assert code == 200 and json.loads(body)[0]["reference"]["document"] == doc
            assert http(url + "/api/v1/documents")[0] == 401
            assert compose("exec", "-T", "api", "id", "-u", capture=True).strip() == "10001"
            assert "Biblioteca local" in http(url + "/")[1].decode()
            print(
                "PASS Compose: loopback HTTP, non-root, UI, auth, persisted source and citation after recreate",
                flush=True,
            )
            if with_n8n:
                try:
                    compose("up", "-d", "--wait", "--wait-timeout", "120", "n8n")
                except subprocess.CalledProcessError:
                    compose("logs", "--tail", "30", "n8n-init", "n8n")
                    raise
                hook = url + "/webhook/legacyforge-search"
                headers = {
                    "Content-Type": "application/json",
                    "X-LegacyForge-Webhook": keys["webhook_key"],
                }
                assert http(hook, "POST", data=b"{}", headers={"Content-Type": "application/json"})[
                    0
                ] in (401, 403)
                code, body = http(hook, "POST", data=b'{"query":"settlement"}', headers=headers)
                assert code == 200, (code, body[:200])
                hit = json.loads(body)["hits"][0]
                assert hit["reference"]["document"] == doc
                cite = (
                    url
                    + "/api/v1/documents/"
                    + doc["document_id"]
                    + "/chunks/"
                    + hit["reference"]["chunk_id"]
                )
                assert json.loads(http(cite, token=keys["api_reader"])[1])["text"] == hit["text"]
                assert json.loads(
                    http(hook, "POST", data=b'{"query":"xyzzy"}', headers=headers)[1]
                ) == {"hits": []}
                assert (
                    http(hook, "POST", data=b'{"query":"x","limit":51}', headers=headers)[0] == 422
                )
                compose("stop", "n8n")
                compose("up", "--wait", "--wait-timeout", "120", "n8n")
                code, body = http(hook, "POST", data=b'{"query":"settlement"}', headers=headers)
                assert code == 200 and json.loads(body)["hits"][0] == hit
                print(
                    "PASS n8n: authenticated search, citation, empty result, invalid limit and restart",
                    flush=True,
                )
        finally:
            compose("down", "--volumes", "--rmi", "local")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n8n", action="store_true")
    smoke(parser.parse_args().n8n)
