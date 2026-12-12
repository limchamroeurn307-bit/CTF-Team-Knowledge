# OSINT practice exercises

Learner-facing only: **no solutions here.** Exercise O*NN* is solved in the *Worked example* of the matching type guide and in `solves/sNN_*.py`. Open them only after you have solved it or used both hints.

```bash
cd challenges/osint/scripts/lab
python3 run_all.py --serve     # builds public/NN/ (and starts any services)
python3 run_all.py NN          # afterwards: check the reference solution passes
```

The OSINT lab is offline: a geotagged photo with a small gazetteer (standing in for a map) and a git repository. Live-internet techniques have illustrative worked examples in their guides.

| # | Exercise | Type | Level |
|---|---|---|---|
| O01 | [Where was the trip?](#o01-where-was-the-trip) | [Photo geolocation from metadata (EXIF GPS)](../../challenge-types/image-geolocation-exif/README.md) | Beginner |
| O02 | [Who is nightowl?](#o02-who-is-nightowl) | [Code repository OSINT (commit metadata)](../../challenge-types/code-repository-osint/README.md) | Beginner |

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
