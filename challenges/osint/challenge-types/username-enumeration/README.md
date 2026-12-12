# Username enumeration across platforms

> **Category:** OSINT · Identity · **Difficulty:** Beginner · **Owner:** all · **Worked example:** illustrative, not executed (see note in that section)
> **Related:** [Code repository OSINT (commit metadata)](../code-repository-osint/README.md) · [Web archives (Wayback Machine)](../web-archives/README.md)

## Overview

- **What:** People reuse handles; finding the same username on other sites reveals more information (bio links, photos, other names).
- **Objective:** Find accounts that belong to the target and confirm they are the same person.
- **Concepts:** Handle variants, enumeration tools, confirmation by shared details.
- **Typical difficulty:** Beginner.

## Recognition

- A handle (`@nightowl_dev`) or a name is the starting point.
- Challenge asks for something posted on *another* platform.

## Prerequisites

- Same username ≠ same person: confirm with shared avatar, bio, links, writing style, timeline.
- Only research what the challenge is about. Don't contact, follow or interact with real people; record sources as you go.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| sherlock / maigret | Check a username on hundreds of sites | `maigret nightowl --html` |
| WhatsMyName | Web version of username checks | whatsmyname.app |
| Search engines | Quoted handle searches | `"nightowl_dev"` |

### Scripts and automation

- `challenges/osint/scripts/username_variants.py "First Last" --urls` (handle candidates + profile URLs; makes no requests)
- `challenges/osint/scripts/evidence_logger.py add URL 'note' --file saved.png` (timestamped evidence log with hashes; `md` exports a table)

## Solving workflow

1. Generate variants of the handle/name (`username_variants.py`).
2. Run sherlock/maigret/WhatsMyName; open every hit.
3. Confirm each account (avatar, links, bio, timeline); discard look-alikes.
4. Collect the requested detail and archive the page (Wayback *Save Page Now*).

## Worked example (illustrative, not executed)

**Not executed:** this method needs live internet services. Values shown are placeholders (reserved `example.*` names), not real results.

```bash
python3 challenges/osint/scripts/username_variants.py "Dara Keo" --extra 99 --urls > candidates.txt
maigret darakeo --html          # report lists sites where the account exists
```
Then confirm: the GitHub account `example-dev` links to a personal site whose footer repeats the same handle → same person (log both URLs).

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Treating every enumeration hit as the target.
- Not archiving pages that may change or be deleted.

### Advanced techniques and variations

- Reverse email/phone lookups where legal and in scope.
- Gravatar hash of an email to find avatars.

## Quick reference

| Clue / situation | First action |
|---|---|
| Handle known | maigret / sherlock |
| Name known | username_variants.py first |
