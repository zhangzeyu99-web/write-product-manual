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

## Pick the reader's first question

| Reader asks | Open with | Follow with |
| --- | --- | --- |
| How do I use this app? | One real task, the entry point and the exact control | What appears, how to save or undo and what happens if they leave |
| What do I say to this assistant? | One copyable request with the actual input and a stopping point | A worked example of the reply and one follow-up that changes only part of it |
| Which conversation do I open? | Choose by the result the reader wants | One ambiguous case, the correct destination and where the result returns |
| Can you simplify this manual? | Get the first useful action on screen before background detail | Keep working examples and visuals. Collapse duplicate explanations and remove internal process narration |

For Chinese guides use ordinary questions as headings. “发到哪里？” and “选错了怎么改？” help a reader find a task. For example, replace “完成配置持久化并验证回显” with “点‘保存’，关掉再打开。刚改的名字还在，就存好了。” Only name controls and outcomes that have been verified.

Keep one case from start to finish. If two actions sound similar but have different effects, show both outcomes in that case. Put the picture beside the decision it clarifies. Let the caption point out what to compare, without repeating the whole step.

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

- Use direct verbs and exact labels, for example “点‘同步到 OBS’”.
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

Check the guide as a first-time reader. Hide the headings and ask whether the first example still tells you where to begin, what to try and how to tell it worked. Cut any paragraph that only restates the previous step. Keep important limits, irreversible consequences and recovery steps.

Refresh screenshots when the documented area changes. If a user asks to keep an original, retain it as a clearly labelled comparison and show the current state separately.
