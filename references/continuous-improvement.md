# Continuous improvement

## Close every run with evidence

Record:

- product/version and manual revision;
- reader task and delivery target;
- source artifacts inspected;
- screenshots planned, accepted, and rejected;
- local hard failures and fixes;
- remote omissions or layout problems and fixes;
- delivery/readback result;
- elapsed time by evidence, capture, drafting, publishing, and repair.

Run `scripts/manifest_quality_gate.py <run-manifest.yaml> --require-complete` before closing. A valid draft with `completion_ready: false` is evidence of an unfinished run, not a delivery success.

## Promote a finding only when reusable

Change the skill, template, or validator when one of these is true:

- the same failure appears in two products;
- the failure can silently produce a false completion claim;
- a deterministic check can prevent it cheaply;
- the user explicitly identifies a recurring quality problem.

Keep one-off product facts in the run manifest or product repository.

## GitHub issue format

Open one issue per reusable failure with:

- observed behavior;
- affected product/version;
- evidence path or redacted trace;
- why the current SOP missed it;
- proposed skill/template/script change;
- regression prompt or fixture;
- acceptance test.

Use the repository issue form when available. After a fix, forward-test the skill on a fresh product task without leaking the expected answer.

## Versioning

- Patch: wording, examples, or stricter checks without changing the workflow.
- Minor: new reusable phase, reference, template, or compatible script option.
- Major: changed input/output contract or delivery acceptance semantics.
