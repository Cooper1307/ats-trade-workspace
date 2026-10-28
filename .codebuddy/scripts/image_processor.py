# -*- coding: utf-8 -*-
"""
Local Image Engineering & Batch Processing Tool for B2B E-commerce Listings
Provides automated padding, resizing, format conversion, EXIF stripping, and resolution auditing.
"""

import os
import sys
import argparse
from PIL import Image

SUPPORTED_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

def get_image_files(directory):
    files = []
    for f in os.listdir(directory):
        ext = os.path.splitext(f)[1].lower()
        if ext in SUPPORTED_EXTS:
            files.append(os.path.join(directory, f))
    return sorted(files)

def make_square(img, target_size=1000, bg_color=(255, 255, 255)):
    """Pads image into a 1:1 square canvas with target background color without stretching."""
    w, h = img.size
    ratio = min(target_size / w, target_size / h)
    new_w = int(w * ratio)
    new_h = int(h * ratio)
    
    resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    
    # Create canvas
    if img.mode == "RGBA" or (img.mode == "RGB" and bg_color == (255, 255, 255)):
        canvas = Image.new("RGBA", (target_size, target_size), (*bg_color, 255))
        canvas.paste(resized, ((target_size - new_w) // 2, (target_size - new_h) // 2), resized if resized.mode == "RGBA" else None)
        return canvas.convert("RGB")
    else:
        canvas = Image.new("RGB", (target_size, target_size), bg_color)
        canvas.paste(resized, ((target_size - new_w) // 2, (target_size - new_h) // 2))
        return canvas

def strip_exif(img):
    """Returns a copy of the image without any EXIF or proprietary metadata."""
    data = list(img.getdata())
    clean_img = Image.new(img.mode, img.size)
    clean_img.putdata(data)
    return clean_img

def process_square(src_dir, out_dir, target_size=1000):
    os.makedirs(out_dir, exist_ok=True)
    images = get_image_files(src_dir)
    print(f"Processing {len(images)} images to {target_size}x{target_size} square...")
    count = 0
    for p in images:
        try:
            with Image.open(p) as img:
                sq = make_square(img, target_size)
                base = os.path.splitext(os.path.basename(p))[0]
                out_path = os.path.join(out_dir, f"{base}_{target_size}x{target_size}.png")
                sq.save(out_path, "PNG", quality=95)
                count += 1
                print(f"  [OK] {os.path.basename(p)} -> {os.path.basename(out_path)}")
        except Exception as e:
            print(f"  [FAIL] {os.path.basename(p)}: {e}")
    print(f"Completed: {count}/{len(images)} images converted.\n")

def process_clean_exif(src_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    images = get_image_files(src_dir)
    print(f"Stripping EXIF metadata for {len(images)} images...")
    count = 0
    for p in images:
        try:
            with Image.open(p) as img:
                clean = strip_exif(img)
                out_path = os.path.join(out_dir, os.path.basename(p))
                clean.save(out_path, quality=95)
                count += 1
                print(f"  [Cleaned] {os.path.basename(p)}")
        except Exception as e:
            print(f"  [FAIL] {os.path.basename(p)}: {e}")
    print(f"Completed: {count}/{len(images)} images desensitized.\n")

def audit_directory(src_dir):
    images = get_image_files(src_dir)
    print(f"=== Image Audit Report: {src_dir} ({len(images)} files) ===")
    print(f"{'Filename':<35} | {'Size':<12} | {'Ratio':<7} | {'FileSize':<10} | {'Status'}")
    print("-" * 80)
    for p in images:
        try:
            with Image.open(p) as img:
                w, h = img.size
                ratio = f"{w/h:.2f}"
                fsize = f"{os.path.getsize(p) / 1024:.1f} KB"
                status = "OK"
                if w < 750 or h < 750:
                    status = "LOW_RES"
                elif w == h:
                    status = "1:1 PASS"
                print(f"{os.path.basename(p):<35} | {f'{w}x{h}':<12} | {ratio:<7} | {fsize:<10} | {status}")
        except Exception as e:
            print(f"{os.path.basename(p):<35} | ERROR: {e}")
    print("-" * 80 + "\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="B2B E-commerce Image Engineering Tool")
    parser.add_argument("--audit", help="Audit image specifications in directory")
    parser.add_argument("--square", help="Source directory to pad and resize to square")
    parser.add_argument("--out", default="", help="Output directory for processed images")
    parser.add_argument("--size", type=int, default=1000, help="Target square size (default: 1000)")
    parser.add_argument("--clean-exif", help="Strip EXIF metadata from directory")

    args = parser.parse_args()

    if args.audit:
        audit_directory(args.audit)
    elif args.square:
        out = args.out if args.out else os.path.join(args.square, "square_output")
        process_square(args.square, out, args.size)
    elif args.clean_exif:
        out = args.out if args.out else os.path.join(args.clean_exif, "clean_output")
        process_clean_exif(args.clean_exif, out)
    else:
        parser.print_help()
