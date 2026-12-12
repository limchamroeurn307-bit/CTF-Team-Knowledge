# Visual geolocation

> **Category:** OSINT · Geolocation · **Difficulty:** Intermediate → Advanced · **Owner:** all · **Worked example:** illustrative, not executed (see note in that section)
> **Related:** [Photo geolocation from metadata (EXIF GPS)](../image-geolocation-exif/README.md)

## Overview

- **What:** Finding where a photo was taken from what it shows: signs, language, architecture, vegetation, road markings, sun, landmarks.
- **Objective:** Narrow down country → city → exact spot, then confirm with Street View/satellite imagery.
- **Concepts:** Clue inventory, reverse image search, map pivots, verification.
- **Typical difficulty:** Intermediate to Advanced.

## Recognition

- A photo/screenshot with no metadata and a *where* question.
- Requested precision (city, street, coordinates, shop name) tells you how far to go.

## Prerequisites

- Systematic clue list: text/script, phone/area codes, plates, road lines, driving side, poles, vegetation, architecture, shadows.
- Only research what the challenge is about. Don't contact, follow or interact with real people; record sources as you go.

## Tools

| Tool | When / why | Key command |
|---|---|---|
| Google Lens / Bing / Yandex image search | Find the same or similar photos | crop to distinctive parts and search each |
| Google Maps / Street View / Earth | Confirm candidate places | match buildings, angles, skyline |
| Overpass Turbo | Query OpenStreetMap for feature combinations | `node[amenity=fuel](around:500,lat,lon);` |
| SunCalc | Shadow direction/time ↔ location | suncalc.org |

### Scripts and automation

- `challenges/osint/scripts/exif_gps.py photo.jpg` (decimal GPS, time, camera, map links) (always check first)
- `challenges/osint/scripts/evidence_logger.py add URL 'note' --file saved.png` (timestamped evidence log with hashes; `md` exports a table)

## Solving workflow

1. Check metadata first (EXIF).
2. List every clue; rank by how much it narrows the area.
3. Reverse-search the whole image and crops (signs, buildings).
4. Form a candidate area; use maps/Overpass to find matching features.
5. Confirm with Street View from the same viewpoint; log the evidence.

## Worked example (illustrative, not executed)

**Not executed:** this method needs live internet services. Values shown are placeholders (reserved `example.*` names), not real results.

1. Clue list for a hypothetical photo: Khmer script on a shop sign, a tuk-tuk, a temple roof with naga finials, sun high and slightly north.
2. Reverse image search on a crop of the sign → candidate shop name.
3. Search the shop name in Google Maps → three branches; Street View at each.
4. The branch whose pole layout and roofline match the photo is the answer; save the Street View link and a screenshot in the evidence log.

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Jumping to a guess and seeking confirmation only.
- Not cropping (whole-image searches drown in look-alikes).
- Forgetting mirrored images (text reversed).

### Advanced techniques and variations

- Chronolocation (when) from shadows/weather archives.
- Overpass queries combining several features around candidates.

## Quick reference

| Clue / situation | First action |
|---|---|
| No EXIF | Clue list → reverse search crops |
| Candidate area | Street View confirmation |
