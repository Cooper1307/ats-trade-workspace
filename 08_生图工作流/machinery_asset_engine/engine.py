# -*- coding: utf-8 -*-
"""Core local-first rendering pipeline for Alibaba.com machinery assets."""

import os
import time
from pathlib import Path

from PIL import Image, ImageDraw

from asset_pipeline import paste_grounded, prepare_product_asset
from config import CANVAS_SIZE, COLORS
from content_guard import validate_product_data, write_run_manifest
from render_callout import render_callout_image
from render_dimension import render_dimension_image
from render_scene_composite import render_scene_image
from render_spec_table import render_spec_table_image


class MachineryAssetEngine:
    def __init__(self, output_root=None, cache_root=None, manifest_root=None):
        workflow_root = Path(__file__).resolve().parents[1]
        self.output_root = Path(output_root) if output_root else workflow_root / "output_showcase"
        self.cache_root = Path(cache_root) if cache_root else workflow_root / "cache" / "cutouts"
        self.manifest_root = Path(manifest_root) if manifest_root else workflow_root / "run_manifests"
        self.output_root.mkdir(parents=True, exist_ok=True)
        self.cache_root.mkdir(parents=True, exist_ok=True)
        self.manifest_root.mkdir(parents=True, exist_ok=True)

    def render_slot1_hero(self, product_asset, output_path):
        """Alibaba.com hero: pure white, real product only, no badges or copy."""
        canvas = Image.new("RGBA", CANVAS_SIZE, COLORS["white"])
        paste_grounded(canvas, product_asset, (95, 82, 905, 914), shadow_opacity=30, shadow_blur=18)
        canvas.convert("RGB").save(output_path, quality=95, optimize=True)
        return output_path

    def generate_full_suite(self, product_data, source_img_path, sku_id=None):
        errors, warnings = validate_product_data(product_data)
        if errors:
            raise ValueError("Source validation failed: " + "; ".join(errors))

        sku = sku_id or product_data.get("model") or "SKU_ITEM"
        target_dir = self.output_root / sku
        target_dir.mkdir(parents=True, exist_ok=True)
        product_asset, cache_path = prepare_product_asset(source_img_path, self.cache_root)

        output_paths = {
            "slot1_hero": target_dir / f"{sku}_01_Hero_v2.jpg",
            "slot2_scene": target_dir / f"{sku}_02_Scene_v2.jpg",
            "slot3_dimension": target_dir / f"{sku}_03_Dimension_v2.jpg",
            "slot4_anatomy": target_dir / f"{sku}_04_Anatomy_v2.jpg",
            "slot5_spectable": target_dir / f"{sku}_05_SpecTable_v2.jpg",
        }

        start_time = time.perf_counter()
        self.render_slot1_hero(product_asset, output_paths["slot1_hero"])
        render_scene_image(product_asset, product_data, output_paths["slot2_scene"])
        render_dimension_image(product_asset, product_data, output_paths["slot3_dimension"])
        render_callout_image(product_asset, product_data, output_paths["slot4_anatomy"])
        render_spec_table_image(product_asset, product_data, output_paths["slot5_spectable"])
        duration = round(time.perf_counter() - start_time, 3)

        result = {
            "status": "completed",
            "sku": sku,
            "product_name": product_data.get("short_name", ""),
            "duration_seconds": duration,
            "tokens_consumed": 0,
            "paid_api_calls": 0,
            "paid_api_cost_usd": 0.0,
            "cache": {"product_cutout": cache_path},
            "warnings": warnings,
            "images": {key: str(path) for key, path in output_paths.items()},
        }
        manifest_path = self.manifest_root / f"{sku}_latest.json"
        write_run_manifest(str(manifest_path), result)
        result["manifest"] = str(manifest_path)
        return result
