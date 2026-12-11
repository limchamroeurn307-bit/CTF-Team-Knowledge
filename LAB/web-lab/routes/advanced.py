"""Advanced demos: 35 GraphQL, 37 OAuth, 38 API authorization (mass assignment),
39 business logic, 40 source code review, 41 deployment misconfiguration (.git/.env),
42 web crypto (AES-CBC bit flipping).
"""
import os
import secrets
from pathlib import Path
from urllib.parse import urlparse, urlencode

import graphene
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from flask import Blueprint, request, redirect, make_response, send_from_directory, Response

from flags import FLAGS

bp = Blueprint("advanced", __name__)
LAB = Path(__file__).resolve().parent.parent


# ---------- 35 GraphQL ----------
class User(graphene.ObjectType):
    id = graphene.Int()
    username = graphene.String()
    internal_note = graphene.String()        # not used by the front-end, still exposed


USERS35 = [{"id": 1, "username": "admin", "internal_note": FLAGS["35"]},
           {"id": 2, "username": "alice", "internal_note": "likes cats"}]


class Query(graphene.ObjectType):
    me = graphene.Field(User)
    user = graphene.Field(User, id=graphene.Int(required=True))

    def resolve_me(self, info):
        return User(**USERS35[1])

    def resolve_user(self, info, id):        # no authorization on arbitrary id
        for u in USERS35:
            if u["id"] == id:
                return User(**u)
        return None


SCHEMA = graphene.Schema(query=Query)


@bp.post("/graphql")
def graphql():
    body = request.get_json(silent=True) or {}
    res = SCHEMA.execute(body.get("query", ""), variable_values=body.get("variables"))
    out = {"data": res.data}
    if res.errors:
        out["errors"] = [str(e) for e in res.errors]
    return out


# ---------- 37 OAuth (authorization server + client in one lab) ----------
CODES: dict[str, str] = {}
CLIENT_SESSIONS: dict[str, str] = {}
REGISTERED_REDIRECT = "http://localhost:5000/oauth/client/callback"


@bp.get("/oauth/provider/authorize")
def oauth_authorize():
    # The provider recognises the logged-in user by its own cookie.
    # Players get their own low-privilege provider account via the provider_user cookie.
    user = "admin" if request.cookies.get("lab_admin") == "1" else request.cookies.get("provider_user")
    if not user:
        return "login to provider first", 401
    redirect_uri = request.args.get("redirect_uri", REGISTERED_REDIRECT)
    if urlparse(redirect_uri).hostname != urlparse(REGISTERED_REDIRECT).hostname:
        return "redirect_uri not allowed", 400              # host-only check: the bug
    code = secrets.token_urlsafe(12)
    CODES[code] = user
    sep = "&" if "?" in redirect_uri else "?"
    return redirect(redirect_uri + sep + urlencode({"code": code, "state": request.args.get("state", "")}))


@bp.get("/oauth/client/callback")
def oauth_callback():
    user = CODES.pop(request.args.get("code", ""), None)    # no state check either
    if not user:
        return "invalid code", 400
    sid = secrets.token_hex(8)
    CLIENT_SESSIONS[sid] = user
    r = make_response(f"logged in to client as {user}")
    r.set_cookie("client_sid", sid)
    return r


@bp.get("/oauth/client/me")
def oauth_me():
    user = CLIENT_SESSIONS.get(request.cookies.get("client_sid", ""))
    if user == "admin":
        return {"user": "admin", "billing_token": FLAGS["37"]}
    return {"user": user}


# ---------- 38 API authorization: mass assignment ----------
API_USERS: dict[str, dict] = {}


@bp.post("/api/v1/register")
def api_register():
    tok = secrets.token_hex(8)
    API_USERS[tok] = {"username": (request.get_json(silent=True) or {}).get("username", "u"),
                      "role": "user", "email": None}
    return {"token": tok}


@bp.patch("/api/v1/users/me")
def api_patch_me():
    u = API_USERS.get(request.headers.get("Authorization", "").removeprefix("Bearer "))
    if not u:
        return {"error": "auth"}, 401
    u.update(request.get_json(silent=True) or {})            # binds every field: the bug
    return u


@bp.get("/api/v1/admin/stats")
def api_admin():
    u = API_USERS.get(request.headers.get("Authorization", "").removeprefix("Bearer "))
    if not u or u.get("role") != "admin":
        return {"error": "admin only"}, 403
    return {"flag": FLAGS["38"]}


# ---------- 39 business logic ----------
SHOP = {"balance": 100}
PRICES = {"sticker": 5, "flag": 1000}


@bp.post("/shop/buy")
def shop_buy():
    item = request.form.get("item", "")
    qty = int(request.form.get("qty", "1"))                  # negative accepted
    if item not in PRICES:
        return {"error": "no such item"}, 400
    cost = PRICES[item] * qty
    if cost > SHOP["balance"]:
        return {"error": "insufficient funds", "balance": SHOP["balance"]}, 402
    SHOP["balance"] -= cost
    out = {"bought": item, "qty": qty, "balance": SHOP["balance"]}
    if item == "flag" and qty > 0:
        out["flag"] = FLAGS["39"]
    return out


@bp.post("/shop/reset")
def shop_reset():
    SHOP["balance"] = 100
    return SHOP


# ---------- 40 source code review ----------
REVIEW_SECRET = secrets.token_hex(16)
REVIEW_SOURCE = '''
@app.get("/review/flag")
def flag():
    token = request.args.get("token", "")
    # Compare only as many characters as the user sent (to "support short tokens")
    if REVIEW_SECRET.startswith(token):
        return FLAG
    return "denied", 403
'''


@bp.get("/review/source")
def review_source():
    return Response(REVIEW_SOURCE, mimetype="text/plain")


@bp.get("/review/flag")
def review_flag():
    token = request.args.get("token", "")
    if REVIEW_SECRET.startswith(token):
        return FLAGS["40"]
    return "denied", 403


# ---------- 41 deployment misconfiguration ----------
DEPLOY = LAB / "data" / "deploy"


@bp.get("/deploy/<path:p>")
def deploy_static(p):
    # Web root served straight from the deployment folder, dotfiles included.
    return send_from_directory(DEPLOY, p)


# ---------- 42 AES-CBC bit flipping ----------
KEY42 = os.urandom(16)


@bp.get("/crypto/login")
def crypto_login():
    user = request.args.get("user", "guest").replace(";", "").replace("=", "")
    pt = f"role=guest;user={user};ts=1700000000".encode()
    iv = os.urandom(16)
    ct = AES.new(KEY42, AES.MODE_CBC, iv).encrypt(pad(pt, 16))
    r = make_response({"note": "session cookie set", "plaintext_format": "role=guest;user=<name>;ts=<n>"})
    r.set_cookie("enc_session", (iv + ct).hex())
    return r


@bp.get("/crypto/whoami")
def crypto_whoami():
    try:
        raw = bytes.fromhex(request.cookies.get("enc_session", ""))
        pt = unpad(AES.new(KEY42, AES.MODE_CBC, raw[:16]).decrypt(raw[16:]), 16)
    except Exception:
        return {"error": "bad session"}, 400
    fields = dict(kv.split(b"=", 1) for kv in pt.split(b";") if b"=" in kv)
    role = fields.get(b"role", b"").decode(errors="replace")
    out = {"role": role}
    if role == "admin":
        out["flag"] = FLAGS["42"]
    return out
