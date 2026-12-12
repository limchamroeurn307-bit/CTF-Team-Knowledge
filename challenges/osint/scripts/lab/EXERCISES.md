# OSINT practice exercises

Learner-facing only: **no solutions here.** Exercise O*NN* is solved in the *Worked example* of the matching type guide and in `solves/sNN_*.py`. Open them only after you have solved it or used both hints.

```bash
cd challenges/osint/scripts/lab
python3 run_all.py --serve     # builds public/NN/ (and starts any services)
python3 run_all.py NN          # afterwards: check the reference solution passes
```

The OSINT lab is offline: every artifact (photo + gazetteer, git repo, account export, forum dump, IP table, company documents and website, shadow measurements, image copies) is saved locally; people, companies and accounts are fictional. Live-internet techniques have illustrative worked examples in their guides.

| # | Exercise | Type | Level |
|---|---|---|---|
| O01 | [Where was the trip?](#o01-where-was-the-trip) | [Photo geolocation from metadata (EXIF GPS)](../../challenge-types/image-geolocation-exif/README.md) | Beginner |
| O02 | [Who is nightowl?](#o02-who-is-nightowl) | [Code repository OSINT (commit metadata)](../../challenge-types/code-repository-osint/README.md) | Beginner |
| O08 | [Before the edit](#o08-before-the-edit) | [Social media investigation](../../challenge-types/social-media-investigation/README.md) | Beginner → Intermediate |
| O09 | [Who is nightfox?](#o09-who-is-nightfox) | [Email address OSINT](../../challenge-types/email-osint/README.md) | Beginner |
| O10 | [Who hosts the attackers?](#o10-who-hosts-the-attackers) | [IP addresses and ASN lookups](../../challenge-types/ip-asn-lookups/README.md) | Beginner |
| O12 | [Paths in titles](#o12-paths-in-titles) | [Public records and document metadata](../../challenge-types/public-documents/README.md) | Beginner |
| O13 | [Format follows](#o13-format-follows) | [Organisation reconnaissance](../../challenge-types/organisation-recon/README.md) | Beginner |
| O14 | [What time is the shadow?](#o14-what-time-is-the-shadow) | [Chronolocation (when was it taken?)](../../challenge-types/chronolocation/README.md) | Intermediate |
| O15 | [Who took it first?](#o15-who-took-it-first) | [Source verification (finding the original)](../../challenge-types/source-verification/README.md) | Beginner → Intermediate |

## O01. Where was the trip?

- **Objective:** Name the place where `temple_trip.jpg` was taken.
- **Category / type:** OSINT / Photo geolocation from metadata (EXIF GPS)
- **Files / target:** `public/01/`
- **Tools:** exiftool or Python
- **Verify:** your flag matches the one `python3 run_all.py 01` prints in `results/s01.txt`.

<details><summary>Hint 1</summary>

The photo knows where it was taken.
</details>
<details><summary>Hint 2</summary>

Convert the coordinates to decimal and compare with the gazetteer.
</details>

## O02. Who is nightowl?

- **Objective:** Find the real name behind the handle.
- **Category / type:** OSINT / Code repository OSINT (commit metadata)
- **Files / target:** `public/02/`
- **Tools:** git
- **Verify:** your flag matches the one `python3 run_all.py 02` prints in `results/s02.txt`.

<details><summary>Hint 1</summary>

Who are all the authors in this history?
</details>
<details><summary>Hint 2</summary>

One commit doesn't match the others.
</details>

## O08. Before the edit

- **Objective:** Find where the account owner works.
- **Category / type:** OSINT / Social media investigation
- **Files / target:** `public/08/`
- **Tools:** jq or any JSON viewer
- **Verify:** your flag matches the one `python3 run_all.py 08` prints in `results/s08.txt`.

<details><summary>Hint 1</summary>

Which posts were changed after publishing?
</details>
<details><summary>Hint 2</summary>

Does the export keep anything from before the change?
</details>

## O09. Who is nightfox?

- **Objective:** Find nightfox's email address.
- **Category / type:** OSINT / Email address OSINT
- **Files / target:** `public/09/`
- **Tools:** md5sum or Python
- **Verify:** your flag matches the one `python3 run_all.py 09` prints in `results/s09.txt`.

<details><summary>Hint 1</summary>

What is a Gravatar hash made from?
</details>
<details><summary>Hint 2</summary>

How do companies usually build their addresses from names?
</details>

## O10. Who hosts the attackers?

- **Objective:** Name the organisation behind most attacker IPs.
- **Category / type:** OSINT / IP addresses and ASN lookups
- **Files / target:** `public/10/`
- **Tools:** awk or Python
- **Verify:** your flag matches the one `python3 run_all.py 10` prints in `results/s10.txt`.

<details><summary>Hint 1</summary>

Each line of the table is a range of addresses. Which range contains each IP?
</details>
<details><summary>Hint 2</summary>

Two different ranges can belong to the same AS.
</details>

## O12. Paths in titles

- **Objective:** Find the finance user's Windows username.
- **Category / type:** OSINT / Public records and document metadata
- **Files / target:** `public/12/`
- **Tools:** exiftool or pdfinfo
- **Verify:** your flag matches the one `python3 run_all.py 12` prints in `results/s12.txt`.

<details><summary>Hint 1</summary>

Which metadata fields exist besides Author?
</details>
<details><summary>Hint 2</summary>

What does a Windows file path start with?
</details>

## O13. Format follows

- **Objective:** Find the CFO's email address.
- **Category / type:** OSINT / Organisation reconnaissance
- **Files / target:** `public/13/`
- **Tools:** grep or a browser
- **Verify:** your flag matches the one `python3 run_all.py 13` prints in `results/s13.txt`.

<details><summary>Hint 1</summary>

Which pages list people, and which list email addresses?
</details>
<details><summary>Hint 2</summary>

Do the personal addresses follow one pattern?
</details>

## O14. What time is the shadow?

- **Objective:** Find when the photo was taken.
- **Category / type:** OSINT / Chronolocation (when was it taken?)
- **Files / target:** `public/14/`
- **Tools:** SunCalc.org or Python
- **Verify:** your flag matches the one `python3 run_all.py 14` prints in `results/s14.txt`.

<details><summary>Hint 1</summary>

How do you get the sun's elevation from a pole and its shadow?
</details>
<details><summary>Hint 2</summary>

Which way does a shadow point relative to the sun?
</details>

## O15. Who took it first?

- **Objective:** Find the photographer of the original.
- **Category / type:** OSINT / Source verification (finding the original)
- **Files / target:** `public/15/`
- **Tools:** exiftool, ImageMagick or Python
- **Verify:** your flag matches the one `python3 run_all.py 15` prints in `results/s15.txt`.

<details><summary>Hint 1</summary>

Which candidates show the same picture as viral.jpg?
</details>
<details><summary>Hint 2</summary>

Which copy is bigger and older than the others?
</details>
