<div align="center">

# ⚡ AGY Harness Kit

### **裸跑 AI 像唯唯诺诺的实习生；按 5 步装上这套工程护栏，它像一支资深研发团队一样运转。**

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![Footprint](https://img.shields.io/badge/核心规则-%3C4.5%20KB-6366f1.svg)](rules/AGENTS.md)
[![Dependencies](https://img.shields.io/badge/外部依赖-零依赖%20(标准库)-0ea5e9.svg)](scripts/harness_doctor.py)
[![SWE Pass@1](https://img.shields.io/badge/SWE%20Pass%401-3.05x%20提升-10b981.svg)](assets/zh/hero_scorecard.png)
[![KV-Cache Hit](https://img.shields.io/badge/KV--Cache%20命中-93.8%25-10b981.svg)](assets/zh/upgrade_04_cache_hooks_scorecard.png)
[![Input Bloat](https://img.shields.io/badge/无效新输入--71.3%25-8b5cf6.svg)](assets/zh/upgrade_04_cache_hooks_scorecard.png)

**[English](README.md)** | **简体中文**

<br/>

![裸跑 AI vs AGY Harness Kit 客观对比](assets/zh/hero_scorecard.png)

</div>

---

> **Prompt Engineering 已死，欢迎来到 Harness Engineering（`Agent = Model + Harness`）。**
> **AGY Harness Kit** 是一套零依赖、跨平台通用的 `<4.5 KB` Agent 工程护栏套件（`rules/` + `skills/` + `hooks/` + `scripts/`），可直接用于 Claude Code、Cursor、Codex、Antigravity 或任意大模型编程工具。与其反复祈求模型「认真思考」，不如通过 **5 个循序渐进的工程护栏**，用客观可衡量的指标解决规划模糊、重构失控、算力卡死、Token 浪费和虚假完成。

### 🗺️ 5 个循序渐进的核心提升点

| 阶段 | 提升点 | 解决什么常见痛点 | 客观可衡量结果 |
| :---: | :--- | :--- | :--- |
| **01** | [**规格编译器**](#提升点-1--把模糊需求编译成可量化规格) | 需求太短 → AI 瞎猜且刷出长篇废话 | 可测约束密度 **`8×`**（`~6 → 48+` 项具体参数） |
| **02** | [**智能任务路由**](#提升点-2--小改动直出大重构自动切片) | 小改动过度设计；大重构撑爆上下文 | 盲测路由准确率 **`100%`**（延迟 **`-0.19s`**） |
| **03** | [**零泄漏云端显卡**](#提升点-3--零泄漏云端-gpu-自动卸载) | 轻薄本跑模型卡死 + 云端显卡忘关机扣费 | CPU 脚本 **`0s`** 本地直跑 · **`0`** 空置虚拟机残留 |
| **04** | [**Token 与缓存经济性**](#提升点-4--压降-token-冗余并保护-kv-cache) | 未缓存提示词墙、缓存冷重置与轮询空转 | 无效新输入 **`-71.3%`** · 缓存命中 **`93.8%`** · 轮询浪费 **`-60.7%`** |
| **05** | [**反臃肿验真闭环**](#提升点-5--把踩坑经验沉淀为自动化代码检查) | 提示词规则越写越长；AI 口头宣称完成却没跑测试 | 核心体积锁死 **`<4.5 KB`** · 提示词瘦身 **`-23%`** · 真测试凭证 |

---

## 提升点 1 · 把模糊需求编译成可量化规格

**常见痛点：** 扔给裸跑 AI 一句口语需求（「把登录接口改得更稳、更快一点」），它通常只会猜出 ~6 个模糊点，漏掉边界条件与异常状态，写完的代码极易返工。

**什么是提示词加工：** [`skills/prompt-architect/SKILL.md`](skills/prompt-architect/SKILL.md) + [`schemas.md`](skills/prompt-architect/schemas.md) 会在写代码前对你的原始提示词做一次**工程化编译**——把所有不可验收的形容词（「更稳、更快、干净」）视为编译错误，按领域骨架扩展成一份可直接交给 Agent 严格执行的 `.md` 规格提示词。

![提升点 1 规格编译器](assets/zh/upgrade_01_spec_compiler.png)

#### 完整加工示例：1 句大白话 → 编译后的完整 `.md` 提示词

**原始输入（1 句话）：**
```text
把登录接口改得更稳、更快一点
```

**经过 `prompt-architect` 加工后自动生成的 `.md` 规格书（按 [`schemas.md`](skills/prompt-architect/schemas.md) 软件工程 6 维骨架完整展开）：**
```markdown
# Compiled Prompt / Master Spec: Login API Hardening

## 0. Vocabulary Elevation (模糊形容词 -> 精确工程原语)
- "更快" -> P95 Latency Budget (< 80ms), Redis Read-Through Cache, Connection Pooling
- "更稳" -> Idempotency Key, Fail-Closed Circuit Breaker, Token-Bucket Rate Limiting

## 1. System Boundary & Non-Goals
- Owned files: `src/auth/login.ts`, `src/auth/session_cache.ts`, `tests/auth.login.spec.ts`
- NEVER: modify DB migration schema, log raw passwords/tokens, or break `/api/login` response keys

## 2. Contracts & Data Schemas
- `POST /api/login` Request: `{ email: string, password: string }` + Header `X-Request-Id: uuid`
- Responses: `200 { token, expires_in: 3600 }` | `401 INVALID_CRED` | `429 RATE_LIMITED` | `503 CACHE_UNAVAILABLE`

## 3. State Machine & Edge Cases
- Duplicate `X-Request-Id` within 60s -> return cached response (idempotent)
- Redis timeout > 150ms -> fail-closed with `503` (never silently bypass rate limit)
- Brute-force > 10 fails / IP / min -> return `429` with exponential backoff

## 4. Quantitative SLOs & Budgets
- Latency: `P95 < 80ms`, `P99 < 150ms` @ `200 QPS`; cache hit target `>= 90%`; memory `< 64 MB`

## 5. Security & Permissions
- Constant-time hash comparison (`timingSafeEqual`); redact `Authorization` and `password` in all logs

## 6. Executable Proof Harness
- Unit & negative tests: `npm test -- tests/auth.login.spec.ts` (covers 200/401/429/503/replay)
- Load test: `k6 run load/login.js` (`http_req_duration{p(95)} < 80ms`, `0%` unexpected 5xx)
```

**拆解：上面的 `.md` 是怎么加工出来的？（3 步机械流程）**
1. **第 1 步 · 术语升维（消灭空洞形容词）**：把「更快、更稳」强行翻译为可测工程原语（`P95 < 80ms`、`Idempotency Key`、`Fail-Closed Circuit Breaker`），不留任何模棱两可的修饰词。
2. **第 2 步 · 套用领域骨架补全盲区（[`schemas.md`](skills/prompt-architect/schemas.md)）**：根据任务类型命中内置的 5 套领域矩阵之一（**软件工程**、**视频/动效**、**视觉/3D/CAD**、**硬件/PCB**、**商业文档/PPT**），把修改边界、接口契约、异常状态机、性能 SLO、安全红线和验收命令全部填实。
3. **第 3 步 · 自检门禁 + 探查限流**：前期读取代码封顶 `15` 次（严禁钻进 `node_modules/` 或 `dist/`），并自检「资深工程师拿到这份 `.md` 是否还需要靠猜」，零盲区后才交由下游执行。

---

## 提升点 2 · 小改动直出，大重构自动切片

**常见痛点：** 裸跑 Agent 往往走两个极端——改 2 行代码也要拉起笨重的子代理，或者把跨多个模块的大重构硬塞进同一个主会话，直到上下文失控、改崩其他文件。

**解决机制：** [`rules/coding-executor.md`](rules/coding-executor.md) + [`scripts/telemetry_audit.py`](scripts/telemetry_audit.py) 用明确的文件数与代码行数阈值自动分流，在未见过的盲测任务集上实现 **`88.3% → 100%` 准确率**、**`85.0% → 100%` 三次重复稳定性**，且路由延迟降低 **`0.19s`**。

![提升点 2 智能任务路由](assets/zh/upgrade_02_routing_scorecard.png)

| 任务体量 | 自动执行通道 | 验收门禁 |
| :--- | :--- | :--- |
| **小改动（`<=3` 文件且 `<=150` 行）** | **主会话直接修改**（`0s` 派发开销） | 局部自检 + Diff 复核 |
| **大重构（`>3` 文件或 `>150` 行）** | **隔离切片编码（每片 `<=20` 轮）** + 文件写围栏 | 分片 `测试 → 修复 → 通过` + 全量 Diff |
| **批量图片（`>=3` 张截图或幻灯片）** | **独立视觉 QA 代理（`<=16` 张/批）** | 只返回纯文本缺陷清单（不污染主会话缓存） |

---

## 提升点 3 · 零泄漏云端 GPU 自动卸载

**常见痛点：** 本地笔记本跑 PyTorch、Whisper、ComfyUI 或 Blender Cycles 极易卡死；而直接上云端 Notebook 又容易跑完忘关机一夜烧光算力，甚至误把本地 `.env` 密钥上传到云端。

**解决机制：** [`skills/colab-offload`](skills/colab-offload/SKILL.md) 把云端 GPU 封装成自动识别依赖、严防密钥泄露且保证自动关机的本地命令。

![提升点 3 零泄漏云端显卡卸载](assets/zh/upgrade_03_colab_offload.png)

- **CPU 脚本零开销本地直跑**：`--route auto` 自动解析 Python AST 依赖（`torch`、`transformers`、`diffusers`、`whisper`、`bpy`），无需 GPU 的脚本 `0s` 本地直接执行。
- **高配显卡自动同步 + 密钥零上传**：重算力任务自动调度到 `L4 / A100` 显卡并同步代码，避开慢速算力陷阱，且严格拦截 `.env` 与私钥文件上传。
- **自动关机零空置实例**：超时看门狗与 `SIGINT`/`SIGTERM` 信号捕获兜底执行关机，确保 **`0` 台空置虚拟机**留到过夜。

---

## 提升点 4 · 压降 Token 冗余并保护 KV-Cache

**常见痛点：** 长对话中 API 账单往往悄悄翻倍——每轮塞入大量未缓存文本、会话中途切换模型打穿 KV-Cache，以及 Agent 在后台反复轮询任务状态或逐条串行执行终端命令。

**解决机制：** `<4.5 KB` 极简核心规则、零通配符运行时钩子（[`hooks/hooks.json`](hooks/hooks.json) + [`scripts/harness_guard_hook.mjs`](scripts/harness_guard_hook.mjs)）配合干净的自动接力脚本（[`scripts/handoff_new_chat.py`](scripts/handoff_new_chat.py)），在正常工具 **`0 ms` 额外延迟**的前提下实时止损。

![提升点 4 Token 与缓存经济性](assets/zh/upgrade_04_cache_hooks_scorecard.png)

- **未缓存新输入减少 `-71.3%`**：把常驻规则锁死在 `<4.5 KB` 并将长规格落盘 `.md`，大幅削减每轮重算的未缓存 Token。
- **KV-Cache 冷重置下降 `-63.6%`（`6.6% → 2.4%`）**：保持单会话单模型稳态，热缓存命中率稳定在 **`93.8%`**（命中缓存的 Token 成本比新输入低 `5×–10×`）。
- **轮询空转浪费下降 `-60.7%`（正常工具 `0 ms` 延迟税）**：禁用 `*` 通配符钩子，精准在盘中拦截重复状态轮询并提示合批串行命令。

---

## 提升点 5 · 把踩坑经验沉淀为自动化代码检查

**常见痛点：** 绝大多数 Agent 配置越用越臃肿——每次踩坑都往 `AGENTS.md` 追加一段规则，提示词越来越长、文档前后矛盾，而且 AI 经常嘴上说「改好了」却根本没跑测试。

**解决机制：** [`scripts/harness_doctor.py`](scripts/harness_doctor.py) + [`rules/lessons.md`](rules/lessons.md) 通过硬限制文字教训上限（`<=15` 条），把可机检的规范直接升级成确定性脚本探针。

![提升点 5 反臃肿验真闭环](assets/zh/upgrade_05_closed_loop_doctor.png)

- **核心体量永久锁死 `<4.5 KB`（提示词瘦身 `-23%`）**：拒绝规则文件无限膨胀，把体积预算、路径与密钥脱敏、跨文档同步及钩子校验全部交给命令行脚本。
- **无真实测试输出不放行**：非琐碎交付必须附上真实命令输出与代码 Diff，彻底杜绝口头宣称完成。
- **自治推进，仅在关键节点请示**：低风险可逆闭环自动跑通，只在涉及付费/不可逆操作、方案路线分叉或人工登录/验证码时暂停。

---

## ⚡ 30 秒快速上手

```bash
# 1. 克隆仓库
git clone https://github.com/EdwardXIE6666/agy-harness-kit.git
cd agy-harness-kit

# 2. 将 rules/、skills/ 与 hooks/ 放入你的 Agent 配置目录
#    （Claude Code、Cursor、Codex、Antigravity 或项目根目录）

# 3. 本地一键校验规则体积、脱敏、钩子与 GPU 安全（零外部依赖）
python scripts/harness_doctor.py --rules-dir rules --strict

# 4. （可选）本地 0 计费预演 GPU 自动分流
python scripts/colab_offload.py --route auto --gpu L4,A100 --dry-run scripts/harness_doctor.py

# 5. （可选）1 秒为任意业务仓库初始化工程护栏
python scripts/init_project_harness.py --git /path/to/your-project
```

---

## 🧭 方案对比与仓库清单

| 方案流派 | 规格编译 | 任务路由 | 云端 GPU 卸载 | 自动化验收 | 接入体量 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **裸跑大模型** | 无（靠猜） | 单会话硬塞直到失忆 | 仅本地终端 | 口头宣称完成 | 零散提示词 |
| **提示词合集包** | 堆砌形容词 | 无 | 无 | 无 | 冗长 `.md` 文档墙 |
| **重型编排框架** *(OpenHands / LangGraph)* | 绑定特定运行时 | 服务端事件图 | Docker / 付费云沙盒 | 依赖服务端网关 | 整套重基础设施 |
| **⚡ AGY Harness Kit** | **清单编译器（`8×`）** | **直出 / 隔离切片** | **本地 vs `L4/A100`（零泄漏）** | **CLI 脚本 + 实时钩子** | **`<4.5 KB` + 纯 Py3 标准库** |

<details>
<summary><strong>📦 完整仓库文件清单</strong></summary>

| 模块 | 文件 | 职责 |
| :--- | :--- | :--- |
| **核心控制** | [`rules/AGENTS.md`](rules/AGENTS.md) | `<4.5 KB` 核心控制面、决策闸门与机器验真规范 |
| **01 · 编译** | [`skills/prompt-architect/SKILL.md`](skills/prompt-architect/SKILL.md) + [`schemas.md`](skills/prompt-architect/schemas.md) | 规格编译器 + 5 大领域检查清单 |
| **02 · 路由** | [`rules/coding-executor.md`](rules/coding-executor.md) + [`scripts/telemetry_audit.py`](scripts/telemetry_audit.py) | 直出与切片路由规则 + 生产遥测审计器 |
| **03 · 显卡** | [`skills/colab-offload/SKILL.md`](skills/colab-offload/SKILL.md) + [`colab_offload.py`](scripts/colab_offload.py) | AST 自动分流、`L4/A100` 卸载、密钥拦截与零泄漏执行器 |
| **03 · 显卡** | [`colab_xfer.py`](scripts/colab_xfer.py)、[`colab_attach.py`](scripts/colab_attach.py)、[`colab_ssh_guard.py`](scripts/colab_ssh_guard.py)、[`colab_monitor.py`](scripts/colab_monitor.py) | Keep-Alive 分片传输、网页运行时接管、SSH 守卫与显存监控 |
| **03 · 测试** | [`scripts/verify_colab_rules.py`](scripts/verify_colab_rules.py) + [`test_colab_fast_path.py`](scripts/test_colab_fast_path.py) | 离线 GPU 安全测试 + 传输回归单测 |
| **04 · 钩子** | [`hooks/hooks.json`](hooks/hooks.json) + [`harness_guard_hook.mjs`](scripts/harness_guard_hook.mjs) + [`test_hook.mjs`](scripts/test_hook.mjs) | 运行时轮询断路器、合批提示与单元测试 |
| **04 · 接力** | [`scripts/handoff_new_chat.py`](scripts/handoff_new_chat.py) | 跨平台 Python 3 干净换窗接力脚本 |
| **05 · 体检** | [`scripts/harness_doctor.py`](scripts/harness_doctor.py) + [`rules/lessons.md`](rules/lessons.md) | 自动化 CLI 健康检查器 + `<=15` 条错题本上限 |
| **05 · 模板** | [`scripts/init_project_harness.py`](scripts/init_project_harness.py) + [`templates/project/`](templates/project) | 1 秒仓库初始化脚本与项目启动模板 |

</details>

---

> **如果 AGY Harness Kit 帮你把模糊需求变成了清晰规格、可控切片和更低的 Token 账单——顺手点个 ⭐ Star 吧！**

## 📄 开源协议

[MIT](LICENSE) © 2026 [EdwardXIE6666](https://github.com/EdwardXIE6666)
