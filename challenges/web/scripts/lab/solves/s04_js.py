"""04 JavaScript analysis: recover an obfuscated endpoint and header key from a bundle."""
import base64
import re
import requests
from common import BASE, step, show, find_flag, done

step("Find script tags on the home page")
scripts = re.findall(r'<script[^>]+src="([^"]+)"', requests.get(BASE).text)
show("scripts", scripts)

js = requests.get(BASE + scripts[0]).text
show("bundle", js, 600)

step("String array entry is base64 written backwards: reverse, then base64-decode")
arr = re.search(r'var _0x1a=\["([^"]+)","([^"]+)"\]', js)
endpoint = base64.b64decode(arr.group(1)[::-1]).decode()
header = arr.group(2)
show("endpoint", endpoint)
show("header", header)

step("Key is built with String.fromCharCode(...): convert the numbers")
codes = re.search(r"fromCharCode\(([\d,]+)\)", js).group(1)
key = "".join(chr(int(c)) for c in codes.split(","))
show("key", key)

r = requests.get(BASE + endpoint, headers={header: key})
show("response", r.text)
done(find_flag(r.text))
