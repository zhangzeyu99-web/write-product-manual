from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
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

    def test_rewrite_keeps_original_media_and_link_targets(self) -> None:
        old = '<p>说明</p><img src="one"/><figure><source token="two" name="demo.html"/></figure><a href="#help">旧文</a>'
        revised = old.replace("说明", "打开附件").replace("旧文", "点这里练习")
        self.assertEqual(GATE.preservation_failures(old, revised, True), [])
        for changed in (
            revised.replace('src="one"', 'src="other"'),
            revised.replace('<source token="two" name="demo.html"/>', ""),
            revised.replace('name="demo.html"', 'name="other.html"'),
            revised.replace('href="#help"', 'href="#missing"'),
            revised.replace('src="one"', ""),
            revised[:-1],
        ):
            with self.subTest(changed=changed):
                self.assertTrue(GATE.preservation_failures(old, changed, True))

    def test_reordering_or_doubling_one_image_is_detected(self) -> None:
        original = '<img src="a"/><img src="b"/>'
        for other in ('<img src="b"/><img src="a"/>', '<img src="a"/><img src="a"/>'):
            self.assertIn("preserve.media_or_order_changed", GATE.preservation_failures(original, other, True))

    def test_markdown_keeps_download_and_anchor_even_when_labels_change(self) -> None:
        original = "![说明](a.png)\n[练习](<try it.html>)\n[帮助](guide.md#step)"
        edited = original.replace("说明", "选好再保存").replace("帮助", "下一步")
        self.assertEqual(GATE.preservation_failures(original, edited, False), [])
        for dest in ("a.png", "try it.html", "guide.md#step"):
            self.assertTrue(GATE.preservation_failures(original, edited.replace(dest, "x"), False))

    def test_cli_preservation_check_is_optional_and_redacts_resources(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            before, after = (Path(directory) / name for name in ("old.xml", "new.xml"))
            prefix = "<h1>开始</h1><h2>练习</h2><h2>下一步</h2>"
            before.write_text(prefix + '<img src="secret-one"/>', encoding="utf-8")
            after.write_text(prefix + '<img src="secret-two"/>', encoding="utf-8")
            cmd = [sys.executable, "-X", "utf8", str(SCRIPT), str(after), "--min-images", "1"]
            for extra, passed in (([], True), (["--preserve-from", str(before)], False),
                                  (["--preserve-from", str(after)], False)):
                result = subprocess.run(cmd + extra, capture_output=True, encoding="utf-8")
                self.assertEqual(result.returncode == 0, passed)
                self.assertEqual(json.loads(result.stdout)["ok"], passed)
                self.assertNotIn("secret-", result.stdout + result.stderr)

    def test_non_inline_assets_do_not_silently_pass_as_an_empty_guide(self) -> None:
        for original in ('![图][id]\n[id]: photo.png', '<img src="a"/>', '![图](name with space.png)'):
            self.assertTrue(GATE.preservation_failures(original, '新说明', False))

    def test_chinese_prompt_left_in_copy_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            draft = Path(directory) / "guide.md"
            draft.write_text("# 手册\n## 操作\n{{这里填真实步骤。}}\n## 完成\n", encoding="utf-8")
            cmd = [sys.executable, "-X", "utf8", str(SCRIPT), str(draft), "--forbid-template-placeholders"]
            result = subprocess.run(cmd, capture_output=True, encoding="utf-8")
            self.assertEqual(result.returncode, 1)
            self.assertIn("content.template_placeholder", json.loads(result.stdout)["failures"])


if __name__ == "__main__":
    unittest.main()
