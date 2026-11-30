// Isolated bootstrap regression: node test-memory-setup.mjs
import assert from 'node:assert/strict';
import { spawnSync, execFileSync } from 'node:child_process';
import { mkdtemp, mkdir, writeFile, readFile, readlink, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';

const root = await mkdtemp(join(tmpdir(), 'memory-setup-'));
try {
  const bin = join(root, 'bin');
  const agent = join(root, 'agent');
  const repo = join(root, 'checkout with spaces');
  const log = join(root, 'calls');
  await mkdir(bin);
  await mkdir(agent);
  const stub = async (name, body) => writeFile(join(bin, name), `#!/usr/bin/env bash\nset -eu\n${body}\n`, { mode: 0o755 });
  await stub('git', 'printf "git\\n" >> "$CALL_LOG"\n[[ "$1" == clone ]]\nmkdir -p "$3/pi"\nprintf "{}" > "$3/pi/package-lock.json"\ntouch "$3/pi/sync.mjs"');
  await stub('npm', '[[ "$1" == --prefix && "$3" == ci && "$4" == --ignore-scripts ]]\nprintf "npm\\n" >> "$CALL_LOG"');
  for (const name of ['pi', 'gitleaks']) await stub(name, 'exit 0');
  const env = { ...process.env, PATH: `${bin}:${process.env.PATH}`, HOME: root,
    MEMORY_REPO_DIR: repo, PI_CODING_AGENT_DIR: agent, CALL_LOG: log };
  const run = () => spawnSync('bash', [resolve('bin/memory-setup')], { env, encoding: 'utf8' });
  let result = run();
  assert.equal(result.status, 1);
  assert.match(result.stderr, /Configure the user-level/);
  const config = { mcpServers: { executor: { url: 'https://example.invalid/mcp' }, other: { command: 'keep-me' } } };
  const configText = JSON.stringify(config);
  await writeFile(join(agent, 'mcp.json'), configText);
  result = run();
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /No login or sync activation/);
  assert.equal(await readlink(join(agent, 'extensions/executor-memory')), `${repo}/pi`);
  assert.equal(await readFile(log, 'utf8'), 'git\nnpm\n');
  result = run();
  assert.equal(result.status, 0, result.stderr);
  assert.equal(await readFile(log, 'utf8'), 'git\nnpm\nnpm\n');
  assert.equal(await readFile(join(agent, 'mcp.json'), 'utf8'), configText);
  await assert.rejects(readFile(join(agent, 'memory-sync/settings.json')), { code: 'ENOENT' });
  const link = join(agent, 'extensions/executor-memory');
  await rm(link);
  await writeFile(link, 'unrelated extension');
  result = run();
  assert.equal(result.status, 1);
  assert.match(result.stderr, /Refusing to replace/);
  assert.equal(await readFile(link, 'utf8'), 'unrelated extension');
  config.mcpServers.executor.disabled = true;
  await writeFile(join(agent, 'mcp.json'), JSON.stringify(config));
  result = run();
  assert.equal(result.status, 1);
  assert.match(result.stderr, /Configure the user-level/);
  const privatePath = 'home/.pi/agent/memory-sync/ledger.json';
  assert.equal(execFileSync('git', ['check-ignore', '--no-index', privatePath], { encoding: 'utf8' }).trim(), privatePath);
  console.log('Memory setup checks passed: configuration, clone, rerun, path spaces, conflict safety, private state.');
} finally {
  await rm(root, { recursive: true, force: true });
}
