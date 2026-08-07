from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml


SCRIPT = Path(__file__).parents[1] / "scripts" / "manifest_quality_gate.py"


def base_manifest() -> dict[str, object]:
    return {
        "product": {
            "name": "Example CLI",
            "version": "v1.0.0",
            "visual": False,
        },
        "source_truth": {"commit_or_tag": "abc123"},
        "delivery": {
            "status": "complete",
            "local_source": "manual.md",
            "remote_target": "",
            "send_message": False,
        },
        "acceptance": {
            "expected_images": 0,
            "screenshot_exemption": "",
            "local_gate": "passed",
            "runtime_ui_readback": "not-required",
            "screenshot_gate": "not-required",
            "remote_structure_readback": "not-required",
            "remote_visual_review": "not-required",
            "message_readback": "not-required",
        },
        "screenshots": [],
        "unresolved": [],
    }


def run_gate(manifest: dict[str, object], *args: str) -> subprocess.CompletedProcess[str]:
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        path = root / "run-manifest.yaml"
        (root / "manual.md").write_text("# Manual\n", encoding="utf-8")
        path.write_text(yaml.safe_dump(manifest, allow_unicode=True), encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(path), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )


class ManifestQualityGateTests(unittest.TestCase):
    def test_non_visual_product_requires_screenshot_exemption(self) -> None:
        result = run_gate(base_manifest())
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertIn("acceptance.screenshot_exemption.required", payload["failures"])

    def test_complete_visual_product_with_accepted_screenshot_passes(self) -> None:
        manifest = base_manifest()
        manifest["product"]["visual"] = True
        manifest["acceptance"]["expected_images"] = 1
        manifest["acceptance"]["runtime_ui_readback"] = "passed"
        manifest["acceptance"]["screenshot_gate"] = "passed"
        manifest["screenshots"] = [
            {
                "path": "https://example.invalid/shot.png",
                "target_version": "v1.0.0",
                "source_build": "abc123",
                "status": "accepted",
            }
        ]

        result = run_gate(manifest, "--require-complete")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["completion_ready"])

    def test_complete_visual_product_rejects_blocked_runtime_and_missing_images(self) -> None:
        manifest = base_manifest()
        manifest["product"]["visual"] = True
        manifest["acceptance"]["expected_images"] = 1
        manifest["acceptance"]["runtime_ui_readback"] = "blocked"
        manifest["acceptance"]["screenshot_gate"] = "blocked"

        result = run_gate(manifest, "--require-complete")

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["completion_ready"])
        self.assertIn("acceptance.runtime_ui_readback:blocked", payload["failures"])
        self.assertIn("acceptance.screenshot_gate:blocked", payload["failures"])
        self.assertIn("screenshots.accepted_count:0<1", payload["failures"])

    def test_accepted_screenshot_requires_version_source_and_path(self) -> None:
        manifest = base_manifest()
        manifest["product"]["visual"] = True
        manifest["acceptance"]["expected_images"] = 1
        manifest["acceptance"]["runtime_ui_readback"] = "passed"
        manifest["acceptance"]["screenshot_gate"] = "passed"
        manifest["screenshots"] = [{"status": "accepted"}]

        result = run_gate(manifest, "--require-complete")

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertIn("screenshots[0].path.required", payload["failures"])
        self.assertIn("screenshots[0].target_version.required", payload["failures"])
        self.assertIn("screenshots[0].source_build.required", payload["failures"])

    def test_blocked_visual_draft_is_valid_but_not_completion_ready(self) -> None:
        manifest = base_manifest()
        manifest["product"]["visual"] = True
        manifest["delivery"]["status"] = "draft"
        manifest["acceptance"]["expected_images"] = 1
        manifest["acceptance"]["runtime_ui_readback"] = "blocked"
        manifest["acceptance"]["screenshot_gate"] = "blocked"

        draft_result = run_gate(manifest)
        complete_result = run_gate(manifest, "--require-complete")

        self.assertEqual(draft_result.returncode, 0, draft_result.stdout + draft_result.stderr)
        self.assertFalse(json.loads(draft_result.stdout)["completion_ready"])
        self.assertEqual(complete_result.returncode, 1, complete_result.stdout + complete_result.stderr)
        self.assertIn("delivery.not_complete:draft", json.loads(complete_result.stdout)["failures"])

    def test_complete_remote_delivery_requires_local_remote_and_message_readback(self) -> None:
        manifest = base_manifest()
        manifest["acceptance"]["screenshot_exemption"] = "命令行产品，以验证过的命令输出代替截图。"
        manifest["acceptance"]["local_gate"] = "blocked"
        manifest["delivery"]["remote_target"] = "https://example.invalid/manual"
        manifest["delivery"]["send_message"] = True

        result = run_gate(manifest, "--require-complete")

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertIn("acceptance.local_gate:blocked", payload["failures"])
        self.assertIn("acceptance.remote_structure_readback:not-required", payload["failures"])
        self.assertIn("acceptance.remote_visual_review:not-required", payload["failures"])
        self.assertIn("acceptance.message_readback:not-required", payload["failures"])

    def test_complete_manifest_requires_explicit_visual_classification(self) -> None:
        manifest = base_manifest()
        del manifest["product"]["visual"]

        result = run_gate(manifest, "--require-complete")

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("product.visual:required-boolean", json.loads(result.stdout)["failures"])

    def test_malformed_section_returns_structured_failure(self) -> None:
        manifest = base_manifest()
        manifest["product"] = "not-a-mapping"

        result = run_gate(manifest, "--require-complete")

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("product:required-mapping", json.loads(result.stdout)["failures"])

    def test_complete_manifest_requires_version_source_and_existing_manual(self) -> None:
        manifest = base_manifest()
        manifest["product"]["version"] = ""
        manifest["source_truth"]["commit_or_tag"] = ""
        manifest["delivery"]["local_source"] = "missing.md"
        manifest["acceptance"]["screenshot_exemption"] = "命令行产品，以验证过的命令输出代替截图。"

        result = run_gate(manifest, "--require-complete")

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertIn("product.version.required", payload["failures"])
        self.assertIn("source_truth.commit_or_tag.required", payload["failures"])
        self.assertIn("delivery.local_source.missing:missing.md", payload["failures"])

    def test_accepted_screenshot_must_match_product_version(self) -> None:
        manifest = base_manifest()
        manifest["product"]["visual"] = True
        manifest["acceptance"]["expected_images"] = 1
        manifest["acceptance"]["runtime_ui_readback"] = "passed"
        manifest["acceptance"]["screenshot_gate"] = "passed"
        manifest["screenshots"] = [
            {
                "path": "https://example.invalid/shot.png",
                "target_version": "v0.9.0",
                "source_build": "abc123",
                "status": "accepted",
            }
        ]

        result = run_gate(manifest, "--require-complete")

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("screenshots[0].target_version:v0.9.0!=v1.0.0", json.loads(result.stdout)["failures"])

    def test_complete_non_visual_product_requires_zero_images_and_explicit_gate_exemption(self) -> None:
        manifest = base_manifest()
        manifest["acceptance"]["screenshot_exemption"] = "命令行产品，以验证过的命令输出代替截图。"
        manifest["acceptance"]["expected_images"] = 1
        manifest["acceptance"]["runtime_ui_readback"] = "pending"
        manifest["acceptance"]["screenshot_gate"] = "pending"

        result = run_gate(manifest, "--require-complete")

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertIn("acceptance.expected_images:must-be-zero-for-non-visual-product", payload["failures"])
        self.assertIn("acceptance.runtime_ui_readback:pending", payload["failures"])
        self.assertIn("acceptance.screenshot_gate:pending", payload["failures"])

    def test_complete_local_only_delivery_requires_explicit_not_required_states(self) -> None:
        manifest = base_manifest()
        manifest["acceptance"]["screenshot_exemption"] = "命令行产品，以验证过的命令输出代替截图。"
        manifest["acceptance"]["remote_structure_readback"] = "pending"
        manifest["acceptance"]["remote_visual_review"] = "pending"
        manifest["acceptance"]["message_readback"] = "pending"

        result = run_gate(manifest, "--require-complete")

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertIn("acceptance.remote_structure_readback:pending", payload["failures"])
        self.assertIn("acceptance.remote_visual_review:pending", payload["failures"])
        self.assertIn("acceptance.message_readback:pending", payload["failures"])


if __name__ == "__main__":
    unittest.main()
