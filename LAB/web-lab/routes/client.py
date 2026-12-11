"""Client-side demos driven by the admin bot:
10 XSS (attribute context), 11 stored XSS, 12 reflected XSS, 13 DOM XSS,
14 CSRF, 33 cache poisoning, 34 CORS misconfiguration.

The bot's cookies (set for host `localhost`):
  admin_token = flag of the demo being visited is NOT used; each demo's secret is
  reachable only with   lab_admin=1   (a session-ish cookie) or is the cookie itself.
"""
import html
import time

from flask import Blueprint, request, make_response, Response

import bot
from flags import FLAGS

bp = Blueprint("client", __name__)

GUESTBOOK: list[str] = []
BALANCES = {"attacker": 0, "admin": 5000}
CACHE: dict[str, tuple[float, str]] = {}


def bot_cookies(demo: str):
    """Cookies the admin bot holds. `admin_token` is readable by JS (no HttpOnly) on purpose."""
    return [
        {"name": "admin_token", "value": FLAGS[demo], "domain": "localhost", "path": "/",
         "httpOnly": False, "sameSite": "Lax"},
        {"name": "lab_admin", "value": "1", "domain": "localhost", "path": "/",
         "httpOnly": True, "sameSite": "Lax"},
    ]


@bp.get("/bot/visit")
def bot_visit():
    """Ask the admin bot to visit a URL: /bot/visit?demo=11&url=http://localhost:5000/..."""
    demo = request.args.get("demo", "11")
    url = request.args.get("url", "")
    if demo not in FLAGS:
        return {"error": "unknown demo"}, 400
    return {"bot": bot.visit(url, bot_cookies(demo))}


# ---------- 10 XSS: attribute context ----------
@bp.get("/xss/profile")
def xss_attr():
    # Encodes < and > only. Quotes survive, so the attacker can break out of value="..."
    nick = request.args.get("nick", "").replace("<", "&lt;").replace(">", "&gt;")
    return f'<html><body><form><input name="nick" value="{nick}"></form></body></html>'


# ---------- 11 stored XSS ----------
@bp.post("/guestbook")
def guestbook_post():
    GUESTBOOK.append(request.form.get("msg", ""))
    return {"stored": len(GUESTBOOK)}


@bp.get("/guestbook")
def guestbook_view():
    items = "".join(f"<li>{m}</li>" for m in GUESTBOOK)    # no escaping: the bug
    return f"<html><body><h1>Guestbook</h1><ul>{items}</ul></body></html>"


@bp.post("/guestbook/clear")
def guestbook_clear():
    GUESTBOOK.clear()
    return {"cleared": True}


# ---------- 12 reflected XSS ----------
@bp.get("/search")
def search():
    q = request.args.get("q", "")
    q = q.replace("<script>", "").replace("</script>", "")  # case-sensitive blacklist
    return f"<html><body><p>No results for: {q}</p></body></html>"


# ---------- 13 DOM-based XSS ----------
@bp.get("/dom/welcome")
def dom():
    return """<html><body><h1 id="hi"></h1>
<script>
  // Reads the fragment (#...) which never reaches the server.
  var name = decodeURIComponent(location.hash.slice(1)) || "guest";
  document.getElementById("hi").innerHTML = "Welcome, " + name;
</script></body></html>"""


# ---------- 14 CSRF ----------
@bp.post("/bank/transfer")
def transfer():
    if request.cookies.get("lab_admin") != "1":
        return {"error": "login required"}, 401
    to = request.form.get("to", "")
    amount = int(request.form.get("amount", "0"))
    if to in BALANCES and 0 < amount <= BALANCES["admin"]:
        BALANCES["admin"] -= amount
        BALANCES[to] += amount
        return {"ok": True}
    return {"ok": False}, 400


@bp.get("/bank/balance")
def balance():
    who = request.args.get("user", "attacker")
    out = {"user": who, "balance": BALANCES.get(who, 0)}
    if who == "attacker" and BALANCES["attacker"] >= 1000:
        out["flag"] = FLAGS["14"]
    return out


# ---------- 33 web cache poisoning ----------
@bp.get("/cache/home")
def cache_home():
    key = request.full_path                              # cache key ignores headers: the bug
    now = time.time()
    if key in CACHE and now - CACHE[key][0] < 10:
        r = make_response(CACHE[key][1])
        r.headers["X-Cache"] = "HIT"
        return r
    host = request.headers.get("X-Forwarded-Host", "localhost:5000")
    body = (f'<html><head><script src="http://{html.escape(host)}/static/analytics.js">'
            f"</script></head><body>Home</body></html>")
    CACHE[key] = (now, body)
    r = make_response(body)
    r.headers["X-Cache"] = "MISS"
    return r


@bp.get("/static/analytics.js")
def analytics():
    return Response("/* analytics */", mimetype="application/javascript")


@bp.post("/cache/clear")
def cache_clear():
    CACHE.clear()
    return {"cleared": True}


# ---------- 34 CORS misconfiguration ----------
@bp.route("/cors/api/account", methods=["GET", "OPTIONS"])
def cors_account():
    origin = request.headers.get("Origin")
    if request.method == "OPTIONS":
        r = make_response("", 204)
    elif request.cookies.get("lab_admin") == "1":
        r = make_response({"user": "admin", "api_key": FLAGS["34"]})
    else:
        r = make_response({"error": "login required"}, 401)
    if origin:                                            # reflects ANY origin: the bug
        r.headers["Access-Control-Allow-Origin"] = origin
        r.headers["Access-Control-Allow-Credentials"] = "true"
        r.headers["Vary"] = "Origin"
    return r
