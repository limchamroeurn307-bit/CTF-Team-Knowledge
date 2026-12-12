# Docker image layers

> **Category:** Misc · Containers · **Difficulty:** Beginner · **Owner:** all · **Lab demo:** `solves/s11_docker_layers.py` (verified ✔, see [RESULTS.md](../../scripts/lab/RESULTS.md))
> **Related:** [Multi-stage puzzles](../multi-stage-puzzles/README.md)
> **Practice first:** exercise M11 in [EXERCISES.md](../../scripts/lab/EXERCISES.md) (local lab). The worked example below is its solution.

## Overview

- **What:** A container image is a stack of tar layers plus a config with the build history. Deleting a file in a later layer only hides it (whiteout); the earlier layer still contains it.
- **Objective:** Unpack every layer and look for files and build steps that leaked secrets.
- **Concepts:** `docker save` format (manifest.json, config, layer tars), whiteouts `.wh.`, build history, ENV/ARG leaks.
- **Typical difficulty:** Beginner.

## Recognition

- A `.tar` with `manifest.json` and hash-named folders (or OCI `index.json`, `blobs/sha256/`).
- An image name on a registry ('pushed by mistake').

## Prerequisites

- Each layer is a tar of changed files; a whiteout `.wh.NAME` deletes NAME from the merged view.
- `docker history --no-trunc` shows build commands (ARGs/ENVs can leak there too).

## Tools

| Tool | When / why | Key command |
|---|---|---|
| tar + jq | Unpack and read manifest/config without Docker | `tar -xf image.tar; jq . manifest.json` |
| dive | Browse layers interactively (not run here) | `dive image:tag` |
| docker history / skopeo / crane | History; pull images without a daemon | `crane export img - \| tar -t` |
| trufflehog / gitleaks | Scan unpacked layers for secrets | `trufflehog filesystem dir/` |

### Scripts and automation

- `challenges/shared/scripts/flag_search.py <file>`

## Solving workflow

1. Unpack the image tar; read manifest.json for the layer order.
2. Read the config history (build commands, ENV).
3. List each layer; extract interesting files (`.env`, keys, configs), including those later whiteout-ed.
4. Search everything for secrets (`grep -r`, trufflehog).

**If that fails:**
- Only a registry name → `docker pull` / `skopeo copy docker://img oci:dir` / `crane export`.
- Squashed images → history gone, but check the final filesystem and image labels.

## Worked example (verified in the local lab)

`webapp.tar`: a `docker save` export whose second layer adds `/app/.env` and third layer deletes it.

Challenge files (`public/11/`): `README.txt`, `webapp.tar`

<!-- BEGIN demo-code s11 -->
_File: `challenges/misc/scripts/lab/solves/s11_docker_layers.py`_

```python
"""11 Docker image layers: an image is a stack of tar layers. A file deleted in a later layer (whiteout
`.wh.<name>`) still exists in the earlier layer that added it."""
import io
import json
import tarfile
from common import pub, step, show, done, find_flag

img = tarfile.open(pub("11", "webapp.tar"))
manifest = json.load(img.extractfile("manifest.json"))[0]
config = json.load(img.extractfile(manifest["Config"]))
show("tags", manifest["RepoTags"])
step("Build history (docker history --no-trunc shows the same)")
for h in config["history"]:
    print(f"    {h['created']}  {h['created_by']}")
flag = None
step("Files per layer")
for i, layer in enumerate(manifest["Layers"], 1):
    lt = tarfile.open(fileobj=io.BytesIO(img.extractfile(layer).read()))
    names = [m.name for m in lt.getmembers() if m.isfile()]
    print(f"    layer {i}: {names}")
    for n in names:
        if "/.wh." in n:
            print(f"      whiteout: {n} hides {n.replace('.wh.', '')} in the final image")
        elif n.endswith(".env"):
            content = lt.extractfile(n).read().decode()
            show(f"  layer {i} {n}", content.strip())
            flag = flag or find_flag(content)
done(flag)
```
<!-- END demo-code s11 -->

Output of the verified run:

<!-- BEGIN demo-output s11 -->
```text
$ python3 solves/s11_docker_layers.py
tags: ['lab/webapp:1.0']
[*] Build history (docker history --no-trunc shows the same)
    2026-03-10T09:00:00Z  /bin/sh -c #(nop) COPY dir:app in /app
    2026-03-10T09:01:00Z  /bin/sh -c #(nop) COPY file:.env in /app/.env
    2026-03-10T09:02:00Z  /bin/sh -c rm /app/.env && echo '# webapp' > /app/README.md
    2026-03-10T09:02:01Z  /bin/sh -c #(nop)  CMD ["python3" "/app/server.py"]
[*] Files per layer
    layer 1: ['app/server.py', 'app/requirements.txt']
    layer 2: ['app/.env']
      layer 2 app/.env: DB_PASSWORD=FLAG{deleted_in_a_later_layer_still_ships}
    layer 3: ['app/.wh..env', 'app/README.md']
      whiteout: app/.wh..env hides app/.env in the final image
[+] FLAG: FLAG{deleted_in_a_later_layer_still_ships}
```
<!-- END demo-output s11 -->

**Why it works:** the final container has no `.env`, but layer 2's tar still contains it, and the history even names the step.

### Kali terminal solution

The same lab challenge solved from a Kali Linux terminal with standard tools (verified: the script below is run by `run_all.py` and must print the flag, see `RESULTS.md`).

<!-- BEGIN demo-kali s11 -->
_File: `challenges/misc/scripts/lab/solves/s11_docker_layers.sh` (run from `solves/`)_

```bash
#!/usr/bin/env bash
# 11 Docker image from a Kali terminal: tar + jq, no Docker daemon needed (`docker history`, dive or
# container-diff show the same). Every layer is a tar; whiteout files (.wh.NAME) delete NAME only in later layers.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
N=11; D=/tmp/img$N; rm -rf $D; mkdir -p $D; tar -xf ../public/$N/webapp.tar -C $D; cd $D
jq -r '.[0].RepoTags[], .[0].Layers[]' manifest.json
jq -r '.history[] | "\(.created)  \(.created_by)"' $(jq -r '.[0].Config' manifest.json)
for l in $(jq -r '.[0].Layers[]' manifest.json); do echo "--- $l"; tar -tf $l; done
for l in $(jq -r '.[0].Layers[]' manifest.json); do tar -xOf $l app/.env 2>/dev/null || true; done | tee /tmp/m$N
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/m$N | head -1)"
```
<!-- END demo-kali s11 -->

Output of the verified run:

<!-- BEGIN demo-kali-output s11 -->
```text
$ bash solves/s11_docker_layers.sh
lab/webapp:1.0
21a3bf2524097e3c3755de74dfcb7ff0bcc5352741a08830b6f1493a8940d270/layer.tar
1358b533b9635fce5b710d34e553cfdab0700f5751dbc96e033e6a85de9ef0d8/layer.tar
39778c8fbe1846d1458038130f3e2eccdef945662956032ddf83db7fb8fe2502/layer.tar
2026-03-10T09:00:00Z  /bin/sh -c #(nop) COPY dir:app in /app
2026-03-10T09:01:00Z  /bin/sh -c #(nop) COPY file:.env in /app/.env
2026-03-10T09:02:00Z  /bin/sh -c rm /app/.env && echo '# webapp' > /app/README.md
2026-03-10T09:02:01Z  /bin/sh -c #(nop)  CMD ["python3" "/app/server.py"]
--- 21a3bf2524097e3c3755de74dfcb7ff0bcc5352741a08830b6f1493a8940d270/layer.tar
app/
app/server.py
app/requirements.txt
--- 1358b533b9635fce5b710d34e553cfdab0700f5751dbc96e033e6a85de9ef0d8/layer.tar
app/.env
--- 39778c8fbe1846d1458038130f3e2eccdef945662956032ddf83db7fb8fe2502/layer.tar
app/.wh..env
app/README.md
DB_PASSWORD=FLAG{deleted_in_a_later_layer_still_ships}
[+] FLAG: FLAG{deleted_in_a_later_layer_still_ships}
```
<!-- END demo-kali-output s11 -->

## Troubleshooting and advanced approaches

### Common mistakes and dead ends

- Running the image instead of reading its layers.
- Looking only at the last layer.

### Advanced techniques and variations

- OCI layout (`index.json`, blobs by digest).
- Multi-stage builds: only the final stage ships, so earlier stages' secrets are usually gone (but check build args).

## Quick reference

| Clue / situation | First action |
|---|---|
| Image tar | Unpack all layers + read history |
| `.wh.` files | The deleted file is in an earlier layer |
