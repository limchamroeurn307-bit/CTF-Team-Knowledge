"""'Attacker box' on http://localhost:5001.

Plays the role of the server you control during a CTF (a VPS, webhook.site, an
ngrok tunnel). It can:
  POST /page/<name>   store an HTML/JS/PHP-text page   (body = raw content)
  GET  /page/<name>   serve that page
  GET  /collect?...   record any exfiltrated query string / body
  GET  /log           show everything collected (JSON)
  POST /reset         clear the log
"""
from flask import Flask, request, jsonify, Response

app = Flask(__name__)
PAGES: dict[str, tuple[str, str]] = {}
LOG: list[dict] = []

TYPES = {".html": "text/html", ".js": "application/javascript", ".txt": "text/plain"}


@app.post("/page/<path:name>")
def store(name):
    ctype = next((v for k, v in TYPES.items() if name.endswith(k)), "text/plain")
    PAGES[name] = (request.get_data(as_text=True), ctype)
    return {"stored": name, "url": f"http://localhost:5001/page/{name}"}


@app.get("/page/<path:name>")
def serve(name):
    if name not in PAGES:
        return "not found", 404
    body, ctype = PAGES[name]
    return Response(body, mimetype=ctype)


@app.route("/collect", methods=["GET", "POST"])
def collect():
    LOG.append({"args": request.args.to_dict(), "body": request.get_data(as_text=True)[:4000],
                "path": request.full_path})
    resp = Response("ok")
    resp.headers["Access-Control-Allow-Origin"] = "*"
    return resp


@app.get("/log")
def log():
    return jsonify(LOG)


@app.post("/reset")
def reset():
    LOG.clear()
    return "cleared"


if __name__ == "__main__":
    app.run("127.0.0.1", 5001, threaded=True)
