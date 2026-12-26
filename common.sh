# what install.sh, uninstall.sh and colour.sh share
SETS=(leaf black white glass bee butterfly ladybird paw avocado rocket snow plane)
SIZES=(24 32 36 48 64 72 96)
MARK=avela-pointers      # a file in each theme with the names of everything that belongs to it
here=$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")
say() { printf '%s\n' "$*"; }
stop() { printf '%s\n' "$*" >&2; exit 1; }
[ "$(id -u)" != 0 ] || stop "Run this as your normal user, not as root."
case ${HOME:-} in /?*) ;; *) stop "HOME is not set." ;; esac
data=${XDG_DATA_HOME:-}; case $data in /?*) ;; *) data=$HOME/.local/share ;; esac
icons=$data/icons
theme() { echo "Avela-${1^}-Cursors"; }
# a short name; the shell calls the one with the leaf avela
known() { local s; [ "$1" != avela ] || set -- leaf; for s in "${SETS[@]}"; do [ "$s" != "$1" ] || { echo "$s"; return; }; done; say "There is no set called '$1'. There are: ${SETS[*]}" >&2; return 1; }
old=$HOME/.icons      # the settings of KDE and old programs look only here, so each theme gets a link in it
there() { [ -e "$1" ] || [ -L "$1" ]; }
mine() { [ ! -L "$1" ] && [ ! -L "$1/cursors" ] && [ -f "$1/$MARK" ]; }      # FOLDER: is it one of these themes
files() { grep -xE '(cursors/)?[A-Za-z0-9_][A-Za-z0-9_-]*(\.theme)?' "$1/$MARK"; }
tint() { cut -d' ' -f2 "$1/drawn" 2>/dev/null; }      # the colour of the leaf

# FOLDER: remove file by file what belongs to it, then the folder if nothing else is in it
take() {
  local list=() n
  mapfile -t list < <(files "$1")
  for n in "${list[@]}"; do rm -f -- "$1/$n"; done
  rmdir -- "$1/cursors" 2>/dev/null; rmdir -- "$1" 2>/dev/null || say "  other files are in it, they stay: $1"
}
# THEME ARCHIVE: unpack it and link it; a folder of the same name that is not from here stays as it is
put() {
  local d=$icons/$1 l=$old/$1 had=() n
  if there "$d"; then
    mine "$d" || { say "  $1: skipped. There is something of this name already, and it is not from here: $d"; return 1; }
    mapfile -t had < <(files "$d")
  fi
  tar -tJf "$2" >/dev/null || { say "  $1: the archive is damaged."; return 1; }
  mkdir -p "$icons" "$old" && tar -xmJf "$2" -C "$icons" || return 1
  for n in "${had[@]}"; do grep -qxF -- "$n" "$d/$MARK" || rm -f -- "$d/$n"; done      # names an older version had
  [ ! "$l" -ef "$d" ] || return 0
  ! mine "$l" || take "$l"      # unpacked there by hand
  if there "$l"; then say "  $1: this stands in the way of its link, so KDE will not show it: $l"
  elif [ "$icons" = "$HOME/.local/share/icons" ]; then ln -s "../.local/share/icons/$1" "$l"
  else ln -s "$d" "$l"; fi
}
