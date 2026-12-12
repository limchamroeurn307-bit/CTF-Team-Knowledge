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
