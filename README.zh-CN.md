<div align="center">

# ⚡ AGY Harness Kit

### **别再手搓几百行保姆级提示词了！给你的 AI Agent 直接装上一套「5 层硅谷核动力外骨骼」**

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)
[![SSOT Rules](https://img.shields.io/badge/规则体积-%3C%3D%205%20KB%20唯一真相-indigo.svg)](rules/AGENTS.md)
[![Zero Drift](https://img.shields.io/badge/Agent%20Markdown-100%25%20纯英文防幻觉-blue.svg)](rules/AGENTS.md)
[![Cross Platform](https://img.shields.io/badge/Python%203-Win%20%7C%20macOS%20%7C%20Linux-teal.svg)](scripts/harness_doctor.py)
[![Harness Engineering](https://img.shields.io/badge/工程范式-Harness%20Engineering-amber.svg)](#五层架构全景)

**[English](README.md)** | **简体中文**

<br/>

![AGY Harness Kit 五层架构大图](assets/architecture.png)

</div>

---

## 🚀 为什么说这套「外骨骼」降维打击普通玩法？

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

### 🔥 五大逆天黑科技拆解

1. **🧠 全自动 `Reframe + Sharpen` 提示词编译器**：绝不让你写专业术语或底层命令。后台自动把模糊大白话翻译成精确领域标准，直接从最原始的一手文件开工；能靠试跑实验定夺的技术选型 AI 自己测完推荐；小活直接出 v1，大活先给 10 秒可拍板的默认方案再全量开干。
2. **🎯 纯英文零幻觉 SSOT 总控大脑**：所有写给 AI 看的 `.md`（规则、技能、任务书、项目地图）强制精简英文，直接命中大模型原生训练分布、杜绝翻译漂移并疯狂省 Token；同时和你对话依然用流畅中文。
3. **🛡️ 冷酷的「无实证不完工」门禁与反水货（Anti-Slop）**：自动清理多余水货注释和无意义的防御代码。代码必须拿到真实测试通过输出；文档/PPT 必须渲染看图清净遮挡截断溢出；视频/视觉必须过首帧与低清草稿才准渲高清。
4. **📈 越用越强的自进化复利记忆（`lessons.md` + `PROJECT_MAP.md`）**：你每纠正一次习惯或踩一次坑，AI 自动浓缩 1 行写入错题本（硬封顶 15 条、自动合并淘汰旧项永不膨胀）；大项目自动维护 `<=100` 行架构地图，新开对话 1 秒进入状态。
5. **🩺 零常驻开销的机械硬护栏（`harness_doctor.py` + `handoff_new_chat.py`）**：纯 Python 3 标准库实现，不占后台内存，1 秒查清规则体积、中文污染、敏感路径泄露和自动接力链路是否全部健康。

---

## 🏗️ 五层架构全景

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

## 📦 仓库文件一览

| 文件 | 体量 / 定位 | 核心作用 |
| :--- | :--- | :--- |
| [`rules/AGENTS.md`](rules/AGENTS.md) | `< 5 KB` SSOT 大脑 | 开箱即用的唯一总控规则：提示词编译、实证门禁、止损与上下文接力 |
| [`rules/lessons.md`](rules/lessons.md) | 硬上限 15 条 | 自进化复利错题本模板 |
| [`rules/coding-executor.md`](rules/coding-executor.md) | 可选编码分流规则 | 中立版主从阈值（`<=3` 文件且 `<=150` 行直出，大重构/并行外包） |
| [`scripts/handoff_new_chat.py`](scripts/handoff_new_chat.py) | 跨平台 Python 3 | 零复制粘贴自动创建干净接力新对话 |
| [`scripts/harness_doctor.py`](scripts/harness_doctor.py) | 1 秒机械体检 | 强制检查规则大小、0 中文漂移、路径/密钥脱敏与 DryRun 健康度 |
| [`assets/architecture.png`](assets/architecture.png) | `2720×1530` 大图 | 五层架构高清全景图 |

---

## ⚡ 30 秒极速起飞

```bash
# 1. 克隆仓库
git clone https://github.com/EdwardXIE6666/agy-harness-kit.git
cd agy-harness-kit

# 2. 将 rules/AGENTS.md 与 rules/lessons.md 放进你的 Agent 全局规则目录
#    （如 Antigravity 插件 rules/、Claude Code 的 CLAUDE.md 或仓库根目录）
#    可选：在 rules/AGENTS.md 里把 <USER_LANGUAGE> 改成 Chinese 等你的偏好语言

# 3. 运行 1 秒机械护栏体检
python scripts/harness_doctor.py --rules-dir rules --strict
```

> **如果这套「核动力外骨骼」帮你省下了大把调试和重写提示词的时间，欢迎点个 ⭐ Star 让更多折腾 AI 的朋友一步到位起飞！**

---

## 📄 开源协议

[MIT](LICENSE) © 2026 [EdwardXIE6666](https://github.com/EdwardXIE6666)
