#!/usr/bin/env python3
"""Portable repository validation for the skill metadata."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    skill_text = (root / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"\A---\s*\n(.*?)\n---\s*\n", skill_text, flags=re.DOTALL)
    if not match:
        raise SystemExit("SKILL.md frontmatter is missing")
    frontmatter = yaml.safe_load(match.group(1))
    if set(frontmatter) != {"name", "description"}:
        raise SystemExit("frontmatter must contain only name and description")
    if frontmatter["name"] != root.name or not re.fullmatch(r"[a-z0-9-]{1,64}", frontmatter["name"]):
        raise SystemExit("skill name and folder must match lowercase hyphen-case")
    if len(frontmatter["description"].strip()) < 40:
        raise SystemExit("description is too short to trigger reliably")

    required_files = (
        "scripts/manual_quality_gate.py",
        "scripts/manifest_quality_gate.py",
        "assets/manual-template.md",
        "assets/run-manifest.yaml",
    )
    missing_files = [relative for relative in required_files if not (root / relative).is_file()]
    if missing_files:
        raise SystemExit(f"required skill files are missing: {', '.join(missing_files)}")

    manifest = yaml.safe_load((root / "assets" / "run-manifest.yaml").read_text(encoding="utf-8"))
    if not isinstance(manifest.get("product", {}).get("visual"), bool):
        raise SystemExit("run manifest must classify product.visual")
    if manifest.get("delivery", {}).get("status") != "draft":
        raise SystemExit("run manifest must default delivery.status to draft")
    if "screenshot_exemption" not in manifest.get("acceptance", {}):
        raise SystemExit("run manifest must include acceptance.screenshot_exemption")

    agent = yaml.safe_load((root / "agents" / "openai.yaml").read_text(encoding="utf-8"))
    interface = agent.get("interface", {})
    prompt = interface.get("default_prompt", "")
    if f"${frontmatter['name']}" not in prompt:
        raise SystemExit("default_prompt must mention the skill name")
    print("skill_repository_validation: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
