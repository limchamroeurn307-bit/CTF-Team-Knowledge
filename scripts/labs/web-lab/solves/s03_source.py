"""03 Source-code inspection: comments, hidden elements, meta tags."""
import re
import requests
from common import BASE, step, show, find_flag, done

html = requests.get(f"{BASE}/about").text
step("HTML comments")
for c in re.findall(r"<!--(.*?)-->", html, re.S):
    show("comment", c)
step("Elements hidden with CSS")
for el in re.findall(r'<[^>]+display:\s*none[^>]*>(.*?)</', html, re.S):
    show("hidden", el)
step("meta tags")
for m in re.findall(r"<meta[^>]+>", html):
    show("meta", m)
done(find_flag(html))
