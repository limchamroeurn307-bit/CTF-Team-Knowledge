"""Headless 'admin bot' used by client-side demos (XSS, CSRF, CORS, cache poisoning, OAuth).

Real CTF XSS challenges include a bot that visits a URL you submit while logged in
as admin. This module reproduces that with Playwright + Chrome.

The bot:
  * holds cookies for host `localhost` (port-independent, as browsers do)
  * visits the submitted URL, waits for network activity to settle, then closes
"""
from __future__ import annotations

import os
from playwright.sync_api import sync_playwright

CHROME = os.environ.get("LAB_CHROME", "/usr/bin/google-chrome")


def visit(url: str, cookies: list[dict], wait_ms: int = 2500) -> str:
    """Visit `url` as the admin bot. Returns a short status string for the lab log."""
    if not (url.startswith("http://localhost:") or url.startswith("http://127.0.0.1:")):
        return "refused: bot only visits lab URLs"
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME,
            args=["--no-sandbox", "--host-resolver-rules=MAP localhost 127.0.0.1",
                  "--disable-background-networking", "--disable-component-update",
                  "--no-first-run", "--disable-sync"],
        )
        ctx = browser.new_context()
        ctx.add_cookies(cookies)
        page = ctx.new_page()
        try:
            page.goto(url, wait_until="load", timeout=8000)
            page.wait_for_timeout(wait_ms)
            status = "visited"
        except Exception as exc:  # timeouts on attacker pages are normal
            status = f"visited with error: {type(exc).__name__}"
        finally:
            browser.close()
    return status
