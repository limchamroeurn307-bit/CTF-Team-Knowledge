# OSINT tools

Everyone's category. Type guides: [`../challenge-types/`](../challenge-types/). Tested team scripts: [`../scripts/`](../scripts/README.md).

> Scope and ethics: research only what the challenge is about, don't contact or interact with real people, don't log in to anyone's accounts. Log every source with `evidence_logger.py` as you go: OSINT answers must be verifiable.

## First 10 minutes
| Min | Action |
|---|---|
| 0–2 | Write down exactly what is asked and the answer format (city? coordinates? full name? date?) |
| 2–4 | Inventory the starting points: image, handle, name, domain, email, date |
| 4–6 | Cheap wins first: EXIF (`exif_gps.py`), quoted search of handles/names, `dig TXT`, crt.sh, Wayback |
| 6–10 | Pick the type guide; start `evidence_logger.py`; verify every candidate answer with a second independent source |

## Starting point → type
| You have | Go to |
|---|---|
| Original photo file | [Photo geolocation (EXIF)](../challenge-types/image-geolocation-exif/README.md) |
| Photo without metadata | [Visual geolocation](../challenge-types/visual-geolocation/README.md) |
| Handle or full name | [Username enumeration](../challenge-types/username-enumeration/README.md) |
| GitHub/GitLab user or repository | [Code repository OSINT](../challenge-types/code-repository-osint/README.md) |
| Domain name | [Domain, DNS, WHOIS](../challenge-types/domain-dns-whois/README.md) → [Certificate transparency](../challenge-types/certificate-transparency/README.md) |
| Deleted or changed page | [Web archives](../challenge-types/web-archives/README.md) |
| Email address / Gravatar hash | [Email OSINT](../challenge-types/email-osint/README.md) |
| Social media account or export | [Social media investigation](../challenge-types/social-media-investigation/README.md) |
| IP addresses | [IP and ASN lookups](../challenge-types/ip-asn-lookups/README.md) |
| A company name or domain | [Organisation recon](../challenge-types/organisation-recon/README.md) → [Search operators](../challenge-types/search-operators/README.md) |
| Documents published by the target | [Public documents](../challenge-types/public-documents/README.md) (single files: forensics [metadata analysis](../../digital-forensics/challenge-types/metadata-analysis/README.md)) |
| 'When was it taken?' (shadows) | [Chronolocation](../challenge-types/chronolocation/README.md) |
| 'Is this image real / who took it?' | [Source verification](../challenge-types/source-verification/README.md) |

## Tool notes
| Tool | Use it for | Install / access | Pitfalls |
|---|---|---|---|
| exiftool | Metadata of images/documents | `apt install libimage-exiftool-perl` | Platforms strip EXIF from uploads |
| Google Lens, Bing Visual, Yandex Images, TinEye | Reverse image search | web | Crop to distinctive parts; try all engines |
| Google Maps / Street View / Earth Pro | Confirm places | web / desktop | Street View dates vary; check history |
| Overpass Turbo | Find map features by combination | overpass-turbo.eu | Query small areas first |
| SunCalc | Sun position ↔ time and place | suncalc.org | Needs an approximate date |
| sherlock / maigret / WhatsMyName | Username across sites | `pip install maigret` | False positives: confirm each account |
| dig / whois / RDAP | DNS and registration | `apt install dnsutils whois` | WHOIS privacy hides most owners now |
| crt.sh / Censys | Certificate transparency | web | Wildcards hide names |
| Wayback Machine / archive.today / waybackurls | Old versions of pages | web / `go install` | Check http/https and www variants |
| Search operators | Precise searching | `site:` `inurl:` `filetype:` `"exact"` `before:`/`after:` | Engines differ; repeat on several |
| holehe / epieos / hunter.io | Email registrations and company formats | `pip install holehe` / web | Passive only; never trigger password resets |
| Team Cymru whois / bgp.he.net / ipinfo | IP → ASN → organisation | `whois -h whois.cymru.com " -v IP"` | Geolocation databases disagree |
| metagoofil / FOCA | Download a domain's documents and pull metadata | `metagoofil -d example.com -t pdf` | Respect robots/scope; log sources |
