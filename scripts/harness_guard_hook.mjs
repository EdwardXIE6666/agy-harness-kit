import fs from "node:fs";
import path from "node:path";

const SESSION_IGNORE_RE = /(?:[/\\]\.gemini[/\\]|[/\\]sidecars(?:[/\\]|$)|AppData[/\\]Local[/\\]Temp|[/\\]brain[/\\])/i;
const PREINV_SIDECAR_RE = /[/\\]sidecars(?:[/\\]|$)/i;
const TAIL_BYTES = 262144;
const MID_TURN_TAIL_BYTES = 65536;
const CONTEXT_LIMIT = 512000;
const HANDOFF_RATIO = 0.8;
const URGENT_RATIO = 0.9;
const RESET_RATIO = 0.6;
const TOK_80PCT = Math.round(CONTEXT_LIMIT * HANDOFF_RATIO);
const TOK_90PCT = Math.round(CONTEXT_LIMIT * URGENT_RATIO);
const TOK_RESET = Math.round(CONTEXT_LIMIT * RESET_RATIO);
const META_TOOLS = new Set(["update_steps", "update_focus"]);
const POLL_WARN = 2;
const SOLO_META_WARN = 2;
const SERIAL_CMD_WARN = 3;
const SERIAL_READ_WARN = 3;
const EFF_BUCKETS = ["eff_poll", "eff_solo_meta", "eff_serial_cmd", "eff_serial_read"];
const POLL_GUARD_REASON = "[HARNESS POLL GUARD] Blocked repeated manage_task(status) polling in the same turn. Do NOT poll background tasks; end your turn (call no more tools) and wait for the automatic completion notification, or set NotificationTimeoutSeconds when launching commands.";

function emit(obj) {
  process.stdout.write(`${JSON.stringify(obj)}\n`);
}

function readStdin() {
  return new Promise((resolve) => {
    const chunks = [];
    process.stdin.on("data", (c) => chunks.push(c));
    process.stdin.on("end", () => resolve(Buffer.concat(chunks).toString("utf8")));
    process.stdin.on("error", () => resolve(""));
  });
}

function hasAnyFile(dir, names) {
  return names.some((n) => fs.existsSync(path.join(dir, n)));
}

function detectGit(dir) {
  if (fs.existsSync(path.join(dir, ".git"))) return true;
  // Avoid treating broad multi-project containers (e.g. a top-level Project folder) as a single git repo.
  if (path.basename(dir).toLowerCase() === "project") return false;
  try {
    const entries = fs.readdirSync(dir, { withFileTypes: true });
    const childRepos = entries.filter(
      (ent) => ent.isDirectory() && !ent.name.startsWith(".") && fs.existsSync(path.join(dir, ent.name, ".git"))
    );
    return childRepos.length === 1 && entries.length <= 30;
  } catch {
    return false;
  }
}

function handleSessionStart(payload) {
  const ws = (Array.isArray(payload.workspacePaths) && payload.workspacePaths[0]) || payload.cwd || "";
  if (!ws || SESSION_IGNORE_RE.test(ws)) return {};
  let stat;
  try {
    stat = fs.statSync(ws);
  } catch {
    return {};
  }
  if (!stat.isDirectory()) return {};

  const hasAgents = hasAnyFile(ws, ["AGENTS.md", "GEMINI.md"]);
  const hasProgress = hasAnyFile(ws, ["PROGRESS.md", "PROJECT_MAP.md"]);
  const hasGit = detectGit(ws);
  const name = path.basename(ws.replace(/[\\/]+$/, "")) || ws;

  const sysMsg = [
    `[PROJECT HARNESS] workspace=${name} | AGENTS=${hasAgents ? "YES" : "NO"} | PROGRESS=${hasProgress ? "YES" : "NO"} | GIT=${hasGit ? "YES" : "NO"}`,
    `Show a 1-line [Phase | Route | Gate] header on non-trivial tasks, honor coding-executor routing${hasGit ? "" : " (offer init_project_harness.py --git if code exceeds delegation threshold)"}, and end deliveries with the 4-line Receipt + 3-bullet coaching.`,
  ].join("\n");

  const userMd = hasAgents
    ? `> **Project Harness Active** (\`${name}\`): \`AGENTS.md\` OK | \`PROGRESS/MAP\` ${hasProgress ? "OK" : "MISSING"} | \`.git\` ${hasGit ? "OK" : "MISSING"}`
    : `> **Bare Workspace Notice** (\`${name}\`): missing \`AGENTS.md\`${hasGit ? "" : " / `.git`"}; run \`python scripts/init_project_harness.py\` to scaffold guardrails.`;

  return {
    injectSteps: [
      {
        systemMessage: {
          systemMessage: sysMsg,
          metadata: { user_markdown: userMd },
        },
      },
    ],
  };
}

function readTailLines(filePath, maxBytes) {
  const st = fs.statSync(filePath);
  if (st.size <= 0) return { size: 0, lines: [] };
  const start = Math.max(0, st.size - maxBytes);
  const len = st.size - start;
  const fd = fs.openSync(filePath, "r");
  try {
    const buf = Buffer.allocUnsafe(len);
    const bytesRead = fs.readSync(fd, buf, 0, len, start);
    const raw = buf.subarray(0, bytesRead).toString("utf8");
    const lines = raw.split(/\r?\n/);
    if (start > 0 && lines.length > 0) lines.shift(); // Drop partial first line/char slice
    return { size: st.size, lines: lines.filter((l) => l.length > 0) };
  } finally {
    fs.closeSync(fd);
  }
}

function isRealHandoffCall(obj) {
  const tcs = Array.isArray(obj.tool_calls) ? obj.tool_calls : [];
  for (const tc of tcs) {
    if (!tc || tc.name !== "run_command") continue;
    const args = tc.args || tc.arguments || {};
    const cmd = typeof args.CommandLine === "string" ? args.CommandLine : "";
    if (/handoff_new_chat\.(?:py|ps1)\b/i.test(cmd) && !/(?:--dry-run|-DryRun)\b/i.test(cmd)) {
      return true;
    }
  }
  return false;
}

function isManageTaskStatusPoll(tc) {
  if (!tc || tc.name !== "manage_task") return false;
  let args = tc.args || tc.arguments || {};
  if (typeof args === "string") {
    try {
      args = JSON.parse(args);
    } catch {
      return false;
    }
  }
  const raw = args && typeof args === "object" ? args.Action : "";
  const action = typeof raw === "string" ? raw.trim().replace(/^"|"$/g, "").toLowerCase() : "";
  return action === "status";
}

function inspectTail(lines) {
  let lastTotalTokens = 0;
  let lastHandoffTokens = -1;
  let pollCount = 0;
  let soloMetaCount = 0;
  let serialRunCmd = 0;
  let maxSerialRunCmd = 0;
  let serialReadFile = 0;
  let maxSerialReadFile = 0;
  for (const ln of lines) {
    if (!ln.includes("PLANNER_RESPONSE") && !ln.includes("USER_INPUT")) continue;
    let obj;
    try {
      obj = JSON.parse(ln);
    } catch {
      continue;
    }
    if (obj && obj.type === "USER_INPUT") {
      serialRunCmd = 0;
      serialReadFile = 0;
      continue;
    }
    if (obj && obj.type === "PLANNER_RESPONSE") {
      const inTok = Number(obj.input_tokens) || 0;
      const cacheTok = Number(obj.cache_read_tokens) || 0;
      const total = inTok + cacheTok;
      if (total > 0) lastTotalTokens = total;
      if (isRealHandoffCall(obj)) {
        lastHandoffTokens = lastTotalTokens;
      }
      const tcs = Array.isArray(obj.tool_calls) ? obj.tool_calls.filter((tc) => tc && typeof tc === "object") : [];
      if (tcs.length === 0) {
        serialRunCmd = 0;
        serialReadFile = 0;
      } else {
        const names = tcs.map((tc) => String(tc.name || ""));
        if (names.every((n) => META_TOOLS.has(n))) {
          soloMetaCount += 1;
        }
        if (tcs.some(isManageTaskStatusPoll)) pollCount += 1;
        const nonMeta = names.filter((n) => !META_TOOLS.has(n));
        if (nonMeta.length === 1 && nonMeta[0] === "run_command") {
          serialRunCmd += 1;
          serialReadFile = 0;
          if (serialRunCmd > maxSerialRunCmd) maxSerialRunCmd = serialRunCmd;
        } else if (nonMeta.length === 1 && nonMeta[0] === "read_file") {
          serialReadFile += 1;
          serialRunCmd = 0;
          if (serialReadFile > maxSerialReadFile) maxSerialReadFile = serialReadFile;
        } else {
          serialRunCmd = 0;
          serialReadFile = 0;
        }
      }
    }
  }
  const handedOffRecently = lastHandoffTokens >= 0 && lastTotalTokens - lastHandoffTokens < 30000;
  return { lastTotalTokens, handedOffRecently, pollCount, soloMetaCount, maxSerialRunCmd, maxSerialReadFile };
}

function inspectTurnPolls(lines) {
  let userCount = 0;
  let lastUserSig = "";
  let pollsSinceUser = 0;
  for (const ln of lines) {
    if (!ln.includes("PLANNER_RESPONSE") && !ln.includes("USER_INPUT")) continue;
    let obj;
    try {
      obj = JSON.parse(ln);
    } catch {
      continue;
    }
    if (obj && obj.type === "USER_INPUT") {
      userCount += 1;
      lastUserSig = `${userCount}:${String(obj.content || "").slice(0, 64)}:${String(obj.created_at || "")}`;
      pollsSinceUser = 0;
      continue;
    }
    if (obj && obj.type === "PLANNER_RESPONSE") {
      const tcs = Array.isArray(obj.tool_calls) ? obj.tool_calls.filter((tc) => tc && typeof tc === "object") : [];
      if (tcs.some(isManageTaskStatusPoll)) pollsSinceUser += 1;
    }
  }
  return { userCount, lastUserSig, pollsSinceUser };
}

function resolveStateFile(artifactDir, transcriptPath) {
  if (artifactDir) return path.join(artifactDir, "scratch", ".harness_hook_state.json");
  if (transcriptPath) return path.join(path.dirname(transcriptPath), ".harness_hook_state.json");
  return "";
}

function loadState(stateFile) {
  try {
    return JSON.parse(fs.readFileSync(stateFile, "utf8")) || {};
  } catch {
    return {};
  }
}

function saveState(stateFile, state) {
  fs.mkdirSync(path.dirname(stateFile), { recursive: true });
  fs.writeFileSync(stateFile, JSON.stringify(state), "utf8");
}

function handlePreInvocation(payload) {
  const invNum = payload.invocationNum;
  if (typeof invNum !== "number" || !Number.isInteger(invNum) || invNum < 0) return {};
  const isTurnStart = invNum === 0;
  if (!isTurnStart && invNum < 2) return {};
  const ws = (Array.isArray(payload.workspacePaths) && payload.workspacePaths[0]) || payload.cwd || "";
  if (ws && PREINV_SIDECAR_RE.test(ws)) return {};

  const artifactDir = typeof payload.artifactDirectoryPath === "string" ? payload.artifactDirectoryPath : "";
  const convId = typeof payload.conversationId === "string" && payload.conversationId ? payload.conversationId : "unknown";
  let transcriptPath = typeof payload.transcriptPath === "string" ? payload.transcriptPath : "";
  if (!transcriptPath || !fs.existsSync(transcriptPath)) {
    if (!artifactDir) return {};
    transcriptPath = path.join(artifactDir, ".system_generated", "logs", "transcript.jsonl");
    if (!fs.existsSync(transcriptPath)) return {};
  }

  const stateFile = resolveStateFile(artifactDir, transcriptPath);
  if (!stateFile) return {}; // Never emit without persistent debounce state

  const state = loadState(stateFile);
  let seen = Array.isArray(state[convId]) ? state[convId] : [];
  if (!isTurnStart && EFF_BUCKETS.every((b) => seen.includes(b))) return {};

  let lines = [];
  try {
    ({ lines } = readTailLines(transcriptPath, isTurnStart ? TAIL_BYTES : MID_TURN_TAIL_BYTES));
  } catch {
    return {};
  }

  const { lastTotalTokens, handedOffRecently, pollCount, soloMetaCount, maxSerialRunCmd, maxSerialReadFile } = inspectTail(lines);

  let ctxBucket = "";
  let ctxMark = [];
  if (isTurnStart && !handedOffRecently) {
    if (lastTotalTokens >= TOK_90PCT) {
      ctxBucket = "ctx_90pct";
      ctxMark = ["ctx_80pct", "ctx_90pct"];
    } else if (lastTotalTokens >= TOK_80PCT) {
      ctxBucket = "ctx_80pct";
      ctxMark = ["ctx_80pct"];
    }
  }

  const effReasons = [];
  const effMarks = [];
  if (pollCount >= POLL_WARN && !seen.includes("eff_poll")) {
    effReasons.push(`manage_task(status) poll x${pollCount}`);
    effMarks.push("eff_poll");
  }
  if (soloMetaCount >= SOLO_META_WARN && !seen.includes("eff_solo_meta")) {
    effReasons.push(`solo meta turns x${soloMetaCount}`);
    effMarks.push("eff_solo_meta");
  }
  if (maxSerialRunCmd >= SERIAL_CMD_WARN && !seen.includes("eff_serial_cmd")) {
    effReasons.push(`serial run_command x${maxSerialRunCmd}`);
    effMarks.push("eff_serial_cmd");
  }
  if (maxSerialReadFile >= SERIAL_READ_WARN && !seen.includes("eff_serial_read")) {
    effReasons.push(`serial read_file x${maxSerialReadFile}`);
    effMarks.push("eff_serial_read");
  }

  let stateDirty = false;
  if (isTurnStart && !ctxBucket && lastTotalTokens > 0 && lastTotalTokens < TOK_RESET && seen.some((b) => String(b).startsWith("ctx_"))) {
    seen = seen.filter((b) => !String(b).startsWith("ctx_"));
    if (seen.length > 0) state[convId] = seen;
    else delete state[convId];
    stateDirty = true;
  }

  const fireCtx = Boolean(ctxBucket) && !seen.includes(ctxBucket);
  const fireEff = effReasons.length > 0;

  if (!fireCtx && !fireEff) {
    if (stateDirty) {
      try {
        saveState(stateFile, state);
      } catch {
        // Ignore cleanup write failure
      }
    }
    return {};
  }

  const nextSeen = new Set(seen);
  if (fireCtx) {
    for (const b of ctxMark) nextSeen.add(b);
  }
  if (fireEff) {
    for (const b of effMarks) nextSeen.add(b);
  }
  state[convId] = Array.from(nextSeen);
  try {
    saveState(stateFile, state);
  } catch {
    return {};
  }

  const injectSteps = [];
  if (fireCtx) {
    const tokK = Math.round(lastTotalTokens / 1000);
    const limitK = Math.round(CONTEXT_LIMIT / 1000);
    const pct = Math.round((lastTotalTokens / CONTEXT_LIMIT) * 100);
    const metricLabel = `${pct}% (~${tokK}K/${limitK}K total tokens)`;
    injectSteps.push({
      systemMessage: {
        systemMessage: `[HARNESS CONTEXT GATE] Conversation reached ${metricLabel} (input + cache_read). Per AGENTS.md Sec 3, finish the current step cleanly, write <scratch>/handoff.md, and run handoff_new_chat.py BEFORE hitting ~${limitK}K auto-compaction.`,
        metadata: {
          user_markdown: `> **Harness Context Gate**: Session reached **${metricLabel}** (input + cache). Notified agent to hand off cleanly via \`handoff_new_chat.py\` before hitting ${limitK}K auto-compaction.`,
        },
      },
    });
  }
  if (fireEff) {
    const effSummary = effReasons.join(", ");
    injectSteps.push({
      systemMessage: {
        systemMessage: `[HARNESS EFFICIENCY NUDGE] Detected live token waste (${effSummary}). Stop polling manage_task(status) (wait reactively with NotificationTimeoutSeconds), never emit solo update_steps/update_focus turns, batch >=2 commands/reads in parallel, and write multi-line debug scripts to a .py file instead of trial-and-error shell one-liners.`,
        metadata: {
          user_markdown: `> **Harness Efficiency Nudge**: Detected **${effSummary}** in this session. Reminded agent to stop polling/spinning and batch parallel calls.`,
        },
      },
    });
  }

  return injectSteps.length ? { injectSteps } : {};
}

function handlePreToolUse(payload) {
  const tc = payload && payload.toolCall;
  if (!isManageTaskStatusPoll(tc)) return {};

  const convId = typeof payload.conversationId === "string" && payload.conversationId ? payload.conversationId : "unknown";
  const artifactDir = typeof payload.artifactDirectoryPath === "string" ? payload.artifactDirectoryPath : "";
  let transcriptPath = typeof payload.transcriptPath === "string" ? payload.transcriptPath : "";
  if ((!transcriptPath || !fs.existsSync(transcriptPath)) && artifactDir) {
    const candidate = path.join(artifactDir, ".system_generated", "logs", "transcript.jsonl");
    if (fs.existsSync(candidate)) transcriptPath = candidate;
  }

  let userCount = 0;
  let lastUserSig = "";
  let pollsSinceUser = 0;
  if (transcriptPath && fs.existsSync(transcriptPath)) {
    try {
      const { lines } = readTailLines(transcriptPath, MID_TURN_TAIL_BYTES);
      ({ userCount, lastUserSig, pollsSinceUser } = inspectTurnPolls(lines));
    } catch {
      // Ignore transcript read errors and rely on state-only tracking
    }
  }

  const turnSig = userCount > 0 ? lastUserSig : `u0:${String(payload.lastUserInput || "").slice(0, 64)}`;
  const stateFile = resolveStateFile(artifactDir, transcriptPath);
  if (stateFile) {
    const state = loadState(stateFile);
    const guardMap = state._pollGuard && typeof state._pollGuard === "object" ? state._pollGuard : {};
    const prev = guardMap[convId];
    const stateCount = prev && prev.turnSig === turnSig ? Number(prev.count) || 0 : 0;
    const isRepeated = stateCount >= 1 || pollsSinceUser >= 2;
    state._pollGuard = {
      ...guardMap,
      [convId]: { turnSig, count: stateCount + 1 },
    };
    try {
      saveState(stateFile, state);
    } catch {
      // Fail open on state persistence error
    }
    if (isRepeated) {
      return { decision: "deny", reason: POLL_GUARD_REASON };
    }
    return {};
  }

  if (pollsSinceUser >= 2) {
    return { decision: "deny", reason: POLL_GUARD_REASON };
  }
  return {};
}

async function main() {
  try {
    const raw = (await readStdin()).trim();
    if (!raw) {
      emit({});
      return;
    }
    const payload = JSON.parse(raw);
    const ev = payload && payload.hookEventName;
    if (ev === "SessionStart") {
      emit(handleSessionStart(payload));
    } else if (ev === "PreInvocation") {
      emit(handlePreInvocation(payload));
    } else if (ev === "PreToolUse") {
      emit(handlePreToolUse(payload));
    } else {
      emit({});
    }
  } catch {
    emit({});
  }
}

void main();
