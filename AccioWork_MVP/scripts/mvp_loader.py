#!/usr/bin/env python3
"""Minimal workspace skill discovery, routing, and loading harness."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "skills-registry.json"

ROUTE_TERMS = {
    "skill-finder": ("find skill", "search skill", "install skill", "找skill", "找技能", "安装技能"),
    "skill-creator": ("create skill", "new skill", "improve skill", "创建skill", "创建技能", "新技能", "优化技能"),
    "self-improvement": ("remember lesson", "log error", "self improvement", "记录错误", "复盘", "自我改进"),
    "accio-mcp-cli": ("mcp", "accio-mcp-cli", "remote tool", "远程工具"),
    "image-prompt-guide": ("generate image", "edit image", "product image", "生图", "修图", "商品图"),
}


def parse_frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\r?\n(.*?)\r?\n---\s*\r?\n", text, re.DOTALL)
    if not match:
        raise ValueError(f"missing YAML frontmatter: {path}")
    block = match.group(1)
    name_match = re.search(r"(?m)^name:\s*[\"']?([^\r\n\"']+)[\"']?\s*$", block)
    desc_match = re.search(r"(?m)^description:\s*(.*)$", block)
    if not name_match or not desc_match:
        raise ValueError(f"missing name or description: {path}")
    name = name_match.group(1).strip()
    raw_desc = desc_match.group(1).strip()
    if raw_desc in {">", ">-", "|", "|-"}:
        tail = block[desc_match.end():]
        lines = []
        for line in tail.splitlines():
            if line.startswith(("  ", "\t")):
                lines.append(line.strip())
            elif line.strip():
                break
        description = " ".join(lines)
    else:
        description = raw_desc.strip("\"'")
    return {"name": name, "description": description, "text": text}


def discover() -> list[dict[str, object]]:
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    found = []
    for entry in data["skills"]:
        skill_dir = (ROOT / entry["path"]).resolve()
        try:
            skill_dir.relative_to(ROOT.resolve())
        except ValueError as exc:
            raise ValueError(f"skill escapes workspace: {skill_dir}") from exc
        metadata = parse_frontmatter(skill_dir / "SKILL.md")
        if metadata["name"] != entry["id"]:
            raise ValueError(f"registry/frontmatter mismatch: {entry['id']} != {metadata['name']}")
        found.append({**entry, **metadata, "resolvedPath": str(skill_dir)})
    return found


def route(prompt: str, skills: list[dict[str, object]]) -> dict[str, object] | None:
    lowered = prompt.casefold()
    scored = []
    for skill in skills:
        terms = ROUTE_TERMS.get(str(skill["id"]), ())
        score = sum(1 for term in terms if term.casefold() in lowered)
        if score:
            scored.append((score, skill))
    return max(scored, key=lambda item: item[0])[1] if scored else None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--list", action="store_true", help="List discovered skills")
    parser.add_argument("--prompt", help="Route a prompt and load the matching skill")
    parser.add_argument("--load", help="Load one skill by id")
    args = parser.parse_args()

    try:
        skills = discover()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if args.list:
        for skill in skills:
            print(f"{skill['id']}\t{skill['sourceVersion']}\t{skill['resolvedPath']}")
        return 0

    selected = next((s for s in skills if s["id"] == args.load), None) if args.load else route(args.prompt or "", skills)
    if not selected:
        print("NO_MATCH", file=sys.stderr)
        return 2

    payload = {
        "status": "loaded",
        "skill": selected["id"],
        "version": selected["sourceVersion"],
        "path": selected["resolvedPath"],
        "description": selected["description"],
        "contentLength": len(str(selected["text"])),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
