import os
import subprocess
import tempfile
from pathlib import Path

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
base_dir = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材\产品发布素材\2026年9月25日\托盘\1008 九脚网格托盘\202609260102")
output_dir = base_dir / "finished_assets"
output_dir.mkdir(parents=True, exist_ok=True)

# 1. Check and unify SVGs in base_dir
svg_files = list(base_dir.glob("*.svg"))
print(f"Found {len(svg_files)} SVGs to check and unify...")

for svg_path in svg_files:
    txt = svg_path.read_text(encoding="utf-8")
    modified = False
    
    # Ensure company name rule: ATS International Trading, no Co, Ltd
    if "ATS Import & Export Co., Ltd." in txt:
        txt = txt.replace("ATS Import & Export Co., Ltd.", "ATS International Trading")
        modified = True
    if "ATS Import & Export Trading Co., Ltd." in txt:
        txt = txt.replace("ATS Import & Export Trading Co., Ltd.", "ATS International Trading")
        modified = True
    if "ATS LOGISTICS ADVANTAGE" in txt:
        txt = txt.replace("ATS LOGISTICS ADVANTAGE", "ATS International Trading | LOGISTICS ADVANTAGE")
        modified = True
    if "ATS TECHNICAL DATA SHEET" in txt:
        txt = txt.replace("ATS TECHNICAL DATA SHEET", "ATS International Trading | TECHNICAL DATA SHEET")
        modified = True

    if modified:
        svg_path.write_text(txt, encoding="utf-8")
        print(f"Updated branding in {svg_path.name}")

# 2. Render target SVGs to finished_assets using headless chrome
render_targets = [
    ("ats-grid-plastic-pallet-1008-factory-direct-shot-01.svg", "ats-grid-plastic-pallet-1008-factory-direct-shot-01.jpg"),
    ("ats-grid-plastic-pallet-1008-nestable-advantage-01.svg", "ats-grid-plastic-pallet-1008-nestable-advantage-01.jpg"),
    ("ats-grid-plastic-pallet-1008-technical-data-sheet-01.svg", "ats-grid-plastic-pallet-1008-technical-data-sheet-01.jpg")
]

user_data = Path(tempfile.gettempdir()) / "chrome_batch_render"

for svg_name, out_jpg_name in render_targets:
    svg_path = base_dir / svg_name
    if not svg_path.exists():
        print(f"Warning: {svg_name} does not exist, skipping")
        continue
    
    svg_code = svg_path.read_text(encoding="utf-8")
    html_content = (
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        "<style>* { margin:0; padding:0; box-sizing:border-box; } "
        "html, body { width:1000px; height:1000px; overflow:hidden; background:#fff; } "
        "svg { display:block; width:1000px; height:1000px; }</style></head><body>"
        + svg_code +
        "</body></html>"
    )
    
    html_tmp = Path(tempfile.gettempdir()) / f"render_{Path(svg_name).stem}.html"
    html_tmp.write_text(html_content, encoding="utf-8")
    
    out_png_tmp = Path(tempfile.gettempdir()) / f"tmp_{Path(svg_name).stem}.png"
    if out_png_tmp.exists():
        out_png_tmp.unlink()
        
    cmd = [
        chrome,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--force-device-scale-factor=1",
        "--hide-scrollbars",
        f"--user-data-dir={user_data}",
        "--window-size=1000,1000",
        f"--screenshot={out_png_tmp}",
        html_tmp.as_uri()
    ]
    subprocess.run(cmd, timeout=30)
    
    if out_png_tmp.exists():
        from PIL import Image
        im = Image.open(out_png_tmp).convert("RGB")
        target_path = output_dir / out_jpg_name
        im.save(target_path, "JPEG", quality=95, optimize=True)
        print(f"[OK] Rendered and saved: {target_path.name} (1000x1000)")
    else:
        print(f"[FAIL] Rendering failed for {svg_name}")

# 3. Copy/Link already perfected master images to finished_assets
import shutil
for ready_name in [
    "ats-grid-plastic-pallet-1008-hero-white-bg-01.jpg",
    "ats-grid-plastic-pallet-1008-dimension-diagram-01.jpg"
]:
    src = base_dir / ready_name
    dst = output_dir / ready_name
    if src.exists():
        shutil.copy2(src, dst)
        print(f"[OK] Copied master image to finished_assets: {dst.name}")

print("Batch rendering and finishing completed!")
