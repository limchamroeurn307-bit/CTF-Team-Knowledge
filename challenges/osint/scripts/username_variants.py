#!/usr/bin/env python3
"""username_variants.py - generate likely usernames for a person/handle and the profile URLs to check.

    python3 username_variants.py "Dara Keo"                 # name -> handle variants
    python3 username_variants.py nightowl --urls             # handle -> profile URLs on common sites
    python3 username_variants.py "Dara Keo" --extra 1999 --urls > to_check.txt

Generates candidates only; it makes NO requests. Check the URLs by hand or with sherlock /
maigret / whatsmyname (they query hundreds of sites). Only investigate people/accounts the
challenge is about; record every finding with evidence_logger.py.
"""
import argparse
import itertools
import re

SITES = ["https://github.com/{}", "https://gitlab.com/{}", "https://x.com/{}", "https://www.instagram.com/{}",
         "https://www.reddit.com/user/{}", "https://www.tiktok.com/@{}", "https://www.youtube.com/@{}",
         "https://medium.com/@{}", "https://keybase.io/{}", "https://t.me/{}", "https://www.twitch.tv/{}",
         "https://steamcommunity.com/id/{}", "https://hub.docker.com/u/{}", "https://pypi.org/user/{}",
         "https://www.linkedin.com/in/{}", "https://ctftime.org/user/{} (search)", "https://www.facebook.com/{}"]


def variants(text, extras):
    parts = [p for p in re.split(r"[\s._-]+", text.lower()) if p]
    out = set()
    if len(parts) == 1:
        out.add(parts[0])
    else:
        f, l = parts[0], parts[-1]
        for sep in ("", ".", "_", "-"):
            out.update({f + sep + l, l + sep + f, f[0] + sep + l, f + sep + l[0], l + sep + f[0]})
    base = set(out)
    for b, e in itertools.product(base, extras):
        out.update({b + e, b + "_" + e})
    return sorted(out, key=lambda s: (len(s), s))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name", help='full name ("First Last") or a handle')
    ap.add_argument("--extra", nargs="*", default=[], help="suffixes to try (birth year, '1', 'dev', ...)")
    ap.add_argument("--urls", action="store_true", help="print profile URLs for each candidate")
    a = ap.parse_args()
    cands = variants(a.name, a.extra)
    print(f"# {len(cands)} candidates for {a.name!r}")
    for c in cands:
        print(c)
        if a.urls:
            for s in SITES:
                print("   ", s.format(c))


if __name__ == "__main__":
    main()
