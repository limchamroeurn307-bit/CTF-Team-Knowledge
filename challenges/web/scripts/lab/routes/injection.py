"""Server-side injection demos: 08 SQLi, 09 blind SQLi, 15 SSRF, 18 path traversal,
20 command injection, 21 SSTI, 22 XXE, 23 insecure deserialization.

INTENTIONALLY VULNERABLE. Bind to 127.0.0.1 only.
"""
import base64
import pickle
import sqlite3
import subprocess
from pathlib import Path
from urllib.parse import urlparse

import requests
from flask import Blueprint, request, render_template_string, make_response, Response
from lxml import etree

from flags import FLAGS

bp = Blueprint("injection", __name__)
LAB = Path(__file__).resolve().parent.parent


def db():
    con = sqlite3.connect(":memory:")
    con.executescript(f"""
    CREATE TABLE products(id INTEGER, name TEXT, price REAL);
    INSERT INTO products VALUES (1,'widget',9.99),(2,'gadget',19.5),(3,'gizmo',4.25);
    CREATE TABLE users(id INTEGER, username TEXT, password TEXT);
    INSERT INTO users VALUES (1,'admin','S3cure!adm1n'),(2,'alice','alice123');
    CREATE TABLE secrets(id INTEGER, flag TEXT);
    INSERT INTO secrets VALUES (1,'{FLAGS['08']}');
    CREATE TABLE vault(id INTEGER, secret TEXT);
    INSERT INTO vault VALUES (1,'{FLAGS['09']}');
    """)
    return con


# ---------- 08 SQL injection (UNION, in-band) ----------
@bp.get("/sqli/products")
def sqli_products():
    q = request.args.get("q", "")
    sql = f"SELECT id, name, price FROM products WHERE name LIKE '%{q}%'"
    try:
        rows = db().execute(sql).fetchall()
    except sqlite3.Error as e:
        return {"error": str(e), "query": sql}, 500      # verbose error = recon gift
    return {"results": [list(r) for r in rows]}


# ---------- 09 blind SQL injection (boolean) ----------
@bp.get("/blind/check")
def blind_check():
    u = request.args.get("username", "")
    try:
        row = db().execute(f"SELECT 1 FROM users WHERE username = '{u}'").fetchone()
    except sqlite3.Error:
        row = None                                         # errors hidden: truly blind
    return {"available": row is None}


# ---------- 15 SSRF ----------
BLOCKED = ("localhost", "127.0.0.1", "0.0.0.0", "::1")


@bp.get("/ssrf/preview")
def ssrf_preview():
    url = request.args.get("url", "")
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        return {"error": "only http/https"}, 400
    if any(b in url.lower() for b in BLOCKED):
        return {"error": "internal addresses are not allowed"}, 400
    try:
        r = requests.get(url, timeout=3)
    except requests.RequestException as e:
        return {"error": type(e).__name__}, 502
    return {"status": r.status_code, "preview": r.text[:500]}


# ---------- 18 path traversal ----------
FILES = LAB / "data" / "downloads"


@bp.get("/files/download")
def download():
    name = request.args.get("name", "")
    name = name.replace("../", "")                         # non-recursive strip: the bug
    target = FILES / name
    try:
        return Response(target.read_bytes(), mimetype="text/plain")
    except (FileNotFoundError, IsADirectoryError):
        return "not found\n", 404


# ---------- 20 command injection ----------
@bp.get("/tools/lookup")
def lookup():
    host = request.args.get("host", "")
    for bad in (";", "&", "|", "`", "$"):
        if bad in host:
            return {"error": f"character {bad!r} not allowed"}, 400
    out = subprocess.run(f"getent hosts {host}", shell=True, capture_output=True,
                         text=True, timeout=5, cwd=LAB / "secret")
    return {"output": out.stdout + out.stderr}


# ---------- 21 SSTI ----------
@bp.get("/greet")
def greet():
    name = request.args.get("name", "guest")
    return render_template_string("<h1>Hello " + name + "!</h1>")


# ---------- 22 XXE ----------
@bp.post("/xml/import")
def xml_import():
    parser = etree.XMLParser(resolve_entities=True, load_dtd=True, no_network=True)
    try:
        root = etree.fromstring(request.get_data(), parser)
    except etree.XMLSyntaxError as e:
        return {"error": str(e)}, 400
    items = [el.text for el in root.iter("name")]
    return {"imported": items}


# ---------- 23 insecure deserialization ----------
class Prefs:
    def __init__(self, theme="light"):
        self.theme = theme


@bp.get("/prefs")
def prefs():
    raw = request.cookies.get("prefs")
    if not raw:
        r = make_response("Default prefs set. Reload.\n")
        r.set_cookie("prefs", base64.b64encode(pickle.dumps(Prefs())).decode())
        return r
    obj = pickle.loads(base64.b64decode(raw))             # the bug
    return f"theme={getattr(obj, 'theme', obj)}\n"
