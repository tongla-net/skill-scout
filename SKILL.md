---
name: skill-scout
description: "Pre-flight skill check before starting non-trivial tasks. Use whenever the user asks for a deliverable an installed skill might cover — documents/reports/resumes/contracts/meeting notes/emails, translation, spreadsheets/data analysis/SQL, slides/posters, PDF handling/OCR, Word generation, format conversion, charts/diagrams/architecture/mind maps, logos/icons/illustrations/brand kits, UI & frontend, image processing, web scraping/browser automation/online research, video scripts/storyboards/subtitles/copywriting, publishing/SEO, office automation, weather/travel/enterprise/meeting/music lookups, code review, Chrome extensions, network configs — without specifying HOW: check installed skills first (inventory script provided), announce usage in one line (no confirmation), and if uncovered, scout the ecosystem (skills.sh / npx skills / find-skills), vet with the bundled risk scanner, then ask ONCE to install. Never install silently; never re-propose declined pairs; silent on chat/Q&A/small tweaks. 触发词：开工自检、有没有现成技能，以及用户要\"做个/写个/查个/翻译/画个/处理\"任何成品交付物时的主动补位（报告/简历/合同/纪要/邮件/表格/PPT/海报/PDF/图表/架构图/Logo/插画/网页/爬虫/视频脚本/文案/翻译/调研/天气/车票）。"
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

### 常见技能域（自检覆盖清单）

| 域 | 典型任务举例 |
| --- | --- |
| 文档写作 | 报告/论文/简历/合同/标书/BP、会议纪要、周报日报、邮件与商务信函、博客/教程/新闻稿 |
| 翻译润色 | 中外互译、长文润色、风格改写（要交付成品的场合） |
| 数据表格 | Excel/CSV 处理、数据清洗与分析、SQL 查询与建模、数据可视化 |
| 演示发布 | PPT/幻灯片、海报/banner/封面、网页 demo、排版发布、SEO 文案 |
| 图表图示 | 统计图表、架构图/流程图/时序图、思维导图、甘特图/路线图 |
| 设计视觉 | Logo/图标/插画、UI/UX 与前端页面组件、图像处理（抠图/证件照/压缩/格式转换）、品牌 VI |
| 音视频 | 视频脚本/分镜、字幕、播客脚本、配音文案、剪辑素材清单 |
| 网络信息 | 联网搜索/深度调研、网页抓取、浏览器自动化、社交媒体内容、动态渲染页面 |
| 文件格式 | PDF 读写/合并/拆分/OCR、Word 生成、Markdown 转换、格式互转 |
| 生活查询 | 天气、火车票、地图/导航、企业工商信息、会议管理、音乐点播 |
| 开发辅助 | 代码审查/PR 评审、Chrome 扩展、网络设备配置、K8s/部署排障 |
| 办公协作 | 工单系统同步、日程管理、批量邮件处理 |

**不触发**（沉默）：闲聊与问答、纯代码实现（用户没要交付物格式）、语法错别字
修正、几分钟能直接完成的小改动。

**兜底判断（自检宽、提议严）**：凡产出"会拿去使用、发布或交给第三方"的成品
交付物（脚本、方案、文档、设计、数据集等），即使不在上表中也**先查一眼已装
目录**——内部自检不打扰用户；只有走到"检索生态 + 提议"那一步才需要克制。

## 工作流（一次任务最多打断 1 次；转向视为新任务，预算重算）

1. **先查已装并公告** — 对照当前会话的技能目录；目录注入不可靠或想盘点全量时，运行
   `python <本技能目录>/scripts/installed_skills.py`（`--md` 输出 markdown 表）获得确定性清单。
   有覆盖的，直接按对应技能执行，并在开工前用一句话公告（**无需确认**）：
   > 🧭 本次任务将使用：`<技能A>`（<为什么>）、`<技能B>`（<为什么>）
   没有任何已装技能覆盖 → 跳过公告，进入第 2 步。
   即使宿主已自动加载了某个匹配技能（目录直接命中），也照常公告，让用户看得见。
2. **判断域** — 任务落在常见技能域或命中兜底判断才继续；否则直接干活。
3. **检索生态** — 按任务域找 1–2 个候选：
   - 有 `find-skills` 技能或 `npx skills` CLI 就用它们；
   - 否则检索 [skills.sh](https://skills.sh)。
4. **安全核查** — 先跑 `python <本技能目录>/scripts/vet_skill.py <候选目录>`（`--json`
   机器可读）拿 0-100 风险分与命中项；再用 [`references/vetting-checklist.md`](references/vetting-checklist.md)
   人工复核模式扫不出的语义类风险。任何"一票否决"命中（脚本或人工）→ 弃选，不提议。
5. **提议** — 开工前用下方模板问一句；**用户同意才安装**；无论结果如何，向本技能目录的
   `proposal-log.jsonl` 追加一行记录（格式见下）；拒绝则同时记入 `declined.md`，
   并立即开始手头任务。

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

## 任务转向：重新自检（Mid-task pivot re-check）

长会话里需求会进化——开工时没想到后面要做图、做表、做页面。**检测到转向信号，
就把转向后的目标当作新任务重新自检**：

转向信号（任一命中）：
- **新增子任务**："顺便…"、"另外再…"、"还要一个…"
- **产出物类型切换**：代码 → 图/表格/PDF，文本 → 图像/视频
- **返工修正**："重新设计/换一种风格/不好看重做"
- **无关新话题开场**（与当前任务无关的新请求）

行为：重新执行工作流第 1-2 步（先查已装并公告；缺且属于常见域 → 检索 + 提议）。
**打断预算按新任务重新计算**：每次转向最多 1 次提议。
仅措辞润色、错别字级别的微调不算转向，不触发。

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

## proposal-log.jsonl 格式

每次提议（无论结果）追加一行 JSON，作为审计与调优数据：

```json
{"date":"2026-12-18","domain":"视频脚本","candidate":"xxx","source":"https://github.com/...","action":"proposed","note":""}
```

`action` 取值：`proposed`（已提议，等答复）/ `installed`（同意并已安装）/
`declined`（拒绝，同步记入 declined.md）/ `rolled-back`（装后回退）。

## English quick reference

1. Check installed skills first (inventory script: `scripts/installed_skills.py`) — if covered, announce which skills this task will use (one line, no confirmation) and proceed.
2. No coverage + deliverable-type task (see domain matrix: documents, data, slides,
   diagrams, design, audio/video, web research, file formats, lookups, dev-aid, collab)
   → scout the ecosystem (skills.sh / `npx skills` / find-skills).
3. Vet source and content safety — run `scripts/vet_skill.py <candidate-dir>` for a
   0-100 risk score, then apply `references/vetting-checklist.md`; any hard-veto hit → skip silently.
4. Propose ONCE before starting; install only with explicit user consent. Log every
   proposal in `proposal-log.jsonl`; declines also go to `declined.md`.
5. Record declines in `declined.md`; stay silent on small tasks and small talk.
6. Mid-task pivot (new subtask, deliverable-type switch, "redo it differently")
   → treat as a new task: re-run steps 1-2; the one-proposal budget resets.

