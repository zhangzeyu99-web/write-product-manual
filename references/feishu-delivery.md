# Feishu delivery

Use the installed Lark skills as the command authority. This reference defines the acceptance sequence and known manual-writing failures.

## Sequence

1. Run `lark-cli doctor` and `lark-cli auth status --json --verify`; reuse valid user authorization.
2. Read `lark-shared`, `lark-doc`, the document create/update reference, style reference, and `lark-im` references required by the intended operations.
3. Validate the local source before creating or overwriting a document.
4. Create or update with stable components first.
5. Fetch the outline and full content immediately after the first write.
6. Insert images, then move them next to their captions or target chapters if the API appends them.
7. Fetch again and verify title, version, headings, keywords, image count, tables, and checklists.
8. Open the rendered document for visual inspection when layout matters.
9. Send the document link only when requested.
10. Read back the sent message and verify its title, version, URL, and Chinese text.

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
