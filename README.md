<div align="center">
  <img src="assets/mark.svg" width="110" alt="skill-scout logo"/>
</div>

# skill-scout

**开工技能自检** —— 一个面向普通用户的 agent 元技能：你只管说"帮我做个 XX"，
agent 开工前会自己判断有没有现成的技能能做得更好；缺就去开源技能生态找，
**问你一句、经你同意再装**。

> 为什么做这个：技能生态最大的摩擦不是没有技能，而是**你不知道有技能**。
> `find-skills` 能成为 skills.sh 排名第一的技能（百万级安装），恰恰证明
> "发现"是这个生态的第一瓶颈。skill-scout 把"用户主动问"升级成
> "agent 主动查、主动提议、经同意再装"。

## 它解决什么问题

| 没有 skill-scout | 有 skill-scout |
| --- | --- |
| 你必须自己知道"有个技能能干这个" | agent 开工前自动判断需不需要技能 |
| 不知道有什么技能 → agent 闷头手搓，质量看运气 | 无覆盖时自动检索开源生态，找到候选 |
| 装技能 = 盲盒，不知道装的是什么 | 提议时展示来源、热度、作用，你点头才装 |
| 被推荐烦了只能一直忍 | 拒绝一次就记住，不再重复推销 |

## 工作流

```text
接到任务
  │
  ├─ 已装技能有覆盖？ ──→ 直接用对应技能
  │
  ├─ 小任务/闲聊？ ────→ 直接干活，全程沉默
  │
  └─ 无覆盖 + 常见技能域？
        │
        ├─ 检索生态（skills.sh / npx skills / find-skills）
        ├─ 安全核查（来源 + 内容，一票否决制）
        └─ 开工前问一句："用 XX 技能能做得更好，要装吗？"
              ├─ 装 → 装完继续任务
              └─ 不装 → 记入 declined.md，立即开始手搓
```

## 覆盖范围（自检清单 12 大类）

| 域 | 典型任务举例 |
| --- | --- |
| 文档写作 | 报告/论文/简历/合同/标书/BP、会议纪要、周报日报、邮件信函、博客/教程/新闻稿 |
| 翻译润色 | 中外互译、长文润色、风格改写（交付成品场合） |
| 数据表格 | Excel/CSV 处理、数据清洗分析、SQL 查询建模、数据可视化 |
| 演示发布 | PPT/幻灯片、海报/banner/封面、网页 demo、排版发布、SEO 文案 |
| 图表图示 | 统计图表、架构图/流程图/时序图、思维导图、甘特图/路线图 |
| 设计视觉 | Logo/图标/插画、UI/UX 与前端组件、图像处理（抠图/证件照/压缩）、品牌 VI |
| 音视频 | 视频脚本/分镜、字幕、播客脚本、配音文案、剪辑素材清单 |
| 网络信息 | 联网搜索/深度调研、网页抓取、浏览器自动化、社交媒体、动态渲染页面 |
| 文件格式 | PDF 读写/合并/拆分/OCR、Word 生成、Markdown 转换、格式互转 |
| 生活查询 | 天气、火车票、地图导航、企业工商信息、会议管理、音乐点播 |
| 开发辅助 | 代码审查/PR 评审、Chrome 扩展、网络设备配置、K8s/部署排障 |
| 办公协作 | 工单系统同步、日程管理、批量邮件处理 |

清单之外还有兜底：凡"会拿去使用、发布或交付"的成品任务都先查一眼已装目录。

## 安装

### 方式一：作为技能安装（推荐）

适用于支持 SKILL.md 规范的 agent（DSH、Claude Code、Codex 等）。

```bash
# macOS / Linux
git clone https://github.com/tongla-net/skill-scout.git
cd skill-scout && ./install.sh
```

```powershell
# Windows PowerShell
git clone https://github.com/tongla-net/skill-scout.git
cd skill-scout; powershell -ExecutionPolicy Bypass -File install.ps1
```

安装脚本自动探测本机已有的 agent（`.dsh` / `.claude` / `.codex`）并装入其技能目录；
更新时加 `-Force` / `--force`。也可以手动 clone 后把仓库内容拷到对应技能目录。

之后正常使用即可：agent 会在非平凡任务开工前自动触发自检。

### 方式二：零依赖全局指令（不装任何东西）

把 [`AGENTS-RULE.md`](AGENTS-RULE.md) 的内容直接贴进你的全局指令文件
（DSH 的 `~/.dsh/AGENTS.md`、Claude Code 的 `CLAUDE.md` 等）。
效果相同，且不依赖技能触发机制——常驻规则可靠性更高，适合"只要能用就行"的场景。

## 项目结构（以及为什么代码这么少）

```text
skill-scout/
├── SKILL.md                        # 技能本体：触发描述 + 工作流 + 话术模板
├── AGENTS-RULE.md                  # 零依赖版：贴进全局指令即可生效
├── references/vetting-checklist.md # 候选技能安全核查清单（一票否决制）
├── scripts/installed_skills.py     # 已装技能盘点：确定性清单，避免模型漏报
├── scripts/vet_skill.py            # 候选技能风险扫描：0-100 分 + 一票否决检测
├── install.sh / install.ps1        # 一键安装（自动探测 .dsh/.claude/.codex）
└── declined.md / proposal-log.jsonl # 拒绝记忆 + 提议审计日志
```

技能分两类：**判断/流程型**（本体是给 agent 的说明书，agent 就是运行时）和
**确定性产出型**（SVG 生成、文档转换、大数据检索——LLM 不可靠的部分才需要代码）。
skill-scout 的核心是"该不该提议"的判断，所以主体是指令；两个必须确定性的环节
——盘点已装技能（`installed_skills.py`）和扫描候选风险（`vet_skill.py`）——
交给了代码，其余判断留给模型。

## 设计纪律（为什么它不会烦人）

1. **一次任务最多打断 1 次**，且在开工前问，不在干活中途打断。
2. **安装必须用户批准**——第三方技能本质是注入给 agent 的指令，属于供应链风险，
   绝不静默安装。提议时展示来源仓库、热度与作用。
3. **拒绝有记忆**——拒绝过的"任务域-技能"组合记入 `declined.md`，不再重复推销。
4. **宁缺毋滥**——只有"不装明显做不好"才提议；推荐疲劳是这类功能死亡的第一原因。

## FAQ

**Q：它会不会什么任务都来推销技能？**
不会。内部自检从宽——凡"成品交付物"类任务都会先查一眼已装目录（这一步不打扰任何人）：
自检清单覆盖 12 大类——文档写作/翻译润色、数据表格/SQL、演示海报、图表图示、设计视觉/图像处理、
音视频脚本、联网调研/抓取、PDF/OCR/格式转换、生活查询（天气/车票/企业信息）、开发辅助/代码审查、
办公协作等；提议从严：只有"不装明显做不好"才会开口问。
闲聊、问答、小改动全程沉默。

**Q：安装的技能安全吗？**
提议前会按 [`references/vetting-checklist.md`](references/vetting-checklist.md)
核查来源与内容，命中一票否决直接弃选；即便通过核查，也要你点头才装。

**Q：用已装技能时为什么还要公告一句？**
公告零确认、不打断——你要的是"看得见这个任务用了什么技能"，而不是被询问。
只有**未安装**技能才走"提议 → 用户批准 → 安装"流程；已装技能用一句话公告直接开工。

**Q：和 find-skills 什么关系？**
互补。find-skills 是"你问它答"的被动检索；skill-scout 是"agent 主动查、主动提议"
的开工前自检，检索环节会优先复用已装的 find-skills。

**Q：支持哪些 agent？**
任何支持 SKILL.md 规范（name + description 触发）的 agent 都能用技能版；
不支持技能机制的，用方式二的全局指令版。

## License

[MIT](LICENSE)

---

**English**: skill-scout is a pre-flight skill check for agent users who don't know
what skills exist. Before starting a non-trivial task, the agent checks installed
skills, scouts the open skill ecosystem if nothing covers it, vets candidates for
source and content safety, and asks the user ONCE whether to install — never
silently, never re-proposing declined pairs, silent on small tasks.
Drop this repo into your agent's skills directory (SKILL.md-compatible agents)
or paste `AGENTS-RULE.md` into your global instructions file.
