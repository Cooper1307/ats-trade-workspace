# -*- coding: utf-8 -*-
"""Source-aware validation for facts, claims, and paid API budgets."""

import json
import os
from datetime import datetime


NUMERIC_FIELDS = {
    "capacity",
    "max_lift_height",
    "min_height",
    "platform_length",
    "platform_size",
    "wheel_diameter",
    "net_weight",
    "moq",
    "lead_time",
}


def _source_entry(product_data, field):
    return product_data.get("sources", {}).get(field)


def validate_product_data(product_data):
    """Return blocking errors and non-blocking warnings before rendering."""
    errors = []
    warnings = []

    for field in NUMERIC_FIELDS:
        value = product_data.get(field)
        if value not in (None, "") and not _source_entry(product_data, field):
            errors.append(f"{field}: value has no source reference")

    if product_data.get("certifications") and not _source_entry(product_data, "certifications"):
        errors.append("certifications: claim has no source reference")

    for index, callout in enumerate(product_data.get("callouts", []), start=1):
        if not callout.get("source"):
            errors.append(f"callout {index}: text has no source reference")

    for index, claim in enumerate(product_data.get("claims", []), start=1):
        if not claim.get("source"):
            errors.append(f"claim {index}: text has no source reference")

    if product_data.get("comparison_models"):
        for index, model in enumerate(product_data["comparison_models"], start=1):
            if not model.get("source"):
                errors.append(f"comparison model {index}: row has no source reference")

    if not product_data.get("model"):
        warnings.append("model missing: a neutral SKU code will be used")
    if not product_data.get("short_name"):
        warnings.append("short_name missing: a generic product name will be used")

    return errors, warnings


def load_budget_config(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def can_use_paid_api(config, ledger, sku, estimated_cost_usd):
    """Simple key-only budget gate: no SDK orchestration required."""
    mode = config.get("mode", "local_only")
    if mode == "local_only":
        return False, "budget mode is local_only"

    sku_usage = ledger.get("sku_usage", {}).get(sku, {})
    current_calls = sku_usage.get("paid_calls", 0)
    current_cost = sku_usage.get("paid_cost_usd", 0.0)
    if current_calls >= config.get("max_paid_calls_per_sku", 0):
        return False, "per-SKU paid call limit reached"
    if current_cost + estimated_cost_usd > config.get("max_paid_cost_usd_per_sku", 0.0):
        return False, "per-SKU cost ceiling reached"
    if ledger.get("month_paid_cost_usd", 0.0) + estimated_cost_usd > config.get("monthly_budget_usd", 0.0):
        return False, "monthly budget ceiling reached"
    return True, "allowed"


def write_run_manifest(path, payload):
    payload = dict(payload)
    payload["generated_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
