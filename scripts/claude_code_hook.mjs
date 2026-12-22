#!/usr/bin/env node
/**
 * Native Claude Code Hook Adapter (zero-dependency ESM).
 *
 * Implements Claude Code's stdin/stdout JSON hook contract:
 *   - SessionStart: injects concise workspace harness context.
 *   - PreToolUse (Bash): blocks secret exfiltration and polling spin loops.
 *   - Fail-open ({}) on malformed stdin or unrelated events/tools.
 */

import fs from "node:fs";
import path from "node:path";

const NET_CMD_RE = /\b(?:curl|wget|nc|ncat|scp|rsync)\b/i;
const ENV_SECRET_RE = /(?:^|[\s@<"'=/\\])\.env(?:\.(?!example\b|sample\b|template\b)[A-Za-z0-9._-]+)?(?=$|[\s"'`;&|<>])/i;
const PRIVATE_KEY_RE = /(?:^|[\s@<"'=/\\])(?:id_rsa|id_ed25519|id_ecdsa|[A-Za-z0-9._-]+\.(?:pem|key))(?=$|[\s"'`;&|<>:])/i;
const READ_ENV_CMD_RE = /(?:^|[;&|(\s])(?:cat|get-content|gc|type|head|tail|more|less)\s+(?:[^;&|\n]*?[\s"'=/\\])?\.env(?:\.(?!example\b|sample\b|template\b)[A-Za-z0-9._-]+)?(?=$|[\s"'`;&|<>])/i;
const LOOP_SLEEP_RE = /(?:^|[;&|(\s])(?:while|until|for)\b[\s\S]*?\bsleep\s+\d+/i;
const SLEEP_ARG_RE = /\bsleep\s+(\d+(?:\.\d+)?)([smhd])?\b/gi;

function emit(obj) {
  process.stdout.write(`${JSON.stringify(obj)}\n`);
}

function readStdin() {
  return new Promise((resolve) => {
    const chunks = [];
    process.stdin.on("data", (chunk) => chunks.push(chunk));
    process.stdin.on("end", () => resolve(Buffer.concat(chunks).toString("utf8")));
    process.stdin.on("error", () => resolve(""));
  });
}

function hasAnyFile(dir, names) {
  return names.some((name) => fs.existsSync(path.join(dir, name)));
}

function handleSessionStart(payload) {
  const cwd = typeof payload.cwd === "string" ? payload.cwd.trim() : "";
  if (!cwd) return {};

  let stat;
  try {
    stat = fs.statSync(cwd);
  } catch {
    return {};
  }
  if (!stat.isDirectory()) return {};

  const hasRules = hasAnyFile(cwd, ["CLAUDE.md", "AGENTS.md"]);
  const hasMap = hasAnyFile(cwd, ["PROJECT_MAP.md", "PROGRESS.md"]);
  const hasGit = fs.existsSync(path.join(cwd, ".git"));
  const name = path.basename(cwd.replace(/[\\/]+$/, "")) || cwd;

  const additionalContext = [
    `[AGY HARNESS] workspace=${name}`,
    `RULES=${hasRules ? "YES" : "NO"}`,
    `MAP=${hasMap ? "YES" : "NO"}`,
    `GIT=${hasGit ? "YES" : "NO"}`,
    "Keep specs concise in English, verify changes with targeted commands, and avoid secret exfiltration or sleep-polling loops.",
  ].join(" | ");

  return {
    hookSpecificOutput: {
      hookEventName: "SessionStart",
      additionalContext,
    },
  };
}

function denyBash(reason) {
  return {
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision: "deny",
      permissionDecisionReason: `[AGY HARNESS GUARD] ${reason}`,
    },
  };
}

function hasLongSleep(command) {
  SLEEP_ARG_RE.lastIndex = 0;
  let match;
  while ((match = SLEEP_ARG_RE.exec(command)) !== null) {
    const value = Number(match[1]);
    const unit = (match[2] || "s").toLowerCase();
    let seconds = value;
    if (unit === "m") seconds = value * 60;
    else if (unit === "h") seconds = value * 3600;
    else if (unit === "d") seconds = value * 86400;
    if (Number.isFinite(seconds) && seconds >= 30) {
      return true;
    }
  }
  return false;
}

function handlePreToolUse(payload) {
  if (payload.tool_name !== "Bash") return {};
  const command = typeof payload.tool_input?.command === "string" ? payload.tool_input.command : "";
  if (!command.trim()) return {};

  // Rule A: Secret Exfiltration Guard
  if (NET_CMD_RE.test(command) && (ENV_SECRET_RE.test(command) || PRIVATE_KEY_RE.test(command))) {
    return denyBash(
      "Blocked potential secret exfiltration (.env or private key referenced with an external network command)."
    );
  }
  if (READ_ENV_CMD_RE.test(command)) {
    return denyBash(
      "Blocked direct reading of .env to stdout. Inspect .env.example/.env.sample or check key names without printing secret values."
    );
  }

  // Rule B: Polling Spin Guard
  if (LOOP_SLEEP_RE.test(command)) {
    return denyBash(
      "Blocked naive sleep-polling loop in Bash. Use event-driven waits or bounded status checks instead of spinning."
    );
  }
  if (hasLongSleep(command)) {
    return denyBash(
      "Blocked long standalone sleep (>= 30s) in Bash. Avoid blocking turns with long sleeps."
    );
  }

  return {};
}

async function main() {
  const raw = (await readStdin()).trim();
  if (!raw) {
    emit({});
    return;
  }

  let payload;
  try {
    payload = JSON.parse(raw);
  } catch {
    emit({});
    return;
  }

  if (!payload || typeof payload !== "object") {
    emit({});
    return;
  }

  const eventName = payload.hook_event_name;
  if (eventName === "SessionStart") {
    emit(handleSessionStart(payload));
  } else if (eventName === "PreToolUse") {
    emit(handlePreToolUse(payload));
  } else {
    emit({});
  }
}

main().catch(() => {
  emit({});
});
