#!/usr/bin/env bash
# Make a Sprite's web address public (anyone with the link can open it),
# or private again. Fly.io's dashboard has no switch for this, so this script
# calls the Sprites API once.
#
#   bash sprite/make-public.sh rotr-demo           # make it public
#   bash sprite/make-public.sh rotr-demo private   # back to org members only
#
# It asks for a Sprites token (fly.io/dashboard -> Sprites -> Tokens).
# The token is hidden while you paste it and is never saved. Delete the token
# on the Tokens page afterwards.
set -euo pipefail

NAME="${1:?Which Sprite? e.g. bash sprite/make-public.sh rotr-demo}"
MODE="${2:-public}"
case "$MODE" in
  public)  AUTH=public ;;
  private) AUTH=sprite ;;
  *) echo "Second word must be 'public' or 'private'."; exit 1 ;;
esac

printf "Paste your Sprites token, then press Return (it stays hidden): "
read -rs TOKEN
echo
[ -n "$TOKEN" ] || { echo "No token pasted. Nothing changed."; exit 1; }

CODE=$(curl -s -o /tmp/sprite-url-result.$$ -w '%{http_code}' -X PUT \
  "https://api.sprites.dev/v1/sprites/$NAME" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"url_settings\":{\"auth\":\"$AUTH\"}}")
unset TOKEN

if [ "$CODE" = "200" ]; then
  echo "Done: $NAME is now $MODE."
else
  echo "That didn't work (code $CODE). Fly.io said:"
  cat /tmp/sprite-url-result.$$; echo
fi
rm -f /tmp/sprite-url-result.$$
