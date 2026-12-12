#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEST_HOME="$(mktemp -d)"
trap 'rm -rf "$TEST_HOME"' EXIT

run_dot() { DOT_HOME="$TEST_HOME" "$ROOT/install" "$@"; }
for command in init update link unlink packages doctor help; do
    run_dot "$command" --help >/dev/null
done
run_dot packages update --help >/dev/null
run_dot packages list >/dev/null
(
    set -- packages list
    source "$ROOT/install" >/dev/null
    PLATFORM=arch
    DRY_RUN=true
    command() {
        if [[ "$*" == '-v omarchy' ]]; then
            "$has_omarchy"
        else
            builtin command "$@"
        fi
    }
    has_omarchy=true
    [[ "$(package_update)" == '+ omarchy update ' ]]
    has_omarchy=false
    [[ "$(package_update)" == '+ sudo pacman --noconfirm -Syu ' ]]
)
assert_link() {
    [[ -L "$TEST_HOME/$1" ]] || {
        echo "expected link: $1" >&2
        exit 1
    }
    [[ "$(readlink "$TEST_HOME/$1")" == "$ROOT/$2" ]] || {
        echo "wrong target: $1" >&2
        exit 1
    }
}

run_dot link
assert_link .zshrc home/.zshrc
assert_link .config/nvim/init.lua home/.config/nvim/init.lua
assert_link .config/lazygit/config.yml home/.config/lazygit/config.yml
if [[ "$(uname -s)" == Darwin ]]; then
    assert_link 'Library/Application Support/lazygit/config.yml' 'home-darwin/Library/Application Support/lazygit/config.yml'
    cmp "$TEST_HOME/Library/Application Support/lazygit/config.yml" "$ROOT/home/.config/lazygit/config.yml"
fi
run_dot link

rm "$TEST_HOME/.zshrc"
ln -s "$ROOT/home/.bashrc" "$TEST_HOME/.zshrc"
run_dot link
assert_link .zshrc home/.zshrc

rm "$TEST_HOME/.zshrc"
printf 'unmanaged\n' >"$TEST_HOME/.zshrc"
if run_dot link >/dev/null 2>&1; then
    echo "refused overwrite test failed" >&2
    exit 1
fi
rm "$TEST_HOME/.zshrc"

run_dot unlink
[[ ! -e "$TEST_HOME/.zshrc" ]] || {
    echo "unlink failed" >&2
    exit 1
}

run_dot --dry-run link >/dev/null
echo "dot tests passed"
