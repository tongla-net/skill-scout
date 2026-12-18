<div align="center">
  <img src="assets/banner-hero.png" alt="skill-scout — the right skill, every time work begins" width="100%"/>
</div>

# skill-scout

English | [简体中文](README.zh-CN.md)

**The right skill, every time work begins** — an agent meta-skill for ordinary
users. Just say "help me make X": whenever work starts — and whenever the plan
changes mid-course — the agent checks whether an installed skill can do it
better; if not, it scouts the open skill ecosystem, **asks you once, and
installs only with your consent**.

> Why: the biggest friction in the skill ecosystem isn't the lack of skills —
> it's **not knowing they exist**. `find-skills` ranking #1 on skills.sh
> (millions of installs) proves discovery is the bottleneck. skill-scout
> upgrades "you ask first" into "the agent proactively checks, proposes,
> and installs with consent".

## What problem does it solve

| Without skill-scout | With skill-scout |
| --- | --- |
| You must already know a skill exists | Agent checks coverage automatically before work |
| Unknown skills → agent hand-rolls, quality is luck | No coverage → agent scouts the open ecosystem for candidates |
| Installing = mystery box, unknown contents | Proposals show source, stars, purpose — you approve before install |
| Recommendations get annoying, you endure | One decline is remembered, never re-proposed |
| Needs evolve mid-task (a design request in the middle of coding) | Pivot = re-check — the new goal gets the same scouting, no discount |

## Workflow

```text
Task received
  │
  ├─ Covered by an installed skill? ──→ use it (announce in one line, no confirmation)
  │
  ├─ Small task / chitchat? ─────────→ just do it, stay silent
  │
  └─ No coverage + deliverable-type domain?
        │
        ├─ Scout the ecosystem (skills.sh / npx skills / find-skills)
        ├─ Vet safety (source + content, hard-veto rules)
        └─ Ask once before starting: "skill X would do this better — install?"
              ├─ yes → install, then continue the task
              └─ no  → log to declined.md, hand-roll immediately
```

## Mid-task pivots

Needs evolve during long sessions — you didn't plan to make a diagram when the
task started. On any **pivot signal**, the new goal is treated as a **new task**
and re-checked (installed skills announced, missing ones proposed; the
interruption budget resets per pivot):

- **New subtask** — "also…", "and one more thing…"
- **Deliverable-type switch** — code → diagram/table/PDF, text → image/video
- **Rework** — "redesign it / different style / this looks off, redo"
- **Unrelated new topic**

Wording-level tweaks don't trigger a re-check.

## Coverage (pre-flight checklist, 12 domains)

| Domain | Typical tasks |
| --- | --- |
| Writing | reports/papers/resumes/contracts/proposals, meeting notes, weekly updates, emails, blogs/tutorials/press |
| Translation | bilingual translation, long-text polishing, style rewriting (deliverables) |
| Data & sheets | Excel/CSV processing, cleaning & analysis, SQL, data visualization |
| Slides & publishing | PPT/slide decks, posters/banners/covers, web demos, layout & publishing, SEO copy |
| Charts & diagrams | statistical charts, architecture/flow/sequence diagrams, mind maps, Gantt/roadmaps |
| Design & visuals | logos/icons/illustrations, UI/UX & frontend components, image processing (bg removal, ID photos, compression), brand kits |
| Audio/video | video scripts/storyboards, subtitles, podcast scripts, voiceover copy, shot lists |
| Web & research | online search/deep research, web scraping, browser automation, social media content, dynamic pages |
| File formats | PDF read/merge/split/OCR, Word generation, Markdown conversion, format conversion |
| Everyday lookups | weather, train tickets, maps/navigation, company registries, meeting management, music |
| Dev assistance | code review/PR review, Chrome extensions, network device configs, K8s/deploy troubleshooting |
| Office & collab | ticket-system sync, scheduling, bulk email handling |

Beyond the list, a fallback rule: any task producing a deliverable "that will be
used, published, or handed to someone else" gets a silent peek at the installed
catalog first.

## Install

### Option 1: as a skill (recommended)

Works with any SKILL.md-compatible agent (DSH, Claude Code, Codex, ...).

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

The installer auto-detects agents present on your machine (`.dsh` / `.claude` /
`.codex`) and copies the skill into their skill directory; re-run with
`-Force` / `--force` to update. Manual clone-into-the-skill-dir works too.

That's it: the agent will run the pre-flight check automatically before
non-trivial tasks.

### Option 2: zero-dependency global rule

Paste [`AGENTS-RULE.md`](AGENTS-RULE.md) into your agent's global instructions
file (DSH `~/.dsh/AGENTS.md`, Claude Code `CLAUDE.md`, etc). Same behavior,
always in context — more reliable than trigger-based loading, ideal if you
just want it to work.

## Project structure (and why there is so little code)

```text
skill-scout/
├── SKILL.md                        # the skill: trigger description + workflow + proposal script
├── AGENTS-RULE.md                  # zero-dependency version: paste into global instructions
├── references/vetting-checklist.md # candidate-skill safety checklist (hard-veto rules)
├── scripts/installed_skills.py     # inventory of installed skills: deterministic list
├── scripts/vet_skill.py            # candidate risk scan: 0-100 score + veto detection
├── install.sh / install.ps1        # one-command installer (auto-detects .dsh/.claude/.codex)
└── declined.md / proposal-log.jsonl # decline memory + proposal audit log
```

Skills come in two kinds: **judgment/process skills** (the payload is
instructions for the agent — the agent itself is the runtime) and
**deterministic-output skills** (SVG generation, document conversion, large
data lookup — anything where LLMs are unreliable needs code). skill-scout's
core is the "should I propose?" judgment, so its body is instructions; the two
steps that must be deterministic — inventorying installed skills
(`installed_skills.py`) and scanning candidate risk (`vet_skill.py`) — are code.
Everything else stays judgment.

## Design discipline (why it won't annoy you)

1. **Max one interruption per task**, before work starts — never mid-task.
2. **Installation always requires user approval** — third-party skills are
   instructions injected into your agent (a supply-chain risk); never install
   silently. Proposals show the source repo, popularity and purpose.
3. **Declines are remembered** — declined "domain → skill" pairs go into
   `declined.md` and are never re-proposed.
4. **Restraint over spam** — propose only when not installing clearly hurts.
   Recommendation fatigue is the #1 killer of features like this.

## FAQ

**Q: Will it pitch skills for every task?**
No. Self-checks run wide — every deliverable-type task silently peeks at the
installed catalog (12 domains: writing/translation, data/SQL, slides/posters,
charts/diagrams, design/image, audio/video scripts, web research/scraping,
PDF/OCR/format conversion, everyday lookups, dev assistance, office collab) —
but proposals are strict: only when not installing clearly hurts. Chitchat,
Q&A and small tweaks stay fully silent.

**Q: Are proposed skills safe?**
Before proposing, candidates are scanned with
[`scripts/vet_skill.py`](scripts/vet_skill.py) (0-100 risk score) and
[`references/vetting-checklist.md`](references/vetting-checklist.md); any
hard-veto hit → skipped silently. Even after vetting, you approve before
anything is installed.

**Q: What if a new need pops up mid-task (e.g., a design request in the middle of coding)?**
Pivot = re-check. New subtasks ("also…"), deliverable-type switches (code →
diagram/PDF), and "redo it differently" signals all make the agent re-run the
check for the new goal — announce installed skills, propose missing ones
(max 1 per pivot). Wording-level tweaks don't trigger.

**Q: Why announce when using already-installed skills?**
Announcing costs zero confirmations and zero interruptions — what you want is
to *see* which skills a task uses. Only **uninstalled** skills go through the
"propose → approve → install" flow.

**Q: Relationship with find-skills?**
Complementary. find-skills answers when *you* ask; skill-scout shows up before
you know to ask — and its scouting step reuses find-skills when installed.

**Q: Which agents are supported?**
Any agent that supports the SKILL.md convention (name + description
triggering): DSH, Claude Code, Codex, and more. No skill mechanism? Use
Option 2, the global-rule version.

## License

[MIT](LICENSE)
