# -*- coding: utf-8 -*-
import os, shutil
from PIL import Image

base_dir = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月26日发品\三菱电梯梯级优化\P图后的结果"
target_main = os.path.join(base_dir, "01_主图")
target_detail = os.path.join(base_dir, "02_详情图")
target_source = os.path.join(base_dir, "00_实拍与原图存档")

os.makedirs(target_main, exist_ok=True)
os.makedirs(target_detail, exist_ok=True)
os.makedirs(target_source, exist_ok=True)

# 1. 主图配置 (目标: 1000x1000 JPG, <=5MB, 纯正方形, 留白优化)
main_configs = [
    {
        "src": "三菱扶梯梯级_1000型_电商主图_1比1方形纯白底.png",
        "dst": "主图01_整机实物_1000型压铸铝合金梯级_纯白底.jpg",
        "desc": "主图第1张：纯产品白底"
    },
    {
        "src": "三菱J型扶梯梯级_J619003A201C_电商纯白底主图.png",
        "dst": "主图02_全貌多视角_J型梯级J619003A201C_纯白底.jpg",
        "desc": "主图第2张：J型产品多视角"
    },
    {
        "src": "三菱扶梯梯级_1000型_现场维保实拍场景图_真实感精修.png",
        "dst": "主图03_工程维保场景_扶梯轨道安装实拍.jpg",
        "desc": "主图第3张：现场工程场景"
    },
    {
        "src": "三菱J型扶梯梯级_J619003A201C_AI图生图铸造细节标注图.png",
        "dst": "主图04_结构细节特写_压铸加强筋与钢印.jpg",
        "desc": "主图第4张：机械与铸造细节特写"
    },
    {
        "src": "03_原厂合包加强筋_J619001A201B_去红圈精修图.png",
        "dst": "主图05_内部加固结构_原厂J619001A201B钢印.jpg",
        "desc": "主图第5张：原装模具钢印与加强筋"
    },
    {
        "src": "三菱扶梯梯级_J619001A201B_图生图精修仓库合包图.png",
        "dst": "主图06_出口重载包装_两块扣合加固地牛出库实拍.jpg",
        "desc": "主图第6张：两件合包出库实拍"
    }
]

print("=== 正在处理【01_主图】（1000x1000, 纯白底垫底, JPG格式, <=5M）===")
for cfg in main_configs:
    sp = os.path.join(base_dir, cfg["src"])
    dp = os.path.join(target_main, cfg["dst"])
    if not os.path.exists(sp):
        print("Warning: " + sp + " not found!")
        continue
    with Image.open(sp) as im:
        w, h = im.size
        target_size = 1000
        ratio = min(target_size / float(w), target_size / float(h))
        new_w = int(w * ratio)
        new_h = int(h * ratio)
        resized = im.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        canvas = Image.new("RGB", (target_size, target_size), (255, 255, 255))
        canvas.paste(resized, ((target_size - new_w) // 2, (target_size - new_h) // 2))
        
        canvas.save(dp, "JPEG", quality=95)
        size_kb = os.path.getsize(dp) / 1024.0
        print(f"  [主图OK] {cfg['dst']} | 1000x1000 | {size_kb:.1f} KB")

# 2. 详情图配置 (目标: 750px 宽 规范图 + 1200px 宽 高清原版图)
detail_configs = [
    {
        "src": "escalator_step_specifications_1200x1200.png",
        "dst_750": "详情图01_技术参数表_15项核心规格_750w.jpg",
        "dst_1200": "详情图01_技术参数表_15项核心规格_1200w.jpg",
    },
    {
        "src": "escalator_step_details_1200x1200.png",
        "dst_750": "详情图02_四合一部件工艺与钢印特写_750w.jpg",
        "dst_1200": "详情图02_四合一部件工艺与钢印特写_1200w.jpg",
    },
    {
        "src": "escalator_step_packaging_1200x1200.png",
        "dst_750": "详情图03_外贸包装与物流航线规范_750w.jpg",
        "dst_1200": "详情图03_外贸包装与物流航线规范_1200w.jpg",
    },
    {
        "src": "三菱扶梯梯级_1000型_商详工程参数图_精准标注版_1000mm.png",
        "dst_750": "详情图04_1000mm踏面宽度CAD精准标注图_750w.jpg",
        "dst_1200": "详情图04_1000mm踏面宽度CAD精准标注图_1200w.jpg",
    }
]

print("\n=== 正在处理【02_详情图】（750px标准宽度 + 1200px高清版, JPG格式, <=3M）===")
for cfg in detail_configs:
    sp = os.path.join(base_dir, cfg["src"])
    if not os.path.exists(sp):
        print("Warning: " + sp + " not found!")
        continue
    with Image.open(sp) as im:
        w, h = im.size
        h_750 = int(h * (750.0 / float(w)))
        im_750 = im.resize((750, h_750), Image.Resampling.LANCZOS)
        dp_750 = os.path.join(target_detail, cfg["dst_750"])
        im_750.convert("RGB").save(dp_750, "JPEG", quality=95)
        size_750 = os.path.getsize(dp_750) / 1024.0
        print(f"  [详情图750px OK] {cfg['dst_750']} | 750x{h_750} | {size_750:.1f} KB")
        
        dp_1200 = os.path.join(target_detail, cfg["dst_1200"])
        im.convert("RGB").save(dp_1200, "JPEG", quality=95)
        size_1200 = os.path.getsize(dp_1200) / 1024.0
        print(f"  [详情图1200px OK] {cfg['dst_1200']} | {w}x{h} | {size_1200:.1f} KB")

# 3. 归档【00_实拍与原图存档】
print("\n=== 正在归档【00_实拍与原图存档】===")
raw_files = [
    "三菱扶梯梯级_J619001A201B_原厂结构斜梁钢印特写.jpg",
    "三菱扶梯梯级_铰链支架铸件钢印特写_YS1008788.jpg",
    "三菱扶梯梯级_现场轨道侧面三角桁架与从动轮实拍.jpg",
    "三菱J型扶梯梯级_J619003A201C_模具钢印实拍细节图.png",
    "三菱扶梯梯级_1000型_商详工程参数图_3比4竖版.png"
]
for rf in raw_files:
    sp = os.path.join(base_dir, rf)
    if os.path.exists(sp):
        dp = os.path.join(target_source, rf)
        shutil.copy2(sp, dp)
        print(f"  [存档OK] {rf}")

# 4. 清理旧的零散临时文件
temp_imgs = [
    "img-mvq4fidd-e48220fd.png",
    "img-mvq4jj9a-6babab2e.png",
    "img-mvq51t33-f15ca034.png",
    "img-mvq537do-1ca30982.png",
    "img-mvq57be5-0d40ea06.png"
]
temp_archive = os.path.join(base_dir, "00_实拍与原图存档", "_intermediate_drafts")
os.makedirs(temp_archive, exist_ok=True)
for tf in temp_imgs:
    sp = os.path.join(base_dir, tf)
    if os.path.exists(sp):
        shutil.move(sp, os.path.join(temp_archive, tf))
print("临时草稿已移入 _intermediate_drafts 子目录。")
