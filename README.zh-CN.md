<div align="center">

# ⚡ AGY Harness Kit

### **裸跑 AI 只是唯唯诺诺的实习生；装上这套外骨骼，它从编译规格到双轴算力调度一人包圆。**

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![Release](https://img.shields.io/badge/版本-v2.3%20实时护栏版-cyan.svg)](scripts/harness_doctor.py)
[![SSOT Rules](https://img.shields.io/badge/总控大脑-%3C4.8%20KB%20唯一真相-indigo.svg)](rules/AGENTS.md)
[![Closed-Loop Doctor](https://img.shields.io/badge/机械体检-9项%20100%2F100-emerald.svg)](scripts/harness_doctor.py)
[![Live Hook Suite](https://img.shields.io/badge/实时钩子-18%2F18%20PASS-violet.svg)](scripts/test_hook.mjs)
[![Held-Out Routing](https://img.shields.io/badge/盲测路由%20pass%401-100.0%25-emerald.svg)](assets/v23_quantitative_lift.png)
[![Colab Red-Team](https://img.shields.io/badge/Colab%20红队-7%2F7%20零耗额拦截-amber.svg)](scripts/verify_colab_rules.py)

**[English](README.md)** | **简体中文**

<br/>

![Bare AI vs AGY Harness Kit 实测对比](assets/benchmark.png)

</div>

---

## 🔥 为什么裸跑大模型必输，而这套装甲在行业里卡什么位？

> **Prompt Engineering 已死，欢迎来到 Harness Engineering（`Agent = Model + Harness`）时代。**
> 别人家还在玄学求大模型“认真思考、扮演高级工程师”，换来的却是正确的废话博客、盲猜改错代码、KV-Cache 烧穿、本地轻薄本跑模型卡死、以及 40 分钟返工死循环。
>
> **AGY Harness Kit** 是一套**零外部依赖、跨宿主通用的 `< 4.8 KB` 控制与双轴分流外骨骼**（`rules/` + `skills/` + `scripts/`）。你只需甩一句 **5 个字的大白话**，任何旗舰模型都会瞬间切换成 **AI-First 主驾**：先纠偏蠢假设 → 再查一手日志与业内 SOTA → 编译出 **Top 1% Master Spec** → 自动把轻重活拆向**认知代理（主从编码/视觉 QA）**与**云端大显卡（Colab 零泄漏外挂）** → 带着机器实跑凭证向你交差！

### 📊 6 维标准化量化评测：裸跑 AI vs. AGY Harness Kit

同一套旗舰模型底座，完全相同的 1 句话大白话，零人工引导：

| 评测维度 | 专业量化指标 | 🤡 裸跑 AI（无框架） | ⚡ **装上 AGY Harness Kit** | 量化提升幅度 |
| :--- | :--- | :---: | :---: | :---: |
| **D1 · 复杂任务解决率** | SWE-sweep `Pass@1` | `12.8%` | **`39.0%`** | **`+26.2 pp (3.05×)`** |
| **D2 · 规格维度召回率** | 领域 Schema 必填维覆盖 | `15.4%` (`2/13`) | **`100.0%` (`13/13`)** | **`+84.6 pp (6.5×)`** |
| **D3 · 约束参数密度** | 单任务可量化参数/契约数 | `~6 params` | **`48+ params`** | **`8.0×` 信息密度** |
| **D4 · 一手实证检索** | 文件 / 真实日志 / SOTA 核查 | `0 checks` | **`19–50 checks`** *（审计 62 份真日志）* | **零盲猜开工** |
| **D5 · 机器验真覆盖率** | 实跑凭证与体检门禁 | `0%`（`0 cmds`） | **`100%`** *（4 行硬回执 + 3 条微教学 + `100/100`）* | **无凭证不放行** |
| **D6 · 上下文与缓存经济性** | 常驻体积 · Cache 命中 · 限流 | 无约束 / 聊天刷屏 | **`<4.5 KB` · `91%–93.5%` · `10s` 简报** | **`-71.3%` 无效新输入** |

<br/>

![Token 与 KV-Cache 经济性实测图](assets/token_economics.png)

### 📈 v2.2 → v2.3 实证量化提升 & 7 天生产遥测取证

跨日盲测路由（`22` 道未见用例 × `3` 次重复，防污染检验 `4-gram Jaccard = 0.072 < 0.25`）、真实自治 E2E 编程/安全任务，以及 **7 天 45 个真实生产会话（`5,193` 次工具回合 / `6,155` 次热缓存回合）**全量归因实证：

![AGY Harness Kit v2.2 到 v2.3 实证量化提升图谱](assets/v23_quantitative_lift.png)

| 生产量化维度 | `v2.2` 基线 | ⚡ **`v2.3` 硬化版** | 量化提升与机械根因修复 |
| :--- | :---: | :---: | :--- |
| **盲测路由 `pass@1`**（`22 × 3`，`0%` 泄露） | `88.3%` | **`100.0%`** | **`+11.7 pp`**（超公平对照组 `95.5%` 达 `+4.5 pp`，路由延迟 **`-0.19s`**） |
| **3 次稳定性 `pass^3` & `F1`** | `85.0%` · `0.978` | **`100.0%` · `1.000`** | **`+15.0 pp`** 稳定性 · **`0.0%`** 负样本误触 |
| **自治 Agentic E2E 闭环** | 手工核验 | **`100.0%`（`3/3 + 2/2`）** | 未知 Bug 修复 / 写围栏 / 硬验证全自动过关（均值 `5.0` 轮） |
| **单会话有效上下文跑道** | `150K / 16 轮`（`"flash"`） | **`410K / 512K (80%)`** | **`+173%`** 跑道 · `90%` 紧急 / `<60%` 复位 · **取消静默 `"flash"` 降级** |
| **热 KV-Cache 命中 & 冷崩率**（`n=6,155`） | `88.3%` · `6.6%` 冷崩 | **`93.8%` · `2.4%` 冷崩** | **`-63.6%`** 冷崩骤降（单模型稳态消除 `235` 次双模型切换清缓存） |
| **实时生命周期钩子套件** | `0` 运行时钩子 | **`18/18 PASS`**（`0` `*`） | `PreToolUse(manage_task)` 硬熔断 **`60.7%`** 轮询空转；盘中 `inv>=2` 截断串行链 |
| **提示词表面积与技能纪律** | `52` 技能（`95/100`） | **`40` 技能（`100/100`）** | **`-23.1%`** 常驻提示词瘦身 · **9 项 `100/100`** 闭环体检 v2.3 |

### 🧭 2026 主流 Agent 框架生态卡位对比

| 方案流派 | 规格编译能力 | 认知/代理分流 | 算力/云端 GPU 分流 | 验收与安全边界 | 接入体量 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **裸跑旗舰模型** | 无（全靠猜形容词） | 单窗口硬塞直到失忆 | 死磕本地 Terminal | 嘴上口头宣称完成 | 提示词玄学 |
| **普通提示词套壳包** | 堆砌空洞形容词 | 无 | 无 | 无 | 冗长 `.md` 垃圾墙 |
| **重型容器编排框架** *(OpenHands / LangGraph)* | 强绑定自家运行时 | 重量级事件图/服务端 | Docker / 付费无服务器沙盒 | 依赖服务端网关鉴权 | 整套重基础设施 |
| **⚡ AGY Harness Kit** | **`prompt-architect` + 5 领域骨架** | **主从直出/切片 + 遥测账本** | **本地快环 vs `L4->A100` + T4 禁 BF16** | **100/100 体检 + 7/7 红队拦截** | **`<4.5 KB` SSOT + 纯 Py3 标准库** |

---

## ⚡ 30 秒极速武装你的 AI

```bash
# 1. 克隆仓库
git clone https://github.com/EdwardXIE6666/agy-harness-kit.git
cd agy-harness-kit

# 2. 将 rules/ 与 skills/ 放入你的 Agent 全局配置目录
#    （Antigravity 插件、Claude Code、Cursor、Codex 或项目根目录）
#    可选：在 rules/AGENTS.md 中修改 <USER_LANGUAGE> 与 <USER_ADDRESS>

# 3. 1 秒跑通 100/100 闭环机械体检 v2.3（9 大维度：纯英文、预算、技能卫生、全仓脱敏、契约同步、无降级接力、7 项红队、严苛生产遥测、18/18 实时钩子）
python scripts/harness_doctor.py --rules-dir rules --strict

# 4. 跑通 18 项实时生命周期钩子单测（80%/90% 门禁 + 盘中合批纠偏 + PreToolUse 轮询硬熔断）
node scripts/test_hook.mjs

# 5. 离线 0 CCU 跑通 Colab 7 项对抗红队测试
python scripts/verify_colab_rules.py

# 6. （可选）本地 0 计费 Dry-Run 预演「算力分流轴」L4,A100 自动路由
python scripts/colab_offload.py --route auto --gpu L4,A100 --dry-run scripts/harness_doctor.py

# 7. （可选）生产遥测自检 & 1 秒给任意业务项目初始化护栏（支持安全 --git 初始化）
python scripts/telemetry_audit.py --self-test
python scripts/init_project_harness.py --git /path/to/your-project
```

---

## 🏗️ 五层一体架构全景

![AGY Harness Kit 五层统一架构图](assets/architecture.png)

一句 **5 个字的大白话**，如何在这套五层流水线上不掉标准、不烧废额地流转到底？
1. **第一层 · 总控平面（`rules/AGENTS.md`）**：AI-First 主驾接管需求，先纠偏蠢假设，拉取一手日志与业内 SOTA 标杆。
2. **第二层 · 规格编译平面（`skills/prompt-architect/`）**：消灭水词，强行升维 8–12 个硬核术语与量化 Schema，向你交 10 秒 `1/2/Go` 简报（`Surface A`），向执行端落盘独立 `.md` 蓝图（`Surface B`）。
3. **第三层 · 双轴工作分流平面（`coding-executor.md` + `colab-offload/`）**：把「**谁来想/拆多少块（认知分流轴 A）**」与「**在哪里算/上不上大显卡（算力分流轴 B）**」统一到同一套分流中枢下协同调度。
4. **第四层 · 验真与信任边界（`harness_doctor.py`）**：锁死真测试 Diff、云端虚拟机 `0.00 CCU/hr` 零泄漏关机、7 项 0-CCU 红队测试、密钥隐私红线与 4 行交付回执卡 + 3 条微教学。
5. **第五层 · 复利记忆与上下文生命周期（`lessons.md` + `handoff_new_chat.py` + `harness_guard_hook.mjs`）**：踩过的坑永久硬化成 `<=15` 条规则，可机检条目升维进 `harness_doctor.py` 与盘中实时钩子，会话达 `>=80%`（`~410K/512K`）自动无损接力、零静默降级。

---

## 👑 第二层核武器：`skills/prompt-architect`（规格编译引擎）

外头 99% 的“提示词优化器”，说白了就是堆砌“高清、专业、精致”的废话形容词。**在 [`prompt-architect`](skills/prompt-architect/SKILL.md) 眼里，一切没有量化参数的形容词都是编译错误。**

1. **💀 消灭水词，升维 8–12 个硬核行业术语**：把“顺滑高级一点”翻译成 `Spring Damper Physics`、`Kinetic Typography`、`-14.0 LUFS`、`Idempotency Key`、`Impedance Matching`。
2. **📐 五大领域天花板骨架（[`schemas.md`](skills/prompt-architect/schemas.md)）**：原生内置 **视频/动效**（毫秒帧表、物理弹簧、WCAG 对比度、4 轨音频）、**软件/Agent**（接口契约、状态机、SLO、Proof Harness）、**视觉/3D/CAD**、**硬件/PCB**、**商业战略/PPT** 全维度参数表。
3. **⚡ 双轨分离，拒绝聊天刷屏**：**Surface A** 只给老板看 10 秒决策卡；**Surface B** 把超 40 行规格书自动存为 `.md` 交接下游直接开干，零理解损耗。
4. **🛑 95/100 帕累托探查硬刹车（`<= 15` 次封顶）**：严禁规划阶段扎进 `node_modules/`、`site-packages/`、`dist/` 空耗额度，快准狠直出 95 分可投产蓝图。

<br/>

![Prompt Architect 双轨编译全景图](assets/prompt_architect_flow.png)

---

## 🧭 第三层核心中枢：双轴工作分流（认知代理分流 + 云端显卡分流）

借鉴 OpenHands 等顶流框架的「控制与执行解耦」思想，**AGY Harness Kit 把工作分流做成正交双轴**：主线程只握控制权，**既不让重重构堵死单窗口认知，也不让重训练/重渲染压垮本地笔记本！**

### 统一工作分流总表

| 任务特征 | 认知分流轴（Axis A · 谁来干） | 算力分流轴（Axis B · 在哪算） | 第四层硬门禁 |
| :--- | :--- | :--- | :--- |
| **日常问答 / 文档 / 小修小补（`<=3` 文件且 `<=150` 行）** | **主 Agent 直出**（零派发延迟） | **本地快环**（`0s` 冷启动） | 局部检查 + Diff 复核 |
| **跨模块大重构 / 批量单测（`>3` 文件或 `>150` 行）** | **外部编码执行器**（`<=20` 轮分片） | **本地仓库 / 隔离 Worktree** | 分阶段过测 + 全量 Diff |
| **核心安全 Auth Diff 或 `>=3` 张截图 / 幻灯片** | **风险门控审校 / 批量视觉 QA**（`<=16` 图） | **本地 / 后台轻量 Worker** | `PASS` / 纯文本缺陷清单 |
| **LoRA 训练、ComfyUI、Whisper、Cycles、4K 超分** | **主 Agent + `colab-offload`（`--route auto`）** | **Colab 显卡（`L4->A100` / `--attach` + 禁 T4 BF16）** | **`COLAB_RECEIPT_JSON` + 7/7 红队** |

### 认知分流轴 A：主从直出 vs 切片外包（[`rules/coding-executor.md`](rules/coding-executor.md) + [`AGENTS.md` 第 4 节](rules/AGENTS.md)）
- **小活别折腾**：`<=3` 文件且 `<=150` 行直接在主会话手术刀改完，省掉子代理启动税。
- **大活必须切片**：超 `3` 核心文件、超 `150` 行或跨层级改造，按串行流水线、接口锁死后的互不重叠并行分片、或先只读侦察再开写拆成 `<=20` 轮小任务。
- **大批量图片/PPT 隔离审计**：严禁把成批高清截图直接塞进主对话炸毁 KV-Cache，统一分流给后台视觉 QA（`<=16` 张/批）只吐修复清单。

### 算力分流轴 B：双轨零泄漏 Colab 云端显卡引擎

本地轻薄本跑 LoRA 微调、ComfyUI、Whisper large-v3 或 Blender Cycles 直接卡死；而官方 `colab-cli` 在申请 `L4`、`G4 96GB`、`A100`、`H100` 时动不动就爆上游 **HTTP `503`（`googlecolab/google-colab-cli#292`）**——更致命的是跑完忘记关机，一觉醒来白白烧光计算单元（`CCU`）。

**[算力卸载套件](skills/colab-offload/SKILL.md)把云端大显卡统一进分流流水线，变成防呆、零泄漏的本地子命令：**

![Two-Track Colab Cloud GPU Offload Workflow](assets/colab_offload_flow.png)

- **快活死守本地（`--route auto` AST 智能识别 `0s`）**：基于 AST 自动扫描依赖（`torch`、`transformers`、`vllm`、`diffusers`、`whisper`、`bpy`），纯本地脚本零冷启动直跑，且与云端吐出同构 JSON 回执。
- **一轨有序故障转移（`L4 -> A100` + T4 跑 BF16 硬拦截）**：默认 `--gpu L4,A100`（`L4 <=22GB -> A100 >22GB`），`COLAB_CLI_ASSIGN_RETRIES=0` 快速失败锁不空转，并在连接前后双阶段硬拦截用 `T4` 跑 BF16/现代模型（`25x` 慢速陷阱），除非显式传 `--allow-t4-bf16`。
- **二轨 Web-to-CLI 接管 + SSH 守卫（`L4` / `A100` 零 503 通道）**：浏览器点一次「连接」（~5 秒），运行 `python scripts/colab_offload.py --attach -s gpu`（[`colab_attach.py`](scripts/colab_attach.py) 直接收编现役代理令牌，**100% 绕开 `#292` HTTP 503**），随即切回 `about:blank` 防内核争抢。[`colab_ssh_guard.py`](scripts/colab_ssh_guard.py) 阻断未挂载时盲连 SSH 误开空机，[`colab_monitor.py`](scripts/colab_monitor.py) 负责实时显存与存活巡检。
- **防泄密 Merkle 同步 + 超时看门狗 + 机器回执**：[`colab_offload.py`](scripts/colab_offload.py) 基于 `ws_<sha256[:12]>` 缓存跳过重复上传，硬拦截 `.env`/`*.key`/`id_rsa*`/`token.json` 等密钥文件，并用 `--timeout 1800` + `SIGINT`/`SIGTERM` 信号捕获兜底 `colab stop`（确认 `orphan_sessions=0`），最终打印 `COLAB_RECEIPT_JSON` 直通第四层交付回执卡。
- **冷热三层存储与 Keep-Alive 分片直传（读写频率 × 文件体积 × 生命周期）**：[`colab_xfer.py`](scripts/colab_xfer.py)（已直接接入 `colab_offload.py`）通过 `requests.Session` 长连接池做 2 MiB 分片传输、401 令牌自动刷新、SHA-256 校验与 `colab-runtime-proxy-token=REDACTED` 日志脱敏，承接 `<20 MB` 热代码与 `~250 KB` 3×2 拼接质检图；`>50 MB` 可复用模型权重/母版/Checkpoint 沉淀在 Google Drive `/MyDrive/_colab_hub/{assets,weights,checkpoints,outputs}`；所有高并发计算 I/O 严禁跑在 Drive FUSE 盘上，全部在 `/content/work` 本地 NVMe SSD 暂存执行。

---

## 🔁 闭环自检 v2.3（Closed-Loop Doctor）、实时钩子与严苛生产遥测

![闭环体检与实时生命周期钩子扩展 v2.3](assets/closed_loop_doctor.png)

普通框架越用越臃肿，因为每次踩坑都在往 Prompt 里加字；**v2.3 把静态不变量与盘中 Token 损耗一并升维成零开销探针与实时熔断器**：
1. **9 项 100 分制闭环体检 v2.3（`scripts/harness_doctor.py`）**：一键机检全仓纯英文（规则/技能/钩子）、预算、技能卫生、`.md/.py/.mjs/.json` 全量脱敏、契约对齐、无静默降级接力 DryRun、Colab 7 项红队、严格 `source=="prod"` 遥测与 `18/18` 实时钩子单测。
2. **实时生命周期钩子（`hooks/hooks.json` + `scripts/harness_guard_hook.mjs`）**：严禁通配符 `*`（零热路径工具延迟）。包含 `SessionStart` 裸项目体检、`PreInvocation` 80%/90% 满窗接力与盘中（`inv>=2`）串行命令/读文件/空回合分桶纠偏，以及精准匹配 `"manage_task"` 的 `PreToolUse` 轮询硬熔断（同回合第 2 次查询直接 `deny`）。
3. **严格生产遥测账本（`scripts/telemetry_audit.py`）**：强过滤 `source == "prod"`（彻底剥离 `eval`/`dry_run` 噪声），核验通过率 `>=75%`、轻量卸载率 `>=25%`、异常率 `<=25%`（涵盖 `verify_failed` / `fence_violation` / `assertion_guard_failed`）及 `eq/ok` 账单产出比。

---

## 🛡️ 第 1 / 4 / 5 层 · 主驾控制面、信任边界与记忆生命周期

![AI-First 主驾与三闸门实证闭环图](assets/guardrail_lifecycle.png)

- **🧠 AI-First 主驾 + 3 闸门**：低风险可逆闭环全自动跑通，**只在「花钱/不可逆动作」「商业/审美分叉（`1/2/Go`）」「登录/物理卡点」叫你拍板**。
- **🏆 强制抄大佬作业 + 独立 3 条高维微教学卡片**：先核查头部方案再动手；每次非琐碎提案、路线决策或交付结尾强制独立输出 3 条精炼教学（*普通做法 vs 业内头部原语 | 最易踩的隐形坑 | 1 句话可迁移心法*）。
- **📋 硬交付 4 行回执卡 + 教学模块**：`对标来源 | 阶段产物 | 机器验真 | 风险与待拍板` 配独立 3 条高维微教学模块——彻底封死 AI “表演式合规”。
- **📈 15 条错题本 + 80% 满窗无损接力**：复利沉淀踩坑经验（[`lessons.md`](rules/lessons.md)），可机检规则自动升维进 Doctor 探针与盘中钩子，长会话达 `>=80%`（`~410K/512K`）自动经 [`handoff_new_chat.py`](scripts/handoff_new_chat.py) 无损换窗（继承当前模型，杜绝静默降级 `"flash"`）。

### 🔒 核心不变量 vs 可插拔扩展与安全红线

| 分类 | 模块组成 | 机械保障边界 |
| :--- | :--- | :--- |
| **核心不变量（常驻必选）** | `AGENTS.md`、`prompt-architect`、`harness_doctor.py` | 100% 纯英文规则（`<5 KB`）、4 行回执 + 3 条教学、2 次失败止损、0 敏感路径/密钥泄露 |
| **可插拔分流扩展** | `coding-executor.md`、`colab-offload/`、`telemetry_audit.py`、`handoff_new_chat.py` | 中立版编码分流与遥测审计、零 503 `L4->A100` 显卡卸载、标准库跨窗口接力 |
| **信任与隐私红线** | 密钥隔离 + `verify_colab_rules.py` | **严禁**向外部执行器发送 `.env`/API Key/Token；7/7 0-CCU 红队拦截；云端 100% `colab stop` |

---

## 📦 仓库全家桶清单（按五层架构分组）

| 所属层级 | 文件 | 体量 / 定位 | 核心战斗力 |
| :--- | :--- | :--- | :--- |
| **L1 · 控制** | [`rules/AGENTS.md`](rules/AGENTS.md) | **`<4.5 KB` SSOT 大脑** | AI-First 主驾、`prompt-architect` 触发、3 闸门、双轴分流入口、4 行回执卡与止损 |
| **L2 · 编译** | [`skills/prompt-architect/SKILL.md`](skills/prompt-architect/SKILL.md) | **v2.0 王牌编译器** | 8–12 术语升维、95 分探查刹车（`<=12` 规划/`<=15` 全局）、双轨落盘不刷屏 |
| **L2 · 编译** | [`skills/prompt-architect/schemas.md`](skills/prompt-architect/schemas.md) | **五大领域骨架** | 视频毫秒级 / 软件契约 / 3D 光学 / PCB 电气 / 商业研报全维度清单 |
| **L3 · 认知轴 A** | [`rules/coding-executor.md`](rules/coding-executor.md) | 编码分流与遥测规范 | 主从阈值（`<=3F & <=150L` 直出）+ 确定性围栏与 20 次滑动遥测账本 |
| **L3 · 认知轴 A** | [`scripts/telemetry_audit.py`](scripts/telemetry_audit.py) | 滚动遥测审计器 | 统计轻量级卸载率（`>=25%`）与 STALL/空转异常率（`<=25%`）+ `--self-test` |
| **L3 · 算力轴 B** | [`skills/colab-offload/SKILL.md`](skills/colab-offload/SKILL.md) | 云端显卡卸载手册 | `L4->A100` 策略、T4 禁 BF16 硬锁、Web 接管（`about:blank`）与零泄漏规范 |
| **L3 · 算力轴 B** | [`scripts/colab_offload.py`](scripts/colab_offload.py) | AST 分流 + 零泄漏器 | 本地/云端双态路由、`L4,A100` 故障转移、T4-BF16 硬拦截、Merkle 同步与 JSON 回执 |
| **L3 · 算力轴 B** | [`scripts/colab_xfer.py`](scripts/colab_xfer.py) | Keep-Alive 分片直传 | `requests.Session` 长连接池 2 MiB 分片、SHA-256 校验、401 自动刷新与代理令牌脱敏 |
| **L3 · 算力轴 B** | [`scripts/colab_attach.py`](scripts/colab_attach.py) | 零 503 接管桥 | 直接收编网页端现役运行时令牌进本地 `colab-cli`（绕开 `#292` 503） |
| **L3 · 算力轴 B** | [`scripts/colab_ssh_guard.py`](scripts/colab_ssh_guard.py) | Fail-Closed SSH 守卫 | 阻断未挂载或纯 CPU 会话误触 `colab ssh` 静默开空机 |
| **L3 · 算力轴 B** | [`scripts/colab_monitor.py`](scripts/colab_monitor.py) | 实时显存监控器 | 非阻塞巡检远端进程存活、GPU 显存与传输日志 |
| **L3 · 算力轴 B** | [`scripts/test_colab_fast_path.py`](scripts/test_colab_fast_path.py) | 8 项传输回归测试 | 覆盖分片直传、断流自动切块恢复、远端 PID 探活与超时重试 |
| **L4 · 信任门** | [`scripts/harness_doctor.py`](scripts/harness_doctor.py) | **100/100 体检 v2.3** | 9 维机检：纯英文、预算、技能卫生、全仓脱敏、契约同步、无降级接力、7 项红队、严苛遥测、18/18 实时钩子 |
| **L4 · 实时钩子** | [`hooks/hooks.json`](hooks/hooks.json) + [`harness_guard_hook.mjs`](scripts/harness_guard_hook.mjs) | **盘中零延迟护栏** | `SessionStart`、80%/90% 满窗门禁、盘中 `inv>=2` 合批纠偏、精准 `PreToolUse(manage_task)` 轮询硬熔断 |
| **L4 · 钩子单测** | [`scripts/test_hook.mjs`](scripts/test_hook.mjs) | **18/18 回归套件** | 覆盖满窗门禁、`<60%` 复位、盘中分桶去重、`PreToolUse` 放行/硬拦及同文本新回合重置 |
| **L4 · 红队** | [`scripts/verify_colab_rules.py`](scripts/verify_colab_rules.py) | **7 项 0-CCU 红队套件** | 验证 SSH 守卫、`L4,A100`、前后置 T4-BF16 拦截、`.env` 阻断与文档一致 |
| **L4 · 脚手架** | [`scripts/init_project_harness.py`](scripts/init_project_harness.py) | 1 秒项目初始化 | 自动探测 Node/Python/Rust/Go 校验命令、生成项目护栏并支持安全 `--git` 初始化 |
| **L5 · 模板库** | [`templates/project/`](templates/project) | 3 份项目启动模板 | 开箱即用的 `AGENTS.md`、`PROJECT_MAP.md`（`<=100` 行）与紧凑回执脚本 `verify_receipt.py` |
| **L5 · 记忆** | [`rules/lessons.md`](rules/lessons.md) | 10/15 硬上限 | 自进化复利错题本 + 可机检规则升维机制 |
| **L5 · 接力** | [`scripts/handoff_new_chat.py`](scripts/handoff_new_chat.py) | 跨平台 Python 3 | 80% 满窗自动跨会话接力脚本（默认继承当前模型，零静默降级） |
| **视觉图谱** | [`assets/`](assets) | **8 张暗黑高清图谱** | **v2.3 量化提升图谱**、雷达对比图、Token 经济图、五层架构图、编译流程图、Colab 双轨图、主驾闭环图、闭环体检 v2.3 图 |

---

> **如果你的 AI 还在“你推一步它动一步、轻重活全堵死在一个窗口或本地显卡上”，直接克隆这套 `AGY Harness Kit` 装上，顺手点个 ⭐ Star 彻底告别保姆式调 Prompt！**

## 📄 开源协议

[MIT](LICENSE) © 2026 [EdwardXIE6666](https://github.com/EdwardXIE6666)
