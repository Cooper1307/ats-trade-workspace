# -*- coding: utf-8 -*-
"""核心工具的常驻测试。只读 + 内存模拟，不改任何业务文件。

跑法：python -X utf8 -m unittest discover tools/tests -v

覆盖四类断言：
  · 红线件、照录件、历史留痕不被当成「要跟着改」
  · 超预算时检查会报（token_budget 与 ux_verify 口径一致）
  · 件数快照能发现回弹、索引校验只报不改
  · 六个核心工具都能正常 import 并给出结构化结果
"""

import contextlib
import io
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, "tools")
sys.path.insert(0, TOOLS)

import scope_common
import who_mentions
import token_budget
import folder_budget
import ux_verify
import check_unsaved


class TestScopeCommon(unittest.TestCase):
    """共用排除清单：不该改的东西别被判成「要跟着改」。"""

    def test_frozen_original_is_redline(self):
        self.assertTrue(scope_common.is_redline("01_原始素材/客户/图.jpg"))

    def test_redline_marks(self):
        for p in ("_网页AI交付包_FBYS-HA_20261003/a.md",
                  "whatsapp聊天记录/chat.txt",
                  "焊象电葫芦继续优化-20261023/a.md",
                  "_私密_勿入库/a.md"):
            with self.subTest(p=p):
                self.assertTrue(scope_common.is_redline(p))

    def test_history_marks(self):
        for p in (".codebuddy/CHANGELOG.md", ".codebuddy/memory/2026-11-09.md",
                  "05_归档/批次_20261109/a.md", "04_审核记录/01_体检/a.md"):
            with self.subTest(p=p):
                self.assertTrue(scope_common.is_history(p))

    def test_governance_marks(self):
        self.assertTrue(scope_common.is_governance("04_审核记录/报告_某某.md"))
        self.assertTrue(scope_common.is_governance("04_审核记录/03_报告与方案/整理_某某.md"))

    def test_normal_business_file_not_excluded(self):
        p = "03_distilled/02_客户/02_客户_Elias_Mupunhairi_南非.md"
        self.assertFalse(scope_common.is_redline(p))
        self.assertFalse(scope_common.is_history(p))


class TestWhoMentions(unittest.TestCase):
    """查引用：红线件要被标记，搬过的件不该有现役残留。"""

    def test_scan_returns_four_groups(self):
        r = who_mentions.scan(["00_索引.md"])
        self.assertIn("00_索引.md", r)
        self.assertEqual(set(r["00_索引.md"]["groups"]),
                         {"ok", "active", "history", "redline"})

    def test_redline_file_is_locked(self):
        name = "20261002_ATS_翻板运输车电动_复核回应定案v2_照录.md"
        r = who_mentions.scan([name])
        self.assertIn(name, r)
        self.assertTrue(r[name]["locked"])

    def test_moved_file_has_no_active_refs(self):
        # 11-07 已搬进 01_照录归档 的两份照录，引用都改对了
        r = who_mentions.scan([
            "20261005_ATS_两线作战全盘交接档案_Liliana与Patrick_照录与复核.md",
            "4PX直发下单流程.pdf",
        ])
        for name, d in r.items():
            with self.subTest(name=name):
                self.assertEqual(d["groups"]["active"], [])


class TestTokenBudget(unittest.TestCase):
    """记账：读数结构、上限、超预算判定。"""

    def test_measure_shape(self):
        d = token_budget.measure()
        for k in ("startup_kb", "handover_kb", "on_demand_kb",
                  "handover_parts", "on_demand_parts", "rules_files"):
            self.assertIn(k, d)
        self.assertGreaterEqual(d["startup_kb"], 0)
        self.assertGreaterEqual(d["handover_kb"], 0)

    def test_limits_are_sane(self):
        self.assertGreater(token_budget.LIMIT_STARTUP_KB, 0)
        self.assertGreater(token_budget.LIMIT_HANDOVER_KB, 0)
        self.assertGreater(token_budget.LIMIT_STARTUP_KB,
                           token_budget.LIMIT_HANDOVER_KB)

    def test_over_budget_is_detected(self):
        # 和 --check 用同一个判定式
        d = token_budget.measure()
        d["handover_kb"] = 99.0
        over = (d["startup_kb"] > token_budget.LIMIT_STARTUP_KB
                or d["handover_kb"] > token_budget.LIMIT_HANDOVER_KB)
        self.assertTrue(over)

    def test_json_mode_uses_same_rule(self):
        # --json 的返回码不能只判开局（11-12 修过）
        src = open(os.path.join(TOOLS, "token_budget.py"), encoding="utf-8").read()
        self.assertIn("handover_kb", src.split("if \"--json\" in sys.argv:")[1][:400])


class TestFolderBudget(unittest.TestCase):
    """件数快照：一次遍历、索引只报不改、回弹能发现。"""

    def test_measure_counts_rooms(self):
        d = folder_budget.measure()
        self.assertGreaterEqual(len(d["rooms"]), 19)
        self.assertIn("tools", d["rooms"])
        self.assertTrue(all(isinstance(v, int) and v >= 0
                            for v in d["rooms"].values()))

    def test_ok_count_matches_rooms(self):
        d = folder_budget.measure()
        expected = sum(1 for v in d["rooms"].values() if v <= folder_budget.LIMIT_EACH)
        self.assertEqual(d["ok_count"], expected)
        self.assertEqual(len(d["ok_rooms"]), expected)

    def test_check_index_returns_list(self):
        bad = folder_budget.check_index(folder_budget.measure())
        self.assertIsInstance(bad, list)

    def test_check_index_only_reports(self):
        # 脚本里不能出现写 md 的调用
        src = open(os.path.join(TOOLS, "folder_budget.py"), encoding="utf-8").read()
        self.assertNotIn("open(INDEX, \"w\"", src)
        self.assertNotIn("open(INDEX, 'w'", src)

    def test_temp_growth_shape(self):
        t = folder_budget.temp_growth()
        self.assertIn("underscore_scripts", t)
        self.assertIn("recent_logs", t)
        self.assertIsInstance(t["underscore_scripts"], list)

    def test_drop_in_ok_count_is_reported(self):
        # 内存里假装上次有 15 间达标，这次必然报回弹
        prev = {"ok_count": 15, "ok_rooms": ["a"], "rooms": {},
                "temp": {"underscore_count": 0}}
        with mock.patch.object(folder_budget, "load_snapshot", return_value=prev):
            with mock.patch.object(sys, "argv", ["folder_budget.py", "--check"]):
                with contextlib.redirect_stdout(io.StringIO()):
                    rc = folder_budget.main()
        self.assertEqual(rc, 1)


class TestGate4(unittest.TestCase):
    """两处检查说同一句话：接手超了，自检第 4 项必须不通过。"""

    def test_gate4_fails_when_handover_over(self):
        real = token_budget.measure()
        fake = dict(real)
        fake["handover_kb"] = 99.0
        results = []
        orig_rec = ux_verify.rec
        ux_verify.rec = lambda n, name, ok, detail: results.append((n, ok, detail))
        try:
            with mock.patch.object(token_budget, "measure", return_value=fake):
                ux_verify.gate4()
        finally:
            ux_verify.rec = orig_rec
        g4 = [r for r in results if r[0] == 4]
        self.assertEqual(len(g4), 1)
        self.assertFalse(g4[0][1])
        self.assertIn("⑦接手 99.0KB", g4[0][2])

    def test_gate4_has_eight_assertions(self):
        src = open(os.path.join(TOOLS, "ux_verify.py"), encoding="utf-8").read()
        self.assertIn("a7", src)
        self.assertIn("a8", src)
        self.assertIn("⑦接手", src)
        self.assertIn("⑧件数", src)


class TestGate9(unittest.TestCase):
    """「没卷入并发」不能用目录名黑名单，要读共用的 BUSY 清单。"""

    def test_no_hardcoded_blacklist(self):
        src = open(os.path.join(TOOLS, "ux_verify.py"), encoding="utf-8").read()
        i = src.find("def gate9():")
        j = src.find("def gate10():", i)
        body = src[i:j]
        # 只看可执行代码；注释里记「为什么改」提到旧目录名不算黑名单
        import re
        code = re.sub(r'""".*?"""', "", body, flags=re.S)
        code = "\n".join(l for l in code.splitlines()
                         if not l.strip().startswith("#"))
        self.assertNotIn("DS_CarWash", code)
        self.assertNotIn("商品优化|", code)

    def test_uses_shared_busy_list(self):
        src = open(os.path.join(TOOLS, "ux_verify.py"), encoding="utf-8").read()
        i = src.find("def gate9():")
        j = src.find("def gate10():", i)
        self.assertIn("from check_unsaved import BUSY", src[i:j])

    def test_busy_has_no_ds_carwash_audit_file(self):
        # 这个目录不再属于并发范围，正常改引用不该被判成事故
        self.assertFalse(any(
            "11_单据/DS_CarWash/06_审核记录/" in b for b in check_unsaved.BUSY))


class TestCheckUnsaved(unittest.TestCase):
    """查漏存：改了和删了要分开报。"""

    def test_returns_two_lists(self):
        mods, dels = check_unsaved.changed_but_not_saved()
        self.assertIsInstance(mods, list)
        self.assertIsInstance(dels, list)

    def test_busy_split(self):
        busy, other = check_unsaved.split([
            "00_Inbox/客户档案/某客户.md",
            "tools/ux_verify.py",
        ])
        self.assertEqual(len(busy), 1)
        self.assertEqual(len(other), 1)


class TestCoreToolsImportable(unittest.TestCase):
    def test_modules_load(self):
        for name in ("config_sync", "skills_sync", "inbox_check",
                     "pollution_scan", "ux_verify", "folder_budget"):
            with self.subTest(name=name):
                __import__(name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
