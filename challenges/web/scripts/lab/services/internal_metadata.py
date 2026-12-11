"""Pretend cloud metadata / internal admin service on 127.0.0.1:5002.

In the lab story this port is NOT reachable from outside; only the victim web
server can reach it. Solve scripts must not call it directly (SSRF demo).
"""
import sys
from pathlib import Path
from flask import Flask

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from flags import FLAGS  # noqa: E402

app = Flask(__name__)


@app.get("/")
def root():
    return "internal-metadata v1\n/latest/meta-data/\n"


@app.get("/latest/meta-data/")
def md():
    return "hostname\niam/\n"


@app.get("/latest/meta-data/iam/security-credentials/web-role")
def creds():
    return {"AccessKeyId": "AKIA-LAB-FAKE", "SecretAccessKey": FLAGS["15"]}


if __name__ == "__main__":
    app.run("127.0.0.1", 5002)
