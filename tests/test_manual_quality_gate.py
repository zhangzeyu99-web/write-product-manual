from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "manual_quality_gate.py"
SPEC = importlib.util.spec_from_file_location("manual_quality_gate", SCRIPT)
assert SPEC and SPEC.loader
GATE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GATE)


class ManualQualityGateTests(unittest.TestCase):
    def test_hidden_content_is_removed(self) -> None:
        source = """# Visible\n<!-- 关键字 ![x](missing.png) -->\n```md\n## Fake\n![x](missing.png)\n```\n"""
        visible = GATE.visible_source(source)
        self.assertNotIn("关键字", visible)
        self.assertEqual(GATE.markdown_image_targets(visible), [])
        self.assertNotIn("Fake", visible)

    def test_exact_version_does_not_match_substring(self) -> None:
        self.assertTrue(GATE.exact_version_present("适用版本 v1.2.0", "v1.2.0"))
        self.assertFalse(GATE.exact_version_present("适用版本 v11.20.0", "v1.2"))

    def test_relative_image_must_exist(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manual = root / "manual.md"
            manual.write_text("# A\n## B\n## C\n![shot](shot.png)\n", encoding="utf-8")
            self.assertTrue(GATE.local_image_failures(manual, ["shot.png"]))
            (root / "shot.png").write_bytes(b"not-a-real-image-but-present")
            self.assertEqual(GATE.local_image_failures(manual, ["shot.png"]), [])

    def test_setext_heading_is_detectable(self) -> None:
        text = "Title\n=====\nSection\n-------\n"
        self.assertEqual(len(__import__("re").findall(r"(?m)^\S.*\n(?:=+|-+)\s*$", text)), 2)


if __name__ == "__main__":
    unittest.main()
