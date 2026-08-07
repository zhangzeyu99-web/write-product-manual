#!/usr/bin/env python3
"""Validate a product-manual run manifest before delivery."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("path", type=Path)
    parser.add_argument("--require-complete", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        manifest = yaml.safe_load(args.path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as exc:
        print(json.dumps({"ok": False, "failures": [f"manifest.read:{exc}"]}, ensure_ascii=False, indent=2))
        return 1

    failures: list[str] = []
    if not isinstance(manifest, dict):
        failures.append("manifest:required-mapping")
        manifest = {}

    sections: dict[str, dict[str, object]] = {}
    for name in ("product", "source_truth", "acceptance", "delivery"):
        value = manifest.get(name)
        if not isinstance(value, dict):
            failures.append(f"{name}:required-mapping")
            value = {}
        sections[name] = value
    product = sections["product"]
    source_truth = sections["source_truth"]
    acceptance = sections["acceptance"]
    delivery = sections["delivery"]

    screenshots = manifest.get("screenshots")
    if not isinstance(screenshots, list):
        failures.append("screenshots:required-list")
        screenshots = []
    if not isinstance(product.get("visual"), bool):
        failures.append("product.visual:required-boolean")
    if product.get("visual") is False and not str(acceptance.get("screenshot_exemption", "")).strip():
        failures.append("acceptance.screenshot_exemption.required")

    if delivery.get("status") == "complete":
        if not str(product.get("version", "")).strip():
            failures.append("product.version.required")
        if not str(source_truth.get("commit_or_tag", "")).strip():
            failures.append("source_truth.commit_or_tag.required")
        local_source = str(delivery.get("local_source", "")).strip()
        if not local_source:
            failures.append("delivery.local_source.required")
        else:
            local_path = Path(local_source)
            if not local_path.is_absolute():
                local_path = args.path.parent / local_path
            if not local_path.is_file():
                failures.append(f"delivery.local_source.missing:{local_source}")
        if acceptance.get("local_gate") != "passed":
            failures.append(f"acceptance.local_gate:{acceptance.get('local_gate')}")
        expected_remote_status = "passed" if str(delivery.get("remote_target", "")).strip() else "not-required"
        for gate in ("remote_structure_readback", "remote_visual_review"):
            status = acceptance.get(gate)
            if status != expected_remote_status:
                failures.append(f"acceptance.{gate}:{status}")

        expected_message_status = "passed" if delivery.get("send_message") is True else "not-required"
        if acceptance.get("message_readback") != expected_message_status:
            failures.append(f"acceptance.message_readback:{acceptance.get('message_readback')}")

        if product.get("visual") is False:
            if acceptance.get("expected_images") != 0:
                failures.append("acceptance.expected_images:must-be-zero-for-non-visual-product")
            for gate in ("runtime_ui_readback", "screenshot_gate"):
                status = acceptance.get(gate)
                if status != "not-required":
                    failures.append(f"acceptance.{gate}:{status}")

    if delivery.get("status") == "complete" and product.get("visual") is True:
        for gate in ("runtime_ui_readback", "screenshot_gate"):
            status = acceptance.get(gate)
            if status != "passed":
                failures.append(f"acceptance.{gate}:{status}")
        expected_images = acceptance.get("expected_images", 0)
        accepted_images = sum(
            1 for screenshot in screenshots if isinstance(screenshot, dict) and screenshot.get("status") == "accepted"
        )
        if not isinstance(expected_images, int) or expected_images < 1:
            failures.append("acceptance.expected_images:must-be-positive-for-visual-product")
        elif accepted_images < expected_images:
            failures.append(f"screenshots.accepted_count:{accepted_images}<{expected_images}")
        for index, screenshot in enumerate(screenshots):
            if not isinstance(screenshot, dict) or screenshot.get("status") != "accepted":
                continue
            for field in ("path", "target_version", "source_build"):
                if not str(screenshot.get(field, "")).strip():
                    failures.append(f"screenshots[{index}].{field}.required")
            screenshot_version = str(screenshot.get("target_version", "")).strip()
            product_version = str(product.get("version", "")).strip()
            if screenshot_version and product_version and screenshot_version != product_version:
                failures.append(f"screenshots[{index}].target_version:{screenshot_version}!={product_version}")

    if args.require_complete and delivery.get("status") != "complete":
        failures.append(f"delivery.not_complete:{delivery.get('status')}")

    completion_ready = delivery.get("status") == "complete" and not failures
    result = {"ok": not failures, "completion_ready": completion_ready, "failures": failures}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
