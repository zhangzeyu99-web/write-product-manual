---
name: write-product-manual
description: Create, update, and deliver beginner-friendly end-user product manuals from verified builds, source code, real product evidence, and delivery readback. Use when Codex is asked to 写说明书、使用说明、操作手册、用户指南、上手教程, or an onboarding guide for an app, website, desktop tool, game tool, or command-line product, especially when the result must use current-version evidence, plain language, concrete examples, Feishu/Lark publishing, or a repeatable SOP with quality gates. Do not use for a developer-only release runbook unless an end-user manual is also in scope.
---

# Write Product Manual

Produce a manual that a first-time user can execute without understanding the implementation. Treat source truth, current-version screenshots, local validation, remote readback, and delivery confirmation as separate acceptance gates.

## Load only the references needed

- Read [evidence-and-screenshots.md](references/evidence-and-screenshots.md) before inspecting a product or capturing images.
- Read [manual-architecture.md](references/manual-architecture.md) before drafting.
- Read [feishu-delivery.md](references/feishu-delivery.md) only when the target is Feishu/Lark.
- Read [continuous-improvement.md](references/continuous-improvement.md) when updating this skill or closing a manual run with reusable findings.
- Read [case-studies.md](references/case-studies.md) when examples from the calculator or OBS overlay help resolve a design choice.

## Non-negotiable gates

1. Verify the target version from the running product, package metadata, repository tag/commit, or release evidence. Never infer it from an old screenshot.
2. Derive instructions from real behavior. Use code, tests, UI inspection, package output, and existing accepted docs as evidence; do not turn a feature list into a manual.
3. Organize the manual around user tasks and visible success signals. Lead with the shortest successful path.
4. For visual products, use screenshots from the verified target version and wait for async assets, fonts, data, and previews to load. For non-visual products, use verified command/output examples or set the image requirement to zero; never invent screenshots.
5. Validate the local source before publishing. Validate the remote document after publishing. A successful write command is not delivery proof.
6. Keep document publication and message delivery as separate acceptance points. Read back both when the user asks to receive the manual.
7. Preserve unrelated worktree changes and keep temporary capture artifacts isolated.

## Workflow

### 1. Establish the run contract

Discover missing facts from the workspace before asking the user. Record:

- product name and exact version;
- intended reader and their starting state;
- target layer: README quick entry, end-user manual, or maintainer/release runbook;
- supported platform and delivery format;
- source-of-truth paths, build/package, and accepted prior docs;
- primary user outcome;
- publishing target and whether message delivery is required.

Copy [run-manifest.yaml](assets/run-manifest.yaml) into a temporary run directory and fill it with evidence paths and acceptance criteria. Stop only when the version, product, or external target remains materially ambiguous after inspection.

Set `product.visual` explicitly. For a non-visual product, set it to `false`, keep `expected_images: 0`, set the runtime and screenshot gates to `not-required`, and record the verified evidence substitute in `screenshot_exemption`. Keep `delivery.status: draft` until every applicable local, remote, and message gate passes.

If no release/tag version exists, use a reproducible snapshot identifier such as `git describe --always --dirty` plus the full commit and dirty-file boundary. Label it as a snapshot, never as a released version.

### 2. Inspect the product as a user

Run or open the exact target build. Reproduce the main task from a clean or beginner-like state. Build a task map with:

- prerequisite;
- action;
- visible success signal;
- common mistake;
- recovery action.

Confirm labels, limits, defaults, file locations, dimensions, and URLs from the current product. Mark every unsupported claim as unresolved instead of guessing.

Cross-check version-sensitive claims across package metadata, UI, README, changelog, tag/commit, installer name, checksum, and delivery copy when those artifacts exist. Keep private tokens, delivery traces, and internal handoffs out of a public manual or repository.

### 3. Design the manual and screenshot plan

Use the structure in [manual-template.md](assets/manual-template.md). Default order:

1. one-minute quick start;
2. install or access;
3. interface orientation;
4. core task chapters in actual use order;
5. save, export, backup, or migration;
6. troubleshooting;
7. final checklist.

For each core task, plan one evidence image that answers “where do I click?” or “what does success look like?”. Prefer a few purposeful images over decorative coverage.

For a non-visual product, delete image placeholders from the copied template and set `expected_images: 0`; use verified commands and outputs instead.

### 4. Capture and inspect real screenshots

Follow [evidence-and-screenshots.md](references/evidence-and-screenshots.md). Capture from the packaged app or verified release build when possible. Reject images with:

- a version mismatch;
- unloaded assets, blank avatars, checkerboards, spinners, or stale data;
- clipped text, secrets, unrelated personal data, or debug overlays;
- a state that contradicts the surrounding instruction.

Annotate only when the target is not visually obvious. Keep the original and the annotated derivative distinct.

If a visual product cannot be run or captured, a local draft may be handed off only as explicitly incomplete. Set runtime and screenshot gates to `blocked`, state which claims came from source/tests, and do not publish or describe it as a completed manual.

### 5. Draft for execution

Write the action first, then the reason. Use the exact UI label. Give concrete examples using safe, reproducible data. Add a visible success signal after each risky or multi-step action.

Avoid:

- marketing claims and implementation history;
- unexplained jargon;
- repeating every option before the first successful result;
- generic warnings without a recovery step;
- stating that an input action triggers behavior when the user must click, save, sync, or confirm separately.

### 6. Run local gates

Save the source as UTF-8. Resolve the loaded skill folder explicitly; do not assume the product repository contains this script. For a Chinese visual manual, run:

```powershell
$manualSkillDir = "<absolute path of the loaded write-product-manual skill>"
py -3 -X utf8 (Join-Path $manualSkillDir "scripts\manual_quality_gate.py") <manual.md> --expected-version <version> --min-images <count> --require-cjk --forbid-template-placeholders
```

Add `--required-keyword` once per critical term. Omit `--require-cjk` for a non-Chinese manual. Use `--min-images 0` for a non-visual product and explain the evidence substitute in the manifest. If working under `D:\codex`, also run the workspace CJK gate required by `AGENTS.md` when the output is Chinese. Re-read generated YAML/XML/Markdown with strict UTF-8 decoding. Fix every hard failure before any external write.

Validate the run manifest during drafting:

```powershell
py -3 -X utf8 (Join-Path $manualSkillDir "scripts\manifest_quality_gate.py") <run-manifest.yaml>
```

The result may be structurally valid while `completion_ready` remains `false`. Before claiming final delivery, set `delivery.status: complete` and run the same command with `--require-complete`; fix every reported gate instead of editing the result manually.

### 7. Publish and read back

For Feishu/Lark, follow [feishu-delivery.md](references/feishu-delivery.md) and the installed `lark-doc`, `lark-drive`, and `lark-im` skills. Prefer stable paragraphs, headings, lists, tables, callouts, and images. If a rich component disappears silently, replace it with a stable component and re-fetch.

Verify independently:

- title and version;
- required headings and keywords;
- image count and placement;
- table/checklist presence;
- Chinese text and links;
- visual layout in the rendered page;
- delivered message text and document link.

After readback, update the manifest gate fields, set `delivery.status: complete`, and run `manifest_quality_gate.py --require-complete`. Treat a nonzero exit code or `completion_ready: false` as an unfinished delivery.

Do not report completion until all required acceptance points pass or a blocker is stated precisely.

### 8. Close and improve

Preserve the final source, manifest, screenshot list, validation output, remote URL, and readback evidence in a private run/evidence location. Do not commit raw manifests, private URLs/tokens, screenshots with personal data, or delivery traces to the public skill repository. Remove or quarantine only the temporary files created by the run.

Record reusable failures using [continuous-improvement.md](references/continuous-improvement.md). Open a repository issue when a failure should change the skill, template, or validator. Keep product-specific facts out of the generic workflow unless they recur across runs.

## Updating an existing manual

Diff the new release against the documented version. Update only affected tasks, facts, screenshots, examples, and troubleshooting entries. Re-run the full version, screenshot, local, remote, and delivery gates; unchanged chapters do not waive readback.

## Required handoff

Report:

- manual title and version;
- local source and package paths;
- remote document URL when applicable;
- screenshot count and source build;
- runtime UI and screenshot gate results, or the explicit non-visual-product exemption;
- local gate results;
- remote structure/visual readback results;
- message delivery/readback result;
- unresolved risks and the next improvement issue, if any.
