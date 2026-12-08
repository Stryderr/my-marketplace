#!/usr/bin/env node
import { existsSync, readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import path from 'node:path';

let event;
try {
  event = JSON.parse(readFileSync(0, 'utf8'));
} catch {
  process.stdout.write('{}');
  process.exit(0);
}

const toolName = String(event.tool_name ?? event.toolName ?? '').toLowerCase();
const toolInput = event.tool_input ?? event.toolArgs ?? {};
const cwd = event.cwd || process.cwd();
const project = path.resolve(cwd);

function deny(reason) {
  process.stdout.write(JSON.stringify({
    permissionDecision: 'deny',
    permissionDecisionReason: reason,
  }));
  process.exit(0);
}

function toPosix(value) {
  return value.split(path.sep).join('/').replace(/^\.\//, '');
}

function globRegex(glob) {
  let pattern = '';
  for (let index = 0; index < glob.length; index += 1) {
    const character = glob[index];
    if (character === '*' && glob[index + 1] === '*') {
      pattern += '.*';
      index += 1;
    } else if (character === '*') {
      pattern += '[^/]*';
    } else if (character === '?') {
      pattern += '[^/]';
    } else {
      pattern += character.replace(/[|\\{}()[\]^$+?.]/g, '\\$&');
    }
  }
  return new RegExp(`^${pattern}$`);
}

function checkNewComponent() {
  if (!['create', 'edit', 'write'].includes(toolName)) return;
  const file = [toolInput.file_path, toolInput.filePath, toolInput.path]
    .find((value) => typeof value === 'string' && value.length > 0);
  if (!file) return;

  const absolutePath = path.isAbsolute(file) ? path.resolve(file) : path.resolve(cwd, file);
  if (existsSync(absolutePath) || !existsSync(path.join(project, '.agents'))) return;
  const relativePath = toPosix(path.relative(project, absolutePath));

  for (const specName of ['frontend.md', 'mobile.md']) {
    const specPath = path.join(project, '.agents', specName);
    if (!existsSync(specPath)) continue;
    const contents = readFileSync(specPath, 'utf8');
    const componentLine = contents.match(/^Component paths:\s*(.*)$/im)?.[1];
    if (!componentLine) continue;
    const pathList = componentLine.replace(/\s*\([^)]*\)\s*$/, '').trim();
    const patterns = pathList.split(/[\s,]+/).filter(Boolean);
    if (!patterns.some((pattern) => globRegex(toPosix(pattern)).test(relativePath))) continue;

    const approvedHeading = contents.match(/^## Approved components\s*$/im);
    const approvedRemainder = approvedHeading
      ? contents.slice(approvedHeading.index + approvedHeading[0].length)
      : '';
    const nextHeading = approvedRemainder.search(/^## /m);
    const approvedSection = nextHeading === -1
      ? approvedRemainder
      : approvedRemainder.slice(0, nextHeading);
    if (approvedSection.split(/\r?\n/).some((line) => line.includes(relativePath))) continue;
    deny(`Product Delivery rule: ${relativePath} would be a new UI component, and it isn't listed under Approved components in .agents/${specName}. Only the human can approve a new component. Send Mira the request marked NEEDS HUMAN DECISION: new component.`);
  }
}

function checkGitCommand() {
  if (!['bash', 'powershell', 'execute'].includes(toolName)) return;
  const command = [toolInput.command, toolInput.script, toolInput.code]
    .find((value) => typeof value === 'string' && value.length > 0);
  if (!command || !/(?:git|gh)/i.test(command)) return;
  if (!existsSync(path.join(project, '.agents'))) return;

  let branch = '';
  try {
    branch = execFileSync('git', ['-C', cwd, 'branch', '--show-current'], { encoding: 'utf8' }).trim();
  } catch {
    return;
  }

  const protectedBranch = /^(main|master)$/i;
  const commands = command.split(/&&|\|\||[;|\n]/);
  for (const part of commands) {
    if (/(^|\s)gh\s+pr\s+merge\b/i.test(part)) {
      deny('Product Delivery rule: Only the human merges pull requests.');
    }

    const gitCommand = part.match(/(?:^|\s)git(?:\s+-C\s+\S+)?\s+(commit|push|merge|checkout|switch)\b/i)?.[1]?.toLowerCase();
    if (!gitCommand) continue;
    if (gitCommand === 'checkout' || gitCommand === 'switch') {
      const target = part.match(/(?:checkout|switch)\s+(?:(?:-b|--branch|-c|--create)\s+)?([^\s]+)/i)?.[1];
      if (target && !target.startsWith('-')) branch = target;
      continue;
    }
    if (gitCommand === 'commit' && protectedBranch.test(branch)) {
      deny(`Product Delivery rule: Don't commit on ${branch}. Commit on the branch Mira named; Mira opens the pull request once Vera passes, and the human merges.`);
    }
    if (gitCommand === 'merge' && protectedBranch.test(branch)) {
      deny(`Product Delivery rule: Don't merge into ${branch}. Commit on the branch Mira named; Mira opens the pull request once Vera passes, and the human merges.`);
    }
    if (gitCommand === 'push') {
      if (/(?:--force(?:-with-lease)?\b|(?:^|\s)-f(?:\s|$)|(?:^|\s)\+\S+)/i.test(part)) {
        deny('Product Delivery rule: Never force-push.');
      }
      if (/(?:^|[\s:/])(?:refs\/heads\/)?(?:main|master)(?:\s|$)/i.test(part) || protectedBranch.test(branch)) {
        deny('Product Delivery rule: Do not push to main or master. Commit on the branch Mira named; Mira opens the pull request once Vera passes, and the human merges.');
      }
    }
  }
}

checkNewComponent();
checkGitCommand();
process.stdout.write('{}');