#!/bin/bash
# Avela Pointers: takes away what install.sh has put there, and nothing else.
#   ./uninstall.sh           all sets
#   ./uninstall.sh bee       only this one
# Choose another pointer first if you are using one of these.
set -uo pipefail
. "$(dirname "$(readlink -f "$0")")/common.sh"

want=()
for a in "$@"; do case $a in
  -*) sed -n '2,5p' "$0" | cut -c3-; [ "$a" = --help ] || [ "$a" = -h ]; exit ;;
  *) s=$(known "$a") || exit 1; want+=("$s") ;;
esac; done
[ ${#want[@]} -gt 0 ] || want=("${SETS[@]}")
n=0
for s in "${want[@]}"; do
  t=$(theme "$s"); d=$icons/$t; l=$old/$t
  if [ -L "$l" ] && [ "$l" -ef "$d" ] && mine "$d"; then rm -f -- "$l"; fi
  for f in "$d" "$l"; do
    there "$f" || continue
    if mine "$f"; then take "$f"; say "  $t: removed"; n=$((n + 1)); else say "  not from here, it stays: $f"; fi
  done
done
[ $n -gt 0 ] || say "Nothing to remove in $icons"
