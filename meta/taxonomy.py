#!/usr/bin/env python3
"""Single source of truth for the challenge-type taxonomy.

Every challenge type the spec requires is listed here once. Other files
(KNOWLEDGE/INDEX.md, the coverage table in PROJECT_STATE.md, the DOCX build)
are generated from this list, so adding a type means editing one place.

Status values:
  complete   - all ten A-J sections written AND the worked demo was executed
               against the local lab and its output captured
  written    - all ten sections written, demo not executed (marked UNTESTED in file)
  planned    - listed only; no chapter file yet

Usage:
  python3 meta/taxonomy.py index      # rewrite KNOWLEDGE/INDEX.md
  python3 meta/taxonomy.py coverage   # print a coverage table (markdown)
  python3 meta/taxonomy.py check      # verify every non-planned type has its file
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATUS_FILE = ROOT / "meta" / "status.json"

CATEGORIES: dict[str, dict] = {
    "Shared-Fundamentals": {
        "title": "Shared Fundamentals",
        "groups": {
            "Core": [
                "Universal CTF solving workflow",
                "Team competition strategy",
                "AI-assisted CTF solving",
                "Linux command line for CTF",
                "Python scripting for CTF",
                "Networking fundamentals",
                "HTTP basics",
                "File identification",
                "Encoding and decoding",
                "Git and GitHub",
                "Team communication and writeups",
            ],
        },
    },
    "Web": {
        "title": "Web Exploitation",
        "groups": {
            "Reconnaissance and application analysis": [
                "Website structure discovery",
                "Directory and file discovery",
                "Source-code inspection",
                "JavaScript analysis",
                "API discovery",
                "HTTP request and response analysis",
                "Cookie and session analysis",
            ],
            "Common vulnerabilities": [
                "SQL injection",
                "Blind SQL injection",
                "Cross-site scripting",
                "Stored XSS",
                "Reflected XSS",
                "DOM-based XSS",
                "Cross-site request forgery",
                "Server-side request forgery",
                "Local file inclusion",
                "Remote file inclusion",
                "Path traversal",
                "File upload vulnerabilities",
                "Command injection",
                "Server-side template injection",
                "XML external entity injection",
                "Insecure deserialization",
                "Authentication bypass",
                "Broken access control",
                "IDOR",
                "JWT vulnerabilities",
                "Session fixation",
                "Password reset weaknesses",
                "Race conditions",
            ],
            "Advanced web challenges": [
                "Prototype pollution",
                "HTTP request smuggling",
                "Cache poisoning",
                "CORS misconfiguration",
                "GraphQL vulnerabilities",
                "WebSocket vulnerabilities",
                "OAuth weaknesses",
                "API authorization flaws",
                "Business logic vulnerabilities",
                "Source code review",
                "Container and deployment misconfiguration",
                "Web cryptography mistakes",
            ],
        },
    },
    "Reverse-Engineering": {
        "title": "Reverse Engineering",
        "groups": {
            "Core challenge types": [
                "Password and key validation",
                "Custom encoding and decoding",
                "XOR-based challenges",
                "Algorithm reversing",
                "Control-flow analysis",
                "Obfuscated binaries",
                "Packed binaries",
                "Anti-debugging",
                "Dynamic analysis",
                "Static analysis",
                "Cryptographic implementation reversing",
                "Malware analysis",
                "Android and mobile reverse engineering",
                "Firmware and embedded reverse engineering",
                "C and C++ reversing",
                "Rust reversing",
                "Go reversing",
                "Java reversing",
                ".NET reversing",
                "Python reversing",
                "JavaScript reversing",
            ],
            "Advanced and specialized types": [
                "Symbolic execution",
                "Constraint solving with Z3",
                "VM-based obfuscation",
                "Bytecode reversing",
                "Anti-VM techniques",
                "Self-modifying code",
                "Protocol reverse engineering",
                "License and DRM checks",
                "Game and save-file analysis",
                "Multi-stage binary challenges",
                "Unpacking and runtime decryption",
                "Hardware and embedded device analysis",
                "WASM reversing",
            ],
        },
    },
    "Digital-Forensics": {
        "title": "Digital Forensics",
        "groups": {
            "Challenge families": [
                "File identification and magic bytes",
                "Metadata analysis",
                "EXIF and image metadata",
                "Steganography",
                "Image manipulation and hidden content",
                "Audio forensics",
                "Video forensics",
                "Document forensics (PDF, DOCX, XLSX)",
                "Archive and compressed file investigation",
                "File carving",
                "Deleted file recovery",
                "Disk image analysis",
                "Memory forensics",
                "PCAP and network traffic analysis",
                "DNS investigation",
                "HTTP and HTTPS traffic analysis",
                "Browser artifacts",
                "Windows event logs",
                "Linux logs",
                "Authentication and system logs",
                "Timeline analysis",
                "Email forensics",
                "Registry analysis",
                "Malware-related forensics",
                "SQLite and database investigation",
                "Cloud and application log investigation",
                "Git and version history investigation",
                "Hidden data in unusual file formats",
            ],
        },
    },
    "Cryptography": {
        "title": "Cryptography",
        "groups": {
            "Classical cryptography": [
                "Caesar cipher", "Vigenere cipher", "Affine cipher",
                "Substitution cipher", "Transposition cipher",
                "Frequency analysis", "Known plaintext attacks",
            ],
            "Encoding and data transformations": [
                "Base64", "Hexadecimal", "Binary", "ASCII and Unicode",
                "Custom encodings", "XOR", "Repeating-key XOR",
                "Bitwise transformations",
            ],
            "Modern cryptography": [
                "AES", "ECB, CBC, CTR, GCM", "DES and 3DES legacy challenges",
                "ChaCha20", "RSA", "Diffie-Hellman",
                "Elliptic curve cryptography", "Hash functions", "HMAC",
                "Digital signatures", "Password hashing", "Padding vulnerabilities",
            ],
            "Mathematical and implementation weaknesses": [
                "Weak RSA parameters", "Shared prime attacks",
                "Small exponent attacks", "Common modulus attacks",
                "Wiener attacks", "Broadcast attacks", "Factoring attacks",
                "Discrete logarithms", "Weak random number generators",
                "PRNG prediction", "LFSR", "Timing and side-channel concepts",
                "Nonce reuse", "Padding oracle", "Hash length extension",
                "Collision attacks", "Chosen plaintext and ciphertext attacks",
            ],
        },
    },
    "PWN": {
        "title": "PWN / Binary Exploitation",
        "groups": {
            "Fundamentals": [
                "ELF and binary structure", "Stack and heap", "Registers",
                "Calling conventions", "Function prologues and epilogues",
                "Memory layout", "Endianness", "Linux process memory",
            ],
            "Vulnerability types": [
                "Stack buffer overflow", "Ret2win", "Ret2libc", "ROP",
                "Format string vulnerabilities", "Integer overflow",
                "Signedness errors", "Out-of-bounds read", "Out-of-bounds write",
                "Use-after-free", "Double free", "Heap overflow",
                "Arbitrary write", "Arbitrary read", "Race conditions (pwn)",
                "TOCTOU", "Stack pivoting", "Off-by-one vulnerabilities",
                "Canary leaks", "Partial overwrites",
                "Seccomp-related challenges", "Shellcode challenges",
            ],
            "Mitigations and advanced techniques": [
                "NX", "PIE", "RELRO", "Stack canaries", "ASLR", "ret2csu",
                "SROP", "ORW", "Heap exploitation techniques",
                "Glibc-specific challenges", "Dynamic linker and GOT/PLT",
                "Kernel exploitation basics",
            ],
        },
    },
    "OSINT": {
        "title": "OSINT",
        "groups": {
            "Investigation types": [
                "Username investigation", "Email investigation",
                "Domain investigation", "DNS records", "IP address investigation",
                "Reverse image search", "Image geolocation",
                "Landmark identification", "Map and satellite analysis",
                "Social media investigation", "Website history and archives",
                "WHOIS", "Certificate transparency", "Search engine operators",
                "Public document investigation", "Metadata extraction",
                "GitHub and code OSINT",
                "Breach-data CTF puzzles (lawful datasets)",
                "Corporate and organizational research",
                "Timeline reconstruction", "Geospatial intelligence",
                "Cross-platform identity correlation",
                "Fact verification and source reliability",
            ],
        },
    },
    "Misc": {
        "title": "Miscellaneous",
        "groups": {
            "Challenge types": [
                "Programming challenges", "Python scripting challenges",
                "Algorithmic puzzles", "Mathematics", "Number theory",
                "Combinatorics", "Probability", "QR codes and barcodes",
                "Unicode tricks", "Brainfuck and esoteric languages",
                "Image and audio puzzles", "Video puzzles", "File-format puzzles",
                "Blockchain and smart contract challenges",
                "Docker and container challenges", "Git history challenges",
                "Network configuration puzzles", "Data transformation",
                "Multi-stage puzzles", "Password-protected archives",
                "Hidden text and unusual encodings", "Steganographic puzzles",
                "Unfamiliar challenge methodology",
            ],
        },
    },
}


def slugify(title: str) -> str:
    """Turn a type title into a filesystem-safe slug."""
    s = title.lower().replace(".net", "dotnet").replace("+", "p")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def iter_types():
    """Yield (category_key, group, number, title, relative_path) for every type."""
    for cat, info in CATEGORIES.items():
        n = 0
        for group, titles in info["groups"].items():
            for title in titles:
                n += 1
                rel = f"KNOWLEDGE/{cat}/{n:02d}-{slugify(title)}.md"
                yield cat, group, n, title, rel


def load_status() -> dict[str, str]:
    if STATUS_FILE.exists():
        return json.loads(STATUS_FILE.read_text())
    return {}


def status_of(rel: str, status: dict[str, str]) -> str:
    if rel in status:
        return status[rel]
    return "written" if (ROOT / rel).exists() else "planned"


def write_index() -> None:
    status = load_status()
    out = ["# Knowledge Base Index", "",
           "Generated by `meta/taxonomy.py index`. Do not edit by hand.", "",
           "Status: **complete** = written and demo executed; **written** = all sections "
           "written, demo not executed; **planned** = not yet written.", ""]
    for cat, info in CATEGORIES.items():
        out += [f"## {info['title']}", ""]
        current = None
        for c, group, n, title, rel in iter_types():
            if c != cat:
                continue
            if group != current:
                out += [f"### {group}", "", "| # | Type | Status |", "|---|---|---|"]
                current = group
            st = status_of(rel, status)
            link = f"[{title}]({rel.replace('KNOWLEDGE/', '')})" if st != "planned" else title
            out.append(f"| {n} | {link} | {st} |")
            # blank line after the last row of a group is added when group changes
        out.append("")
    (ROOT / "KNOWLEDGE" / "INDEX.md").write_text("\n".join(out) + "\n")


def coverage() -> str:
    status = load_status()
    rows = ["| Category | Types | Complete | Written | Planned |", "|---|---|---|---|---|"]
    tot = [0, 0, 0, 0]
    for cat, info in CATEGORIES.items():
        counts = {"complete": 0, "written": 0, "planned": 0}
        total = 0
        for c, *_rest, rel in iter_types():
            if c == cat:
                total += 1
                counts[status_of(rel, status)] += 1
        rows.append(f"| {info['title']} | {total} | {counts['complete']} | "
                    f"{counts['written']} | {counts['planned']} |")
        for i, v in enumerate([total, counts["complete"], counts["written"], counts["planned"]]):
            tot[i] += v
    rows.append(f"| **Total** | {tot[0]} | {tot[1]} | {tot[2]} | {tot[3]} |")
    return "\n".join(rows)


def check() -> int:
    status = load_status()
    bad = 0
    for *_x, rel in iter_types():
        st = status.get(rel)
        if st in ("complete", "written") and not (ROOT / rel).exists():
            print(f"MISSING FILE for status={st}: {rel}")
            bad += 1
    print("check:", "OK" if not bad else f"{bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "coverage"
    if cmd == "index":
        write_index()
        print("wrote KNOWLEDGE/INDEX.md")
    elif cmd == "coverage":
        print(coverage())
    elif cmd == "check":
        sys.exit(check())
    elif cmd == "list":
        for c, g, n, t, rel in iter_types():
            print(rel)
    else:
        sys.exit(__doc__)
