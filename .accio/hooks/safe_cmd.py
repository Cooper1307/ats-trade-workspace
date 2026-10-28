# -*- coding: utf-8 -*-
"""
safe_cmd.py -- CodeBuddy PreToolUse hook 入口（命令放行闸门）。

契约（官方 hooks 规范）
----------------------
stdin  : JSON {session_id, cwd, hook_event_name, tool_name, tool_input:{command,...}}
stdout : 必须且只能输出一次 JSON
         {"continue": true,
          "hookSpecificOutput": {"hookEventName": "PreToolUse",
                                 "permissionDecision": "allow|ask|deny",
                                 "permissionDecisionReason": "..."}}
退出码 : 恒 0（决策用 JSON 表达；异常也走 ask，绝不让脚本崩溃影响命令链路）

铁律
----
1. stdout 只允许出现那一个 JSON，调试一律走 stderr。
2. 任何异常 → ask（fail-closed），并记 INTERNAL_ERROR 日志。
3. 机制停用（policy.enabled=false）→ 不输出 permissionDecision，交回默认审批流程。
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import policy  # noqa: E402  (先修 sys.path 再导入)

# IDE 环境传 execute_command，CLI 环境传 Bash；两者都接，不依赖 matcher 的别名行为
COMMAND_TOOLS = {"execute_command", "bash", "shell", "run_command", "run_in_terminal"}


def debug(msg: str) -> None:
    try:
        sys.stderr.write(f"[safe-cmd] {msg}\n")
        sys.stderr.flush()
    except Exception:  # noqa: BLE001
        pass


def read_payload() -> dict:
    try:
        raw = sys.stdin.buffer.read().decode("utf-8", "replace")
    except Exception as exc:  # noqa: BLE001
        debug(f"stdin 读取失败: {exc}")
        return {}
    if not raw.strip():
        return {}
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        debug(f"stdin JSON 解析失败: {exc}")
        return {}
    return data if isinstance(data, dict) else {}


def emit(obj: dict) -> None:
    """stdout 只有一次写入，强制 UTF-8，避免 GBK 控制台把 JSON 打断。"""
    line = json.dumps(obj, ensure_ascii=False)
    buf = sys.stdout.buffer
    buf.write((line + "\n").encode("utf-8"))
    buf.flush()


def ask_json(reason: str) -> dict:
    return {
        "continue": True,
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": reason,
        },
    }


def main() -> int:
    t0 = time.perf_counter()
    payload = read_payload()
    tool_name = str(payload.get("tool_name") or "")
    tool_input = payload.get("tool_input") or {}
    command = str(tool_input.get("command") or "")
    session_id = str(payload.get("session_id") or "")
    cwd = str(payload.get("cwd") or "")

    # 非命令类工具（万一 matcher 写宽了）不介入
    if tool_name and tool_name.lower() not in COMMAND_TOOLS:
        debug(f"非命令工具 {tool_name}，跳过判定")
        emit({"continue": True})
        return 0

    cfg, cfg_error = policy.load_config()
    decision = policy.decide(command, cfg, config_error=cfg_error)

    latency_ms = int((time.perf_counter() - t0) * 1000)

    record = policy.make_pre_record(
        command=command,
        decision=decision,
        tool_name=tool_name,
        session_id=session_id,
        cwd=cwd,
        latency_ms=latency_ms,
        requires_approval=tool_input.get("requires_approval"),
        schema_version=cfg.get("schema_version"),
    )
    policy.append_log(record, cfg)

    debug(f"{decision.decision} layer={decision.layer} rule={decision.rule_id} {latency_ms}ms")

    if decision.decision == "pass":
        # 机制停用：不给 permissionDecision，交回 CodeBuddy 默认审批
        emit({"continue": True})
        return 0

    emit({
        "continue": True,
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision.decision,
            "permissionDecisionReason": decision.reason,
        },
    })
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001 -- 顶层兜底：宁可多点一次确认，绝不放行
        debug(f"顶层异常 -> fail-closed ask: {exc}")
        emit(ask_json(f"白名单 hook 内部异常（fail-closed）：{exc}"))
        sys.exit(0)
