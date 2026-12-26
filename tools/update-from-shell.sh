#!/bin/bash
# renews this repository from a checkout of avela-shell, where the pointers are drawn: sources, archives, pictures, then the checks
#   tools/update-from-shell.sh ../avela-shell
# Look at the result with git status and commit it yourself. Needs what colour.sh needs, and Pillow and Adwaita Sans for the pictures.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
shell=${1:-}; [ -f "$shell/icons/drawn_pointers.py" ] || { sed -n '2,4p' "$0" | cut -c3-; exit 1; }
cp -- "$shell/icons/drawn_pointers.py" "$shell/icons/drawn.py" source/
cp -- "$shell"/icons/pointers/*.webp source/pointers/
for f in source/pointers/*.webp; do [ -f "$shell/icons/pointers/${f##*/}" ] || rm -f -- "$f"; done
cp -- "$shell/LICENSE" .
cp -- "$shell/assets/logo.svg" assets/
cp -- "$shell/docs/images/session-system.png" docs/images/avela-shell.png
if [ -n "$(git status --porcelain source)" ] || [ "${2:-}" = --all ]; then
  nice python3 source/pack.py themes
  nice python3 tools/pictures.py
fi
python3 tools/banner.py
python3 tools/check.py
python3 tools/test.py
git status --short
