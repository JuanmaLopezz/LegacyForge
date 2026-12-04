"""Check the real local Compose stack using disposable volumes and synthetic records."""
import argparse
import json
import os
import secrets
import socket
import subprocess
import tempfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def http(url, method="GET", token=None, data=None, headers=None):
    fields=dict(headers or {})
    if token:
        fields["Authorization"]="Bearer "+token
    req=Request(url,data=data,method=method,headers=fields)
    try:
        with urlopen(req,timeout=12) as result:
            return result.status,result.read()
    except HTTPError as exc:
        return exc.code,exc.read()


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        return str(sock.getsockname()[1])


def smoke():
    project="lfcheck"+secrets.token_hex(7)
    with tempfile.TemporaryDirectory(prefix="lf-compose-") as tmp:
        keys={name:secrets.token_urlsafe(40) for name in ("api_writer","api_reader")}
        for name,value in keys.items():
            (Path(tmp)/name).write_text(value,encoding="ascii")
        port=free_port()
        env={**os.environ,"LEGACYFORGE_SECRETS_DIR":Path(tmp).as_posix(),"LEGACYFORGE_PORT":port}
        def compose(*args,capture=False):
            return subprocess.run(["docker","compose","-p",project,"-f",str(ROOT/"compose.yaml"),*args],
                                  cwd=ROOT,env=env,check=True,timeout=600,stdout=subprocess.PIPE if capture else None,
                                  text=True).stdout
        url="http://127.0.0.1:"+port
        try:
            compose("up","--build","--wait","--wait-timeout","120","gateway")
            assert json.loads(http(url+"/health")[1])=={"status":"ok"}
            code,body=http(url+"/api/v1/documents?filename=demo.md","POST",keys["api_writer"],
                           b"COBOL settlement batch",{"Content-Type":"application/octet-stream"})
            assert code==200
            doc=json.loads(body)
            compose("up","--force-recreate","--no-build","--wait","api")
            code,body=http(url+"/api/v1/search","POST",keys["api_reader"],b'{"query":"settlement"}',
                           {"Content-Type":"application/json"})
            assert code==200 and json.loads(body)[0]["reference"]["document"]==doc
            assert http(url+"/api/v1/documents")[0]==401
            assert compose("exec","-T","api","id","-u",capture=True).strip()=="10001"
            assert "Biblioteca local" in http(url+"/")[1].decode()
            print("PASS Compose: loopback HTTP, non-root, UI, auth, persisted source and citation after recreate",flush=True)
        finally:
            compose("down","--volumes","--rmi","local")


if __name__=="__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    smoke()
