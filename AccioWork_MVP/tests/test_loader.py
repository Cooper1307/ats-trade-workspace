#!/usr/bin/env python3

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOADER = ROOT / "scripts" / "mvp_loader.py"


def run(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(LOADER), *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")


def main() -> int:
    listing = run("--list")
    assert listing.returncode == 0, listing.stderr
    ids = {line.split("\t", 1)[0] for line in listing.stdout.splitlines() if line.strip()}
    expected = {"skill-finder", "skill-creator", "self-improvement", "accio-mcp-cli", "image-prompt-guide"}
    assert ids == expected, (ids, expected)

    routed = run("--prompt", "请创建一个新技能并验证 SKILL.md")
    assert routed.returncode == 0, routed.stderr
    result = json.loads(routed.stdout)
    assert result["status"] == "loaded"
    assert result["skill"] == "skill-creator"
    assert result["contentLength"] > 1000

    direct = run("--load", "self-improvement")
    assert direct.returncode == 0, direct.stderr
    assert json.loads(direct.stdout)["skill"] == "self-improvement"

    print("PASS: discovered 5 skills; routed and loaded skill-creator; directly loaded self-improvement")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
