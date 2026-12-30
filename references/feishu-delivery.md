# Feishu delivery

Use the installed Lark skills as the command authority. This reference defines the acceptance sequence and known manual-writing failures.

## Sequence

1. Run `lark-cli doctor` and `lark-cli auth status --json --verify`; reuse valid user authorization.
2. Read `lark-shared`, `lark-doc`, the document create/update reference, style reference, and `lark-im` references required by the intended operations.
3. Validate the local source before creating or overwriting a document.
4. Create with stable components, or use the in-place edit procedure below.
5. Fetch the outline and full content immediately after the first write.
6. Put new images by the relevant action. Retain existing images, attachment cards and linked headings on wording edits.
7. Fetch again and verify title, version, headings, keywords, image count, tables, and checklists.
8. Open the rendered document for visual inspection when layout matters.
9. Send the document link only when requested.
10. Read back the sent message and verify its title, version, URL, and Chinese text.

## Edit a guide without losing its pictures

1. Fetch the current outline and full XML with block IDs. Keep the exact content string in a private UTF-8 file. Check the URL, revision, captions, media tokens, download links and section links. A chat's active tab may show a different guide.
2. For text changes, keep the original document. Patch only changed paragraphs or adjacent text blocks. Stop each range before an image, attachment, embedded resource or heading linked from another document. Use the current revision and re-fetch changed blocks before the next edit. Resolve concurrent edits from the latest copy.
3. Compare before/after XML fetched with the same options. From the skill folder run `python scripts/manual_quality_gate.py after.xml --preserve-from before.xml`. Use original cloud XML on both sides, never a local image path against an uploaded token. Compare local Markdown separately. The check reports media order and link targets. Check inbound section IDs, captions, working downloads and image placement separately.
4. Inspect the rendered guide or export. Look for a heading without its steps, a table header isolated from the rows, a blank final page, or an image separated from the text it explains. Fix affected sections only. Do not resend a message or change permissions without a request.

## Stable-first components

Prefer headings, paragraphs, numbered lists, bullets, tables, callouts, quotes, links, checkboxes, and images.

Treat buttons, complex grids/columns, nested code blocks, or unusual rich combinations as provisional. Feishu may accept the request but silently omit a block or truncate the following section. Detect this only through readback.

When a block disappears:

1. isolate the smallest failing block;
2. replace buttons with links or plain action text;
3. replace grids with tables or headings;
4. replace code blocks containing complex user data with quotes, tables, or plain paragraphs;
5. write the replacement as a small block-level update;
6. fetch and verify the repaired section before continuing.

## Acceptance evidence

Keep separate evidence for:

- local UTF-8/format gate;
- document create/update response;
- document structure readback;
- rendered visual review;
- message send response;
- message readback.

Never substitute one for another. A document URL is not proof that its body or images survived parsing.
