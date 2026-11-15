# -*- coding: utf-8 -*-
"""ignore_common 的单元测试。

覆盖：
  - 目录 / 文件名模式（.vscode/、*.swp、node_modules/、$RECYCLE.BIN/）
  - Windows / macOS / Linux 系统缓存
  - AI 编码助手目录
  - 依赖 / 构建缓存（**/__pycache__/ 不吞 .py 源文件）
  - 反忽略「最后匹配生效」
  - 前导 / 锚定
  - 内置 .git / .accio 跳过
  - 真实工作区集成：冗余被忽略、业务单证因反忽略不被吞
"""

import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # tools/
from ignore_common import load, is_ignored


def _root_with(patterns):
    d = tempfile.mkdtemp(prefix="igtest_")
    with open(os.path.join(d, ".ignore"), "w", encoding="utf-8") as f:
        f.write("\n".join(patterns) + "\n")
    return d


class TestIgnoreCommon(unittest.TestCase):
    def setUp(self):
        self._tmp = []

    def tearDown(self):
        for d in self._tmp:
            shutil.rmtree(d, ignore_errors=True)

    def _mk(self, patterns):
        d = _root_with(patterns)
        self._tmp.append(d)
        return d

    def test_dir_and_file_patterns(self):
        root = self._mk([".vscode/", "*.swp", "node_modules/", "$RECYCLE.BIN/"])
        load(root)
        self.assertTrue(is_ignored(".vscode/settings.json", root))
        self.assertTrue(is_ignored(".vscode", root))          # 目录本身
        self.assertTrue(is_ignored("a/b.swp", root))
        self.assertTrue(is_ignored("node_modules/x.js", root))
        self.assertTrue(is_ignored("$RECYCLE.BIN/y", root))
        self.assertFalse(is_ignored("tools/foo.py", root))    # 业务文件 keep

    def test_system_caches(self):
        root = self._mk(["Thumbs.db", ".DS_Store", "Desktop.ini",
                         "._*", ".Spotlight-V100/", ".directory"])
        load(root)
        self.assertTrue(is_ignored("Thumbs.db", root))
        self.assertTrue(is_ignored("a/.DS_Store", root))
        self.assertTrue(is_ignored("._x", root))
        self.assertTrue(is_ignored(".Spotlight-V100/foo", root))
        self.assertTrue(is_ignored(".directory", root))

    def test_ai_assistants(self):
        root = self._mk([".cursor/", ".claude/", ".windsurf/",
                         ".trae/", ".augment/", ".codeium/"])
        load(root)
        for p in [".cursor/x", ".claude/cache", ".windsurf/y",
                  ".trae/z", ".augment/a", ".codeium/b"]:
            self.assertTrue(is_ignored(p, root))

    def test_build_caches(self):
        root = self._mk(["dist/", "build/", ".venv/", ".pytest_cache/",
                         "**/__pycache__/", "**/*.py[cod]"])
        load(root)
        self.assertTrue(is_ignored("dist/out.js", root))
        self.assertTrue(is_ignored(".venv/lib/x", root))
        self.assertTrue(is_ignored(".pytest_cache/c", root))
        self.assertTrue(is_ignored("a/b/__pycache__/m.pyc", root))
        self.assertTrue(is_ignored("m.pyc", root))
        self.assertFalse(is_ignored("m.py", root))     # .py 源不被 [cod] 吞

    def test_negation_last_wins(self):
        root = self._mk(["*", "!keep/**"])
        load(root)
        self.assertTrue(is_ignored("anything.txt", root))
        self.assertFalse(is_ignored("keep/x.txt", root))   # 反忽略生效

    def test_anchored(self):
        root = self._mk(["/onlyroot.txt"])
        load(root)
        self.assertTrue(is_ignored("onlyroot.txt", root))
        self.assertFalse(is_ignored("sub/onlyroot.txt", root))

    def test_builtin_git_accio(self):
        # 内置，无需 load，且不依赖 root
        self.assertTrue(is_ignored(".git/config"))
        self.assertTrue(is_ignored(".accio/x/y"))

    def test_integration_real_root(self):
        # 真实工作区：.gitignore + .ignore 合并，业务放行与冗余屏蔽都正确
        load()  # 默认仓库根
        # 冗余应被忽略
        self.assertTrue(is_ignored(".vscode/settings.json"))
        self.assertTrue(is_ignored(".claude/cache"))
        self.assertTrue(is_ignored("node_modules/a.js"))
        self.assertTrue(is_ignored(".Spotlight-V100/x"))
        # 业务文件不应被吞（含反忽略保护，如 !11_单据/**/*.pdf）
        self.assertFalse(is_ignored("11_单据/PI.pdf"))
        self.assertFalse(is_ignored("01_原始素材/00_索引.md"))
        self.assertFalse(is_ignored("tools/folder_budget.py"))
        self.assertFalse(is_ignored("00_目录索引.md"))


if __name__ == "__main__":
    unittest.main()
