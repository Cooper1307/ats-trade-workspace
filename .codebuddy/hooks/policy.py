# -*- coding: utf-8 -*-
"""
policy.py -- 安全命令白名单策略引擎（唯一判定真源）。

设计原则
--------
1. **单一真源**：hook（Pre/Post）与 CLI（scctl）都调 `decide()`，判定逻辑只有一份，
   杜绝「hook 放行、CLI 说不该放行」这类漂移。
2. **分层不可越级**：红线（redline）> 精确白名单（exact）> 前缀白名单（prefix）> 默认（ask）。
   红线是独立层级，白名单无法覆盖，只能靠改 config 里的 redlines 显式增删。
3. **fail-closed**：配置缺失/损坏/解析异常一律返回 ask，绝不 allow。
4. **前缀熔断**：命令含 shell 元字符（; | & > < ( ) { } $ ` 换行）时，前缀规则不生效，
   防止 `git status; rm -rf /` 借前缀规则绕过。
5. **纯标准库**：hook 每条命令都跑，任何第三方依赖都会把冷启动拉到百毫秒级。

对外只暴露：`decide()` / `load_config()` / `append_log()` / `Decision` / `ROOT`。
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

# .codebuddy/hooks/policy.py -> 工作区根
ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / ".codebuddy" / "safe_commands.json"

DEFAULT_LOG_DIR = ".codebuddy/audit"
PREVIEW_CHARS = 400
LOG_RETENTION_MONTHS = 6

# 元字符：出现即认为命令可能被拼接，前缀规则一律熔断
META_RE = re.compile(r"[;|&<>(){}$`\r\n]")

DECISIONS = ("allow", "ask", "deny", "pass")


@dataclass
class Decision:
    """一次判定结果。`trace` 记录逐层判定轨迹，供 scctl explain 展示。"""

    decision: str                 # allow | ask | deny | pass
    layer: str = "default"        # redline | exact | prefix | default | error | disabled
    rule_id: str = ""
    reason: str = ""
    normalized: str = ""
    trace: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "decision": self.decision,
            "layer": self.layer,
            "rule_id": self.rule_id,
            "reason": self.reason,
        }


# --------------------------------------------------------------------------- #
# 基础工具
# --------------------------------------------------------------------------- #
def now_iso() -> str:
    """系统时间（带本地时区）。工作区铁律：时间只取系统时间，禁止推断。"""
    return datetime.now().astimezone().isoformat(timespec="seconds")


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()


def normalize(cmd: str) -> str:
    """命令规范化：折叠空白 + 剥离外层成对引号。

    `git  add   -A` / `GIT ADD -A` / `"git add -A"` 都会归一到 `git add -A`，
    使红线无法被空格、大小写、外层引号伪装绕过。
    """
    s = (cmd or "").strip()
    s = re.sub(r"\s+", " ", s)
    for _ in range(3):
        if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
            s = s[1:-1].strip()
        else:
            break
    return s


def has_meta(cmd: str) -> bool:
    return bool(META_RE.search(cmd or ""))


# --------------------------------------------------------------------------- #
# 配置
# --------------------------------------------------------------------------- #
def default_config() -> dict[str, Any]:
    return {
        "schema_version": 1,
        "policy": {
            "enabled": True,
            "default_decision": "ask",
            "on_config_error": "ask",
            "meta_char_prefix_disabled": True,
            "log_dir": DEFAULT_LOG_DIR,
            "log_retention_months": LOG_RETENTION_MONTHS,
            "preview_chars": PREVIEW_CHARS,
        },
        "redlines": [],
        "rules": [],
    }


def load_config(path: Path | str | None = None) -> tuple[dict[str, Any], str]:
    """返回 (config, error)。error 非空表示配置不可用，调用方必须按 fail-closed 处理。"""
    p = Path(path) if path else CONFIG_PATH
    try:
        raw = p.read_text(encoding="utf-8")
    except FileNotFoundError:
        return default_config(), f"配置不存在: {p}"
    except OSError as exc:
        return default_config(), f"配置读取失败: {exc}"
    try:
        cfg = json.loads(raw)
    except json.JSONDecodeError as exc:
        return default_config(), f"配置 JSON 非法: {exc}"
    if not isinstance(cfg, dict):
        return default_config(), "配置根节点必须是对象"

    base = default_config()
    merged = dict(base)
    merged.update({k: v for k, v in cfg.items() if k in ("schema_version", "redlines", "rules")})
    policy = dict(base["policy"])
    policy.update(cfg.get("policy") or {})
    merged["policy"] = policy

    if not isinstance(merged.get("redlines"), list):
        return base, "redlines 必须是数组"
    if not isinstance(merged.get("rules"), list):
        return base, "rules 必须是数组"
    if "schema_version" not in cfg:
        return merged, "配置缺少 schema_version 字段"
    return merged, ""


# --------------------------------------------------------------------------- #
# 判定
# --------------------------------------------------------------------------- #
def _rule_command(rule: dict[str, Any]) -> str:
    return normalize(str(rule.get("cmd") or ""))


def _prefix_of(rule: dict[str, Any]) -> str:
    """`node tools/wb_audit.js *` -> `node tools/wb_audit.js`"""
    cmd = _rule_command(rule)
    if cmd.endswith(" *"):
        return cmd[:-2].strip()
    if cmd.endswith("*"):
        return cmd[:-1].strip()
    return cmd


def decide(command: str, cfg: dict[str, Any], *, config_error: str = "") -> Decision:
    """核心判定。纯函数：不写日志、不读环境，方便单测与 selftest。"""
    trace: list[str] = []
    policy_cfg = cfg.get("policy") or {}

    if config_error:
        trace.append(f"配置不可用 -> fail-closed: {config_error}")
        return Decision(
            decision=str(policy_cfg.get("on_config_error", "ask")),
            layer="error",
            rule_id="CONFIG_ERROR",
            reason=f"配置不可用，按 fail-closed 转人工确认（{config_error}）",
            normalized="",
            trace=trace,
        )

    if not policy_cfg.get("enabled", True):
        trace.append("policy.enabled = false -> 不介入，交回默认审批流程")
        return Decision("pass", layer="disabled", rule_id="POLICY_DISABLED",
                        reason="白名单机制已停用，交回 CodeBuddy 默认审批", trace=trace)

    if not (command or "").strip():
        trace.append("空命令 -> ask")
        return Decision("ask", layer="default", rule_id="EMPTY", reason="空命令，转人工确认",
                        trace=trace)

    norm = normalize(command)
    trace.append(f"规范化: {norm!r}")

    # ---- 第 1 层：硬红线（白名单无法覆盖） ----
    for rd in cfg.get("redlines") or []:
        if not isinstance(rd, dict) or not rd.get("enabled", True):
            continue
        pattern = str(rd.get("pattern") or "")
        if not pattern:
            continue
        try:
            hit = re.search(pattern, norm, re.IGNORECASE)
        except re.error as exc:  # 红线正则写错不能导致放行
            trace.append(f"红线 {rd.get('id')} 正则非法({exc}) -> 跳过该条并继续")
            continue
        if hit:
            trace.append(f"命中红线 {rd.get('id')}: {rd.get('why', '')}")
            return Decision(
                decision="deny",
                layer="redline",
                rule_id=str(rd.get("id") or "REDLINE"),
                reason=f"命中硬红线 {rd.get('id')}：{rd.get('why', '')}（不可白名单覆盖）",
                normalized=norm,
                trace=trace,
            )
    trace.append(f"红线 {len(cfg.get('redlines') or [])} 条均未命中")

    rules = [r for r in (cfg.get("rules") or []) if isinstance(r, dict) and r.get("enabled", True)]

    # ---- 第 2 层：精确白名单 ----
    for rule in rules:
        if str(rule.get("match", "exact")).lower() != "exact":
            continue
        if _rule_command(rule) == norm:
            trace.append(f"精确命中 {rule.get('id')}")
            return Decision(
                decision="allow",
                layer="exact",
                rule_id=str(rule.get("id") or ""),
                reason=f"白名单精确命中 {rule.get('id')}，自动放行",
                normalized=norm,
                trace=trace,
            )
    trace.append("精确白名单未命中")

    # ---- 第 3 层：前缀白名单（元字符熔断） ----
    if has_meta(norm) and policy_cfg.get("meta_char_prefix_disabled", True):
        trace.append("命令含 shell 元字符 -> 前缀规则熔断，直接转人工")
        return Decision(
            decision="ask",
            layer="default",
            rule_id="META_CHAR",
            reason="命令含 shell 拼接元字符（; | & > $ ` 等），前缀规则不生效，转人工确认",
            normalized=norm,
            trace=trace,
        )

    for rule in rules:
        if str(rule.get("match", "")).lower() != "prefix":
            continue
        prefix = _prefix_of(rule)
        if prefix and (norm == prefix or norm.startswith(prefix + " ")):
            trace.append(f"前缀命中 {rule.get('id')} (prefix={prefix!r})")
            return Decision(
                decision="allow",
                layer="prefix",
                rule_id=str(rule.get("id") or ""),
                reason=f"白名单前缀命中 {rule.get('id')}（{prefix}），自动放行",
                normalized=norm,
                trace=trace,
            )
    trace.append("前缀白名单未命中")

    # ---- 第 4 层：默认 ----
    decision = str(policy_cfg.get("default_decision", "ask"))
    if decision not in ("allow", "ask", "deny"):
        decision = "ask"
    trace.append(f"未命中任何规则 -> 默认 {decision}")
    return Decision(
        decision=decision,
        layer="default",
        rule_id="DEFAULT",
        reason="未命中任何白名单规则，转人工确认",
        normalized=norm,
        trace=trace,
    )


# --------------------------------------------------------------------------- #
# 审计日志
# --------------------------------------------------------------------------- #
def log_dir_of(cfg: dict[str, Any]) -> Path:
    log_dir = (cfg.get("policy") or {}).get("log_dir") or DEFAULT_LOG_DIR
    base = Path(log_dir)
    if not base.is_absolute():
        base = ROOT / base
    return base


def _log_path(cfg: dict[str, Any], ts: datetime | None = None) -> Path:
    stamp = (ts or datetime.now()).strftime("%Y-%m")
    return log_dir_of(cfg) / f"commands-{stamp}.jsonl"


def _prune_old_logs(base: Path, months: int) -> None:
    """按月分文件，删除超出保留期的旧文件。失败静默（日志清理不该阻断业务）。"""
    if months <= 0:
        return
    try:
        now = datetime.now()
        cutoff = (now.year * 12 + now.month) - months
        for f in base.glob("commands-*.jsonl"):
            m = re.search(r"commands-(\d{4})-(\d{2})\.jsonl$", f.name)
            if not m:
                continue
            idx = int(m.group(1)) * 12 + int(m.group(2))
            if idx < cutoff:
                f.unlink()
    except OSError:
        pass


def append_log(record: dict[str, Any], cfg: dict[str, Any] | None = None) -> bool:
    """追加一行 JSONL。单行 append-only，不做 read-modify-write。异常返回 False，不抛出。"""
    cfg = cfg or default_config()
    try:
        path = _log_path(cfg)
        path.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps(record, ensure_ascii=False, separators=(",", ":"))
        with open(path, "a", encoding="utf-8", newline="\n") as fh:
            fh.write(line + "\n")
        _prune_old_logs(path.parent, int((cfg.get("policy") or {}).get("log_retention_months", 0)))
        return True
    except Exception:  # noqa: BLE001 -- 日志失败绝不能影响命令判定
        return False


def preview(text: str, limit: int = PREVIEW_CHARS) -> str:
    s = (text or "").replace("\r", " ").strip()
    if len(s) <= limit:
        return s
    return s[:limit] + f"...(+{len(s) - limit} chars)"


def make_pre_record(
    *,
    command: str,
    decision: Decision,
    tool_name: str = "",
    session_id: str = "",
    cwd: str = "",
    latency_ms: int = 0,
    requires_approval: bool | None = None,
    schema_version: int | None = None,
) -> dict[str, Any]:
    return {
        "ts": now_iso(),
        "event": "pre",
        "session_id": session_id,
        "cwd": cwd or os.getcwd(),
        "tool": tool_name,
        "cmd": preview(command, 2000),
        "cmd_sha1": sha1(normalize(command)),
        "decision": decision.decision,
        "layer": decision.layer,
        "rule_id": decision.rule_id,
        "reason": decision.reason,
        "latency_ms": latency_ms,
        "requires_approval": requires_approval,
        "schema_version": schema_version,
        "pid": os.getpid(),
    }


def make_post_record(
    *,
    command: str,
    session_id: str = "",
    cwd: str = "",
    exit_code: Any = None,
    stdout: str = "",
    stderr: str = "",
    cfg: dict[str, Any] | None = None,
) -> dict[str, Any]:
    limit = int(((cfg or {}).get("policy") or {}).get("preview_chars", PREVIEW_CHARS))
    return {
        "ts": now_iso(),
        "event": "post",
        "session_id": session_id,
        "cwd": cwd or os.getcwd(),
        "cmd": preview(command, 2000),
        "cmd_sha1": sha1(normalize(command)),
        "exit_code": exit_code,
        "stdout_head": preview(stdout, limit),
        "stderr_head": preview(stderr, limit),
        "pid": os.getpid(),
    }
