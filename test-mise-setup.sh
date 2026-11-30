#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMP="$(mktemp -d)"
trap 'rm -rf "$TEMP"' EXIT
mkdir -p "$TEMP/.mise/tasks"
cp "$ROOT/.mise/tasks/setup" "$TEMP/.mise/tasks/setup"
source "$TEMP/.mise/tasks/setup"

uname() { printf '%s\n' "$os"; }
grep() { "$ubuntu"; }
command() {
    if [[ "$*" == '-v omarchy' ]]; then
        "$omarchy"
    else builtin command "$@"; fi
}

os=Darwin ubuntu=false omarchy=false
[[ "$(select_groups)" == '"home", "darwin"' ]]
os=Linux omarchy=true
[[ "$(select_groups)" == '"home", "arch"' ]]
omarchy=false ubuntu=true
[[ "$(select_groups)" == '"home"' ]]
ubuntu=false
if select_groups 2>/dev/null; then
    echo 'Accepted unsupported Linux' >&2
    exit 1
fi
os=FreeBSD
if select_groups 2>/dev/null; then
    echo 'Accepted unsupported OS' >&2
    exit 1
fi

# Unsupported machines must not leave a partial config.
if main >/dev/null 2>&1; then exit 1; fi
[[ ! -e "$TEMP/mise.local.toml" ]]
os=Linux omarchy=true
main >/dev/null
[[ "$(<"$TEMP/mise.local.toml")" == $'[bootstrap]\ndotfile_groups = ["home", "arch"]' ]]
printf '# custom local config\n' >>"$TEMP/mise.local.toml"
cp "$TEMP/mise.local.toml" "$TEMP/expected"
os=Darwin
main >/dev/null
cmp "$TEMP/expected" "$TEMP/mise.local.toml"
rm "$TEMP/mise.local.toml"
ln -s missing "$TEMP/mise.local.toml"
main >/dev/null
[[ -L "$TEMP/mise.local.toml" && ! -e "$TEMP/mise.local.toml" ]]
echo 'mise setup checks passed'
