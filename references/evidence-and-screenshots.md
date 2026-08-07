# Evidence and screenshots

## Source hierarchy

Use the strongest available evidence in this order:

1. packaged target build or deployed target version;
2. automated UI tests and release evidence from that version;
3. current source code and configuration;
4. accepted manual for the previous version;
5. user recollection or inference.

Resolve conflicts upward. Record the evidence path or URL for every version-sensitive claim.

## Task map

For each task, record:

| Field | Question |
|-|-|
| Starting state | What must already be open, installed, or selected? |
| Action | What exact label does the user click or enter? |
| Success signal | What visible state proves it worked? |
| Common mistake | What is the likely novice error? |
| Recovery | What exact action restores a good state? |
| Evidence | Which build, test, source path, or screenshot proves this? |

## Screenshot plan

Name images in task order: `01-quick-start.png`, `02-core-task.png`, and so on. Record target version, capture source, window size, state setup, and ready signal.

For every accepted image, add a manifest entry with at least:

```yaml
- path: "screenshots/01-quick-start.png"
  target_version: "v1.2.3"
  source_build: "release tag, package SHA, or full commit"
  status: "accepted"
```

Use a readiness condition instead of a fixed short delay. Examples:

- all images report complete and non-zero natural size;
- loading text/spinner disappears;
- expected count reaches the target;
- local service health is green;
- preview and output show the same state.

Capture the whole product only for orientation. Crop to the relevant area for detailed steps. Do not show the same image repeatedly unless each occurrence answers a different question.

## Annotation rules

- Use numbered markers for multi-step images.
- Use a single outline or arrow for one target.
- Keep labels outside important UI text.
- Do not cover success signals.
- Preserve an unannotated original for audit.
- Avoid decorative arrows, gradients, or stickers.

## Screenshot acceptance

Reject the image when any answer is “no”:

- Does it display the documented version or a version-neutral state verified from that version?
- Are all async assets loaded?
- Is the action target readable?
- Does the screenshot match the written starting state?
- Is the success signal visible?
- Is sensitive or irrelevant personal data absent?
- Does the surrounding chapter need this image?
