<div align="center">

# ⚡ AGY Harness Kit

### **Stop Writing 400-Line Babysitting Prompts. Strap a 5-Layer Nuclear Exoskeleton onto Your AI Agent.**
### **别再手搓保姆级提示词了！给你的 AI Agent 直接装上一套「5 层硅谷核动力外骨骼」**

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![SSOT Rules](https://img.shields.io/badge/Rules-%3C%3D%205%20KB%20SSOT-indigo.svg)](rules/AGENTS.md)
[![Zero Drift](https://img.shields.io/badge/Agent%20Markdown-100%25%20English--Only-blue.svg)](rules/AGENTS.md)
[![Cross Platform](https://img.shields.io/badge/Python%203-Win%20%7C%20macOS%20%7C%20Linux-teal.svg)](scripts/harness_doctor.py)
[![Harness Engineering](https://img.shields.io/badge/Paradigm-Harness%20Engineering-amber.svg)](#5-layer-architecture)

**[English](#-english-why-this-changes-everything)** | **[简体中文](#-简体中文为什么说这套外骨骼降维打击普通玩法)**

<br/>

![AGY Harness Kit 5-Layer Architecture](assets/architecture.png)

</div>

---

## 🚀 English: Why This Changes Everything

> **Prompt Engineering is dead. Welcome to Harness Engineering.**
> While everyone else is busy copy-pasting bloated 12-page "act as a 10x rockstar engineer" system prompts that rot the context window, **AGY Harness Kit** distills the battle-tested playbooks of top SpaceX, Anthropic, and elite open-source builders into **one surgical `< 5 KB` Single-Source-of-Truth brain** that forces any coding agent to operate like a ruthless Staff Engineer—even when you only type **five sloppy words**.

### 💀 Ordinary AI Setup vs. ⚡ AGY Harness Kit

| Pain Point | 🐢 Ordinary AI Agent Setup | ⚡ With **AGY Harness Kit** |
| :--- | :--- | :--- |
| **Prompting Effort** | You write essays explaining style, edge cases, and output formats | **Drop a 5-word casual thought.** Built-in `Reframe + Sharpen` compiler auto-translates it into domain-exact 5-part specs |
| **Rule Bloat & Conflicts** | 8 overlapping `.md` files arguing with each other, burning tokens every turn | **One `< 5 KB` English-only `AGENTS.md` (SSOT)** — zero drift, zero contradiction, 58%+ context overhead wiped out |
| **Fake "Done" Claims** | *"Everything looks great!"* -> crashes on the first run | **No Receipt, No Done.** Mandatory tests + `git diff` + Anti-Slop cleanup + batch visual QA before delivery |
| **Infinite Doom Loops** | Burns 40 minutes patching its own broken patches | **2-Fail Stop-Loss & 3-Round Cap** — aborts broken paths fast and forces architectural rethink |
| **Goldfish Amnesia** | Repeats the exact same mistake in every fresh conversation | **Self-Evolving `lessons.md`** — every correction compounds permanently (hard-capped at 15 razor-sharp bullets) |
| **Context Meltdown** | 300-turn zombie chats slowing down 7x from cache misses | **Zero-Nag Auto-Handoff (`handoff_new_chat.py`)** + **`harness_doctor.py`** 1-second mechanical guardrail audit |

### 🔥 The 5 Superpowers Packed Inside

1. **🧠 Autonomous `Reframe + Sharpen` Prompt Compiler** — Never asks you for jargon, prompts, or commands. Translates vague wishes into measurable engineering specs, starts from raw primary files, runs quick experiments to settle technical choices itself, and delivers working v1 straight away for low-cost tasks (or a 10-second sanity-check blueprint before heavy lifts).
2. **🎯 Zero-Drift English-Only SSOT** — All agent-facing `.md` files stay strictly in crisp, unambiguous English to eliminate translation hallucination and preserve reasoning bandwidth, while still conversing with you in your preferred language.
3. **🛡️ Ruthless Proof Gates & Anti-Slop** — Strips filler comments and speculative defensive clutter (`try/catch` around impossible paths). Code requires passing tests; decks/UI require batch visual inspection; media requires keyframe-to-draft sign-off before burning HD credits.
4. **📈 Self-Evolving Compounding Memory (`lessons.md` + `PROJECT_MAP.md`)** — Every correction you give becomes a permanent guardrail (pruned automatically at 15 bullets so it never bloats), paired with `<= 100`-line per-repo maps so new sessions hit full speed in 1 second.
5. **🩺 Mechanical Guardrails (`harness_doctor.py` + `handoff_new_chat.py`)** — Pure Python 3 standard-library scripts with **zero background RAM overhead** that verify rule size, CJK drift, path/secret sanitization, and spin up clean continuation conversations automatically.

---

## 🇨🇳 简体中文：为什么说这套「外骨骼」降维打击普通玩法？

> **别再沉迷调那几句玄学提示词了！真正拉开 10 倍差距的，是「Harness Engineering（工程护栏系统）」。**
> 当别人还在把几万字的“请扮演资深专家、请你仔细思考”硬塞进系统提示词、把 30 个插件开得内存爆炸还整天遇到 AI 失忆乱改时——**AGY Harness Kit** 直接把硅谷顶级 AI 工程师（SpaceX / Anthropic / 开源大神）的实战心法，压榨成了一套 **不到 5 KB 的极致核动力底座**。
>
> **你只管像发微信一样丢一句 5 个字的“垃圾大白话”，剩下的专业翻译、路径规划、止损纠偏、实证验收、跨对话接力，AI 自己管好自己，一步给你干到 Staff Engineer 级水准！**

### 💥 痛点暴击：普通配置 vs 装上 AGY Harness Kit 之后

| 场景痛点 | 🤡 普通人的 AI 日常折磨 | 🚀 装上 **AGY Harness Kit** 之后 |
| :--- | :--- | :--- |
| **不会写提示词** | 憋半天写小作文，结果 AI 还是理解跑偏、漏掉关键边界 | **只管扔大白话！** 内置 `Reframe + Sharpen` 引擎自动秒译成该领域最狠的 5 要素硬核规格，绝不反过来考你写提示词 |
| **规则打架 & 越用越卡** | 规则文件东拼西凑七八份，互相打架还狂吃上下文，越聊越慢 | **全系统唯一真相 `AGENTS.md`（不到 5 KB）+ 纯英文防幻觉铁律**，零翻译损耗、零自相矛盾、响应直接起飞 |
| **嘴硬“已修好”** | AI 信誓旦旦说改完了，你一运行满屏报错，PPT 全是遮挡 | **无实证不算完工！** 代码必跑通测试 + 审 `git diff` + 清理水货注释；PPT 必走批量看图质检；视频先审首帧与低清草稿 |
| **死循环烧额度** | 一个 Bug 来回打 10 轮补丁，越修越烂、额度烧光 | **2 次失败极速止损 + 最多 3 轮修补封顶**，第 3 轮还冒新错立刻停手推倒重想架构，绝不硬打烂补丁 |
| **金鱼记忆反复犯错** | 今天刚骂完的习惯，明天新开对话它照犯不误 | **自进化错题本 `lessons.md`**——每次被纠正自动刻 1 条铁律（硬上限 15 条自动淘汰旧条），越用越懂你 |
| **长对话智商掉线** | 聊到几百轮上下文爆炸，还得手动复制粘贴开新窗口 | **无感自动接力 + 1 秒机械体检脚本**，聊胖了后台自动开干净新对话填好进度，只给你一个一键直达链接！

---

## 🏗️ 5-Layer Architecture / 五层架构全景

```mermaid
flowchart TD
    U["Plain-Language User Goal"] --> L1

    subgraph L1["Layer 1: Control Plane (SSOT Rules)"]
        R1["rules/AGENTS.md: Core ethos, compilation, gates, context lifecycle"]
        R2["rules/lessons.md: Self-evolving mistake log (hard cap 15 bullets)"]
    end

    L1 --> L2

    subgraph L2["Layer 2: Routing & Execution Plane"]
        E1["Main Agent: Fast direct edits (<=3 files & <=150 lines) and drafts"]
        E2["Optional External Coder: Large/parallel slices (>3 files or >150 lines)"]
        E3["Optional Reviewer / Visual QA: Risk-gated diff audit & batch screenshot QA"]
    end

    L2 --> L3

    subgraph L3["Layer 3: Capability Plane (Progressive Disclosure)"]
        M1["Lean Always-On MCPs: Core daily tools only"]
        S1["On-Demand Skills: Domain playbooks loaded only when triggered"]
    end

    L2 --> L4

    subgraph L4["Layer 4: Verification & Lifecycle Harness"]
        V1["Proof Gates: Tests + diff + Anti-Slop | Visual QA | Keyframe -> Draft -> HD"]
        V2["Stop-Loss Cap: 2-fail fallback & max 2-3 fix rounds before redesign"]
        V3["scripts/handoff_new_chat.py & scripts/harness_doctor.py"]
    end

    L4 --> L5

    subgraph L5["Layer 5: Project Memory Plane"]
        P1["Per-Repo PROJECT_MAP.md (<=100 lines: architecture, commands, pitfalls)"]
    end
```

---

## 📦 What's in the Box / 仓库文件一览

| File / 文件 | Size / 定位 | What It Does / 核心作用 |
| :--- | :--- | :--- |
| [`rules/AGENTS.md`](rules/AGENTS.md) | `< 5 KB` SSOT Brain | Drop-in master rulebook: compilation, proof gates, stop-loss, context hygiene / 核心单文件总控规则 |
| [`rules/lessons.md`](rules/lessons.md) | Hard Cap 15 Bullets | Self-evolving compounding mistake memory / 自进化错题本模板 |
| [`rules/coding-executor.md`](rules/coding-executor.md) | Optional Split Rule | Vendor-neutral threshold (`<=3 files & <=150 lines` direct vs external coder) / 可选主从编码分流规则 |
| [`scripts/handoff_new_chat.py`](scripts/handoff_new_chat.py) | Cross-Platform Python 3 | Zero-copy-paste automated conversation handoff via local API / 跨平台自动开新对话接力脚本 |
| [`scripts/harness_doctor.py`](scripts/harness_doctor.py) | 1-Second Guardrail | Verifies rule size, 0 CJK drift, zero leaked paths/secrets, and dry-run health / 1 秒机械体检门禁 |
| [`assets/architecture.png`](assets/architecture.png) | `2720×1530` Diagram | High-resolution 5-layer architecture visual / 5 层架构高清大图 |

---

## ⚡ 30-Second Quickstart / 30 秒极速起飞

```bash
# 1. Clone the repository / 克隆仓库
git clone https://github.com/EdwardXIE6666/agy-harness-kit.git
cd agy-harness-kit

# 2. Drop rules/AGENTS.md & rules/lessons.md into your agent's global rules directory
#    (e.g., Antigravity plugin rules/, Claude Code CLAUDE.md, or repo root)
#    Optional: edit <USER_LANGUAGE> and <USER_ADDRESS> in rules/AGENTS.md

# 3. Run the 1-second mechanical guardrail check / 运行 1 秒机械体检
python scripts/harness_doctor.py --rules-dir rules --strict
```

> **If this harness just saved you hours of prompt wrestling and debugging loops, drop a ⭐ Star so more builders can stop babysitting their AI!**
> **如果这套「核动力外骨骼」帮你省下了大把调试和重写提示词的时间，欢迎点个 ⭐ Star 让更多折腾 AI 的朋友一步到位起飞！**

---

## 📄 License

[MIT](LICENSE) © 2026 [EdwardXIE6666](https://github.com/EdwardXIE6666)
