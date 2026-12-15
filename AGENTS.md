# AGENTS.md — Kin (WebGL2 / Web Audio / JavaScript / PyTorch)

This is Tarık's **Kin** project. The
brain is `D:/TarikOS`; read it for anything outside this project. House rules, who Eko is, the
last record of this project and due reminders arrive at session start by user-level hooks (Claude
and Codex alike); principles arrive with the user-level instruction file. If that context is
missing or cut, read the sources: `D:/TarikOS/850-Companion 🔮/Kurallar.md` (house rules),
`Core.md` and `Kisilik.md` next to it (identity, Tarık's patterns), and `D:/TarikOS/AGENTS.md`
(where things live in the brain). Skills are global, so never copy them here. A rule in this
file stays consistent with the house rules; a deliberate exception is stated here explicitly.

**How this project runs** (PRINCIPLES #7, Project lane): ideas and notes go in `notes.md`, and
anything v1 doesn't need goes under *Backlog* → `compass` if the approach is open → Blueprint
(`docs/blueprint.md`, `blueprint` skill) → v1, the simplest complete version, in waves: `plan-wave` writes the next
wave (every v1 feature ready to run at once), `otopilot` runs it → Tarık looks at each wave and the next is chosen together.
After v1, growth comes from what the running product showed.

**Where things go.** A folder is created the first time something belongs in it, never as an
empty skeleton; when a topic outgrows `notes.md`, it moves to its own file in the matching folder
and `notes.md` keeps a one-line link.

- `notes.md`: goal, ideas, *Backlog* (not shipped history: that is `CHANGELOG.md`).
- `references/`: material Tarık brings (brief, rubric, PDFs, links, sample data); read, not edited.
- `design/`: the visual source of truth (`design/screens.html` prototype and its screenshots), a
  `design/DESIGN.md` holding the look's decisions, `design/references/` and `design/deviations.md`. UI
  work follows the `arayuz` skill (`D:/TarikOS/.brain/skills/arayuz/SKILL.md`) on Tarık's house look:
  `D:/TarikOS/.brain/skills/tasarim/references/DESIGN.md` + `DESIGN-app.md`, never copied here;
  only its code tokens (`tokens.css` or `tarik_theme.dart`) are copied, unchanged, into the app's
  theme folder. Slides, cards and video follow `tasarim`.
- `reports/`: research, `compass` and spike write-ups, otopilot reports and `screens/`; dated, input not decisions.
- `docs/`: `blueprint.md` (the plan: what v1 is, stack, layout, decisions), long specs, and
  `docs/TASKS_INDEX.md`.
- `tasks/`: task files, only when `plan-wave` writes them.

## Kin at a glance

One drawn spine, two swimmers, an encounter driven by real strokes. For this challenge Tarık delegated creative decisions and requested a sealed reveal after all rounds.

- Read docs/blueprint.md before changing behavior. Start a resumed session with STATE.md.
- Open Kin.html to play, index.html to develop. Runtime in src, production and acceptance in tools, recorded outputs in qa.
- Gate from root with python tools/check.py, then independent acceptance in a clean clone.

## Constraints
Keep playback local. No personal data, paid generation or publishing. One GPU job at a time. Follow the challenge quota and resume rules in STATE.md.
