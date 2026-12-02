# MCP setup on another machine

MCP servers give agent clients access to browsers, devices, and connected
services. This guide documents the intended setup, not every tool a server
exposes. Discover current tools through the client; discover Executor apps
through Executor's search and describe tools.

## What belongs in Git

- This guide and the [Pi template](../examples/pi-mcp.json): commands, endpoints,
  package versions, flags, and credential variable names.
- The existing [OpenCode config](../home/.config/opencode/opencode.jsonc).
- No credential values, OAuth tokens, session state, or app-generated caches.

Pi's active `~/.pi/agent/mcp.json` stays local and is ignored in this repo.
The template lives outside `home/` so `./install link` neither installs an
example config nor overwrites local server choices. Updating the template does
not automatically update a machine's active config.

## Pi servers

Chrome DevTools, agent-device, and Executor were verified connected on the
source Mac with Pi 1.7.0. The template enables the first two; Executor stays
disabled until its placeholder URL and credentials are configured. This is
not evidence of a Linux or fresh-machine test.

| Server | Default | Prerequisites and authentication | First read-only check |
| --- | --- | --- | --- |
| `chrome-devtools` | Enabled | Node/`npx` and a supported Chrome installation; no service credential. Runs headless with an isolated browser profile. | List browser pages. |
| `agent-device` | Enabled | Node/`npx`; Android SDK/ADB or supported Apple device/simulator tooling for the intended target. No service credential in the config. | List devices; an empty list can mean no target is available. |
| `executor` | Disabled, configure first | Your authorized Executor endpoint and local `EXECUTOR_CLIENT_ID` / `EXECUTOR_CLIENT_SECRET` values. | Search for an available app/tool. |
| `opencode-browse` | Disabled, opt-in | Node/`npx` and the package's browser-session setup. Only enable for an explicitly requested browser-session task; disable afterward. | After setup and permission, inspect available browser sessions without interacting with pages. |
| `cua-driver` | Disabled, opt-in | Install the CLI separately, put it on `PATH`, and grant required OS permissions. | Inspect the accessibility tree without clicking or typing. |

The CLI-backed servers are launched on demand; `npx -y` may download packages
on first connection. `agent-device` is pinned to `0.20.0`; Chrome DevTools and
opencode-browse currently use rolling `@latest` versions. Pin those if upgrades
need to be controlled. The template does not install Chrome, device SDKs, or
cua-driver.

## New-machine setup

### 1. Install the dotfiles and prerequisites

From the repo root:

```sh
./install
node --version
npx --version
pi --version
```

Node and Pi are declared in the existing package/mise configuration. Confirm
that executables are on the same `PATH` used to launch Pi. Install Chrome and
any optional device/desktop tooling separately for the target OS. Remove or
disable servers you do not need rather than installing unused dependencies.

### 2. Create or merge the Pi config

For a machine without an existing config, run from the repo root:

```sh
mkdir -p "$HOME/.pi/agent"
cp -n examples/pi-mcp.json "$HOME/.pi/agent/mcp.json"
```

`cp -n` leaves an existing file untouched. If the destination already exists
(including a dotfiles symlink), review it and manually merge the desired server
entries instead. Do not replace an existing config blindly. A machine that
already links its config into this checkout can keep that arrangement; the
ignored file still needs to be provisioned separately on each new machine.

### 3. Provision credentials locally

For Executor, replace `https://executor.example.invalid/mcp` in your local
config with your authorized endpoint. The template URL is a non-resolving
placeholder. Obtain an authorized Cloudflare Access service-token pair through
the existing secure provisioning process. Make these variables available to
Pi's launch environment using a local secret manager or an untracked local
configuration:

```text
EXECUTOR_CLIENT_ID
EXECUTOR_CLIENT_SECRET
```

Do not paste credential values into this template, shell history, or tracked
files. A terminal export does not necessarily reach a desktop-launched client.
Once the endpoint and credentials are configured, set Executor\'s local entry
to `"enabled": true`. Otherwise leave it disabled.

The personal Executor endpoint and Five Q Agent Gateway are different access
paths. Configuring either does not grant access to the other or authorize use
of its connected services. Follow the relevant skills and scoped-access rules.
Do not bypass a denied gateway request through another integration.

### 4. Verify from the new machine

```sh
pi mcp list
```

Enabled servers should connect. Disabled optional servers should remain disabled.
Then start Pi and perform the read-only checks in the table for the servers you
intend to use. Connection alone does not establish that browser/device targets
or downstream app accounts are usable.

For a running Pi session, use `/reload` after editing config and `/mcp` to
inspect server state, reconnect, or enable/disable an optional server. For an
added OAuth-backed HTTP server, use `/mcp` to sign in on that machine; approve
access yourself rather than copying another machine's token cache.

Keep `mcp-auth.json`, `mcp-oauth/`, and runtime caches local. These Pi paths are
already ignored by the repo. Never include their contents in setup examples
or diagnostic reports.

## Other clients

These entries were found in configuration on the source machine. Their
connections were not tested as part of this inventory.

| Client | Configured servers | Portability notes |
| --- | --- | --- |
| OpenCode | Cloudflare Docs, Context7, Sentry, Chrome DevTools, agent-device, GA4, Five Q Agent Gateway | Config is tracked and linked by dotfiles. It currently nests entries under `mcp.servers`; validate against the installed OpenCode version before treating it as a working setup. GA4 references `{env:GA4_MCP_TOKEN}`. Provision that credential locally; complete any OAuth sign-in per client and machine. |
| Cursor | Context7, Sentry, Teamwork, Chrome DevTools | Local `~/.cursor/mcp.json` is not managed by this repo. Re-add desired servers explicitly and authenticate in Cursor. Its Chrome entry is not the isolated/headless Pi setup. |
| Codex | App-managed `node_repl` | Contains application-specific executable paths and environment. Let the Codex app provision it; do not copy it into shared dotfiles. |

Do not copy JSON blocks unchanged between clients. Pi uses `mcpServers`, a
string `command` plus `args`, and `${NAME}` credential references. OpenCode
uses different configuration fields and `{env:NAME}` references. OAuth state
is client-local, not part of portable configuration.

## Maintenance

When adding or changing a server, update the template and this inventory in
the same change. Record its client, purpose, prerequisites, default state,
authentication variable names, and one read-only verification step. Test it on
the intended machine and record limitations rather than assuming cross-platform
support. Keep development-only and app-managed servers out of the shared setup.
