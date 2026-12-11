"""39 Business logic: the shop validates 'can you afford it' but never 'is quantity positive'."""
import requests
from common import BASE, step, show, find_flag, done

requests.post(f"{BASE}/shop/reset")
step("Normal purchase and the expensive item")
show("1 sticker", requests.post(f"{BASE}/shop/buy", data={"item": "sticker", "qty": "1"}).json())
show("1 flag", requests.post(f"{BASE}/shop/buy", data={"item": "flag", "qty": "1"}).json())
step("Boundary values for qty: zero and negative")
show("qty=0", requests.post(f"{BASE}/shop/buy", data={"item": "sticker", "qty": "0"}).json())
show("qty=-200", requests.post(f"{BASE}/shop/buy", data={"item": "sticker", "qty": "-200"}).json())
step("Negative quantity refunded us 1000 credits. Buy the flag")
r = requests.post(f"{BASE}/shop/buy", data={"item": "flag", "qty": "1"})
show("1 flag", r.json())
done(find_flag(r.text))
