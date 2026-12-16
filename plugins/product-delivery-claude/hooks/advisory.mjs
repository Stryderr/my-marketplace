#!/usr/bin/env node
// Advisory hooks for Product Delivery. They add context for the agent and never
// block anything; the hard rules live in git-guard.sh and component-guard.sh.
//
//   advisory.mjs session-start   SessionStart: point the agent at the project's records
//   advisory.mjs pre-bash        PreToolUse (Bash): commit-message hygiene, pre-push standards check
//
// Does nothing in projects without .agents/, and, for pre-bash, for other plugins' agents.
import { existsSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const LAZY = /^(wip|work in progress|fix(es|ed)?( (stuff|things|it|bug|bugs))?|updates?|changes?|misc|stuff|things|temp|tmp|test(ing)?|asdf|\.+)$/i;
const PAST = /^(added|fixed|updated|changed|removed|deleted|created|implemented|refactored|renamed|moved|cleaned|improved|adjusted|tweaked|corrected|resolved|merged)\b/i;
const GERUND = /^(adding|fixing|updating|changing|removing|deleting|creating|implementing|refactoring|renaming|moving|cleaning|improving)\b/i;
const GIT_COMMIT = /(^|[\s;&|])git(\s+-C\s+\S+)?\s+commit(\s|$)/;
const GIT_PUSH = /(^|[\s;&|])git(\s+-C\s+\S+)?\s+push(\s|$)/;

// Pull the first line of the -m / --message text out of a `git commit` command,
// when the message is on the command line. Returns undefined when it can't be read
// (for example, a message passed through a heredoc or an editor).
export function commitSubject(command) {
  const m = command.match(/(?:\s-m\s*|--message[=\s])\s*(?:"((?:[^"\\]|\\.)*)"|'([^']*)'|(\S+))/);
  if (!m) return undefined;
  const text = m[1] ?? m[2] ?? m[3] ?? '';
  return text.split(/\\n|\n/)[0].trim();
}

export function commitProblems(subject) {
  const problems = [];
  if (!subject) return ['the message is empty'];
  if (LAZY.test(subject)) problems.push(`"${subject}" says nothing about what changed or why`);
  if (subject.length > 72) problems.push(`the subject is ${subject.length} characters; keep it to 72 or fewer`);
  if (PAST.test(subject) || GERUND.test(subject)) problems.push('use the imperative mood ("Add", "Fix"), not "Added" or "Adding"');
  if (/\.$/.test(subject)) problems.push('drop the trailing period from the subject');
  return problems;
}

export function preBashAdvice(command) {
  if (GIT_COMMIT.test(command) && !/--no-edit\b/.test(command)) {
    const subject = commitSubject(command);
    if (subject === undefined) return undefined;
    const problems = commitProblems(subject);
    if (problems.length === 0) return undefined;
    return `Commit hygiene (standards skill, principle 1): ${problems.join('; ')}. Fix the message before committing if you can. This is advice, not a block.`;
  }
  if (GIT_PUSH.test(command)) {
    return 'Before this push, check the outgoing commits against the `standards` skill (one change per commit, tests with new behavior, docs updated, no dead code). This is advice, not a block.';
  }
  return undefined;
}

export function sessionStartAdvice(project) {
  if (!existsSync(path.join(project, '.agents'))) return undefined;
  const lines = ["This project uses Product Delivery. The team's records are in `.agents/`: read `.agents/plan.md` and the end of `.agents/log.md` before starting work."];
  lines.push(existsSync(path.join(project, '.agents/standards.md'))
    ? "Project standards are in `.agents/standards.md`; they add to the `standards` skill's constitution."
    : "No `.agents/standards.md` yet: the `standards` skill's generic constitution applies on its own.");
  const logFile = path.join(project, '.agents/log.md');
  if (existsSync(logFile)) {
    const heads = readFileSync(logFile, 'utf8').split(/\r?\n/).filter((l) => l.startsWith('### ')).slice(-3);
    if (heads.length) lines.push(`Recent log entries: ${heads.map((h) => h.replace(/^###\s*/, '')).join('; ')}.`);
  }
  return lines.join(' ');
}

async function readInput() {
  let raw = '';
  for await (const chunk of process.stdin) raw += chunk;
  try { return JSON.parse(raw || '{}'); } catch { return {}; }
}

function respond(hookEventName, additionalContext) {
  if (!additionalContext) return;
  process.stdout.write(JSON.stringify({ hookSpecificOutput: { hookEventName, additionalContext } }));
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const event = process.argv[2];
  const input = await readInput();
  const project = process.env.CLAUDE_PROJECT_DIR || input.cwd || process.cwd();
  if (event === 'session-start') {
    respond('SessionStart', sessionStartAdvice(project));
  } else if (event === 'pre-bash') {
    const agent = input.agent_type ?? '';
    if (agent.startsWith('product-delivery-claude:') && existsSync(path.join(project, '.agents'))) {
      respond('PreToolUse', preBashAdvice(input.tool_input?.command ?? ''));
    }
  }
}
