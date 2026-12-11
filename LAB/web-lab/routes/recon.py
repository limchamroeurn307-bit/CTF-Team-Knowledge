"""Recon demos 01-07: structure, directories, source, JS, APIs, HTTP, cookies."""
import base64
import json

from flask import Blueprint, Response, request, make_response

from flags import FLAGS

bp = Blueprint("recon", __name__)

# ---------- 01 website structure discovery ----------
@bp.get("/robots.txt")
def robots():
    return Response("User-agent: *\nDisallow: /staging-portal-7f3a/\nDisallow: /cgi-bin/\n"
                    "Sitemap: http://localhost:5000/sitemap.xml\n", mimetype="text/plain")


@bp.get("/sitemap.xml")
def sitemap():
    urls = ["/", "/about", "/products", "/contact"]
    body = "".join(f"<url><loc>http://localhost:5000{u}</loc></url>" for u in urls)
    return Response(f'<?xml version="1.0"?><urlset>{body}</urlset>', mimetype="application/xml")


@bp.get("/.well-known/security.txt")
def securitytxt():
    return Response("Contact: mailto:security@lab.test\nPolicy: /about\n", mimetype="text/plain")


@bp.get("/staging-portal-7f3a/")
def staging():
    return f"<h1>Staging portal</h1><p>Build notes: {FLAGS['01']}</p>"


# ---------- 02 directory and file discovery ----------
@bp.get("/backup/")
def backup_dir():
    return "Forbidden", 403          # exists but listing denied


@bp.get("/backup/db.sql.bak")
def backup_file():
    return Response(f"-- dump\nINSERT INTO secrets VALUES ('{FLAGS['02']}');\n", mimetype="text/plain")


# ---------- 03 source-code inspection ----------
@bp.get("/about")
def about():
    return f"""<!doctype html><html><head><title>About</title>
<!-- TODO(dev): remove before release. QA account qa:qa-pass-2026 -->
<meta name="build" content="v2.3.1">
</head><body><h1>About us</h1>
<p>We sell widgets.</p>
<div style="display:none" id="debug">{FLAGS['03']}</div>
</body></html>"""


# ---------- 04 JavaScript analysis ----------
_KEY_CODES = [100, 98, 103, 45, 50, 48, 50, 54]   # "dbg-2026"


@bp.get("/static/app.js")
def app_js():
    js = f"""// minified bundle (excerpt)
var _0x1a=["{base64.b64encode(b'/api/internal/debug').decode()[::-1]}","X-Debug-Key"];
function _k(){{return String.fromCharCode({",".join(map(str, _KEY_CODES))});}}
function loadDebug(){{fetch(atob(_0x1a[0].split("").reverse().join("")),{{headers:{{[_0x1a[1]]:_k()}}}});}}
// loadDebug() is only called when window.DEBUG === true
"""
    return Response(js, mimetype="application/javascript")


@bp.get("/api/internal/debug")
def internal_debug():
    if request.headers.get("X-Debug-Key") != "".join(map(chr, _KEY_CODES)):
        return {"error": "missing or wrong X-Debug-Key"}, 401
    return {"debug": True, "flag": FLAGS["04"]}


# ---------- 05 API discovery ----------
@bp.get("/openapi.json")
def openapi():
    return {"openapi": "3.0.0", "info": {"title": "Shop API", "version": "1.4"},
            "paths": {"/api/v1/products": {"get": {}}, "/api/v1/status": {"get": {}}}}


@bp.get("/api/v1/products")
def products_api():
    return {"products": [{"id": 1, "name": "widget"}]}


@bp.get("/api/v1/status")
def status_api():
    return {"status": "ok", "supported_versions": ["v1", "v2-beta"]}


@bp.get("/api/v2-beta/")
def v2_root():
    return {"endpoints": ["/api/v2-beta/products", "/api/v2-beta/admin/export"]}


@bp.get("/api/v2-beta/admin/export")
def v2_export():
    return {"export": [{"table": "secrets", "rows": [FLAGS["05"]]}]}


# ---------- 06 HTTP request and response analysis ----------
@bp.route("/http/gate", methods=["GET", "POST", "OPTIONS", "DEBUG"])
def gate():
    xff = request.headers.get("X-Forwarded-For", "")
    if request.method == "OPTIONS":
        r = make_response("", 204)
        r.headers["Allow"] = "GET, OPTIONS, DEBUG"
        return r
    if not xff.startswith("10."):
        r = make_response("Access restricted to the internal network (10.0.0.0/8).\n", 403)
        r.headers["Vary"] = "X-Forwarded-For"
        return r
    if request.method == "DEBUG":
        return f"debug dump: {FLAGS['06']}\n"
    return "Internal client recognised. Nothing to show for this method.\n"


# ---------- 07 cookie and session analysis ----------
def _enc(obj):
    return base64.b64encode(json.dumps(obj).encode()).decode()


@bp.get("/cookie/login")
def cookie_login():
    r = make_response("Logged in as guest. Visit /cookie/dashboard\n")
    r.set_cookie("session_data", _enc({"user": "guest", "is_admin": False}))
    return r


@bp.get("/cookie/dashboard")
def cookie_dash():
    raw = request.cookies.get("session_data")
    if not raw:
        return "no session\n", 401
    try:
        data = json.loads(base64.b64decode(raw))
    except Exception:
        return "bad session\n", 400
    if data.get("is_admin") is True:
        return f"Welcome admin {data.get('user')}: {FLAGS['07']}\n"
    return f"Welcome {data.get('user')}. Admins see more.\n"
