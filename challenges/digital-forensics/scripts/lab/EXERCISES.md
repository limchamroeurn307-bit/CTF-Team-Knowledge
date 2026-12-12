# Digital Forensics practice exercises

Learner-facing only: **no solutions here.** Exercise F*NN* is solved in the *Worked example* of the matching type guide and in `solves/sNN_*.py`. Open them only after you have solved it or used both hints.

```bash
cd challenges/digital-forensics/scripts/lab
python3 run_all.py --serve     # builds public/NN/ (and starts any services)
python3 run_all.py NN          # afterwards: check the reference solution passes
```

`build.py` creates every evidence file deterministically (PNG/JPEG via Pillow, PCAPs via scapy, a SQLite history, an auth.log and a git repo). Work on copies, as the solves do.

| # | Exercise | Type | Level |
|---|---|---|---|
| F01 | [Magic bytes don't lie](#f01-magic-bytes-dont-lie) | [File signatures and repairing headers](../../challenge-types/file-signatures/README.md) | Beginner |
| F02 | [EXIF remembers](#f02-exif-remembers) | [Metadata analysis (EXIF and document properties)](../../challenge-types/metadata-analysis/README.md) | Beginner |
| F03 | [Least significant, most important](#f03-least-significant-most-important) | [LSB steganography in images](../../challenge-types/lsb-steganography/README.md) | Beginner → Intermediate |
| F04 | [Something after the picture](#f04-something-after-the-picture) | [Embedded and appended files (carving)](../../challenge-types/embedded-files/README.md) | Beginner |
| F05 | [Export the object](#f05-export-the-object) | [PCAP analysis: HTTP traffic](../../challenge-types/pcap-http-analysis/README.md) | Beginner → Intermediate |
| F06 | [Names that carry data](#f06-names-that-carry-data) | [DNS exfiltration and covert channels](../../challenge-types/dns-exfiltration/README.md) | Intermediate |
| F07 | [Weak password](#f07-weak-password) | [Password-protected archives](../../challenge-types/archive-password-cracking/README.md) | Beginner |
| F08 | [The browser keeps a diary](#f08-the-browser-keeps-a-diary) | [Browser artifacts (SQLite history)](../../challenge-types/browser-artifacts/README.md) | Beginner → Intermediate |
| F09 | [The logs saw the attacker](#f09-the-logs-saw-the-attacker) | [Log analysis (authentication logs)](../../challenge-types/log-analysis/README.md) | Beginner |
| F10 | [Git never forgets](#f10-git-never-forgets) | [Git history forensics](../../challenge-types/git-history-forensics/README.md) | Beginner |

## F01. Magic bytes don't lie

- **Objective:** Repair `evidence.dat` and read the note inside.
- **Category / type:** Digital Forensics / File signatures and repairing headers
- **Files / target:** `public/01/`
- **Tools:** xxd, a hex editor or Python, unzip
- **Verify:** your flag matches the one `python3 run_all.py 01` prints in `results/s01.txt`.

<details><summary>Hint 1</summary>

Which readable text do you see in the first 64 bytes?
</details>
<details><summary>Hint 2</summary>

This format has a signature at the start and another near the end.
</details>

## F02. EXIF remembers

- **Objective:** Find the flag in `photo.jpg`.
- **Category / type:** Digital Forensics / Metadata analysis (EXIF and document properties)
- **Files / target:** `public/02/`
- **Tools:** exiftool
- **Verify:** your flag matches the one `python3 run_all.py 02` prints in `results/s02.txt`.

<details><summary>Hint 1</summary>

Viewers show only a few fields.
</details>
<details><summary>Hint 2</summary>

Ask exiftool for every group.
</details>

## F03. Least significant, most important

- **Objective:** Extract the hidden text from `holiday.png`.
- **Category / type:** Digital Forensics / LSB steganography in images
- **Files / target:** `public/03/`
- **Tools:** zsteg or Python/Pillow
- **Verify:** your flag matches the one `python3 run_all.py 03` prints in `results/s03.txt`.

<details><summary>Hint 1</summary>

Look at the lowest bit of each colour channel.
</details>
<details><summary>Hint 2</summary>

Group 8 bits into a byte, most significant first.
</details>

## F04. Something after the picture

- **Objective:** Find what is attached to `cat.jpg`.
- **Category / type:** Digital Forensics / Embedded and appended files (carving)
- **Files / target:** `public/04/`
- **Tools:** xxd, binwalk/foremost, unzip
- **Verify:** your flag matches the one `python3 run_all.py 04` prints in `results/s04.txt`.

<details><summary>Hint 1</summary>

Where does a JPEG end?
</details>
<details><summary>Hint 2</summary>

Which signature appears after that point?
</details>

## F05. Export the object

- **Objective:** Find what was downloaded from the intranet and read it.
- **Category / type:** Digital Forensics / PCAP analysis: HTTP traffic
- **Files / target:** `public/05/`
- **Tools:** Wireshark or tshark
- **Verify:** your flag matches the one `python3 run_all.py 05` prints in `results/s05.txt`.

<details><summary>Hint 1</summary>

Which request looks different from the others?
</details>
<details><summary>Hint 2</summary>

Wireshark can save files transferred over HTTP.
</details>

## F06. Names that carry data

- **Objective:** Recover the exfiltrated data from `dns.pcap`.
- **Category / type:** Digital Forensics / DNS exfiltration and covert channels
- **Files / target:** `public/06/`
- **Tools:** tshark
- **Verify:** your flag matches the one `python3 run_all.py 06` prints in `results/s06.txt`.

<details><summary>Hint 1</summary>

Which domain is queried by only one host, with strange names?
</details>
<details><summary>Hint 2</summary>

The labels have a counter and hex digits.
</details>

## F07. Weak password

- **Objective:** Open `backup.zip`.
- **Category / type:** Digital Forensics / Password-protected archives
- **Files / target:** `public/07/`
- **Tools:** john/fcrackzip or Python zipfile
- **Verify:** your flag matches the one `python3 run_all.py 07` prints in `results/s07.txt`.

<details><summary>Hint 1</summary>

A wordlist is provided.
</details>
<details><summary>Hint 2</summary>

Try each word; a wrong one fails the check.
</details>

## F08. The browser keeps a diary

- **Objective:** Find what the user saved in a paste.
- **Category / type:** Digital Forensics / Browser artifacts (SQLite history)
- **Files / target:** `public/08/`
- **Tools:** sqlite3
- **Verify:** your flag matches the one `python3 run_all.py 08` prints in `results/s08.txt`.

<details><summary>Hint 1</summary>

Which table holds visited URLs?
</details>
<details><summary>Hint 2</summary>

One URL carries encoded data.
</details>

## F09. The logs saw the attacker

- **Objective:** Find what the attacker ran after getting in.
- **Category / type:** Digital Forensics / Log analysis (authentication logs)
- **Files / target:** `public/09/`
- **Tools:** grep, awk, base64
- **Verify:** your flag matches the one `python3 run_all.py 09` prints in `results/s09.txt`.

<details><summary>Hint 1</summary>

Count failed logins per IP.
</details>
<details><summary>Hint 2</summary>

What did the compromised account do with sudo?
</details>

## F10. Git never forgets

- **Objective:** Find the database password that was removed.
- **Category / type:** Digital Forensics / Git history forensics
- **Files / target:** `public/10/`
- **Tools:** git
- **Verify:** your flag matches the one `python3 run_all.py 10` prints in `results/s10.txt`.

<details><summary>Hint 1</summary>

The current file isn't the only version.
</details>
<details><summary>Hint 2</summary>

Show every change on every branch.
</details>
