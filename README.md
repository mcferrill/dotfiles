# mcferrill's dotfiles

This is a set of config files mostly starting with "." (hence the repo name)
that allow consistent behavior between multiple tools across environments.

## Installing and Updating

Clone the repo (eg. to $HOME/.files or $HOME/dotfiles) and install with:

`./install`

With no command, `./install` performs an idempotent, non-destructive installation.

Use `./install update` to update dotfiles, submodules, packages, and plugins.

Use `./install link`, `./install unlink`, `./install packages`, or `./install doctor` for individual operations. Use `./install help` for command help. Add `--dry-run` to inspect changes without applying them.

Managed home files live under `home/` and mirror paths below `$HOME`. Platform-specific files live under `home-darwin/`, `home-ubuntu/`, or `home-arch/`. The linker walks these trees recursively and refuses to replace unmanaged files.

Packages are declared in `packages.conf` using one entry per line: `scope type package`. Use `all` for shared packages and `darwin`, `ubuntu`, or `arch` for platform-specific entries. Use `auto` for a shared package whose native package type is obvious. Run `./install packages list` to inspect the selected package set.

## Secrets

Some things like SSH keys or private configs shouldn't be used. You can use a secrets manager like bitwarden to store and sync these items.

## Tools Configured

- zsh - completion, history search, syntax highlighting, and autosuggestions
- [starship](https://starship.rs/) - terminal styling
- [Git](https://git-scm.com/) - source code management
- Tmux - terminal multiplexer (splits/tabs, etc)
- tmate - remote terminal sharing with shared tmux configuration
- [herdr](https://herdr.dev/) - a tmux-like multiplexer made for agents
- [Neovim](https://neovim.io/) - Telescope, LSP, completion, formatting, and Treesitter (based on [kickstart.nvim](https://github.com/nvim-lua/kickstart.nvim))
- [mise](https://mise.jdx.dev/) - manages tool versions including Python, Node, Neovim, Starship, uv, PDM, and OpenCode
- [OpenCode](https://opencode.ai/) - TUI, package, and custom plugin configuration
- [pi](https://pi.dev/) - Config, extensions, MCP
- uv and PDM - Python environments and tooling
- lazygit, jq, ripgrep, fzf, git-lfs, and the Silver Searcher - command-line development tools
- [wezterm](https://wezfurlong.org/wezterm/) - cross platform terminal emulator
- macos
  - [karabiner](https://karabiner-elements.pqrs.org/) - keyboard customization (more easily generated with [this](https://github.com/mxstbr/karabiner))
  - [aerospace](https://github.com/nikitabobko/AeroSpace) - window manager (like i3)

## MCP servers

For the server inventory and new-machine setup, see [the MCP guide](docs/mcp.md).
The [portable Pi template](examples/pi-mcp.json) and
[OpenCode template](examples/opencode.jsonc) are opt-in: active configs,
credentials, and OAuth state stay local. Copy or merge the templates as
described in the guide; linking alone does not provision these configs.

## Memory sync

To connect another Linux or macOS machine to the existing Executor Memory
server, follow [the Memory setup guide](docs/memory.md), then run
`./bin/memory-setup`. Setup is opt-in: credentials, sync consent, and machine
state stay local. Run `node test-memory-setup.mjs` to check the bootstrap.

## Herdr app

Shared settings, keybindings, layouts, themes, and mod sources live under
`home/.config/herdr-app/`. Run `./install link` (also included in `init` and
`update`) to activate `main-smart-nav-insights`, its Tokyo Night day/moon
themes, Smart Nav, Annotator tabs/reviews, and the Insights toolbar on Linux
and macOS. The original `main-smart-nav` layout is kept as a fallback.
Prefix, Sessionizer, and the optional Markdown panel are also included.

Mod files are copied, not symlinked: Herdr rejects imports that resolve outside
the mod directory. Edit sources here, then run `./install link` to deploy them.
Existing mod file symlinks are migrated automatically; differing local files
are backed up before replacement. `./install unlink` leaves copied mods intact.

**New machine:** install Herdr App, herdr-core (`hc`), Node.js **22.15+**,
and FiraCode Nerd Font. Annotator additionally needs its compiled helper;
follow [the Herdr portability guide](docs/herdr-app.md) **before linking**.
No mod npm dependencies are needed.

Setup generates a local `mods/insights/runtime.json` using the Node executable
running setup, so the desktop does not need mise on its PATH. Rerun
`./install link` after changing/removing that Node installation.

The app's `shared.json` stays local-only: it mixes preferences with workspace
IDs and runtime state. If Herdr is running, setup activates the layout through
its CLI; otherwise it merges only `layout` and `frame.welcomed`, preserving all
other keys and backing up the file before changes. Invalid shared JSON is left
untouched and reported as an error. `--dry-run` does not modify preferences.
Quota integrations, credentials, usage history, and session state stay local;
see the portability guide for per-machine activation.

The custom smart-nav mod assigns uncolored spaces the least-used color from
`ansi1` through `ansi6` as spaces appear, including remote spaces. Existing
color choices and disconnected spaces' mappings are preserved; unnamed home
(`~`) spaces retain Herdr's default. No workspace names, IDs, groups, or
per-space mappings are distributed.

Run `node test-herdr-config.mjs` to check portable setup, state preservation,
and the active layout's mod dependencies.

## Omarchy idle and lock

Arch-only user plugins in `home-arch/.config/omarchy/plugins/` preserve the
AC + HDMI policy: screensaver after five minutes, secure lock after ten,
then black without powering off the displays. Battery timing and lid-close
sleep behavior stay unchanged. See [restore instructions and compatibility
notes](docs/omarchy-idle.md) before enabling the clones; linking alone does
not activate them.

## Omarchy workspaces

The Arch-only `home-arch/.config/hypr/workspaces.lua` keeps global workspaces
1–5 on HDMI (falling back to the laptop when unplugged) and 6–10 on the laptop.
See [restore and load-order instructions](docs/omarchy-workspaces.md); linking
alone does not activate the policy. Run `lua test-hypr-workspaces.lua` to check it.

## Zoom camera light (Arch)

`home-arch/.local/bin/zoom-litra` controls a USB Logitech Litra Glow without
additional Python packages. It checks every two seconds: a native Zoom process
or the Zoom web-app window must be open, and a camera must be active. It leaves
brightness and color temperature unchanged and turns the light off on shutdown
or detection errors. Unplugged lights are retried automatically.

After `./install link`, enable it with
`systemctl --user enable --now zoom-litra.service`. Disable it with
`systemctl --user disable --now zoom-litra.service`; view logs with
`journalctl --user -u zoom-litra.service`. It needs the graphical session's
Hyprland environment and user write access to the Litra's `/dev/hidraw*` device
(already provided on this machine).

Camera detection uses running PipeWire camera sources or an open physical
V4L2 camera device. A camera used by another app also counts while Zoom is open;
a browser that keeps the device open while muted can produce a false positive.
Run `python3 test-zoom-litra.py` for hardware-free checks, and verify a real
Zoom camera on/off cycle after changing browsers or camera backends.

## Shared agent instructions

Global agent instructions live in `home/.agents/AGENTS.md`, installed as
`~/.agents/AGENTS.md` by `./install link`. The harness entry points
`home/.pi/agent/AGENTS.md` and `home/.config/opencode/AGENTS.md` are relative
symlinks to that shared source, so Pi and OpenCode receive the same guidance
without duplicated files. Edit the shared source to update both harnesses.

The shared policy defines execution/completion checks and scoped Executor Memory
routes. Micah's reviewed working preferences live at
`Agent Memory/wiki/personal/working-guide.md`; workspace indexes live under the
`personal/` and `fiveq/` wiki silos as `workspace-index.md`. These are lightweight
pointers, not a second client database. The Five Q index records client-intelligence
(Rivendell) as a possible successor, not an already completed migration.

For Grok Bot, follow the [manual copy-and-paste setup](docs/grok-bot-instructions.md)
to add the portable Executor/Memory policy to each bot's persistent instructions.

## Pi

Local extensions live in `home/.pi/agent/extensions/`:

- `git-interceptor.ts` prevents interactive Git editor hangs and blocks `--no-verify`
  in Git-related bash calls. This is a convenience guard, not a shell sandbox.
- `/save-md path` saves the latest assistant response on the active branch as
  Markdown, excluding thinking/tool calls and refusing to overwrite existing files.

New shared skills belong in `home/.agents/skills/` (installed to
`~/.agents/skills/`, which Pi discovers automatically). Existing externally managed
collections stay in place; their explicit includes/exclusions use portable `~/`
paths. Missing collections must be installed separately on each machine.

Run `node test-pi.mjs` with Node 24+ to check the extensions and configuration.
After linking new files with `./install link`, run `/reload` in Pi. On both Linux
and macOS, verify `/save-md`, `/skill:herdr`, and `/skill:context7-mcp` are available;
check startup diagnostics and `/skills-toggle` for the intended collection filters.

## Caps Lock shortcuts on Linux

`home/.config/keyd/common` recreates the Karabiner navigation and media
shortcuts: tap Caps Lock for Escape; hold it with A/D for Home/End, W/S for
Page Up/Down, Space for play/pause, Up/Down for volume, and Left/Right for
previous/next track. This is a named layer, not Ctrl+Alt+Shift+Super; unmapped
keys do not send four modifiers.

`default.conf` explicitly matches this MacBook's built-in keyboard, leaving its
modifiers unchanged. `quefrency.conf` matches both Quefrency Rev. 6 typing
interfaces and swaps Alt/Super on both sides (ordinary Alt, not AltGr). The full
IDs from `sudo keyd monitor` exclude trackpads, mice, and consumer controls.
Other keyboards are unchanged; add their IDs deliberately if needed.

On Arch, `./install` installs keyd and activates its configuration. If keyd is
already installed, `./install link` is sufficient. On Linux, the linking step
creates `/etc/keyd` as a symlink to this repo (replacing only an empty directory),
checks the config, enables the service, and restarts keyd. Existing nonempty or
unrelated configurations are left untouched with a warning; review and back them
up before moving them aside and rerunning. macOS and `DOT_HOME` test installs skip
system keyd setup.

Link the whole directory directly to the repo: keyd rejects includes that resolve
outside their config directory, so individual file symlinks will not work here.
The home config links are harmless on macOS; keyd is only used on Linux.

Before activation, back up `~/.config/hypr/input.lua` and remove its old
Quefrency `altwin:swap_alt_win` device overrides; keyd now owns that swap. Leave
other input settings alone. Run `hyprctl reload` and `hyprctl configerrors`.

After edits, run `keyd check` (including checking for warnings), then
`sudo systemctl restart keyd`. Avoid `keyd reload`: keyd 2.6.0 can crash after
reloading freed keyboard state ([upstream #1320](https://github.com/rvaiya/keyd/issues/1320)).
Check `journalctl -u keyd -b` for the expected device matches.
Test Caps alone and all nine shortcuts on both keyboards, check both sides of
the modifier row, and reconnect the Quefrency. Confirm mice/trackpad still work.
Hardware or firmware changes may require updating the interface IDs.

To undo, run `sudo systemctl disable --now keyd`, restore the saved Hyprland
input config, and reload Hyprland. keyd's emergency exit is Backspace+Escape+Enter.

## Per-machine config

On unixy systems you can put system specific configuration in ~/.files/sys.sh and they will also be sourced.

## Currently used on

 - macOS
- Ubuntu
- Arch Linux

The `bin/` directory also includes tmux, Herdr, and Rex sessionizers plus small cleanup and dependency utilities.

Run `rex-sessionizer` to pick a local directory from `~/projects` or your home directory,
or `rex-sessionizer /path/to/project` to open one directly. It reuses Rex sessions by
folder name and selects the connected Rex app. Requires `rex`, `jq`, and `fzf` (for
the picker). Set `REX_CLIENT` to an app label or ID if multiple apps are connected.
Run `python3 test-rex-sessionizer.py` to check it without a running Rex app.
