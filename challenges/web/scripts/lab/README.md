# Web Exploitation Training Lab

Intentionally vulnerable services that reproduce all 42 web challenge types in [`challenges/web/challenge-types/`](../../challenge-types/), plus the reference solve scripts that each type guide's *Worked example* quotes verbatim. Learner-facing practice: [EXERCISES.md](EXERCISES.md); the solutions are the worked examples and `solves/`.

> ⚠️ **Intentionally vulnerable (RCE by design).** Everything binds to 127.0.0.1. Run it only inside your CTF VM. Never expose these ports.

## Install
```bash
pip install -r requirements.txt
python3 -m playwright install chromium     # or set LAB_CHROME=/path/to/chrome
# also needed: php-cli (LFI/RFI/upload demos), node (prototype pollution demo), git
```

## Use
```bash
python3 run_all.py              # start all services, run 42 solves, write RESULTS.md and results/sNN.txt
python3 run_all.py 08 27        # only selected demos
python3 run_all.py --serve      # practice mode: start services and wait (Ctrl+C to stop)
```

| Port | Service | Demos |
|---|---|---|
| 5000 | Flask victim app (`app.py`, `routes/*.py`) + admin bot endpoint `/bot/visit` | most |
| 5001 | Attacker box (`services/attacker.py`): host pages (`POST /page/<path>`), collect exfil (`/collect`, `/log`) | XSS, CSRF, CORS, cache, OAuth, RFI |
| 5002 | "Internal" metadata service (SSRF target; don't call it directly) | 15 |
| 5003/5004 | Request-smuggling front-end / back-end (`services/smuggling.py`) | 32 |
| 5005 | Node prototype-pollution app (`node/pollution.js`) | 31 |
| 5006 | WebSocket chat (`services/ws_server.py`) | 36 |
| 5007 | PHP built-in server with Apache-like `.phtml` handling (`php/`) | 16, 17, 19 |

The **admin bot** (`bot.py`) is a real headless Chrome (Playwright) holding the cookies `admin_token=<flag of the demo>` (readable by JS) and `lab_admin=1` (HttpOnly), both for host `localhost`.

## Files
- `flags.py`: fake training flags (safe to commit), one per type.
- `setup_lab.py`: creates secret files, the PHP config, and the exposed git repo (run automatically).
- `solves/sNN_*.py`: reference solutions (also the worked demos in the type guides).
- `results/`: verbatim output of the last run · `RESULTS.md`: pass/fail table.

## Verified environment
Python 3.13, Flask 3.1 (Werkzeug), PHP 8.3, Node 22, Chrome via Playwright, Linux. See `RESULTS.md` for the latest run.
