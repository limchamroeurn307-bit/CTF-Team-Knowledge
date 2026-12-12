# Social media investigation

> **Category:** OSINT · Identity · **Difficulty:** Beginner → Intermediate · **Owner:** all · **Lab demo:** `solves/s08_social_media.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Username enumeration across platforms](../username-enumeration/README.md) · [Source verification (finding the original)](../source-verification/README.md) · [Email address OSINT](../email-osint/README.md)
> **Practice first:** exercise O08 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** Public posts, profile fields, media alt text, replies, edit histories and timestamps together reveal where someone works, lives or travels, even after they delete or edit the obvious post.
- **Objective:** Collect everything the account published (including edits and media descriptions) and answer the question with sources.
- **Concepts:** Edit history, alt text, replies and mentions, cross-account links, archived copies.
- **Typical difficulty:** Beginner → Intermediate.

## Recognition

- A handle or profile link; questions like 'where does X work', 'which city', 'who is their friend'.
- Data exports (JSON), screenshots or archived pages of a profile.

## Prerequisites

- Only research what the challenge is about. Don't contact, follow or interact with real people; record sources as you go.
- Edited posts often keep the previous version (Mastodon, X, Facebook show 'edited' history).
- Image alt text and captions are searchable text.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| jq | Read JSON exports and API answers | `jq '.posts[] \| .text' export.json` |
| Platform search / advanced search | Filter by user, date, keywords (e.g. `from:user until:2026-02-04`) | native search |
| Wayback Machine / archive.today | Deleted or edited content | `web.archive.org/web/*/profile-url` |
| instaloader / snscrape-style tools | Bulk download public content (check the platform's terms) | `instaloader profile_name` |

### Scripts and automation

- `challenges/osint/scripts/evidence_logger.py add URL 'note' --file saved.png` (timestamped evidence log with hashes; `md` exports a table)
- `challenges/osint/scripts/username_variants.py "First Last" --urls` (handle candidates + profile URLs; makes no requests)

## Solving workflow

1. Save the profile and all posts (export, archive, screenshots with dates).
2. Read everything: bio, links, alt text, replies, mentions, edit history, location tags.
3. Pivot on what you find (a café name → maps, a mentioned account → its posts).
4. Confirm with two independent clues; log sources.

**If that fails:**
- Private account → public interactions (replies on other accounts, tagged photos).
- Deleted account → archives, search engine caches, mentions by others.

## Worked example (verified in the local lab)

`account_export.json`: a public account's export on a fictional platform; the owner removed their workplace from a post.

Challenge files (`public/08/`): `README.txt`, `account_export.json`

<!-- BEGIN demo-code s08 -->
_File: `challenges/osint/scripts/lab/solves/s08_social_media.py`_

```python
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
```
<!-- END demo-code s08 -->

Output of the verified run:

<!-- BEGIN demo-output s08 -->
```text
$ python3 solves/s08_social_media.py
account: @sokha_travels (Sokha): Coffee, rivers and photos
[*] Every post with its media alt text, replies and edit history
    2026-02-02T08:10:00Z  New city, new start!
    2026-02-03T07:45:00Z  First shift at the new job today. Wish me luck
        media IMG_2231.jpg: alt='Latte art on a wooden counter'
        EDITED 2026-02-03T09:02:00Z, previous text: 'First shift at Blue Lotus Café today. Wish me luck'
    2026-02-07T18:30:00Z  Sunset by the river
        media IMG_2290.jpg: alt='River at sunset'
    2026-02-09T12:00:00Z  @lotus_regular thanks for the kind review!
        reply to @lotus_regular  (another account worth checking)
    workplace (from the edit history): Blue Lotus Café
[+] FLAG: FLAG{blue_lotus_cafe}
```
<!-- END demo-output s08 -->

**Why it works:** the post was edited, and the export keeps the previous text, which names the café.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s08 -->
_File: `challenges/osint/scripts/lab/solves/s08_social_media.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 08 Social media export from a Kali terminal: jq prints every post with alt text, replies and edit history.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
J=../public/08/account_export.json
jq -r '"@\(.handle): \(.bio)"' $J
jq -r '.posts[] | "\(.created)  \(.text)", (.media[]? | "    alt: \(.alt_text)"), (.reply_to // empty | "    reply to @\(.)"), (.edits[]? | "    EDITED \(.edited): \(.previous_text)")' $J | tee /tmp/o08
place=$(grep -oP 'EDITED .*First shift at \K.*(?= today)' /tmp/o08)
echo "[*] workplace before the edit: $place"
echo "[+] FLAG: FLAG{$(echo "$place" | sed 's/é/e/g' | tr 'A-Z ' 'a-z_')}"
```
<!-- END demo-kali s08 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s08 -->
```text
$ bash solves/s08_social_media.sh
@sokha_travels: Coffee, rivers and photos
2026-02-02T08:10:00Z  New city, new start!
2026-02-03T07:45:00Z  First shift at the new job today. Wish me luck
    alt: Latte art on a wooden counter
    EDITED 2026-02-03T09:02:00Z: First shift at Blue Lotus Café today. Wish me luck
2026-02-07T18:30:00Z  Sunset by the river
    alt: River at sunset
2026-02-09T12:00:00Z  @lotus_regular thanks for the kind review!
    reply to @lotus_regular
[*] workplace before the edit: Blue Lotus Café
[+] FLAG: FLAG{blue_lotus_cafe}
```
<!-- END demo-kali-output s08 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Reading only the current text of posts.
- Interacting with the account (follows, likes, messages).

### Advanced techniques and variations

- EXIF on originals posted via cloud links; reflections and background details in photos.
- Timeline analysis of posting hours (time zone of the person).

## Quick reference

| Clue / situation | First action |
|---|---|
| 'edited' posts | Read the previous versions |
| Photos | Alt text, location tags, then visual geolocation |
