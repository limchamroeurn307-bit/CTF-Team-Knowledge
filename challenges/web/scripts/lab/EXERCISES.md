# Web Practice Exercises (student-facing)

**No solutions here.** Exercise W*NN* is solved in the *Worked example* of the matching type guide (`challenges/web/challenge-types/<type>/README.md`) and in `solves/sNN_*.py`. Open them only after solving it or using both hints.

**Setup:** `cd challenges/web/scripts/lab && pip install -r requirements.txt && python3 run_all.py --serve`. Victim app: `http://localhost:5000` · your 'attacker box': `http://localhost:5001` (`POST /page/<name>` to host, `GET /log` to read exfil) · admin bot: `GET /bot/visit?demo=NN&url=…`.

**Rules:** work only against the local lab. Record each attempt with `CHALLENGE_TEMPLATE.md` (source: `practice/web-lab`). Timebox each exercise: Beginner 20 min, Intermediate 40 min, Advanced 60 min; then take hint 1, and after another timebox, hint 2.

## Beginner track (weeks 1–4)

### W01. Hidden portal

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/` | curl, browser |

> *The shop says its staging portal is unlisted.*

**Expected learning outcome:** Read site metadata files.

<details><summary>Hint 1</summary>

What file do crawlers read first?

</details>
<details><summary>Hint 2</summary>

Every Disallow line is a lead; not all are real.

</details>

### W02. Protected backups

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/` | ffuf or directory_enum_helper.py |

> *Backups are 'protected'. Find one.*

**Expected learning outcome:** Interpret 403 vs 404; fuzz inside directories.

<details><summary>Hint 1</summary>

A 403 is information.

</details>
<details><summary>Hint 2</summary>

Backups usually keep their original extension plus another.

</details>

### W03. QA sign-off

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/about` | view-source, http_inspector.py |

> *The About page passed QA.*

**Expected learning outcome:** Raw HTML vs rendered page.

<details><summary>Hint 1</summary>

What doesn't the browser display?

</details>
<details><summary>Hint 2</summary>

Look for CSS that hides elements.

</details>

### W04. Debug disabled

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/static/app.js` | DevTools, Python |

> *Developer debug tools are off in production.*

**Expected learning outcome:** Decode obfuscated JS literals; replay requests.

<details><summary>Hint 1</summary>

Which string looks backwards?

</details>
<details><summary>Hint 2</summary>

The key is built from numbers.

</details>

### W05. Undocumented

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/openapi.json` | curl, jq |

> *The API is fully documented.*

**Expected learning outcome:** Enumerate API versions.

<details><summary>Hint 1</summary>

Call every documented endpoint and read the JSON.

</details>
<details><summary>Hint 2</summary>

Versions have roots.

</details>

### W06. Internal gate

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/http/gate` | curl -i |

> *Only the internal network may open the gate.*

**Expected learning outcome:** Headers, methods, spoofable client data.

<details><summary>Hint 1</summary>

Read every response header.

</details>
<details><summary>Hint 2</summary>

Ask the server which methods it allows.

</details>

### W07. Cookie jar

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/cookie/login` | DevTools, base64 |

> *Admins get a special dashboard.*

**Expected learning outcome:** Classify and tamper with cookies.

<details><summary>Hint 1</summary>

What encoding starts with eyJ?

</details>
<details><summary>Hint 2</summary>

Is there a signature?

</details>

### W08. Catalogue search

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/sqli/products?q=` | Burp/curl |

> *Search our widgets.*

**Expected learning outcome:** UNION SQLi end to end.

<details><summary>Hint 1</summary>

What does a single quote do?

</details>
<details><summary>Hint 2</summary>

How many columns does the original query return?

</details>

### W11. Guestbook

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/guestbook` | Burp, receiver |

> *The admin reads every entry.*

**Expected learning outcome:** Stored XSS + bot trigger.

<details><summary>Hint 1</summary>

Does <b> render?

</details>
<details><summary>Hint 2</summary>

Trigger the bot after storing.

</details>

### W12. Search filter

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/search?q=` | Browser |

> *We strip <script> tags.*

**Expected learning outcome:** Blacklist bypass.

<details><summary>Hint 1</summary>

Is the filter case-sensitive? Does it cover other tags?

</details>
<details><summary>Hint 2</summary>

Use an auto-firing event handler.

</details>

### W18. Report download

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/files/download?name=` | curl |

> *We remove ../ from names.*

**Expected learning outcome:** Filter characterisation.

<details><summary>Hint 1</summary>

Design a request whose success proves your filter theory.

</details>
<details><summary>Hint 2</summary>

What does removing ../ once leave behind?

</details>

### W20. DNS lookup

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/tools/lookup?host=` | Burp/curl |

> *We block ; & | ` and $.*

**Expected learning outcome:** Shell grammar.

<details><summary>Hint 1</summary>

Which separators exist besides those?

</details>
<details><summary>Hint 2</summary>

URL-encode it.

</details>

### W24. SSO admin

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `POST /auth/login (JSON)` | requests json= |

> *Admin has no local password.*

**Expected learning outcome:** Type juggling.

<details><summary>Hint 1</summary>

JSON can send types forms can't.

</details>
<details><summary>Hint 2</summary>

What is None == None?

</details>

### W25. Hidden button

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/bac/` | curl/Burp |

> *Users don't see the admin report button.*

**Expected learning outcome:** Authorization vs UI.

<details><summary>Hint 1</summary>

Guess admin paths and request them.

</details>
<details><summary>Hint 2</summary>

What does the endpoint actually check?

</details>

### W26. Private notes

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/idor/api/notes/<id>` | requests |

> *Notes are private. Token: alice-token.*

**Expected learning outcome:** IDOR enumeration.

<details><summary>Hint 1</summary>

What IDs do you own?

</details>
<details><summary>Hint 2</summary>

Admins usually have low IDs.

</details>

### W38. Profile update

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/api/v1/` | Burp |

> *Admin stats are admins-only.*

**Expected learning outcome:** Mass assignment.

<details><summary>Hint 1</summary>

What does the update response contain?

</details>
<details><summary>Hint 2</summary>

Send the field you shouldn't control.

</details>

### W39. Sticker shop

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/shop/buy` | Burp |

> *100 credits; flag costs 1000.*

**Expected learning outcome:** Boundary values.

<details><summary>Hint 1</summary>

What validates quantity?

</details>
<details><summary>Hint 2</summary>

Negative numbers.

</details>

### W40. Short tokens

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Beginner | Web | `/review/source` | reading |

> *Short tokens supported. Source attached.*

**Expected learning outcome:** White-box condition analysis.

<details><summary>Hint 1</summary>

Work backwards from the flag.

</details>
<details><summary>Hint 2</summary>

What does every string start with?

</details>

## Intermediate track (weeks 5–8)

### W09. Username checker

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `/blind/check?username=` | Python, blind_extractor.py |

> *We only tell you if a name is available.*

**Expected learning outcome:** Build an oracle; binary search.

<details><summary>Hint 1</summary>

Anchor your condition on a user that exists.

</details>
<details><summary>Hint 2</summary>

Guess a table name like vault/secret/flag.

</details>

### W10. Nickname

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `/xss/profile?nick=` | Browser, receiver |

> *We encode HTML, so XSS is impossible. Report profiles to the admin.*

**Expected learning outcome:** Context-aware payloads; admin bot.

<details><summary>Hint 1</summary>

Which characters survive?

</details>
<details><summary>Hint 2</summary>

You are inside an attribute.

</details>

### W13. Greeting

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `/dom/welcome#name` | DevTools Sources |

> *Your name never touches our servers.*

**Expected learning outcome:** Source→sink tracing.

<details><summary>Hint 1</summary>

What does the page's JS read?

</details>
<details><summary>Hint 2</summary>

innerHTML ignores <script>.

</details>

### W14. Bank transfer

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `/bank/transfer` | Hosted page (port 5001) |

> *Transfers are POST-only and cookies are SameSite=Lax.*

**Expected learning outcome:** Same-site vs same-origin CSRF.

<details><summary>Hint 1</summary>

Where is your attack page relative to the bank?

</details>
<details><summary>Hint 2</summary>

Auto-submitting form.

</details>

### W15. Link preview

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `/ssrf/preview?url=` | Burp, bypass list |

> *Internal addresses are blocked. Metadata runs on port 5002.*

**Expected learning outcome:** SSRF filter bypass.

<details><summary>Hint 1</summary>

How many ways can you write 127.0.0.1?

</details>
<details><summary>Hint 2</summary>

Walk the metadata paths.

</details>

### W16. Page loader

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `PHP :5007/index.php?page=` | curl, base64 |

> *config.php is never shown to visitors.*

**Expected learning outcome:** LFI + php://filter.

<details><summary>Hint 1</summary>

What happens when you include config?

</details>
<details><summary>Hint 2</summary>

Encode before include.

</details>

### W17. Remote skins

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `PHP :5007/theme.php?skin=` | Your file host |

> *Skins can be loaded from anywhere.*

**Expected learning outcome:** RFI execution context.

<details><summary>Hint 1</summary>

Prove execution with arithmetic.

</details>
<details><summary>Hint 2</summary>

Where is __DIR__ when code is remote?

</details>

### W19. Avatar upload

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `PHP :5007/upload.php` | curl -F, Burp |

> *PHP files blocked; images only.*

**Expected learning outcome:** Map upload checks one variable at a time.

<details><summary>Hint 1</summary>

Which check rejects what?

</details>
<details><summary>Hint 2</summary>

PHP runs more than one extension.

</details>

### W21. Greeting card

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `/greet?name=` | curl --data-urlencode |

> *Personalised greetings.*

**Expected learning outcome:** SSTI detect/fingerprint/RCE.

<details><summary>Hint 1</summary>

Does {{7*7}} compute?

</details>
<details><summary>Hint 2</summary>

Jinja2 globals reach os.

</details>

### W22. XML import

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `POST /xml/import` | curl |

> *Bulk import product names.*

**Expected learning outcome:** XXE file read.

<details><summary>Hint 1</summary>

Are DTD entities expanded?

</details>
<details><summary>Hint 2</summary>

Use an external entity in a reflected field.

</details>

### W27. Signed tokens

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `/jwt/login, /jwt/admin` | jwt_inspector.py |

> *HS256 tokens can't be forged.*

**Expected learning outcome:** JWT attack order.

<details><summary>Hint 1</summary>

Decode first. Is alg=none accepted?

</details>
<details><summary>Hint 2</summary>

Crack the HMAC secret offline.

</details>

### W28. Support link

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `/fix/` | two sessions |

> *Support logs in via your session link.*

**Expected learning outcome:** Session lifecycle.

<details><summary>Hint 1</summary>

Can you choose the session ID?

</details>
<details><summary>Hint 2</summary>

Does it change after login?

</details>

### W29. Forgot password

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `/reset/` | Python |

> *Reset tokens are 'secure'. Source says md5(email+time).*

**Expected learning outcome:** Predictable tokens.

<details><summary>Hint 1</summary>

How precisely do you know the server time?

</details>
<details><summary>Hint 2</summary>

Try a small window.

</details>

### W30. Welcome bonus

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `/race/` | Python threads |

> *Redeem WELCOME10 once. Flag costs 50.*

**Expected learning outcome:** Race conditions.

<details><summary>Hint 1</summary>

Sequential vs simultaneous.

</details>
<details><summary>Hint 2</summary>

Release requests with a barrier.

</details>

### W34. Partner API

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `/cors/api/account` | curl, hosted page |

> *Any front-end origin is supported.*

**Expected learning outcome:** CORS with credentials.

<details><summary>Hint 1</summary>

Send an Origin header. What comes back?

</details>
<details><summary>Hint 2</summary>

Your page must be same-site for Lax cookies.

</details>

### W35. GraphQL profile

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `POST /graphql` | curl, Voyager |

> *You only get your own profile.*

**Expected learning outcome:** Introspection + IDOR.

<details><summary>Hint 1</summary>

Ask the schema about itself.

</details>
<details><summary>Hint 2</summary>

Which query takes an id?

</details>

### W36. Live chat

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `ws://:5006/chat` | websocat/Python |

> *#admins is staff-only.*

**Expected learning outcome:** WebSocket authz.

<details><summary>Hint 1</summary>

Send an unknown action.

</details>
<details><summary>Hint 2</summary>

Ask for history of another room.

</details>

### W41. Git deploy

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Intermediate | Web | `/deploy/` | git_dumper.py |

> *We git pull in the web root; key moved to env.*

**Expected learning outcome:** Exposed .git, packs, history.

<details><summary>Hint 1</summary>

Is /.git/HEAD readable?

</details>
<details><summary>Hint 2</summary>

History keeps deleted lines.

</details>

## Advanced track (weeks 9–12)

### W23. Theme prefs

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Advanced | Web | `/prefs` | pickletools, Python |

> *Prefs live in a cookie, no database.*

**Expected learning outcome:** Insecure deserialization.

<details><summary>Hint 1</summary>

Decode the cookie; what are its first bytes?

</details>
<details><summary>Hint 2</summary>

__reduce__.

</details>

### W31. Profile merge

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Advanced | Web | `Node :5005/api/profile` | Burp |

> *isAdmin is filtered.*

**Expected learning outcome:** Prototype pollution.

<details><summary>Hint 1</summary>

What does a recursive merge do with __proto__?

</details>
<details><summary>Hint 2</summary>

Own properties shadow inherited ones.

</details>

### W32. Edge proxy

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Advanced | Web | `raw TCP :5003` | Python sockets |

> */admin is blocked at the proxy.*

**Expected learning outcome:** CL.TE smuggling.

<details><summary>Hint 1</summary>

Which header does each hop trust?

</details>
<details><summary>Hint 2</summary>

The next request gets your prefix.

</details>

### W33. Fast homepage

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Advanced | Web | `/cache/home?lang=en` | Burp Param Miner/curl |

> *Cached for everyone; admin visits often.*

**Expected learning outcome:** Unkeyed header poisoning.

<details><summary>Hint 1</summary>

Which header is reflected but not keyed?

</details>
<details><summary>Hint 2</summary>

Poison lands only on a MISS; mirror the appended path.

</details>

### W37. LabID SSO

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Advanced | Web | `/oauth/provider/authorize` | requests (no redirects) |

> *Admin is always logged in to LabID. Your account: player.*

**Expected learning outcome:** redirect_uri validation.

<details><summary>Hint 1</summary>

Probe with your own account, no auto-redirect.

</details>
<details><summary>Hint 2</summary>

Hostname match isn't URI match.

</details>

### W42. Encrypted session

| Objective | Difficulty | Category | Target | Suggested tools |
|---|---|---|---|---|
| Recover the flag `FLAG{...}` | Advanced | Web | `/crypto/login` | Python |

> *AES-CBC with random IV; format role=guest;user=…*

**Expected learning outcome:** CBC bit flipping.

<details><summary>Hint 1</summary>

Which bytes affect plaintext block 0?

</details>
<details><summary>Hint 2</summary>

IV ⊕ 'guest' ⊕ 'admin'.

</details>

