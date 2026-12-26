#!/bin/bash
# Avela Pointers: draws the set with the leaf in your own colour and installs it.
#   ./colour.sh '#8fbad6'
# Needs python3, rsvg-convert (librsvg) and magick (ImageMagick 7).
set -uo pipefail
. "$(dirname "$(readlink -f "$0")")/common.sh"

c=${1:-}; [[ $c =~ ^#?[0-9A-Fa-f]{6}$ ]] || { sed -n '2,4p' "$0" | cut -c3-; exit 1; }
c=${c#\#}; c="#${c,,}"
for p in python3 rsvg-convert magick; do command -v $p >/dev/null || stop "$p is missing. It needs python3, rsvg-convert (librsvg) and magick (ImageMagick 7)."; done
t=$(theme leaf); tmp=$(mktemp -d) || exit 1
python3 "$here/source/pack.py" "$tmp" leaf "$c" >/dev/null && put "$t" "$tmp/$t.tar.xz" && say "$t has a leaf in $c now. If you are using it, choose it again to see the colour."; r=$?
rm -f -- "$tmp/$t.tar.xz"; rmdir -- "$tmp"
exit $r
