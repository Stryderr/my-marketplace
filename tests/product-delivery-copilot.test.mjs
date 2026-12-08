import assert from 'node:assert/strict';
import { existsSync, mkdtempSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import test from 'node:test';

const guard = path.resolve('sources/product-delivery/copilot-guard.mjs');

function makeProject() {
  const project = mkdtempSync(path.join(tmpdir(), 'product-delivery-copilot-'));
  mkdirSync(path.join(project, '.agents'));
  mkdirSync(path.join(project, '.agents/skills'));
  writeFileSync(path.join(project, '.agents/frontend.md'), [
    'Component paths: src/components/** (web components)',
    '',
    '## Approved components',
    '| Path | Reason |',
    '| --- | --- |',
    '| src/components/Existing.tsx | Existing approval |',
    '',
    '## Notes',
  ].join('\n'));
  return project;
}

function runGuard(project, toolName, toolInput) {
  const result = spawnSync(process.execPath, [guard], {
    cwd: project,
    encoding: 'utf8',
    input: JSON.stringify({
      hook_event_name: 'PreToolUse',
      cwd: project,
      tool_name: toolName,
      tool_input: toolInput,
    }),
  });
  assert.equal(result.status, 0, result.stderr);
  return JSON.parse(result.stdout);
}

test('denies creating a new unapproved UI component', () => {
  const project = makeProject();
  try {
    const result = runGuard(project, 'create', { path: 'src/components/New.tsx' });
    assert.equal(result.permissionDecision, 'deny');
    assert.match(result.permissionDecisionReason, /Only the human can approve/);
  } finally {
    rmSync(project, { recursive: true, force: true });
  }
});

test('allows an approved component and files outside component paths', () => {
  const project = makeProject();
  try {
    assert.deepEqual(runGuard(project, 'create', { path: 'src/components/Existing.tsx' }), {});
    assert.deepEqual(runGuard(project, 'create', { path: 'src/utils/helper.ts' }), {});
  } finally {
    rmSync(project, { recursive: true, force: true });
  }
});

test('denies commits from the protected branch', () => {
  const project = makeProject();
  try {
    const initialized = spawnSync('git', ['init', '-b', 'main'], { cwd: project, encoding: 'utf8' });
    assert.equal(initialized.status, 0, initialized.stderr);
    const result = runGuard(project, 'bash', { command: 'git commit -m "not allowed"' });
    assert.equal(result.permissionDecision, 'deny');
    assert.match(result.permissionDecisionReason, /Don't commit on main/);
  } finally {
    rmSync(project, { recursive: true, force: true });
  }
});

test('allows commits from a feature branch', () => {
  const project = makeProject();
  try {
    const initialized = spawnSync('git', ['init', '-b', 'feature/test'], { cwd: project, encoding: 'utf8' });
    assert.equal(initialized.status, 0, initialized.stderr);
    assert.deepEqual(runGuard(project, 'bash', { command: 'git commit -m "allowed"' }), {});
  } finally {
    rmSync(project, { recursive: true, force: true });
  }
});

test('denies force-pushes on any branch', () => {
  const project = makeProject();
  try {
    const initialized = spawnSync('git', ['init', '-b', 'feature/test'], { cwd: project, encoding: 'utf8' });
    assert.equal(initialized.status, 0, initialized.stderr);
    const result = runGuard(project, 'bash', { command: 'git push --force origin feature/test' });
    assert.equal(result.permissionDecision, 'deny');
    assert.match(result.permissionDecisionReason, /Never force-push/);
  } finally {
    rmSync(project, { recursive: true, force: true });
  }
});

test('allows a feature-branch switch followed by a commit', () => {
  const project = makeProject();
  try {
    const initialized = spawnSync('git', ['init', '-b', 'main'], { cwd: project, encoding: 'utf8' });
    assert.equal(initialized.status, 0, initialized.stderr);
    assert.deepEqual(runGuard(project, 'bash', {
      command: 'git switch -c feature/test && git commit -m "allowed"',
    }), {});
  } finally {
    rmSync(project, { recursive: true, force: true });
  }
});

test('has one generated Copilot agent for every Claude agent with scoped hooks', () => {
  const sourceDir = path.resolve('plugins/product-delivery-claude/agents');
  const targetDir = path.resolve('plugins/product-delivery-copilot/com.github.copilot/agents');
  const sourceFiles = readdirSync(sourceDir).filter((file) => file.endsWith('.agent.md')).sort();
  const targetFiles = readdirSync(targetDir).filter((file) => file.endsWith('.agent.md')).sort();
  assert.deepEqual(targetFiles, sourceFiles);
  for (const filename of sourceFiles) {
    const copilotAgent = readFileSync(path.join(targetDir, filename), 'utf8');
    const header = copilotAgent.match(/^---\r?\n([\s\S]*?)\r?\n---/);
    assert.ok(header, `${filename} has valid YAML frontmatter delimiters`);
    assert.match(header[1], /^hooks:\s*$/m, `${filename} scopes hard-rule hooks to its agent`);
    assert.match(header[1], /copilot-guard\.mjs/);
    assert.doesNotMatch(copilotAgent, /\/squad:/, `${filename} does not use the retired skill prefix`);
    assert.doesNotMatch(copilotAgent, /claude --agent/, `${filename} uses Copilot agent IDs`);
  }
});

test('leaves the standard .agents/skills subtree untouched', () => {
  const project = makeProject();
  try {
    assert.deepEqual(runGuard(project, 'create', { path: 'src/utils/helper.ts' }), {});
    assert.equal(existsSync(path.join(project, '.agents/skills')), true);
  } finally {
    rmSync(project, { recursive: true, force: true });
  }
});