#!/usr/bin/env python3
"""Build a portable Markdown context bundle for an arbitrary AI IDE."""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_runtime():
    loader_path = ROOT / "scripts" / "mvp_loader.py"
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("mvp_loader", loader_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load runtime: {loader_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", required=True, help="User task used to select a skill")
    parser.add_argument("--output", help="Optional UTF-8 Markdown output path")
    args = parser.parse_args()

    runtime = load_runtime()
    skills = runtime.discover()
    selected = runtime.route(args.prompt, skills)
    if selected is None:
        print("No matching portable skill. Follow the target workspace rules without loading a migrated skill.", file=sys.stderr)
        return 2

    rules = (ROOT / "AGENTS.portable.md").read_text(encoding="utf-8")
    compatibility = (ROOT / "TOOL-COMPATIBILITY.md").read_text(encoding="utf-8")
    body = str(selected["text"])
    bundle = (
        "# Portable AI IDE Context Bundle\n\n"
        f"User task: {args.prompt}\n\n"
        f"Selected skill: `{selected['id']}`\n\n"
        "## Portable runtime rules\n\n"
        f"{rules}\n\n"
        "## Tool compatibility\n\n"
        f"{compatibility}\n\n"
        f"## Selected skill: {selected['id']}\n\n"
        f"Source: `{Path(str(selected['resolvedPath'])).relative_to(ROOT) / 'SKILL.md'}`\n\n"
        f"{body}"
    )

    if args.output:
        output = Path(args.output)
        if not output.is_absolute():
            output = (Path.cwd() / output).resolve()
        output.write_text(bundle, encoding="utf-8")
        print(output)
    else:
        sys.stdout.write(bundle)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
