# Memory on another machine

The Executor Memory server already exists. Install a client on Linux or macOS;
no Docker deployment, vault copy, or new server is needed.

## Prerequisites

- Install/link these dotfiles and install Pi with its configured packages.
- Put Node **22.19+**, npm, Git, Gitleaks, and `pi` on PATH.
  On macOS, Gitleaks is available with `brew install gitleaks`; on Arch,
  `sudo pacman -S gitleaks`. Use your normal Node manager for Node.
- Arrange GitHub SSH access to `mcferrill/executor-memory` (a private repository).
- Obtain the Executor Cloudflare Access service credentials through your secret
  manager. Export `EXECUTOR_ACCESS_CLIENT_ID` and
  `EXECUTOR_ACCESS_CLIENT_SECRET` in the environment used to launch Pi.
  Do not put their values in dotfiles, shell history, or a chat prompt.

## Executor connection

`~/.pi/agent/mcp.json` is private and **not tracked** here. Merge this server into
its `mcpServers` object, preserving any existing servers/settings:

```json
{
  "mcpServers": {
    "executor": {
      "url": "https://executor.example.invalid/mcp",
      "headers": {
        "CF-Access-Client-Id": "${EXECUTOR_ACCESS_CLIENT_ID}",
        "CF-Access-Client-Secret": "${EXECUTOR_ACCESS_CLIENT_SECRET}"
      }
    }
  }
}
```

Replace `https://executor.example.invalid/mcp` with your authorized Executor
endpoint before connecting; it is a non-resolving placeholder, not a live service.

If using `PI_CODING_AGENT_DIR`, configure `mcp.json` in that directory instead.
These are environment references, not literal credential values. The background
worker uses user-level MCP configuration, not a project's MCP configuration.

## Install and activate

From this dotfiles checkout:

```bash
./bin/memory-setup
```

The script checks prerequisites and the Executor entry, clones the source into
`~/projects/executor-memory` if absent, runs `npm ci --ignore-scripts` for its
`pi/` package, and links that package into Pi's extensions directory. Existing
checkouts are used as-is, never pulled/reset. Unrelated extension files are
never overwritten. It does not authenticate, start a worker, or upload sessions.
Optional absolute-path overrides: `MEMORY_REPO_DIR` and `PI_CODING_AGENT_DIR`.
Use the same agent-directory environment when subsequently launching Pi.

Fully quit Pi with `/quit` and relaunch it (`pi -r` to resume). `/reload` can
retain cached `.mjs` dependencies. Then run:

```text
/memory-sync login
/memory-sync start
/memory-sync status
```

Complete any browser authorization flow if prompted; never paste tokens into a
conversation. `start` asks for standing consent to backfill local native Pi
sessions and keep syncing. This is **not download-only**. Shared Memory readers
can access archives, retention is indefinite, and automatic masking is not a
guarantee that all secrets/private content are removed.

## Second-machine smoke test

1. Check `/memory-sync status` for enabled/running state and connection or
   capture errors. Initial backfill may take time; normal scans run about
   every 60 seconds.
2. Open Pi in a local checkout whose Git origin matches a project from the
   first machine. This registers the checkout; no identical HOME path is
   required. Use `/memory-sync map` there if multiple worktrees are ambiguous.
3. After sync, use `pi -r` in that checkout and verify a known remote session
   appears. Resume it and confirm new work eventually syncs to the first
   machine. Remote imports are versioned copies, not live-merged conversations.
4. Run `/memory-sync stop` to disable restart when finished testing, if desired.
   Stop does not delete either local or remote archives.

The detached worker survives Pi exiting. After reboot/crash it is restarted
when an enabled Pi extension runs; there is no login service to install.
If status reports an Executor approval request, resolve it explicitly through
Executor, then use `/memory-sync resume`; setup never answers approvals.

## Keep local; do not copy between machines

Do not commit or sync the agent directory's `memory-sync/` state, OAuth/auth
files, session archives, or credentials. In particular, `ledger.json` carries
machine identity and echo-suppression bookkeeping; each machine needs its own.
Do not delete a ledger while its worker is running.

## Updates and checks

Stop sync first, update the source checkout explicitly (review local changes;
use `git pull --ff-only` for a clean branch), rerun `./bin/memory-setup`, fully
restart Pi, then start sync again. The helper uses the remote default branch
on first clone, not a pinned version. The source used when this guide was added
was `fbc8d17953ce54c0302a9667ebad7632fd8c4237`.

Run `node test-memory-setup.mjs` for an isolated bootstrap check with fake
external commands: no network, credentials, or real session uploads.
Linux sync has been exercised locally; actual macOS sync remains a smoke test.
The memory source repo's `docs/PI_BACKGROUND_SYNC.md` documents sync behavior,
privacy, limits, and its full synthetic checks.
