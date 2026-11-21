# -*- coding: utf-8 -*-
"""文件名体检提案生成器的防回归用例。

2026-11-15：旧版把 .docx/.mp3/.json 一律提成「图01」，还从祖先目录名
拼出「飞书名片」「头像」这类臆测语义，以及抄目录名里的日期当文件日期。
这两条断言守住修好的口径。
"""

import datetime
import importlib.util
import os
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPT = os.path.join(ROOT, ".codebuddy", "skills", "asset-filename-guard",
                      "scripts", "audit_filenames.py")

spec = importlib.util.spec_from_file_location("audit_filenames", SCRIPT)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class TestNeutralNames(unittest.TestCase):
    """非图片不得叫「图NN」，类型词只由扩展名决定。"""

    def test_non_image_never_named_tu(self):
        cases = [
            ("x/新录音 195(1).mp3", "audio", "录音"),
            ("x/采购询价单(1).docx", "doc", "文档"),
            ("x/trace.json", "data", "数据"),
            ("x/report.xlsx", "sheet", "表"),
            ("x/clip.mp4", "video", "视频"),
            ("x/pack.zip", "pack", "包"),
            ("x/page.html", "web", "网页"),
            ("x/unknown.xyz", "other", "文件"),
        ]
        for path, kind, label in cases:
            with self.subTest(path=path):
                name = audit.propose_name(path, kind, 1, "20261115")
                self.assertTrue(name.startswith(label), name)
                self.assertNotIn("图", name) if kind != "image" else None
                self.assertTrue(name.endswith(os.path.splitext(path)[1]), name)

    def test_image_still_uses_tu(self):
        name = audit.propose_name("x/Snipaste_x.jpg", "image", 3, "20261115")
        self.assertEqual(name, "图03_20261115.jpg")

    def test_kind_of_unknown_falls_back_to_other(self):
        self.assertEqual(audit.kind_of(".xyz"), "other")
        self.assertEqual(audit.kind_of(".PNG"), "image")


class TestNoGuessedSemantics(unittest.TestCase):
    """提案不得含祖先目录语义词，日期取实测、不抄目录名。"""

    def test_no_ancestor_words_in_proposal(self):
        path = os.path.join("05_归档", "批次_20261015_头像",
                           "名片_飞书名片", "Snipaste_2026-09-17.jpg")
        name = audit.propose_name(path, "image", 1, "20261115")
        for word in ("名片", "飞书", "头像", "_zip抢救", "货源", "截图"):
            with self.subTest(word=word):
                self.assertNotIn(word, name)

    def test_stamp_uses_mtime_not_dirname_date(self):
        # 目录名带 20261015，文件 mtime 是 2026-11-03；提案应取后者
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "批次_20261015_头像", "x.json")
            os.makedirs(os.path.dirname(p))
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("{}")
            ts = datetime.datetime(2026, 11, 3, 12, 0).timestamp()
            os.utime(p, (ts, ts))
            self.assertEqual(audit.measured_stamp(p), "20261103")
            name = audit.propose_name(p, "data", 1, audit.measured_stamp(p))
            self.assertIn("20261103", name)
            self.assertNotIn("20261015", name)

    def test_missing_file_falls_back_to_today(self):
        stamp = audit.measured_stamp("/definitely/not/here/x.json")
        self.assertEqual(stamp, datetime.date.today().strftime("%Y%m%d"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
