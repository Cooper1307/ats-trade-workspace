# -*- coding: utf-8 -*-
"""
post_cmd.py -- CodeBuddy PostToolUse hook 入口（执行结果留痕）。

与 safe_cmd.py 的分工
--------------------
PreToolUse 记「判了什么」；本脚本记「跑成什么样」。两者靠 `cmd_sha1 + session_id` 关联，
不依赖进程内状态（hook 是独立短命进程，跨进程共享状态既脆弱又慢）。

契约
----
stdin  : JSON 含 tool_name / tool_input / tool_response（后者带 exitCode / stdout / stderr）
stdout : {"continue": true}（PostToolUse 不能阻断，只做事后处理）
退出码 : 恒 0；异常静默降级，绝不因为记日志失败影响命令结果回传。

隐私
----
只落 `preview_chars`（默认 400）截断后的摘要，不落全文；日志目录已 gitignore。
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import policy  # noqa: E402

COMMAND_TOOLS = {"execute_command", "bash", "shell", "run_command", "run_in_terminal"}


def debug(msg: str) -> None:
    try:
        sys.stderr.write(f"[post-cmd] {msg}\n")
        sys.stderr.flush()
    except Exception:  # noqa: BLE001
        pass


def emit(obj: dict) -> None:
    buf = sys.stdout.buffer
    buf.write((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))
    buf.flush()


def _pick(resp: dict, *keys: str) -> str:
    for key in keys:
        if key in resp and resp[key] is not None:
            value = resp[key]
            return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    return ""


def _exit_code(resp: dict) -> object:
    for key in ("exitCode", "exit_code", "code", "status"):
        if key in resp and resp[key] is not None:
            return resp[key]
    return None


def main() -> int:
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", "replace")
        payload = json.loads(raw) if raw.strip() else {}
        if not isinstance(payload, dict):
            emit({"continue": True})
            return 0

        tool_name = str(payload.get("tool_name") or "")
        if tool_name and tool_name.lower() not in COMMAND_TOOLS:
            emit({"continue": True})
            return 0

        tool_input = payload.get("tool_input") or {}
        command = str(tool_input.get("command") or "")
        resp = payload.get("tool_response")
        if isinstance(resp, str):
            resp = {"stdout": resp}
        resp = resp if isinstance(resp, dict) else {}

        cfg, _err = policy.load_config()
        record = policy.make_post_record(
            command=command,
            session_id=str(payload.get("session_id") or ""),
            cwd=str(payload.get("cwd") or ""),
            exit_code=_exit_code(resp),
            stdout=_pick(resp, "stdout", "output", "result"),
            stderr=_pick(resp, "stderr", "error"),
            cfg=cfg,
        )
        policy.append_log(record, cfg)
        debug(f"post logged exit={record.get('exit_code')} sha1={record.get('cmd_sha1')[:8]}")
    except Exception as exc:  # noqa: BLE001
        debug(f"post 记录失败（静默降级）: {exc}")

    emit({"continue": True})
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        debug(f"顶层异常（静默降级）: {exc}")
        try:
            emit({"continue": True})
        except Exception:  # noqa: BLE001
            pass
        sys.exit(0)
