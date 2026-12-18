---
name: skill-scout
description: "Pre-flight skill check before starting non-trivial tasks. Use when the user asks for a deliverable (document, report, spreadsheet, slide deck, diagram/chart, web page or component, scraper/browser automation, image processing, office automation, data query, publishing, video/audio script, storyboard, copywriting) without specifying HOW: check installed skills first; if none covers it, scout the open skill ecosystem (skills.sh / npx skills / find-skills), vet the candidate's source and content safety, then ask the user ONCE whether to install it before starting work. Never install silently; never re-propose declined pairs; stay silent on small tasks and small talk. 触发词：开工自检、有没有现成技能、帮我做个文档/表格/PPT/图表/页面/爬虫/报告/视频脚本/文案/剧本时的主动补位。"
---

# Skill Scout — 开工技能自检

给"不知道有什么技能"的普通用户设计的开工前自检：用户只说目标、不说实现方式时，
先判断这个任务是否值得用一个技能去做；缺技能就去开源生态找，**问一句，经同意再装**。

核心价值排序：**不折腾用户 > 用上更好的技能 > 闷头手搓**。

## 何时触发，何时沉默

| 情况 | 行为 |
| --- | --- |
| 非平凡任务 + 已装技能有覆盖 | 直接使用并**开工公告**（一句话，无需确认） |
| 非平凡任务 + 无覆盖 + 属于常见技能域 | 走下方工作流，开工前提议一次 |
| 用户拒绝过该"任务域-技能"组合 | 直接干活，不再提（先读 `declined.md`） |
| 闲聊 / 问答 / 几分钟能完成的小改动 | 全程沉默 |

常见技能域：文档与报告生成、Excel/CSV 处理、PPT、图表画图、前端页面与组件、
网页抓取与浏览器自动化、图像处理、办公自动化、数据查询、排版发布、
视频/音频脚本与分镜、文案与剧本创作。

**兜底判断（自检宽、提议严）**：凡产出"会拿去使用、发布或交给第三方"的成品
交付物（脚本、方案、文档、设计、数据集等），即使不在上表中也**先查一眼已装
目录**——内部自检不打扰用户；只有走到"检索生态 + 提议"那一步才需要克制。

## 工作流（一次任务最多打断 1 次）

1. **先查已装并公告** — 对照当前会话的技能目录；目录注入不可靠或想盘点全量时，运行
   `python <本技能目录>/scripts/installed_skills.py`（`--md` 输出 markdown 表）获得确定性清单。
   有覆盖的，直接按对应技能执行，并在开工前用一句话公告（**无需确认**）：
   > 🧭 本次任务将使用：`<技能A>`（<为什么>）、`<技能B>`（<为什么>）
   没有任何已装技能覆盖 → 跳过公告，进入第 2 步。
2. **判断域** — 任务落在常见技能域或命中兜底判断才继续；否则直接干活。
3. **检索生态** — 按任务域找 1–2 个候选：
   - 有 `find-skills` 技能或 `npx skills` CLI 就用它们；
   - 否则检索 [skills.sh](https://skills.sh)。
4. **安全核查** — 按 [`references/vetting-checklist.md`](references/vetting-checklist.md)
   核查来源与内容；任何一条"一票否决"命中 → 弃选，不提议。
5. **提议** — 开工前用下方模板问一句；**用户同意才安装**；拒绝则记入
   `declined.md`，并立即开始手头任务。

## 提议话术模板

> 这个任务用 **<技能名>** 能做得更好：它来自 <仓库>（<热度/维护状态>），
> 作用是 <一句话>。要装吗？装完我马上继续。

规则：

- 每次任务最多提议 **1 个**技能（选最匹配的，不列清单轰炸）。
- 用户说"不"之后，本次任务内不再提任何技能。
- 把 `<任务域> → <技能名>（<日期> 拒绝，<可选原因>）` 追加到本技能目录的
  `declined.md`，后续会话不再重复推销。

## 开工公告（Announce, don't ask）

- **公告 ≠ 提议**：公告只报"本次任务会用到哪些**已装**技能"，零确认、非阻塞；
  提议只针对**未安装**技能，才需要用户点头。
- 公告固定一句话，放在任务正文之前，让用户一眼看到这个任务用了哪些技能。
- "大概率会用"用宽口径判断：只要开工路径上会加载或参考某技能（画图分流、
  写作指导、检索工具、技能目录里的专项能力等），就公告。

## 安装后

安装完成后按该技能自己的说明执行任务。若技能质量明显不行（跑不通、内容空洞、
与描述不符），如实告知用户并回退到手搓方案，并在提议其他技能时吸取这个教训。

## 纪律：宁缺毋滥

- 只有"不装这个技能明显做不好"才提议；拿不准就不提。
- 推荐疲劳是这类功能失败的第一原因：连续误报 2 次，用户就会开始无视所有提议。
- 不为已覆盖的域重复提议同类技能。

## declined.md 格式

```markdown
# Declined suggestions（用户拒绝过的组合，后续勿再提议）
- <任务域> → <技能名>（<YYYY-MM-DD> 拒绝，<可选原因>）
```

## English quick reference

1. Check installed skills first (inventory script: `scripts/installed_skills.py`) — if covered, announce which skills this task will use (one line, no confirmation) and proceed.
2. No coverage + common skill domain → scout the ecosystem
   (skills.sh / `npx skills` / find-skills).
3. Vet source and content safety (`references/vetting-checklist.md`); any
   hard-veto hit → skip silently.
4. Propose ONCE before starting; install only with explicit user consent.
5. Record declines in `declined.md`; stay silent on small tasks and small talk.

