# -*- coding: utf-8 -*-
"""Run one product or a JSON list through the local-first rendering engine."""

import argparse
import json
from pathlib import Path

from PIL import Image

from engine import MachineryAssetEngine


def load_products(path):
    with open(path, "r", encoding="utf-8") as handle:
        payload = json.load(handle)
    return payload if isinstance(payload, list) else [payload]


def run(input_json, image_override=None):
    workflow_root = Path(__file__).resolve().parents[1]
    engine = MachineryAssetEngine()
    products = load_products(input_json)
    results = []

    for product in products:
        source_name = image_override or product.get("source_image")
        if not source_name:
            raise ValueError("source_image is required")
        source_path = Path(source_name)
        if not source_path.is_absolute():
            source_path = workflow_root / "sample_assets" / source_path
        result = engine.generate_full_suite(product, str(source_path), sku_id=product.get("model"))
        for path in result["images"].values():
            with Image.open(path) as image:
                if image.size != (1000, 1000):
                    raise ValueError(f"Unexpected image size: {path} -> {image.size}")
        results.append(result)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    return results


def main():
    workflow_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Render verified machinery listing assets locally.")
    parser.add_argument(
        "--input",
        default=str(workflow_root / "sample_assets" / "MHL-500_verified.json"),
        help="Product JSON object or list",
    )
    parser.add_argument("--image", help="Optional image path override")
    args = parser.parse_args()
    run(args.input, args.image)


if __name__ == "__main__":
    main()
