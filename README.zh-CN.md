<div align="center">

# ⚡ AGY Harness Kit v2.0

### **裸跑 AI 只是个唯唯诺诺的实习生；装上这套外骨骼，它直接接管全局当 CTO。**

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![Prompt Architect](https://img.shields.io/badge/核心王牌-Prompt%20Architect%20v2.0-cyan.svg)](skills/prompt-architect/SKILL.md)
[![SSOT Rules](https://img.shields.io/badge/总控大脑-%3C%204.8%20KB%20唯一真相-indigo.svg)](rules/AGENTS.md)
[![Colab Offload](https://img.shields.io/badge/云端算力外挂-双轨%20Colab%20零泄漏-amber.svg)](skills/colab-offload/SKILL.md)
[![Zero Drift](https://img.shields.io/badge/Agent%20Markdown-100%25%20纯英文防幻觉-blue.svg)](rules/AGENTS.md)
[![Cross Platform](https://img.shields.io/badge/Python%203-Win%20%7C%20macOS%20%7C%20Linux-teal.svg)](scripts/harness_doctor.py)

**[English](README.md)** | **简体中文**

<br/>

![Bare AI vs AGY Harness Kit v2.0 实测对比](assets/benchmark.png)

</div>

---

## 🔥 实话实说：裸跑大模型有多菜，装上之后就有多离谱

> **别再沉迷调那几句“请你认真思考”的玄学提示词了！真正拉开 10 倍产出代差的，是「Harness Engineering（工程护栏系统）」+「顶级工业级规格编译引擎」。**
>
> 别人家裸跑最强模型：你甩一句模糊需求，它顺着你的坑往下跳，吐一篇正确的废话博客、不读一行本地代码日志、不给任何可量化参数，最后还得你自己猜、自己踩坑、自己来回返工 5 轮烧光额度。
>
> **装上 AGY Harness Kit v2.0 之后**：你只管丢一句 **5 个字的垃圾大白话**，不到 `4.8 KB` 的 SSOT 控制面 + 王牌 **[`prompt-architect`](skills/prompt-architect/SKILL.md)** 引擎会当场接管全局——**先纠偏你的蠢假设、再查业内大佬 SOTA 打法、实测本地文件与真实日志、编译出该领域 Top 1% 导演/主程级的量化 Master Spec**，最后只给你递一张 **10 秒就能回 `1/2/Go` 的老板决策卡**，干完活拿着机器实跑证据来交差！

### 📊 6 维标准化量化评测：裸跑 AI vs. AGY Harness Kit v2.0

同一套旗舰模型底座，完全相同的 1 句话大白话，零人工引导：

| 评测维度 | 专业量化指标 | 🤡 裸跑 AI（无框架） | ⚡ **装上 AGY Harness Kit v2.0** | 量化提升幅度 |
| :--- | :--- | :---: | :---: | :---: |
| **D1 · 复杂任务解决率** | SWE-sweep `Pass@1` | `12.8%` | **`39.0%`** | **`+26.2 pp (3.05×)`** |
| **D2 · 规格维度召回率** | 领域 Schema 必填维覆盖 | `15.4%` (`2/13`) | **`100.0%` (`13/13`)** | **`+84.6 pp (6.5×)`** |
| **D3 · 约束参数密度** | 单任务可量化参数/契约数 | `~6 params` | **`48+ params`** | **`8.0×` 信息密度** |
| **D4 · 一手实证检索** | 文件 / 真实日志 / SOTA 核查 | `0 checks` | **`19–50 checks`** *（审计 62 份真日志）* | **零盲猜开工** |
| **D5 · 机器验真覆盖率** | 实跑凭证与体检门禁 | `0%`（`0 cmds`） | **`100%`** *（5 行硬回执 + `100/100` 体检）* | **无凭证不放行** |
| **D6 · 上下文与缓存经济性** | 常驻体积 · Cache 命中 · 限流 | 无约束 / 聊天刷屏 | **`4.13 KB` · `91%–93.5%` · `10s` 简报** | **`-71.3%` 无效新输入** |

<br/>

![Token 与 KV-Cache 经济性实测图](assets/token_economics.png)

---

## 👑 v2.0 核武器：`skills/prompt-architect`（全网最狠的提示词降维打击引擎）

外头 99% 的“提示词优化器”，说白了就是给你加几个“请高清、专业、精致、一丝不苟”的废话形容词。**在 [`prompt-architect`](skills/prompt-architect/SKILL.md) 眼里，一切没有参数的形容词都是编译错误。**

1. **💀 消灭一切水词，强行升维 8–12 个行业硬核术语**：
   - 把你口中的“做顺滑一点、高级一点”，瞬间翻译成 `Spring Damper Physics`、`Kinetic Typography`、`-14.0 LUFS`、`Idempotency Key`、`Impedance Matching`——直接唤醒大模型训练分布里最顶级的专家脑区。
2. **📐 五大领域天花板骨架（[`schemas.md`](skills/prompt-architect/schemas.md)）按死每一个细节**：
   - **做视频/动效**：直接干到 `00.000s @ 60fps` 逐毫秒帧表、`spring(1,180,22)` 物理公式、`>18:1` WCAG 色彩面板、FFmpeg 侧链压低四层音轨（`-14 LUFS`）与双遍盲审门禁；
   - **做软件/Agent 架构**：先统计一手日志/源码基线，再给出 TypeScript 接口契约、Hooks 状态机、量化 SLO、安全权限锁与 4 套可直接开跑的 `Proof Harness` 验证脚本；
   - 同理原生内置 **视觉/3D/CAD**、**硬件/PCB/机器人**、**商业战略/PPT** 完整维度矩阵。
3. **⚡ 双轨分离，绝不在聊天框吐垃圾刷屏**：
   - **Surface A（给老板看）**：纠偏结论 + `1/2` 路线利弊 + 2–3 个大白话选择题，10 秒拍板；
   - **Surface B（给下游执行端看）**：超过 40 行的完整 Master Spec **自动落盘成独立 `.md` 规格文件并附链接**，既不拿上万字长文把人看吐，又能让后续 `pi-coder`/子代理照着蓝图一次成型、零返工！
4. **🛑 95/100 帕累托探查硬刹车（`<= 15` 次封顶）**：
   - 严禁 AI 在规划阶段一头钻进 `node_modules/`、`site-packages/`、`dist/` 里自我感动式翻源码，直取核心 bottlenecks，花极少 Token 与时间直接输出 95 分可投产蓝图。

<br/>

![Prompt Architect 双轨编译全景图](assets/prompt_architect_flow.png)

---

## 🔥 凭什么说这套系统比常规配置猛十倍？

1. **🧠 AI-First 主驾协议（人当老板，只在 3 个闸门介入）**：再也不当低效传话筒。AI 发现你的初始想法次优会直接叫停并给 3 倍好路线，可逆试错自己一口气跑通，**只在「花钱/不可逆动作」「商业/审美分叉（`1/2/Go`）」「登录/物理卡点」叫你拍板**。
2. **🏆 强制先抄业内大佬作业 + 高维微教学**：凡有优化空间先核查头部实战方法与最新文档，每次交卷顺带用 2–3 行大白话点透 *“普通做法 vs 业内头部打法差在哪”*，用一次你就白嫖一次行业认知升级。
3. **📋 无凭证不放行（5 行交付回执卡）**：`对标来源 | 阶段产物 | 机器验真 | 风险与待拍板 | 高维微教学`——命令跑过多少退码几、改了哪些文件、有没有真过测试，全写在明面上，彻底封死 AI “表演式合规”。
4. **📈 自进化错题本 `lessons.md` + `PROJECT_MAP.md`**：骂过一次的坑永久写进护栏（硬上限 15 条自动合并淘汰），大项目常驻 `<= 100` 行架构地图，新开窗口 1 秒满血进入状态。
5. **⚡ 默认 `"flash"` 极速接力 + 1 秒机械体检**：修掉了自动交接脚本默认走 `pro` 触发 `xhigh` 思考档的隐形烧额漏洞，配合纯 Python 标准库 [`harness_doctor.py`](scripts/harness_doctor.py) 1 秒体检规则体积、0 中文漂移、敏感路径泄露。

<br/>

![AI-First 主驾与三闸门实证闭环图](assets/guardrail_lifecycle.png)

---

## 🌩️ 零泄漏白嫖云端大显卡：双轨 Colab 算力卸载

本地轻薄本跑 LoRA 微调、ComfyUI、Whisper 或 Blender Cycles 直接卡死；而官方 `colab-cli` 在申请 `L4`、`G4 96GB`、`A100`、`H100` 时动不动就爆上游 **HTTP `503`（`googlecolab/google-colab-cli#292`）**——更致命的是跑完忘记关机，一觉醒来白白烧光计算单元（`CCU`）。

**`agy-harness-kit` 直接把云端大显卡变成一条防呆、零泄漏的本地子命令：**

![Two-Track Colab Cloud GPU Offload Workflow](assets/colab_offload_flow.png)

- **一轨极速 CLI（`CPU` / `T4` ~17 秒冷启动）**：自带 `COLAB_CLI_ASSIGN_RETRIES=0` 快速失败锁，绝不在 503 重试死循环里空转。
- **二轨 Web-to-CLI 接管（`L4` / `G4 96GB` / `A100` / `H100` 零 503 通道）**：网页点一次「连接」（~5 秒），再执行 `python scripts/colab_offload.py --attach -s gpu`——`colab_attach.py` 直接把现役代理令牌注入本地 `colab-cli` 会话库，**100% 绕开官方 `#292` HTTP 503 故障**。
- **铁血 `0.00 CCU/hr` 零泄漏关机**：自动把 `--upload` 目录打包解压到 `/content/work/`，注入 `--pip` / `--env` 并拉回 `--download` 产物；全程用 `try ... finally` 兜底，哪怕脚本崩了或超时，也强制执行 `colab stop` + `colab sessions`（确认 0 残留）+ `colab usage` 审计。

---

## 🏗️ 五层架构全景

![AGY Harness Kit 五层架构大图](assets/architecture.png)

---

## 📦 仓库全家桶清单

| 文件 | 体量 / 定位 | 核心战斗力 |
| :--- | :--- | :--- |
| [`rules/AGENTS.md`](rules/AGENTS.md) | **`< 4.8 KB` SSOT 大脑** | 总控核心：AI-First 主驾、触发 `prompt-architect`、3 闸门、5 行回执卡、止损与接力 |
| [`skills/prompt-architect/SKILL.md`](skills/prompt-architect/SKILL.md) | **v2.0 王牌 Skill** | Top-1% 多维量化规格编译器 + 95 分探查刹车 + 双轨落盘不刷屏 |
| [`skills/prompt-architect/schemas.md`](skills/prompt-architect/schemas.md) | **五大领域骨架** | 视频毫秒级 / 软件契约 / 3D 光学 / PCB 电气 / 商业研报全维度清单 |
| [`rules/lessons.md`](rules/lessons.md) | 硬上限 15 条 | 自进化复利错题本模板 |
| [`rules/coding-executor.md`](rules/coding-executor.md) | 可选编码分流规则 | 中立版主从阈值（`<=3` 文件且 `<=150` 行直出，大重构/并行外包） |
| [`scripts/handoff_new_chat.py`](scripts/handoff_new_chat.py) | 跨平台 Python 3 | 默认走 `"flash"` 极速省额的自动跨会话接力脚本 |
| [`skills/colab-offload/SKILL.md`](skills/colab-offload/SKILL.md) | 云端显卡外挂 | 双轨 `T4` CLI 与 Web 接管 `L4/G4/A100` 算力卸载手册 + 三点零泄漏验收 |
| [`scripts/colab_offload.py`](scripts/colab_offload.py) | 零泄漏卸载器 | 自动打包上传、远程执行、拉回产物、崩溃也强制 `colab stop` 关机 |
| [`scripts/colab_attach.py`](scripts/colab_attach.py) | 零 503 接管桥 | 直接收编网页端现役运行时令牌进本地 `colab-cli`（绕开 `#292` 503） |
| [`scripts/harness_doctor.py`](scripts/harness_doctor.py) | 1 秒机械体检 | 强制检查规则大小、0 中文漂移、路径/密钥脱敏与 DryRun 健康度 |
| [`assets/`](assets) | 6 张暗黑高清图谱 | 6 维雷达对比图、双轨编译流程图、Token/缓存图、AI 主驾闭环图、Colab 双轨图与五层架构图 |

---

## ⚡ 30 秒极速武装你的 AI

```bash
# 1. 克隆仓库
git clone https://github.com/EdwardXIE6666/agy-harness-kit.git
cd agy-harness-kit

# 2. 将 rules/ 与 skills/prompt-architect/ 放入你的 Agent 全局配置目录
#    （Antigravity 插件 rules/+skills/、Claude Code、Cursor 或项目根目录）
#    可选：在 rules/AGENTS.md 中修改 <USER_LANGUAGE> 与 <USER_ADDRESS>

# 3. 1 秒跑通机械护栏体检（确认 FAIL = 0）
python scripts/harness_doctor.py --rules-dir rules --strict

# 4. （可选）本地 Dry-Run 预演双轨 Colab 云端算力卸载（0 计费）
python scripts/colab_offload.py --gpu T4 --dry-run scripts/harness_doctor.py
```

> **如果你的 AI 还在“你推一步它动一步、一问细节就瞎猜”，直接克隆这套 `AGY Harness Kit v2.0` 装上，顺手点个 ⭐ Star 让更多玩家彻底告别保姆式调 Prompt！**

---

## 📄 开源协议

[MIT](LICENSE) © 2026 [EdwardXIE6666](https://github.com/EdwardXIE6666)
