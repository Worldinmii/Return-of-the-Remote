#!/usr/bin/env bash
# Download the latest code from GitHub (main branch) into ~/Return-of-the-Remote.
# Uses the Fly.io GitHub connector, so no GitHub password lives on this Sprite.
set -euo pipefail
REPO="${REPO:-Worldinmii/Return-of-the-Remote}"   # set REPO to use your own fork
BRANCH="${1:-main}"
DEST="$HOME/Return-of-the-Remote"
GW=$(curl -s https://api.sprites.dev/v1/gateway/list | python3 -c 'import json,sys; print([c["gateway_base_url"] for c in json.load(sys.stdin)["connections"] if c["provider"]=="github"][0])')
TMP=$(mktemp -d)
curl -sfL "$GW/repos/$REPO/tarball/$BRANCH" -o "$TMP/code.tgz"
mkdir -p "$TMP/x" && tar xzf "$TMP/code.tgz" -C "$TMP/x" --strip-components=1
rm -rf "$DEST" && mv "$TMP/x" "$DEST" && rm -rf "$TMP"
SHA=$(curl -s "$GW/repos/$REPO/commits/$BRANCH" | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["sha"][:7], "-", d["commit"]["message"].splitlines()[0])')
echo "$SHA" > "$DEST/.version"
echo "Updated $DEST to: $SHA"
