# AGY Harness Kit

一套轻量（`<4.5 KB`、零外部依赖）的编程 Agent 工程护栏，可直接放入 Claude Code、Cursor、Codex、Antigravity 或任意代码仓库根目录使用。

[![CI](https://github.com/EdwardXIE6666/agy-harness-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/EdwardXIE6666/agy-harness-kit/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-gray.svg)](LICENSE)
[![Core Footprint](https://img.shields.io/badge/核心体积-%3C4.5%20KB-blue.svg)](rules/AGENTS.md)
[![Dependencies](https://img.shields.io/badge/核心依赖-零依赖%20(标准库)-green.svg)](scripts/harness_doctor.py)

[English](README.md) · **简体中文**

---

大多数时候，AI 写代码翻车并不是底层模型不够强，而是模型外围缺少工程约束：需求太模糊就靠猜、跨文件大重构全塞进同一个长会话导致失忆、重算力任务把本地笔记本卡死或忘关云端显卡烧钱、长对话里缓存频繁失效和无意义轮询悄悄把 Token 耗光。

**AGY Harness Kit** 把这五个环节串成了一条完整的闭环工作流——全部用纯 Markdown 规则、两个核心技能和标准库脚本实现，不需要部署任何重型编排框架。

![裸跑 AI vs AGY Harness Kit 客观对比](assets/zh/hero_scorecard.png)

*数据测量口径、可离线复现命令与局限性说明见 [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md)。*

## 整体工作流：一个需求如何走完全程

在装上这套护栏后，每一个非琐碎任务都会顺着同一条链路流转：

```text
你的一句话需求
  │
  ├─ 1. 编译规格   skills/prompt-architect/   把模糊口语编译成「验真优先」的 .md 规格书
  ├─ 2. 路由执行   rules/coding-executor.md   小改动主会话直出；大重构拆成隔离切片
  ├─ 3. 算力分流   skills/colab-offload/      CPU 本地直跑；重 GPU 任务自动上云并自动关机
  ├─ 4. 盘中护栏   hooks/ + handoff           保住 KV-Cache 热命中；盘中拦截轮询空转
  └─ 5. 闭环验真   scripts/harness_doctor.py  无真实测试输出不算完成；把踩坑沉淀成检查脚本
```

这五步环环相扣：上一步解决「想清楚」，下一步解决「怎么写、在哪算、怎么省、怎么验」。你可以全套启用，也可以只挑其中某一块放进自己的项目。

---

## 1. 动手写代码前，先做提示词编译

当你随口说一句「把登录接口改得更稳、更快一点」，裸跑 AI 通常只会凭感觉猜五六个模糊点就开始改代码。[`skills/prompt-architect`](skills/prompt-architect/SKILL.md) 会在动代码前把这句话编译成一份可机检的 `.md` 规格书，并依据 [`schemas.md`](skills/prompt-architect/schemas.md) 中的 7 套领域骨架（软件工程、排障/RCA、数据/ML 评测、视频/动效、3D/CAD、硬件/PCB、商业文档）补齐盲区。

![提示词加工：把大白话折射为硬规格](assets/zh/upgrade_01_spec_compiler.png)

下面就是那句大白话在动手前被实际加工出的 `.md` 规格原文：

```markdown
# Spec: Login API Hardening [L2 Full · Software]

## 0. Proof-First Acceptance & Negative Locks (验真与禁区置顶)
- 改前必挂、改后必过：`npm test -- tests/auth.login.spec.ts`（覆盖 200/401/429/503/重放）
- 压测门禁：`k6 run load/login.js` -> `p(95) < 80ms` [ASSUMED · 待确认目标]，`0%` 非预期 5xx
- NEVER：禁止改数据库迁移表结构、禁止打印明文密码/Token、禁止擅自加依赖、禁止删减已有断言

## 1. Vocabulary Elevation (模糊形容词 -> 精确工程原语)
- "更快" -> P95 延迟预算 (< 80ms [ASSUMED]), Redis 读穿缓存, 连接池复用
- "更稳" -> 幂等键 (`X-Request-Id`), 失败关闭熔断 (Fail-Closed), 令牌桶限流

## 2. Core Contracts & Failure Modes
- 允许修改文件 [VERIFIED]：`src/auth/login.ts`, `src/auth/session_cache.ts`, `tests/auth.login.spec.ts`
- `POST /api/login`：`200 { token, expires_in: 3600 }` | `401 INVALID_CRED` | `429 RATE_LIMITED` | `503 CACHE_UNAVAILABLE`
- 60s 内重复 `X-Request-Id` [ASSUMED] -> 返回缓存结果；Redis 超时 > 150ms -> 熔断返回 `503`

## 3. Conditional Modules (按需触发，拒绝凑字数)
- [已触发 · 鉴权安全] 常量时间哈希校验 (`timingSafeEqual`)；日志脱敏 `Authorization` 与 `password`
- [已跳过 · N/A] 响应式 UI / 云端 GPU 路由（与本任务无关，直接省略，避免过度设计）
```

这套编译器的三个关键设计：
- **验真与 `NEVER` 禁区置顶**：先锁死「改前必挂、改后必过」的测试和禁改范围，再谈实现方案，大幅减少返工。
- **区分 `[VERIFIED]` 与 `[ASSUMED]`**：把仓库里读到的事实和 AI 补充的默认阈值明确分开，避免「伪精确」诱发不必要的过度设计。
- **按复杂度分级展开（`L1 轻量` / `L2 完整`）**：只激活与当前任务相关的模块，并限制规划阶段最多读取 `15` 次文件，防止钻进 `node_modules/` 或 `dist/` 浪费上下文。

---

## 2. 按改动体量自动匹配执行通道

规格定好之后，下一个常见问题是执行方式错配：改 2 行小错也拉起子代理会白白多出等待时间，而把跨 10 个文件的重构硬塞进主会话则会让上下文迅速失控。

[`rules/coding-executor.md`](rules/coding-executor.md) 用清晰的文件数和行数边界自动分流——在未见任务的盲测评测中达到 `100%` 路由准确率与 `100%` 三次重复一致性（路由延迟还比基线快 `0.19s`）：

![智能任务路由](assets/zh/upgrade_02_routing_scorecard.png)

- **小改动（`<=3` 文件且 `<=150` 行）**：直接在主会话完成，零派发开销。
- **跨模块大重构（`>3` 文件或 `>150` 行）**：拆成每片不超过 `20` 轮的隔离编码任务，带上文件写围栏和分片测试门禁，并由 [`scripts/telemetry_audit.py`](scripts/telemetry_audit.py) 审计真实生产执行质量。
- **批量视觉检查（`>=3` 张截图或幻灯片）**：交给独立视觉 QA 代理只吐纯文本缺陷清单，避免成批图片打穿主会话缓存。

---

## 3. 重算力自动上云，用完保证关机

普通代码在本地跑最快；可一旦涉及 PyTorch、Whisper、ComfyUI 或 Blender 渲染，轻薄本会直接卡死，而手动上云端 Notebook 又经常忘关机烧钱，甚至误把本地 `.env` 密钥同步上去。

[`skills/colab-offload`](skills/colab-offload/SKILL.md) 与 [`scripts/colab_offload.py`](scripts/colab_offload.py) 把本地和云端算力统一到了同一条命令下：

![零泄漏云端显卡卸载](assets/zh/upgrade_03_colab_offload.png)

加上 `--route auto` 后，脚本会先通过 Python AST 扫描导入依赖：不涉及 GPU 的脚本 `0s` 本地直跑；检测到 GPU 依赖的任务会自动把代码同步到 `L4` / `A100` 云端环境（严禁上传 `.env` 和私钥），通过 [`colab_xfer.py`](scripts/colab_xfer.py) 做长连接分片传输，并用超时看门狗与 `SIGINT`/`SIGTERM` 信号捕获兜底关机，确保退出后残留 **`0` 台空置虚拟机**。

---

## 4. 在长会话里保住 KV-Cache、掐断空转

就算前面规划和路由都没问题，长会话依然有三个隐形 Token 黑洞：每轮重复塞入冗长的未缓存提示词、会话中途切模型打穿 KV-Cache，以及 Agent 在盘中反复轮询状态或一条条串行跑命令。

![Token 与 KV-Cache 经济性](assets/zh/upgrade_04_cache_hooks_scorecard.png)

- **压降未缓存新输入（`-71.3%`）**：常驻核心规则控制在 `<4.5 KB`，长规格自动落盘 `.md`，避免每轮重算大片新文本。
- **稳住单模型热缓存（冷重置 `-63.6%`）**：避免会话中途无故切模型，热缓存命中率稳定在 `93.8%`（命中缓存的 Token 单价通常比新输入低 `5×–10×`）。
- **零延迟盘中熔断（轮询浪费 `-60.7%`）**：[`hooks/hooks.json`](hooks/hooks.json) 与 [`scripts/harness_guard_hook.mjs`](scripts/harness_guard_hook.mjs) 禁用 `*` 通配符钩子，正常工具调用 `0 ms` 额外延迟，只在发生重复状态轮询时实时拦截，并在串行工具链过长时提示合批；会话接近上限时由 [`scripts/handoff_new_chat.py`](scripts/handoff_new_chat.py) 保留原模型干净换窗。

---

## 5. 闭环验真：不让规则文件越用越烂

很多人的 Agent 配置用上两周就开始腐化：每次踩坑都往 `AGENTS.md` 里加一段话，规则越积越厚、前后打架，AI 也渐渐变成嘴上说「改好了」却根本不跑测试。

![把踩坑教训升级为自动化代码](assets/zh/upgrade_05_closed_loop_doctor.png)

这套护栏靠两条简单铁律守住下限：
1. **文字教训设硬顶，可机检规则进代码**：[`rules/lessons.md`](rules/lessons.md) 封顶 `15` 条单行规则；凡是能用脚本检查的规范，一律沉淀进 [`scripts/harness_doctor.py`](scripts/harness_doctor.py)，把核心规则长期锁死在 `<4.5 KB`（提示词体积减少 `23%`）。
2. **用机器输出说话**：非琐碎修改必须附上真实测试输出与代码 Diff 才算交付；低风险可逆闭环自动跑到底，只在涉及不可逆/付费动作、真正的设计分叉或人工登录验证码时停下来等你拍板。

---

## 快速上手

```bash
git clone https://github.com/EdwardXIE6666/agy-harness-kit.git
cd agy-harness-kit

# 1. 一键安装到你的项目（非破坏式写入，支持 --dry-run 预演与 --uninstall 无损卸载）
python scripts/install.py --target claude-code --dest /path/to/your-project
# 其他宿主：--target cursor | --target codex | --target antigravity
# 追加 --with-colab 可选安装云端 GPU 自动卸载脚本

# 2. 本地一键校验规则、脱敏、实时钩子与跨宿主安装器（纯标准库，零外部依赖）
python scripts/harness_doctor.py --rules-dir rules --strict
python scripts/test_install.py

# 3. 随时一键无损卸载（自动还原原有的 CLAUDE.md / AGENTS.md / settings.json）
python scripts/install.py --dest /path/to/your-project --uninstall
```

## 宿主兼容性说明

核心规则与提示词编译器是纯 Markdown，全平台通用；`scripts/install.py` 会按宿主自动适配目录结构、规则头格式与原生 Hook：

| 模块 | Claude Code | Cursor | Codex | Antigravity |
| :--- | :---: | :---: | :---: | :---: |
| **一键安装与无损卸载**（`scripts/install.py`） | 完整支持（`CLAUDE.md` + `.claude/`） | 完整支持（`.cursor/rules/*.mdc`） | 完整支持（`AGENTS.md` + `.agents/`） | 完整支持（`rules/` + `hooks/`） |
| **核心规则 & `prompt-architect` v2.1** | 完整支持 | 完整支持 | 完整支持 | 完整支持 |
| **运行时安全与防空转 Hook** | 原生支持（`claude_code_hook.mjs`） | 规则层生效 | 规则层生效 | 原生支持（`harness_guard_hook.mjs`） |
| **体检 / 遥测 / Colab GPU 卸载**（`--with-colab`） | 完整支持（CLI） | 完整支持（CLI） | 完整支持（CLI） | 完整支持（CLI） |
| **满窗本地自动换窗接力**（`handoff_new_chat.py`） | 手动换窗 | 手动换窗 | 手动换窗 | 原生 API |

## 仓库目录结构

```text
agy-harness-kit/
├── rules/
│   ├── AGENTS.md                 # <4.5 KB 核心总控规则与交付验真标准
│   ├── coding-executor.md        # 小改动直出 vs 大重构切片分流规则
│   └── lessons.md                # 封顶 15 条的复利错题本
├── skills/
│   ├── prompt-architect/         # v2.1 条件化验真优先规格编译器 + 7 大领域骨架
│   └── colab-offload/            # 本地/云端 GPU 自动卸载手册
├── hooks/
│   └── hooks.json                # 零通配符运行时钩子绑定配置
├── scripts/
│   ├── install.py                # 跨宿主一键安装器与无损卸载器（附 test_install.py）
│   ├── claude_code_hook.mjs      # Claude Code 原生 SessionStart 与 PreToolUse(Bash) 钩子适配器
│   ├── harness_doctor.py         # 规则体积、脱敏、契约同步、钩子与安全自动体检
│   ├── harness_guard_hook.mjs    # 盘中轮询熔断与合批提示钩子（附 test_hook.mjs）
│   ├── handoff_new_chat.py       # 保留当前模型的跨窗口干净接力脚本
│   ├── telemetry_audit.py        # 生产执行质量遥测审计脚本
│   ├── init_project_harness.py   # 1 秒项目护栏初始化脚手架
│   └── colab_*.py                # GPU 自动分流、分片直传、网页接管、SSH 守卫与监控
├── docs/
│   └── BENCHMARKS.md             # 评测方法论、离线复现命令与局限说明
├── CHANGELOG.md
├── CONTRIBUTING.md
└── templates/project/            # 开箱即用的项目级 AGENTS.md、PROJECT_MAP.md 与验真脚本
```

## 开源协议

[MIT](LICENSE) © 2026 [EdwardXIE6666](https://github.com/EdwardXIE6666)
