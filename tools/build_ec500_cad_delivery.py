# -*- coding: utf-8 -*-
"""build_ec500_cad_delivery.py —— EC500 接线图 CAD 三语交付生成器

输入（只读）：
  10_对外交付/ATS-EC500_FSZ6_Wiring_Diagram_20261029/01_原参考素材/EC500_CAD提取_20261021/
      三菱控制图_英语版.dxf / 三菱控制图_西语版.dxf / i18n_map.json
输出：
  同项目 03_CAD交付/
      ATS-EC500_Wiring_EN.dxf / _ES.dxf / _ZH-EN双图层.dxf  + 各自 .pdf / .svg

改造内容（与 00_索引_README.md §一 口径一致）：
  1. 新增 FRAME 图层：页眉（公司中英文名 + 文档名 + Rev）与页脚（地址 + Cooper 联系方式 + 双域名）
  2. 新增 FRAME 图层：ATS 标题行（标题含 DOMESTIC / DOMÉSTICO / 家用，呼应原图"家用梯控制器"）
  3. 新增 NOTE 图层：数字顺序说明（按钮组/门组 1空2345 以实拍板为准，CAD 几何未重排）
  4. 中文版：基于英语版新增 ZH 图层，把同一位置的中文标注叠加上去（可开关图层，单文件双语）

用法：
  python tools/build_ec500_cad_delivery.py                # 全量
  python tools/build_ec500_cad_delivery.py --langs en     # 只出英语
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

import ezdxf
from ezdxf import recover

# ---------------------------------------------------------------- 口径常量
HEADER_BAND_TOP = 276.0          # 页眉文字基线
FOOTER_BAND_BOT = 26.0           # 页脚首行基线
TITLE_LINE_Y = 288.0             # ATS 标题行（图幅之上的页眉带内）

COMPANY_CN = r'{\fSimHei|b1|i0|c0|p49;武汉艾特斯进出口贸易有限公司}'
COMPANY_EN = 'ATS INTERNATIONAL TRADING'
DOC_TITLE = {
    'en': 'ATS-EC500 WIRING DIAGRAM  ·  Rev.A  ·  2026',
    'es': 'ESQUEMA DE CONEXIONES ATS-EC500  ·  Rev.A  ·  2026',
    'zh': 'ATS-EC500 家用电梯控制器接线图  ·  Rev.A  ·  2026',
}
ATS_TITLE = {
    'en': 'ATS-EC500  5-FLOOR DOMESTIC ELEVATOR CONTROLLER',
    'es': 'ATS-EC500  CONTROLADOR DE ASCENSOR DOMESTICO DE 5 PARADAS',
    'zh': 'ATS-EC500  5 层家用电梯智能控制器',
}
DOMAINS = {
    'en': 'www.atstrading.cn  ·  atsglobalparts.com (new site, coming soon)',
    'es': 'www.atstrading.cn  ·  atsglobalparts.com (sitio nuevo, proximamente)',
    'zh': 'www.atstrading.cn  ·  atsglobalparts.com (新站筹备中)',
}
ADDRESS = ('Room 2, 9th Floor, Building 5, Block B, Shimao Shili Xinghe, 27 Zuoling Avenue, '
           'Donghu High-Tech Zone, Wuhan, Hubei, China')
CONTACT = ('Cooper Chen · Technical Sales Director · WhatsApp/Mobile +86 152 8265 1307 · '
           'cooper.c@atstrading.cn')
NOTE_LINE = {
    'en': ('NOTE: button and door number order follows the actual board photo: '
           '1 - (blank) - 2 - 3 - 4 - 5.  The PNG / PDF sheets are the reference for ordering.'),
    'es': ('NOTA: el orden de numeros de botonera y puerta sigue la foto de la placa real: '
           '1 - (vacio) - 2 - 3 - 4 - 5.  Las hojas PNG / PDF son la referencia del orden.'),
    'zh': '注：按钮组与门组数字顺序以实拍板为准：1 -（空）- 2 - 3 - 4 - 5；顺序以 PNG / PDF 图为准。',
}

CJK = ''.join(chr(c) for c in (0x4E2D, 0x6587, 0x539F, 0x7248))          # 中文原版
EN = ''.join(chr(c) for c in (0x82F1, 0x8BED, 0x7248))                    # 英语版
ES = ''.join(chr(c) for c in (0x897F, 0x8BED, 0x7248))                    # 西语版


# ---------------------------------------------------------------- 工具
def find_project(root: Path) -> Path:
    for dp, dns, _ in os.walk(root):
        for d in dns:
            if d.startswith('ATS-EC500_FSZ6_Wiring_Diagram_20261029'):
                return Path(dp) / d
    raise SystemExit('找不到项目目录 ATS-EC500_FSZ6_Wiring_Diagram_20261029')


def find_cad_dir(project: Path) -> Path:
    for dp, dns, _ in os.walk(project):
        for d in dns:
            if d.startswith('EC500_CAD'):
                return Path(dp) / d
    raise SystemExit('找不到 CAD 提取目录')


def plain_text(e) -> str:
    t = e.dxf.text if e.dxftype() == 'TEXT' else e.text
    t = re.sub(r'\\f[^;]*;', '', t)
    t = re.sub(r'\\[A-Za-z][^;]*;', '', t)
    t = t.replace('\\P', ' ').replace('{', '').replace('}', '')
    return re.sub(r'\s+', ' ', t).strip()


def ensure_layer(doc, name: str, color: int) -> None:
    if name not in doc.layers:
        doc.layers.add(name, color=color)


def add_mtext(msp, text: str, x: float, y: float, h: float, layer: str,
              right: bool = False) -> None:
    attrs = {'layer': layer, 'char_height': h}
    if right:
        attrs['attachment_point'] = 5          # top-right
    ent = msp.add_mtext(text, dxfattribs=attrs)
    ent.set_location((x, y))


def add_line(msp, x1: float, y1: float, x2: float, y2: float, layer: str) -> None:
    msp.add_line((x1, y1), (x2, y2), dxfattribs={'layer': layer})


def add_frame(doc, msp, lang: str, x_left: float, x_right: float, y_top: float,
              y_bot: float) -> None:
    """页眉页脚带 + ATS 标题行。"""
    ensure_layer(doc, 'FRAME', 7)
    ensure_layer(doc, 'NOTE', 2)

    # 页眉：分隔线 + 公司（中文 SimHei + 英文）+ 右侧文档名
    add_line(msp, x_left, y_top + 3.5, x_right, y_top + 3.5, 'FRAME')
    add_mtext(msp, COMPANY_CN, x_left, y_top + 5.0, 3.2, 'FRAME')
    add_mtext(msp, COMPANY_EN, x_left, y_top + 9.5, 2.6, 'FRAME')
    add_mtext(msp, DOC_TITLE[lang], x_right, y_top + 5.0, 2.6, 'FRAME', right=True)

    # ATS 标题行（标题含 DOMESTIC / DOMESTICO / 家用）
    add_mtext(msp, ATS_TITLE[lang], x_left, TITLE_LINE_Y, 4.0, 'FRAME')

    # 页脚：地址 / 联系方式 / 双域名
    add_line(msp, x_left, y_bot + 6.0, x_right, y_bot + 6.0, 'FRAME')
    add_mtext(msp, ADDRESS, x_left, FOOTER_BAND_BOT + 1.0, 2.2, 'FRAME')
    add_mtext(msp, CONTACT, x_left, FOOTER_BAND_BOT - 2.6, 2.2, 'FRAME')
    add_mtext(msp, DOMAINS[lang], x_right, FOOTER_BAND_BOT - 2.6, 2.4, 'FRAME', right=True)

    # 注记：数字顺序口径
    add_mtext(msp, NOTE_LINE[lang], x_left, FOOTER_BAND_BOT - 7.0, 2.0, 'NOTE')


def build_zh_layer(doc, msp, en_to_zh: dict[str, str]) -> int:
    """把中文标注叠加到英语版同位置（同字号），形成双语可编辑 CAD。"""
    ensure_layer(doc, 'ZH', 3)
    added = 0
    for e in list(msp):
        if e.dxftype() not in ('TEXT', 'MTEXT'):
            continue
        if e.dxf.layer == 'ZH':
            continue
        zh = en_to_zh.get(plain_text(e))
        if not zh:
            continue
        h = getattr(e.dxf, 'height', None) or getattr(e.dxf, 'char_height', 0) or 2.0
        x, y = e.dxf.insert[0], e.dxf.insert[1]
        txt = r'{\fSimHei|b1|i0|c0|p49;' + zh + '}'
        if e.dxftype() == 'MTEXT':
            ent = msp.add_mtext(txt, dxfattribs={'layer': 'ZH', 'char_height': float(h)})
            ent.set_location((x, y))
        else:
            msp.add_text(txt, dxfattribs={'layer': 'ZH', 'height': float(h)}).set_placement((x, y))
        added += 1
    return added


def export_png_pdf_svg(doc, msp, out_base: Path) -> list[str]:
    """用 ezdxf drawing 导出 PDF / SVG（3DSOLID 等实体可能不被后端支持，失败则跳过并记录）。"""
    made = []
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        from ezdxf.addons.drawing import RenderContext, Frontend
        from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
        fig = plt.figure(figsize=(16, 9), dpi=150)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_axis_off()
        Frontend(RenderContext(doc), MatplotlibBackend(ax)).draw_layout(msp, finalize=True)
        pdf = out_base.with_suffix('.pdf')
        fig.savefig(pdf, format='pdf')
        plt.close(fig)
        made.append(pdf.name)
    except Exception as ex:            # noqa: BLE001
        print('  [warn] PDF 导出失败：%s' % ex)
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        from ezdxf.addons.drawing import RenderContext, Frontend
        from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
        fig = plt.figure(figsize=(16, 9), dpi=150)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_axis_off()
        Frontend(RenderContext(doc), MatplotlibBackend(ax)).draw_layout(msp, finalize=True)
        svg = out_base.with_suffix('.svg')
        fig.savefig(svg, format='svg')
        plt.close(fig)
        made.append(svg.name)
    except Exception as ex:            # noqa: BLE001
        print('  [warn] SVG 导出失败：%s' % ex)
    return made


def verify(path: Path, lang: str) -> dict:
    doc = ezdxf.readfile(path)
    msp = doc.modelspace()
    texts = [e for e in msp if e.dxftype() in ('TEXT', 'MTEXT')]
    blob = ' '.join(plain_text(e) for e in texts)
    return {
        'texts': len(texts),
        'layers': sorted({e.dxf.layer for e in msp}),
        'has_domestic': ('DOMESTIC' in blob.upper()) or ('DOMESTICO' in blob.upper()),
        'has_domains': ('atsglobalparts.com' in blob) and ('atstrading.cn' in blob),
        'has_contact': 'cooper.c@atstrading.cn' in blob,
        'has_3s': 'QUICK DOOR LOCK' in blob.upper(),
    }


def main() -> int:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description='EC500 接线图 CAD 三语交付生成')
    ap.add_argument('--langs', default='en,es,zh', help='逗号分隔：en,es,zh')
    ap.add_argument('--no-export', action='store_true', help='只出 DXF，不导 PDF/SVG')
    args = ap.parse_args()

    root = Path(__file__).resolve().parent.parent
    project = find_project(root)
    cad = find_cad_dir(project)
    outdir = project / '03_CAD交付'
    outdir.mkdir(parents=True, exist_ok=True)

    files = {f for f in os.listdir(cad) if f.endswith('.dxf')}
    src = {}
    for tag, key in ((EN, 'en'), (ES, 'es')):
        hit = [f for f in files if tag in f]
        if hit:
            src[key] = hit[0]
    if 'en' not in src:
        raise SystemExit('找不到英语版 DXF（%s）' % cad)

    # 中文对译表（英文 → 中文）
    en_to_zh: dict[str, str] = {}
    i18n = json.loads((cad / 'i18n_map.json').read_text(encoding='utf-8'))
    zh_to_en = i18n.get('zh_to_en', {})
    for zh, en in zh_to_en.items():
        en_to_zh.setdefault(str(en).strip(), str(zh).strip())
    print('i18n 中文条目：%d（英文→中文可反查 %d 条）' % (len(zh_to_en), len(en_to_zh)))

    plan = [('en', 'ATS-EC500_Wiring_EN'),
            ('es', 'ATS-EC500_Wiring_ES'),
            ('zh', 'ATS-EC500_Wiring_ZH-EN双语')]

    for lang, stem in plan:
        base_lang = 'en' if lang == 'zh' else lang
        if base_lang not in src:
            print('[skip] %s：缺少源 DXF' % lang)
            continue
        # 厂家 DXF 的 MATERIAL 表不完整，ezdxf 直接 saveas 会报 materials.get('ByLayer').dxf；
        # 用 recover.readfile 修复后再存（审计 0 错），否则退回跳过表头刷新的存法。
        doc, auditor = recover.readfile(cad / src[base_lang])
        if auditor.errors:
            print('  [warn] DXF 审计错误 %d 条（已自动修复）' % len(auditor.errors))
        msp = doc.modelspace()
        xs, ys = [], []
        for e in msp:
            if e.dxftype() in ('TEXT', 'MTEXT'):
                xs.append(e.dxf.insert[0]); ys.append(e.dxf.insert[1])
        x_left, x_right = min(xs) - 2, max(xs) + 2
        y_top, y_bot = max(ys) + 1, min(ys) - 2
        add_frame(doc, msp, lang, x_left, x_right, y_top, y_bot)
        if lang == 'zh':
            n = build_zh_layer(doc, msp, en_to_zh)
            print('[zh] 叠加中文标注 %d 条' % n)
        out = outdir / (stem + '.dxf')
        doc.saveas(out)
        v = verify(out, lang)
        print('[%s] %s  文字 %d  DOMESTIC=%s 双域名=%s 联系方式=%s 图层=%s'
              % (lang, out.name, v['texts'], v['has_domestic'], v['has_domains'],
                 v['has_contact'], ','.join(v['layers'])))
        if not args.no_export:
            made = export_png_pdf_svg(doc, msp, outdir / stem)
            print('     出版件：%s' % (', '.join(made) if made else '（导出失败，见上）'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
