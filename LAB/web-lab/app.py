#!/usr/bin/env python3
"""Victim web application for the CTF web-exploitation training lab.

INTENTIONALLY VULNERABLE. Listens on 127.0.0.1:5000 only. Never expose it.

    python3 app.py            # run the victim app
    python3 run_all.py        # start every lab service and verify every demo
"""
import sys
from pathlib import Path

from flask import Flask

sys.path.insert(0, str(Path(__file__).resolve().parent))

from routes import recon, injection, client, auth, advanced  # noqa: E402

app = Flask(__name__)
app.config["SECRET_KEY"] = "lab-only"
for mod in (recon, injection, client, auth, advanced):
    app.register_blueprint(mod.bp)


@app.get("/")
def index():
    return ("<h1>Widget Shop (training lab)</h1>"
            '<a href="/about">About</a> <a href="/products">Products</a>'
            '<script src="/static/app.js"></script>')


@app.get("/products")
def products():
    return "<p>widget, gadget, gizmo</p>"


@app.get("/contact")
def contact():
    return "<p>contact: shop@lab.test</p>"


if __name__ == "__main__":
    app.run("127.0.0.1", 5000, threaded=True)
