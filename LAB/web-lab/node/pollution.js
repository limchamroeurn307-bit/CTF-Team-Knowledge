// 31 PROTOTYPE POLLUTION demo on http://127.0.0.1:5005  (plain Node, no dependencies)
// INTENTIONALLY VULNERABLE.
const http = require("http");
const FLAG = process.env.FLAG31 || "FLAG{missing}";

// Typical hand-written deep merge found in CTF source code.
function merge(target, source) {
  for (const key in source) {
    if (typeof source[key] === "object" && source[key] !== null) {
      if (!target[key]) target[key] = {};
      merge(target[key], source[key]);      // walks into "__proto__": the bug
    } else {
      target[key] = source[key];
    }
  }
  return target;
}

const sessions = { guest: { name: "guest" } };   // note: no isAdmin property at all

function send(res, code, obj) {
  res.writeHead(code, { "Content-Type": "application/json" });
  res.end(JSON.stringify(obj));
}

http.createServer((req, res) => {
  let body = "";
  req.on("data", (c) => (body += c));
  req.on("end", () => {
    if (req.method === "POST" && req.url === "/api/profile") {
      let data;
      try { data = JSON.parse(body); } catch { return send(res, 400, { error: "bad json" }); }
      if (Object.prototype.hasOwnProperty.call(data, "isAdmin"))
        return send(res, 400, { error: "isAdmin cannot be set by users" });
      merge(sessions.guest, data);
      return send(res, 200, { profile: sessions.guest });
    }
    if (req.method === "GET" && req.url === "/api/admin") {
      const user = sessions.guest;
      if (user.isAdmin) return send(res, 200, { flag: FLAG });   // inherited from Object.prototype
      return send(res, 403, { error: "admins only" });
    }
    if (req.method === "POST" && req.url === "/api/reset") {
      delete Object.prototype.isAdmin;
      sessions.guest = { name: "guest" };
      return send(res, 200, { reset: true });
    }
    send(res, 404, { error: "not found" });
  });
}).listen(5005, "127.0.0.1");
