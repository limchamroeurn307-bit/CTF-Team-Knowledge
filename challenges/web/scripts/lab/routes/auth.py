"""Authentication / authorization demos:
24 auth bypass, 25 broken access control, 26 IDOR, 27 JWT, 28 session fixation,
29 password reset, 30 race condition.
"""
import hashlib
import secrets
import threading
import time

import jwt
from flask import Blueprint, request, make_response

from flags import FLAGS

bp = Blueprint("auth", __name__)

# ---------- 24 authentication bypass (JSON null) ----------
# admin is an SSO-only account: no local password, stored as None.
LOCAL_USERS = {"alice": "alice-pass-123", "admin": None}


@bp.post("/auth/login")
def auth_login():
    body = request.get_json(silent=True) or {}
    user, pw = body.get("username"), body.get("password")
    if user in LOCAL_USERS and LOCAL_USERS[user] == pw:     # None == None -> True
        msg = FLAGS["24"] if user == "admin" else "welcome"
        return {"logged_in": user, "message": msg}
    return {"error": "invalid credentials"}, 401


# ---------- 25 broken access control ----------
SESSIONS25: dict[str, dict] = {}


@bp.post("/bac/register")
def bac_register():
    tok = secrets.token_hex(8)
    SESSIONS25[tok] = {"user": request.form.get("user", "u"), "role": "user"}
    r = make_response({"registered": True})
    r.set_cookie("bac_session", tok)
    return r


@bp.get("/bac/dashboard")
def bac_dash():
    s = SESSIONS25.get(request.cookies.get("bac_session", ""))
    if not s:
        return "login first\n", 401
    admin_link = '<a href="/bac/admin/report">Admin report</a>' if s["role"] == "admin" else ""
    return f"<p>Hi {s['user']} ({s['role']})</p>{admin_link}"   # link hidden for users


@bp.get("/bac/admin/report")
def bac_report():
    if request.cookies.get("bac_session", "") not in SESSIONS25:   # checks login, not role
        return "login first\n", 401
    return {"report": "quarterly numbers", "flag": FLAGS["25"]}


# ---------- 26 IDOR ----------
NOTES = {1: ("admin", FLAGS["26"]), 2: ("admin", "buy milk"), 7: ("alice", "alice's note")}


@bp.get("/idor/api/notes/<int:nid>")
def idor_note(nid):
    if request.headers.get("Authorization") != "Bearer alice-token":
        return {"error": "auth required"}, 401
    if nid not in NOTES:
        return {"error": "not found"}, 404
    owner, text = NOTES[nid]                                 # ownership never checked
    return {"id": nid, "owner": owner, "text": text}


@bp.get("/idor/api/me/notes")
def idor_mine():
    if request.headers.get("Authorization") != "Bearer alice-token":
        return {"error": "auth required"}, 401
    return {"notes": [7]}


# ---------- 27 JWT ----------
JWT_SECRET = "sunshine"            # in rockyou-style wordlists


@bp.post("/jwt/login")
def jwt_login():
    tok = jwt.encode({"sub": "guest", "role": "user", "iat": int(time.time())},
                     JWT_SECRET, algorithm="HS256")
    return {"token": tok}


@bp.get("/jwt/admin")
def jwt_admin():
    tok = request.headers.get("Authorization", "").removeprefix("Bearer ")
    try:
        claims = jwt.decode(tok, JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError as e:
        return {"error": type(e).__name__}, 401
    if claims.get("role") == "admin":
        return {"flag": FLAGS["27"]}
    return {"error": "admins only", "you": claims}, 403


# ---------- 28 session fixation ----------
SESS28: dict[str, str | None] = {}


@bp.get("/fix/start")
def fix_start():
    sid = request.args.get("sid") or secrets.token_hex(8)   # accepts attacker-chosen sid
    SESS28.setdefault(sid, None)
    r = make_response({"sid": sid})
    r.set_cookie("SID", sid)
    return r


@bp.post("/fix/login")
def fix_login():
    sid = request.cookies.get("SID")
    if sid not in SESS28:
        return {"error": "no session"}, 400
    if request.form.get("user") == "admin" and request.form.get("password") == "admin-Pa55!":
        SESS28[sid] = "admin"                                # sid NOT rotated
        return {"ok": True}
    return {"ok": False}, 401


@bp.get("/fix/profile")
def fix_profile():
    who = SESS28.get(request.cookies.get("SID", ""))
    if who == "admin":
        return {"user": "admin", "secret": FLAGS["28"]}
    return {"user": who}


# ---------- 29 password reset ----------
RESET_TOKENS: dict[str, str] = {}
PASSWORDS29 = {"admin@lab.test": secrets.token_hex(16)}


def make_token(email: str, ts: int) -> str:
    return hashlib.md5(f"{email}{ts}".encode()).hexdigest()


@bp.post("/reset/request")
def reset_request():
    email = request.form.get("email", "")
    if email in PASSWORDS29:
        RESET_TOKENS[make_token(email, int(time.time()))] = email
    return {"message": "If the account exists, a reset link was emailed."}


@bp.post("/reset/confirm")
def reset_confirm():
    email = RESET_TOKENS.pop(request.form.get("token", ""), None)
    if not email:
        return {"error": "invalid token"}, 400
    PASSWORDS29[email] = request.form.get("new_password", "")
    return {"reset": email}


@bp.post("/reset/login")
def reset_login():
    e, p = request.form.get("email"), request.form.get("password")
    if e in PASSWORDS29 and PASSWORDS29[e] == p:
        return {"flag": FLAGS["29"]}
    return {"error": "bad login"}, 401


# ---------- 30 race condition ----------
WALLET = {"balance": 0, "redeemed": set()}
LOCK = threading.Lock()   # exists, but the vulnerable handler doesn't use it


@bp.post("/race/redeem")
def race_redeem():
    code = request.form.get("code", "")
    if code != "WELCOME10":
        return {"error": "bad code"}, 400
    if code in WALLET["redeemed"]:                            # check ...
        return {"error": "already redeemed"}, 409
    time.sleep(0.2)                                           # ... (slow DB call) ...
    WALLET["balance"] += 10                                   # ... then act
    WALLET["redeemed"].add(code)
    return {"balance": WALLET["balance"]}


@bp.get("/race/buy-flag")
def race_buy():
    if WALLET["balance"] >= 50:
        return {"flag": FLAGS["30"]}
    return {"error": f"need 50, have {WALLET['balance']}"}, 402


@bp.post("/race/reset")
def race_reset():
    WALLET["balance"] = 0
    WALLET["redeemed"] = set()
    return {"reset": True}
