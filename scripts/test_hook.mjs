import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HOOK = path.join(path.dirname(fileURLToPath(import.meta.url)), "harness_guard_hook.mjs");

function runHook(inputStr) {
  const t0 = Date.now();
  const res = spawnSync(process.execPath, [HOOK], {
    input: inputStr,
    encoding: "utf8",
    timeout: 4500,
  });
  const ms = Date.now() - t0;
  assert.equal(res.status, 0, `expected exit 0, got ${res.status}, stderr=${res.stderr}`);
  const parsed = JSON.parse(res.stdout.trim());
  return { parsed, ms };
}

const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "harness-hook-test-"));
const case9TmpDir = fs.mkdtempSync(path.join(os.homedir(), ".harness-hook-case9-"));
try {
  const convId = "test-conv-1";
  const trDir = path.join(tmpDir, ".system_generated", "logs");
  fs.mkdirSync(trDir, { recursive: true });
  const trFile = path.join(trDir, "transcript.jsonl");

  // 1. PreInvocation strict invocationNum check (1, null, false, "")
  fs.writeFileSync(trFile, JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 480000, cache_read_tokens: 0 }) + "\n", "utf8");
  for (const badNum of [1, null, false, ""]) {
    const r = runHook(JSON.stringify({
      hookEventName: "PreInvocation",
      invocationNum: badNum,
      conversationId: convId,
      artifactDirectoryPath: tmpDir,
      transcriptPath: trFile,
    }));
    assert.deepEqual(r.parsed, {}, `Case 1 failed for invocationNum=${JSON.stringify(badNum)}`);
  }
  console.log(`[PASS] Case 1: strict invocationNum !== 0 -> {}`);

  // 2. Below 80% non-trigger (157.4K, 250K, 409599 + 20 USER_INPUT lines)
  const manyUsers = Array.from({ length: 20 }, (_, i) => JSON.stringify({ type: "USER_INPUT", content: `turn ${i}` }));
  for (const [inTok, cacheTok, label] of [[3400, 154000, "157.4K"], [10000, 240000, "250K"], [9599, 400000, "409599"]]) {
    fs.writeFileSync(
      trFile,
      [...manyUsers, JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: inTok, cache_read_tokens: cacheTok })].join("\n") + "\n",
      "utf8"
    );
    const r = runHook(JSON.stringify({
      hookEventName: "PreInvocation",
      invocationNum: 0,
      conversationId: convId,
      artifactDirectoryPath: tmpDir,
      transcriptPath: trFile,
    }));
    assert.deepEqual(r.parsed, {}, `Case 2 failed for ${label}`);
  }
  console.log(`[PASS] Case 2: below-80% (157.4K/250K/409599 + 20 turns) -> {}`);

  // 3. Warm-cache 80% trigger (input_tokens=5600 + cache_read_tokens=404000 = 409600 = 80%)
  fs.writeFileSync(trFile, JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 5600, cache_read_tokens: 404000 }) + "\n", "utf8");
  const c3 = runHook(JSON.stringify({
    hookEventName: "PreInvocation",
    invocationNum: 0,
    conversationId: convId,
    artifactDirectoryPath: tmpDir,
    transcriptPath: trFile,
  }));
  assert.deepEqual(Object.keys(c3.parsed), ["injectSteps"]);
  const c3Md = c3.parsed.injectSteps[0].systemMessage.metadata.user_markdown;
  assert.ok(c3Md.includes("80%") && c3Md.includes("~410K/512K"), `expected 80% and ~410K/512K, got ${JSON.stringify(c3.parsed)}`);
  console.log(`[PASS] Case 3: warm-cache 5.6K+404K (80%) -> ctx_80pct (${c3.ms}ms)`);

  // 4. Repeat same convId at 430K (84%) -> debounced {}
  fs.writeFileSync(trFile, JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 30000, cache_read_tokens: 400000 }) + "\n", "utf8");
  const c4 = runHook(JSON.stringify({
    hookEventName: "PreInvocation",
    invocationNum: 0,
    conversationId: convId,
    artifactDirectoryPath: tmpDir,
    transcriptPath: trFile,
  }));
  assert.deepEqual(c4.parsed, {});
  console.log(`[PASS] Case 4: 430K (84%) repeat -> debounced {} (${c4.ms}ms)`);

  // 5. Prose mention of handoff_new_chat.py MUST NOT suppress ctx_90pct gate (465K = 91%)
  fs.writeFileSync(
    trFile,
    [
      JSON.stringify({ type: "GENERIC", content: "Read AGENTS.md mentioning handoff_new_chat.py and \"input_tokens\": 999999" }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 5000, cache_read_tokens: 460000 }),
    ].join("\n") + "\n",
    "utf8"
  );
  const c5 = runHook(JSON.stringify({
    hookEventName: "PreInvocation",
    invocationNum: 0,
    conversationId: convId,
    artifactDirectoryPath: tmpDir,
    transcriptPath: trFile,
  }));
  const c5Md = c5.parsed.injectSteps?.[0]?.systemMessage?.metadata?.user_markdown || "";
  assert.ok(c5Md.includes("91%") && c5Md.includes("~465K/512K"), `expected 91% and ~465K/512K, got ${JSON.stringify(c5.parsed)}`);
  console.log(`[PASS] Case 5: prose mention does not suppress 465K (91%) gate (${c5.ms}ms)`);

  // 6. Jumping straight to ctx_90pct (470K) marks ctx_80pct; dropping below 60% (50K) clears debounce
  const jumpId = "test-conv-jump";
  fs.writeFileSync(trFile, JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 10000, cache_read_tokens: 460000 }) + "\n", "utf8");
  const c6a = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: jumpId, artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.ok(c6a.parsed.injectSteps?.length === 1);
  fs.writeFileSync(trFile, JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 10000, cache_read_tokens: 410000 }) + "\n", "utf8");
  const c6b = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: jumpId, artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.deepEqual(c6b.parsed, {});
  fs.writeFileSync(trFile, JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 10000, cache_read_tokens: 40000 }) + "\n", "utf8");
  const c6c = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: jumpId, artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.deepEqual(c6c.parsed, {});
  fs.writeFileSync(trFile, JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 15000, cache_read_tokens: 400000 }) + "\n", "utf8");
  const c6d = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: jumpId, artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  const c6dMd = c6d.parsed.injectSteps?.[0]?.systemMessage?.metadata?.user_markdown || "";
  assert.ok(c6dMd.includes("81%"), `expected re-fire at 81% after <60% reset, got ${JSON.stringify(c6d.parsed)}`);
  console.log(`[PASS] Case 6: ctx_90pct jump marks ctx_80pct & <60% resets debounce`);

  // 7. Real non-dry-run run_command of handoff_new_chat.py at 470K suppresses gate
  fs.writeFileSync(
    trFile,
    JSON.stringify({
      type: "PLANNER_RESPONSE",
      input_tokens: 10000,
      cache_read_tokens: 460000,
      tool_calls: [{ name: "run_command", args: { CommandLine: "python scripts/handoff_new_chat.py --title x --summary-file y" } }],
    }) + "\n",
    "utf8"
  );
  const c7 = runHook(JSON.stringify({
    hookEventName: "PreInvocation",
    invocationNum: 0,
    conversationId: "test-conv-real-ho",
    artifactDirectoryPath: tmpDir,
    transcriptPath: trFile,
  }));
  assert.deepEqual(c7.parsed, {});
  console.log(`[PASS] Case 7: real run_command handoff suppresses gate`);

  // 8. Missing artifactDirectoryPath at 420K still debounces via transcriptPath dir
  fs.writeFileSync(trFile, JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 400000 }) + "\n", "utf8");
  const c8a = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: "no-art", transcriptPath: trFile }));
  const c8b = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: "no-art", transcriptPath: trFile }));
  assert.ok(c8a.parsed.injectSteps?.length === 1);
  assert.deepEqual(c8b.parsed, {});
  console.log(`[PASS] Case 8: missing artifactDirectoryPath still debounced`);

  // 9. SessionStart hermetic workspace checks (repoA / parentHybrid / Project container / sidecar)
  const repoA = path.join(case9TmpDir, "repoA");
  fs.mkdirSync(path.join(repoA, ".git"), { recursive: true });
  fs.writeFileSync(path.join(repoA, "AGENTS.md"), "# AGENTS\n", "utf8");
  fs.writeFileSync(path.join(repoA, "PROGRESS.md"), "# PROGRESS\n", "utf8");
  const c9a = runHook(JSON.stringify({ hookEventName: "SessionStart", workspacePaths: [repoA] }));
  assert.ok(c9a.parsed.injectSteps[0].systemMessage.systemMessage.includes("AGENTS=YES | PROGRESS=YES | GIT=YES"));

  const parentHybrid = path.join(case9TmpDir, "parentHybrid");
  fs.mkdirSync(path.join(parentHybrid, "child-repo", ".git"), { recursive: true });
  fs.writeFileSync(path.join(parentHybrid, "AGENTS.md"), "# AGENTS\n", "utf8");
  fs.writeFileSync(path.join(parentHybrid, "PROGRESS.md"), "# PROGRESS\n", "utf8");
  const c9b = runHook(JSON.stringify({ hookEventName: "SessionStart", workspacePaths: [parentHybrid] }));
  assert.ok(c9b.parsed.injectSteps[0].systemMessage.systemMessage.includes("AGENTS=YES | PROGRESS=YES | GIT=YES"));

  const projectContainer = path.join(case9TmpDir, "Project");
  fs.mkdirSync(path.join(projectContainer, "app", ".git"), { recursive: true });
  const c9c = runHook(JSON.stringify({ hookEventName: "SessionStart", workspacePaths: [projectContainer] }));
  assert.ok(c9c.parsed.injectSteps[0].systemMessage.systemMessage.includes("GIT=NO"));

  const demoSidecar = path.join(case9TmpDir, "sidecars", "demo-sidecar");
  fs.mkdirSync(demoSidecar, { recursive: true });
  const c9d = runHook(JSON.stringify({ hookEventName: "SessionStart", workspacePaths: [demoSidecar] }));
  assert.deepEqual(c9d.parsed, {});
  console.log(`[PASS] Case 9: SessionStart hermetic workspace checks (repoA/parentHybrid/Project/sidecar)`);

  // 10. Malformed stdin fails open
  const c10 = runHook("{bad json");
  assert.deepEqual(c10.parsed, {});
  console.log(`[PASS] Case 10: malformed JSON fails open`);

  // 11. 2 manage_task(status) poll turns (incl. live JSON-quoted Action) fire once; send_input mentioning "status" does NOT
  fs.writeFileSync(
    trFile,
    [
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 50000, cache_read_tokens: 0, tool_calls: [{ name: "manage_task", args: { Action: '"send_input"', Input: "check status" } }] }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 50000, cache_read_tokens: 0, tool_calls: [{ name: "manage_task", args: { Action: '"send_input"', Input: "print status" } }] }),
    ].join("\n") + "\n",
    "utf8"
  );
  const c11neg = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: "eff-poll-neg", artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.deepEqual(c11neg.parsed, {});
  fs.writeFileSync(
    trFile,
    [
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 50000, cache_read_tokens: 0, tool_calls: [{ name: "manage_task", args: { Action: '"status"', TaskId: "t1" } }] }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 50000, cache_read_tokens: 0, tool_calls: [{ name: "manage_task", args: { Action: "status", TaskId: "t1" } }] }),
    ].join("\n") + "\n",
    "utf8"
  );
  const c11a = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: "eff-poll", artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.ok(c11a.parsed.injectSteps?.[0]?.systemMessage?.systemMessage?.includes("[HARNESS EFFICIENCY NUDGE]"));
  assert.ok(c11a.parsed.injectSteps[0].systemMessage.systemMessage.includes("poll x2"));
  const c11b = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: "eff-poll", artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.deepEqual(c11b.parsed, {});
  console.log(`[PASS] Case 11: manage_task(status) poll x2 fires & debounces; send_input negative ok`);

  // 12. 2 solo update_steps/update_focus turns fire efficiency nudge; mixed [update_steps, read_file] does NOT
  fs.writeFileSync(
    trFile,
    [
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 0, tool_calls: [{ name: "update_steps" }, { name: "read_file" }] }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 0, tool_calls: [{ name: "update_focus" }, { name: "read_file" }] }),
    ].join("\n") + "\n",
    "utf8"
  );
  const c12neg = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: "eff-solo-neg", artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.deepEqual(c12neg.parsed, {});
  fs.writeFileSync(
    trFile,
    [
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 0, tool_calls: [{ name: "update_steps", args: { steps: [] } }] }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 0, tool_calls: [{ name: "update_focus", args: { focus: "wait" } }] }),
    ].join("\n") + "\n",
    "utf8"
  );
  const c12 = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: "eff-solo", artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.ok(c12.parsed.injectSteps?.[0]?.systemMessage?.systemMessage?.includes("solo meta turns x2"));
  console.log(`[PASS] Case 12: solo meta turns x2 fires; mixed meta+tool does not`);

  // 13. 3 consecutive single run_command turns fire; parallel or USER_INPUT-separated do NOT; 0-tok tail keeps ctx_* debounce
  fs.writeFileSync(
    trFile,
    [
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 0, tool_calls: [{ name: "run_command", args: { CommandLine: "echo 1" } }, { name: "run_command", args: { CommandLine: "echo 2" } }] }),
      JSON.stringify({ type: "USER_INPUT", content: "next" }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 0, tool_calls: [{ name: "run_command", args: { CommandLine: "echo 3" } }] }),
      JSON.stringify({ type: "USER_INPUT", content: "again" }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 0, tool_calls: [{ name: "run_command", args: { CommandLine: "echo 4" } }] }),
    ].join("\n") + "\n",
    "utf8"
  );
  const c13a = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: "eff-serial", artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.deepEqual(c13a.parsed, {});
  fs.writeFileSync(
    trFile,
    [
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 0, tool_calls: [{ name: "run_command", args: { CommandLine: "echo 1" } }] }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 0, tool_calls: [{ name: "run_command", args: { CommandLine: "echo 2" } }] }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 0, tool_calls: [{ name: "run_command", args: { CommandLine: "echo 3" } }] }),
    ].join("\n") + "\n",
    "utf8"
  );
  const c13b = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: "eff-serial", artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.ok(c13b.parsed.injectSteps?.[0]?.systemMessage?.systemMessage?.includes("serial run_command x3"));
  fs.writeFileSync(trFile, JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 415000, cache_read_tokens: 0 }) + "\n", "utf8");
  const c13c = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: "zero-tok-keep", artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.ok(c13c.parsed.injectSteps?.length === 1);
  fs.writeFileSync(trFile, JSON.stringify({ type: "GENERIC", content: "partial" }) + "\n", "utf8");
  runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: "zero-tok-keep", artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  fs.writeFileSync(trFile, JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 415000, cache_read_tokens: 0 }) + "\n", "utf8");
  const c13d = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: "zero-tok-keep", artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.deepEqual(c13d.parsed, {});
  console.log(`[PASS] Case 13: serial run_command x3, USER_INPUT reset & 0-tok ctx debounce preserve`);

  // 14. eff_solo_meta debounce persists even after context drops below 60% (<307200 tokens)
  const effPersistId = "eff-persist";
  const soloUpdates420k = [
    JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 420000, cache_read_tokens: 0, tool_calls: [{ name: "update_steps", args: { steps: [] } }] }),
    JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 420000, cache_read_tokens: 0, tool_calls: [{ name: "update_steps", args: { steps: [] } }] }),
  ].join("\n") + "\n";
  fs.writeFileSync(trFile, soloUpdates420k, "utf8");
  const c14a = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: effPersistId, artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.equal(c14a.parsed.injectSteps?.length, 2, `expected 2 injected steps, got ${JSON.stringify(c14a.parsed)}`);
  assert.ok(c14a.parsed.injectSteps[0].systemMessage.systemMessage.includes("[HARNESS CONTEXT GATE]"));
  assert.ok(c14a.parsed.injectSteps[1].systemMessage.systemMessage.includes("[HARNESS EFFICIENCY NUDGE]"));

  fs.writeFileSync(trFile, JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 50000, cache_read_tokens: 0 }) + "\n", "utf8");
  const c14b = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: effPersistId, artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.deepEqual(c14b.parsed, {});

  fs.writeFileSync(trFile, soloUpdates420k, "utf8");
  const c14c = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: effPersistId, artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.equal(c14c.parsed.injectSteps?.length, 1, `expected 1 injected step, got ${JSON.stringify(c14c.parsed)}`);
  const c14cMsg = c14c.parsed.injectSteps[0].systemMessage.systemMessage;
  assert.ok(c14cMsg.includes("[HARNESS CONTEXT GATE]"));
  assert.ok(!c14cMsg.includes("[HARNESS EFFICIENCY NUDGE]"));
  console.log(`[PASS] Case 14: eff_waste debounce persists across <60% ctx_* reset`);

  // 15. Mid-turn PreInvocation (invocationNum: 2) fires efficiency nudge (serial cmd & read) without context gate, debounces on invocationNum: 3
  const midTurnId = "mid-turn-eff";
  fs.writeFileSync(
    trFile,
    [
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 480000, cache_read_tokens: 0, tool_calls: [{ name: "run_command", args: { CommandLine: "echo 1" } }] }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 480000, cache_read_tokens: 0, tool_calls: [{ name: "run_command", args: { CommandLine: "echo 2" } }] }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 480000, cache_read_tokens: 0, tool_calls: [{ name: "run_command", args: { CommandLine: "echo 3" } }] }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 480000, cache_read_tokens: 0, tool_calls: [{ name: "read_file", args: { Path: "a.txt" } }] }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 480000, cache_read_tokens: 0, tool_calls: [{ name: "read_file", args: { Path: "b.txt" } }] }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 480000, cache_read_tokens: 0, tool_calls: [{ name: "read_file", args: { Path: "c.txt" } }] }),
    ].join("\n") + "\n",
    "utf8"
  );
  const c15a = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 2, conversationId: midTurnId, artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.equal(c15a.parsed.injectSteps?.length, 1, `expected 1 mid-turn step, got ${JSON.stringify(c15a.parsed)}`);
  const c15aMsg = c15a.parsed.injectSteps[0].systemMessage.systemMessage;
  assert.ok(c15aMsg.includes("[HARNESS EFFICIENCY NUDGE]"));
  assert.ok(c15aMsg.includes("serial run_command x3") && c15aMsg.includes("serial read_file x3"));
  assert.ok(!c15aMsg.includes("[HARNESS CONTEXT GATE]"));
  const c15b = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 3, conversationId: midTurnId, artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.deepEqual(c15b.parsed, {});
  console.log(`[PASS] Case 15: mid-turn PreInvocation (inv=2) nudges serial cmd/read without ctx gate & debounces`);

  // 16. PreToolUse on manage_task: allows list/kill/send_input & 1st status (even if already logged in transcript); denies 2nd status
  const pollGuardId = "pretool-poll-guard";
  fs.writeFileSync(
    trFile,
    [
      JSON.stringify({ type: "USER_INPUT", content: "run build", created_at: "2026-12-21T10:00:00Z" }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 10000, cache_read_tokens: 0, tool_calls: [{ name: "manage_task", args: { Action: "status", TaskId: "t1" } }] }),
    ].join("\n") + "\n",
    "utf8"
  );
  for (const act of ["list", "kill", "send_input"]) {
    const allowed = runHook(JSON.stringify({
      hookEventName: "PreToolUse",
      conversationId: pollGuardId,
      artifactDirectoryPath: tmpDir,
      transcriptPath: trFile,
      toolCall: { name: "manage_task", args: { Action: act, TaskId: "t1" } },
    }));
    assert.deepEqual(allowed.parsed, {}, `expected ${act} allowed`);
  }
  const c16first = runHook(JSON.stringify({
    hookEventName: "PreToolUse",
    conversationId: pollGuardId,
    artifactDirectoryPath: tmpDir,
    transcriptPath: trFile,
    toolCall: { name: "manage_task", args: { Action: '"status"', TaskId: "t1" } },
  }));
  assert.deepEqual(c16first.parsed, {});
  const c16second = runHook(JSON.stringify({
    hookEventName: "PreToolUse",
    conversationId: pollGuardId,
    artifactDirectoryPath: tmpDir,
    transcriptPath: trFile,
    toolCall: { name: "manage_task", args: { Action: "status", TaskId: "t1" } },
  }));
  assert.equal(c16second.parsed.decision, "deny");
  assert.ok(String(c16second.parsed.reason || "").includes("[HARNESS POLL GUARD]"));
  console.log(`[PASS] Case 16: PreToolUse allows non-poll & 1st status, denies 2nd status`);

  // 17. PreToolUse resets cleanly after a new USER_INPUT even with identical content text
  const pollResetId = "pretool-poll-reset";
  fs.writeFileSync(trFile, JSON.stringify({ type: "USER_INPUT", content: "continue" }) + "\n", "utf8");
  assert.deepEqual(runHook(JSON.stringify({ hookEventName: "PreToolUse", conversationId: pollResetId, artifactDirectoryPath: tmpDir, transcriptPath: trFile, toolCall: { name: "manage_task", args: { Action: "status", TaskId: "t1" } } })).parsed, {});
  assert.equal(runHook(JSON.stringify({ hookEventName: "PreToolUse", conversationId: pollResetId, artifactDirectoryPath: tmpDir, transcriptPath: trFile, toolCall: { name: "manage_task", args: { Action: "status", TaskId: "t1" } } })).parsed.decision, "deny");
  fs.appendFileSync(trFile, JSON.stringify({ type: "USER_INPUT", content: "continue" }) + "\n", "utf8");
  assert.deepEqual(runHook(JSON.stringify({ hookEventName: "PreToolUse", conversationId: pollResetId, artifactDirectoryPath: tmpDir, transcriptPath: trFile, toolCall: { name: "manage_task", args: { Action: "status", TaskId: "t1" } } })).parsed, {});
  assert.equal(runHook(JSON.stringify({ hookEventName: "PreToolUse", conversationId: pollResetId, artifactDirectoryPath: tmpDir, transcriptPath: trFile, toolCall: { name: "manage_task", args: { Action: "status", TaskId: "t1" } } })).parsed.decision, "deny");
  console.log(`[PASS] Case 17: PreToolUse poll guard resets on new identical USER_INPUT`);

  // 18. Per-bucket efficiency debounce: firing serial read_file does not suppress later solo meta turns
  const bucketId = "per-bucket-eff";
  fs.writeFileSync(
    trFile,
    [
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 0, tool_calls: [{ name: "read_file", args: { Path: "1" } }] }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 0, tool_calls: [{ name: "read_file", args: { Path: "2" } }] }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 0, tool_calls: [{ name: "read_file", args: { Path: "3" } }] }),
    ].join("\n") + "\n",
    "utf8"
  );
  const c18a = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: bucketId, artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.ok(c18a.parsed.injectSteps?.[0]?.systemMessage?.systemMessage?.includes("serial read_file x3"));
  const c18b = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 0, conversationId: bucketId, artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.deepEqual(c18b.parsed, {});
  fs.appendFileSync(
    trFile,
    [
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 0, tool_calls: [{ name: "update_steps", args: { steps: [] } }] }),
      JSON.stringify({ type: "PLANNER_RESPONSE", input_tokens: 20000, cache_read_tokens: 0, tool_calls: [{ name: "update_focus", args: { focus: "wait" } }] }),
    ].join("\n") + "\n",
    "utf8"
  );
  const c18c = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 2, conversationId: bucketId, artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  const c18cMsg = c18c.parsed.injectSteps?.[0]?.systemMessage?.systemMessage || "";
  assert.ok(c18cMsg.includes("solo meta turns x2") && !c18cMsg.includes("serial read_file"));
  const c18d = runHook(JSON.stringify({ hookEventName: "PreInvocation", invocationNum: 3, conversationId: bucketId, artifactDirectoryPath: tmpDir, transcriptPath: trFile }));
  assert.deepEqual(c18d.parsed, {});
  console.log(`[PASS] Case 18: per-bucket efficiency debounce allows distinct waste types once`);

  console.log("ALL_HOOK_TESTS_PASSED (18/18)");
} finally {
  fs.rmSync(tmpDir, { recursive: true, force: true });
  fs.rmSync(case9TmpDir, { recursive: true, force: true });
}
