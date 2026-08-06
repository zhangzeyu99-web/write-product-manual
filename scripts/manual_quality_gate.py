#!/usr/bin/env python3
"""Deterministic local quality gate for product manual source files."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


MOJIBAKE = ("\ufffd", "\u00e6\u00b5\u2039\u00e8\u00af\u2022", "\u00e4\u00bd", "\u00ef\u00bc", "????")
UNFINISHED = ("TODO", "TBD")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--expected-version")
    parser.add_argument("--min-images", type=int, default=0)
    parser.add_argument("--required-keyword", action="append", default=[])
    parser.add_argument("--require-cjk", action="store_true")
    parser.add_argument("--forbid-template-placeholders", action="store_true")
    return parser.parse_args()


def visible_source(text: str) -> str:
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    text = re.sub(r"(?ms)^\s*(```|~~~).*?^\s*\1\s*$", "", text)
    return text


def markdown_image_targets(text: str) -> list[str]:
    return [match.group(1).strip() for match in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", text)]


def local_image_failures(manual_path: Path, targets: list[str]) -> list[str]:
    failures: list[str] = []
    for target in targets:
        normalized = target.split(maxsplit=1)[0].strip("<>")
        parts = urlsplit(normalized)
        if parts.scheme in {"http", "https", "data"} or normalized.startswith("#"):
            continue
        local_path = Path(unquote(parts.path))
        if not local_path.is_absolute():
            local_path = manual_path.parent / local_path
        if not local_path.is_file():
            failures.append(f"content.missing_local_image:{normalized}")
    return failures


def exact_version_present(text: str, version: str) -> bool:
    pattern = rf"(?<![0-9A-Za-z.]){re.escape(version)}(?![0-9A-Za-z.])"
    return re.search(pattern, text) is not None


def main() -> int:
    args = parse_args()
    failures: list[str] = []
    facts: dict[str, object] = {"path": str(args.path)}

    try:
        raw = args.path.read_bytes()
    except OSError as exc:
        print(json.dumps({"ok": False, "failures": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1

    if b"\x00" in raw:
        failures.append("encoding.null_byte")

    try:
        source = raw.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        print(json.dumps({"ok": False, "failures": [f"encoding.utf8:{exc}"]}, ensure_ascii=False, indent=2))
        return 1

    text = visible_source(source)
    failures.extend(f"encoding.mojibake:{marker}" for marker in MOJIBAKE if marker in source)
    failures.extend(f"content.unfinished:{marker}" for marker in UNFINISHED if re.search(rf"\b{marker}\b", text))

    if args.forbid_template_placeholders and re.search(r"\{\{[A-Za-z_][A-Za-z0-9_.-]*\}\}", text):
        failures.append("content.template_placeholder")

    if args.require_cjk and not re.search(r"[\u3400-\u9fff]", text):
        failures.append("content.missing_cjk")

    if args.expected_version and not exact_version_present(text, args.expected_version):
        failures.append(f"content.expected_version:{args.expected_version}")

    missing = [keyword for keyword in args.required_keyword if keyword not in text]
    failures.extend(f"content.required_keyword:{keyword}" for keyword in missing)

    image_targets = markdown_image_targets(text)
    xml_images = len(re.findall(r"<img\b", text, flags=re.IGNORECASE))
    image_count = len(image_targets) + xml_images
    if image_count < args.min_images:
        failures.append(f"content.image_count:{image_count}<{args.min_images}")
    failures.extend(local_image_failures(args.path, image_targets))

    atx_headings = len(re.findall(r"(?m)^#{1,6}\s+\S", text))
    setext_headings = len(re.findall(r"(?m)^\S.*\n(?:=+|-+)\s*$", text))
    xml_headings = len(re.findall(r"<h[1-6]\b", text, flags=re.IGNORECASE))
    heading_count = atx_headings + setext_headings + xml_headings
    if heading_count < 3:
        failures.append(f"content.heading_count:{heading_count}<3")

    facts.update(
        {
            "bytes": len(raw),
            "headings": heading_count,
            "images": image_count,
            "required_keywords": len(args.required_keyword),
            "missing_keywords": missing,
        }
    )
    result = {"ok": not failures, "facts": facts, "failures": failures}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
