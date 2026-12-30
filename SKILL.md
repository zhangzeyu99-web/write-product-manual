---
name: write-product-manual
description: Write, simplify or update illustrated user manuals for apps, tools, Codex skills and team workflows. Use for 说明书、使用说明、操作手册、用户指南、上手教程 or requests to make an existing guide easier to follow. Verify examples, preserve working illustrations and links, and check Feishu delivery when requested. Excludes developer-only release runbooks.
---

# Write Product Manual

Produce a manual that a first-time user can execute without understanding the implementation. Treat source truth, current-version screenshots, local validation, remote readback, and delivery confirmation as separate acceptance gates.

## Write for the person doing the task

- Start with where to go and one useful action. Show an example they can copy, the result they should see and what to try if it fails. For a workflow, say who to ask, where the answer comes back and what still needs their decision.
- Use the reader's language. Keep exact button names. Explain unfamiliar terms once, at first use. Turn internal status and audit language into actions and consequences.
- For “简单点 / 人话一点”, cut repeated explanations first. Keep each useful picture next to its action, choices that matter, the difference between preview and saved changes, and the way back. Read the first screen cold. Can someone start without asking the author?

## Select the requested scope

- For a wording fix to an accepted manual, verify the changed fact and affected section. Reuse valid evidence from the same build and scope. Check linked steps and screenshots when they change.
- For an outline or draft, use only the relevant writing and evidence guidance. Identify gaps and label the draft. Do not publish it or mark the run complete.
- For a completed manual or a new release, use the gates below including current build evidence, necessary screenshots, manifest completion and the requested delivery readback. Validate the requested destination separately from sending a message.

For a wording-only edit, use [the existing-manual path](#updating-an-existing-manual). No new release, recapture or message is implied.

## Load only the references needed

- Read [evidence-and-screenshots.md](references/evidence-and-screenshots.md) before inspecting a product or capturing images.
- Read [manual-architecture.md](references/manual-architecture.md) before drafting.
- Read [feishu-delivery.md](references/feishu-delivery.md) only when the target is Feishu/Lark.
- Read [continuous-improvement.md](references/continuous-improvement.md) when updating this skill or closing a manual run with reusable findings.
- Read [case-studies.md](references/case-studies.md) when examples from the calculator or OBS overlay help resolve a design choice.

## Non-negotiable gates for final delivery

1. Verify the target version from the running product, package metadata, repository tag/commit, or release evidence. Never infer it from an old screenshot.
2. Derive instructions from real behavior. Use code, tests, UI inspection, package output, and existing accepted docs as evidence; do not turn a feature list into a manual.
3. Organize the manual around user tasks and visible success signals. Lead with the shortest successful path.
4. For visual products, use screenshots from the verified target version and wait for async assets, fonts, data, and previews to load. For non-visual products, use verified command/output examples or set the image requirement to zero; never invent screenshots.
5. Validate the local source before publishing. Validate the remote document after publishing. A successful write command is not delivery proof.
6. Keep document publication and message delivery as separate acceptance points. Read back both when the user asks to receive the manual.
7. Preserve unrelated worktree changes and keep temporary capture artifacts isolated.

## Full manual workflow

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

Pick the relevant parts of [manual-template.md](assets/manual-template.md). Omit empty or repetitive chapters. Possible sections:

1. one-minute quick start;
2. install or access;
3. interface orientation;
4. core task chapters in actual use order;
5. save, export, backup, or migration;
6. troubleshooting;
7. final checklist.

For each core task, plan one evidence image that answers “where do I click?” or “what does success look like?”. Prefer a few purposeful images over decorative coverage.

For a non-visual product, use verified examples and set `expected_images: 0`. A useful process diagram is a separate illustration. Keep and verify it even though no UI screenshot is required.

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

Capture reusable findings where the project expects them. Open an external issue only when expressly requested. Keep product-specific evidence private.

## Updating an existing manual

1. Read the latest document. Note its location, revision, pictures in order, captions, attachments, links and any linked headings. Keep a private before-copy.
2. For wording changes, edit in place. Retain working media. In Feishu, patch text **between** protected blocks using [feishu-delivery.md](references/feishu-delivery.md). Preserve incoming section links. Do not re-send an old message on an edit request.
3. Check the new text locally. After writing, compare like-for-like snapshots with `manual_quality_gate.py after.xml --preserve-from before.xml` or the equivalent inline Markdown files. Inspect the layout and follow the example. Update existing local copies in scope.
4. For version or behavior changes, compare with the documented version, verify affected paths on the new build and run the full delivery checks. When asked to keep an older picture, label the old state and explain the change beside it.

## Required handoff

Lead with a link to the finished manual and the main change. Mention any material gap, decision or requested delivery still outstanding. Keep build IDs, paths, check results and detailed evidence in the private run record unless requested.
