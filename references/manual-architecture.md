# Manual architecture

## Reader contract

Assume the reader knows the goal but not the product vocabulary. Let the first page produce a meaningful result. Explain concepts only when they unblock the next action.

## Choose the document layer

Do not force every audience into one file:

| Layer | Purpose | Keep out |
|-|-|-|
| README quick entry | Positioning, download/access, shortest start, links to deeper docs | Full troubleshooting history and release internals |
| End-user manual | Complete task path, screenshots, success signals, recovery, backup | Build pipeline, commit history, private delivery evidence |
| Maintainer/release runbook | Versioning, validation, packaging, rollback, publishing | Beginner-facing explanations already covered by the manual |

When the user asks for a “说明书” without another qualifier, default to the end-user manual and add or update README links only when that is in scope.

## Default chapter pattern

Use this five-part pattern for a core task:

1. State the outcome.
2. Give numbered actions with exact UI labels.
3. Show one real screenshot near the relevant action.
4. State the visible success signal.
5. Add the most likely mistake and recovery.

## Information order

| Priority | Content |
|-|-|
| P0 | One-minute path to first success |
| P1 | Repeated daily workflow |
| P1 | Data safety, saving, export, backup, and recovery |
| P2 | Advanced controls and variants |
| P2 | Troubleshooting based on observed failures |
| P3 | Internal concepts or implementation notes |

Exclude P3 unless the user must understand it to operate or verify the product.

## Writing rules

- Use verbs and exact labels: “点‘同步到 OBS’”, not “进行同步操作”.
- Keep one action per numbered step.
- Put prerequisites before the step, not inside a late warning.
- Use tables for mappings and repeated settings; use prose for decisions and caveats.
- State boundaries: what an export includes and what it does not include.
- Distinguish selection, execution, save, sync, export, and publish when the product treats them differently.
- Turn vague warnings into recovery: symptom → check → action → success signal.
- Prefer one complete example over several abstract examples.

## Update rules

When updating a manual, compare:

- version strings and package names;
- labels and navigation;
- defaults, limits, dimensions, URLs, and file locations;
- save/sync/export semantics;
- screenshots and troubleshooting behavior.
- public image/download links, badges, checksums, and external asset lifecycle;
- privacy boundaries between public guidance and internal handoff/delivery evidence.

Replace screenshots when the documented area changed, even if the written step did not.
