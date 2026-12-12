"""08 Social media investigation: read the whole export, not just the visible posts. Edit history, alt text,
replies and timestamps often hold what the owner later removed."""
import json
from common import pub, step, show, done, find_flag

acc = json.loads(pub("08", "account_export.json").read_text())
show("account", f"@{acc['handle']} ({acc['display_name']}): {acc['bio']}")
step("Every post with its media alt text, replies and edit history")
answer = None
for p in acc["posts"]:
    print(f"    {p['created']}  {p['text']}")
    for m in p.get("media", []):
        print(f"        media {m['file']}: alt='{m['alt_text']}'")
    if p.get("reply_to"):
        print(f"        reply to @{p['reply_to']}  (another account worth checking)")
    for e in p.get("edits", []):
        print(f"        EDITED {e['edited']}, previous text: '{e['previous_text']}'")
        if "First shift at " in e["previous_text"]:
            answer = e["previous_text"].split("First shift at ")[1].split(" today")[0]
show("workplace (from the edit history)", answer)
done(find_flag("FLAG{" + answer.lower().replace("é", "e").replace(" ", "_") + "}"))
