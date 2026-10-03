#!/usr/bin/env python3

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRIDGE = ROOT / "scripts" / "ide_bridge.py"


def main() -> int:
    result = subprocess.run(
        [sys.executable, str(BRIDGE), "--prompt", "请创建一个可复用的新技能并写测试"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert result.returncode == 0, result.stderr
    output = result.stdout
    assert "Selected skill: `skill-creator`" in output
    assert "# Skill Creator" in output
    assert "# Tool Compatibility Layer" in output
    assert "Portable Accio Skill Runtime" in output
    forbidden_source = "C:" + "\\Users\\" + "Lenovo" + "\\.accio\\accounts"
    assert forbidden_source not in output
    print("PASS: cross-IDE context selected and loaded skill-creator with compatibility rules")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
