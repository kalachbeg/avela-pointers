#!/bin/bash
# Avela Pointers: puts the mouse pointers into your own icon folder. Run it again to update.
#   ./install.sh                     all twelve sets
#   ./install.sh bee rocket          only these
#   ./install.sh bee --set bee 48    and use one at once, in KDE Plasma or GNOME; the size may be left out
#   ./install.sh --list              the names of the sets
set -uo pipefail
. "$(dirname "$(readlink -f "$0")")/common.sh"

want=() use='' size=''
while [ $# -gt 0 ]; do case $1 in
  --list) say "${SETS[@]}"; exit ;;
  --set) [ $# -gt 1 ] || stop "--set needs the name of a set."; use=$(known "$2") || exit 1; shift
    if [[ ${2:-} =~ ^[0-9]+$ ]]; then size=$2; shift; [[ " ${SIZES[*]} " = *" $size "* ]] || stop "Sizes: ${SIZES[*]}"; fi ;;
  -*) sed -n '2,6p' "$0" | cut -c3-; [ "$1" = --help ] || [ "$1" = -h ]; exit ;;
  *) s=$(known "$1") || exit 1; want+=("$s") ;;
esac; shift; done
[ ${#want[@]} -gt 0 ] || want=("${SETS[@]}")
[ -z "$use" ] || [[ " ${want[*]} " = *" $use "* ]] || want+=("$use")
command -v tar >/dev/null && command -v xz >/dev/null || stop "Unpacking needs tar and xz. The package is called xz or xz-utils."

say "Mouse pointers go to $icons"; bad=0
for s in "${want[@]}"; do
  t=$(theme "$s"); a=$here/themes/$t.tar.xz
  if [ "$s" = leaf ] && mine "$icons/$t" && [ "$(tint "$icons/$t")" != "$(tar -xJOf "$a" "$t/drawn" | cut -d' ' -f2)" ]; then
    say "  $t: kept, its leaf has your own colour. To draw it anew: ./colour.sh '$(tint "$icons/$t")'"; continue
  fi
  if put "$t" "$a"; then say "  $t"; else bad=1; [ "$s" != "$use" ] || use=; fi
done

if [ -n "$use" ]; then
  t=$(theme "$use")
  case ${XDG_CURRENT_DESKTOP:-} in
    *KDE*) # the size of KDE's own command is not kept, so it is written down first
      [ -z "$size" ] || { k=$(command -v kwriteconfig6 || command -v kwriteconfig5) && "$k" --notify --file kcminputrc --group Mouse --key cursorSize "$size"; } || bad=1
      plasma-apply-cursortheme "$t" || bad=1
      [ -z "$size" ] || dbus-send --session --type=signal /KGlobalSettings org.kde.KGlobalSettings.notifyChange int32:5 int32:0 || true ;;      # 5: the pointer
    *GNOME*) gsettings set org.gnome.desktop.interface cursor-theme "$t" && { [ -z "$size" ] || gsettings set org.gnome.desktop.interface cursor-size "$size"; } || bad=1 ;;
    *) say "This desktop has no command for it that I know. See below."; bad=1 ;;
  esac
fi
t=$(theme "${use:-${want[0]}}")
cat <<END

Choose one
  KDE Plasma      System Settings > Colors & Themes > Pointers
  GNOME           gsettings set org.gnome.desktop.interface cursor-theme $t
  Hyprland        env = XCURSOR_THEME,$t  and  env = XCURSOR_SIZE,32
  Sway            seat * xcursor_theme $t 32
  others          export XCURSOR_THEME=$t XCURSOR_SIZE=32, before the desktop starts
Programs that are already open may keep the old pointer until you start them again.
The links in ~/.icons are for the settings of KDE and for old programs, which look nowhere else.
END
exit $bad
