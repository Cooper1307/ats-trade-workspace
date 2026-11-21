# -*- coding: utf-8 -*-
r"""零积分补图位：全部本地 Pillow / 已有素材，不调用任何 AI 生图或云端图像服务。
- 01 FSZ 补 D1/D2（T3，不复用 EC500 内容）
- 01 补 D4 安装说明（T3，全 TBC）
- 全批次缺 D5 的目录补「Packing & Shipping」T3 信息图（全 TBC，明确标注需补实拍）
- 07 的 D5 用木桌实拍原样缩放（实物刻字证据，不作白底化，详情位允许场景底）
"""
import os
import importlib.util
from PIL import Image

TOOLS = r'd:\MyData\projects\01-活跃项目\07_外贸业务\tools\05_图片视频'
spec = importlib.util.spec_from_file_location('bsi', os.path.join(TOOLS, 'build_slot_images.py'))
bsi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bsi)

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
TBC = '[to be confirmed]'


def out(d, sub=''):
    p = os.path.join(BASE, d, '03_产出', '图位', sub) if sub else os.path.join(BASE, d, '03_产出', '图位')
    os.makedirs(p, exist_ok=True)
    return p


def panel(d, name, title, rows, sub=''):
    p = os.path.join(out(d, sub), name)
    bsi.save(bsi.detail_panel(title, rows), p, dry=False, force=True)
    print('OK %-24s %s' % (d[:24], name))


def dim(d, name, title, dims, sub=''):
    p = os.path.join(out(d, sub), name)
    bsi.save(bsi.dim_panel(title, dims), p, dry=False, force=True)
    print('OK %-24s %s' % (d[:24], name))


# ---------- 01 FSZ（字段只写 FSZ 自身，不复用 EC500 接线图内容） ----------
FSZ = [
    ('Model', 'ATS-FSZ (to be assigned)'),
    ('Product', 'Elevator Control Board — FSZ series'),
    ('Application', TBC),
    ('Input Voltage', TBC),
    ('Output', TBC),
    ('Terminal / Connector', TBC),
    ('Dimensions', TBC),
    ('Protocol', TBC),
    ('Mounting', TBC),
    ('Warranty', TBC),
    ('Documentation', TBC),
    ('Brand', 'ATS'),
]
panel('01_控制板_ATS-EC500', 'ATS-FSZ_详情D1_参数表_v1_750.png', 'FSZ Control Board — Specs', FSZ)
dim('01_控制板_ATS-EC500', 'ATS-FSZ_详情D2_尺寸示意_v1_750.png', 'FSZ Control Board',
    [('Length L', 'TBC'), ('Width W', 'TBC'), ('Height H', 'TBC')])
INSTALL = [
    ('Before Installation', 'Confirm model and wiring against the supplied drawing'),
    ('Power', TBC),
    ('Wiring', TBC),
    ('Terminal Torque', TBC),
    ('Commissioning', 'To be carried out by qualified personnel'),
    ('Safety', 'Isolate power before handling'),
    ('Environment', TBC),
    ('Documentation', TBC),
    ('Support', TBC),
    ('Brand', 'ATS'),
]
panel('01_控制板_ATS-EC500', 'ATS-FSZ_详情D4_安装说明_v1_750.png', 'FSZ — Installation Notes', INSTALL)

# ---------- 全批次 D5「Packing & Shipping」（信息图，全 TBC，不冒充包装实拍） ----------
PACK = lambda prod: [
    ('Product', prod),
    ('Packing Method', TBC),
    ('Inner Pack', TBC),
    ('Carton Size', TBC),
    ('Qty per Carton', TBC),
    ('Net / Gross Weight', TBC),
    ('Pallet / Container', TBC),
    ('Marking', 'Neutral packing, subject to confirmation'),
    ('Lead Time', TBC),
    ('Packing Photo', 'to be supplied — T3 info panel for now'),
    ('Confirmation', 'Specifications subject to written confirmation'),
    ('Brand', 'ATS'),
]

JOBS = [
    ('01_控制板_ATS-EC500', 'ATS-FSZ_详情D5_包装与装运_v1_750.png', 'FSZ — Packing & Shipping', 'FSZ Control Board', ''),
    ('02_滑板车胎_9.5-250', 'ATS-SCT95_详情D5_包装与装运_v1_750.png', 'Scooter Tire — Packing', 'Scooter Tire 9.5x2.50', ''),
    ('04_塞尔多瓦客户询盘', 'ATS-SLT500_详情D5_包装与装运_v1_750.png', 'Lift Table — Packing', 'Scissor Lift Table', ''),
    ('05_叉车轮辋_10寸OTR_13247139', 'ATS-ORW10_详情D5_包装与装运_v1_750.png', 'Forklift Rim — Packing', 'Forklift Rim 5.00F-10', ''),
    ('08_pepsen供应商商品_1040636532392', 'ATS-DGW-SIC_详情D5_包装与装运_v1_750.png', 'Guide Wheel — Packing', 'Diamond Cutting Guide Wheel', ''),
    ('09_pepsen供应商商品_1040084399376', 'ATS-DGW_详情D5_包装与装运_v1_750.png', 'PU Guide Wheel — Packing', 'PU Diamond Guide Wheel',
     '品A_白色金刚石包胶导轮_20261107'),
    ('09_pepsen供应商商品_1040084399376', 'ATS-DCW-PU_详情D5_包装与装运_v1_750.png', 'PU Wheel — Packing', 'PU Coated Guide Wheel',
     '品B_深灰PU包胶轮_20261107'),
    ('10_pepsen供应商商品_1092282096319', 'ATS-TWW-PU_详情D5_包装与装运_v1_750.png', 'Washer Wheel — Packing', 'Tunnel Washer PU Wheel', ''),
]
for d, name, title, prod, sub in JOBS:
    panel(d, name, title, PACK(prod), sub)

# ---------- 09 品A/品B 的 D3（结构说明 T3，避免归属存疑的 det1） ----------
D3A = [
    ('Product', 'PU Diamond Guide Wheel'),
    ('Tyre', 'White PU with abrasive ring (per photo)'),
    ('Hub', 'Metal hub (per photo)'),
    ('Outer Diameter', TBC), ('Bore', TBC), ('Width', TBC),
    ('Abrasive Grit', TBC), ('Bonding', TBC),
    ('Application', 'Precision cutting / guide equipment'),
    ('Fit Check', 'Confirm dimensions against supplied drawing'),
    ('Brand', 'ATS'),
]
D3B = [
    ('Product', 'PU Coated Guide Wheel'),
    ('Tyre', 'Dark grey polyurethane (per photo)'),
    ('Hub', '12-hole metal hub (per photo)'),
    ('Outer Diameter', TBC), ('Bore', TBC), ('Width', TBC),
    ('Hole Count / P.C.D.', TBC), ('Hardness', TBC),
    ('Application', 'Guide / drive wheel for handling equipment'),
    ('Fit Check', 'Confirm dimensions against supplied drawing'),
    ('Brand', 'ATS'),
]
panel('09_pepsen供应商商品_1040084399376', 'ATS-DGW_详情D3_轮面与轮芯说明_v1_750.png',
      'PU Diamond Wheel — Construction', D3A, '品A_白色金刚石包胶导轮_20261107')
panel('09_pepsen供应商商品_1040084399376', 'ATS-DCW-PU_详情D3_轮面与轮芯说明_v1_750.png',
      'PU Wheel — Construction', D3B, '品B_深灰PU包胶轮_20261107')

# ---------- 07 D5：木桌实拍原样缩放（实物刻字 S6204RS 证据，不白底化） ----------
src07 = os.path.join(BASE, r'07_6204RS轴承_1602005862006\02_素材\主图_现有5张_参考\主图_6204RS轴承_现有05_木桌实拍S6204RS_20261105.jpg')
if os.path.exists(src07):
    im = Image.open(src07).convert('RGB')
    w, h = im.size
    im.resize((750, int(h * 750 / w)), Image.LANCZOS).save(
        os.path.join(out('07_6204RS轴承_1602005862006'), 'ATS-S6204RS_详情D5_实物刻字_v1_750.jpg'),
        'JPEG', quality=92, optimize=True)
    print('OK 07 D5 实物刻字（原样缩放，不作白底化）')
print('DONE — 全部本地生成，零 AI 生图 / 零云端图像服务')
