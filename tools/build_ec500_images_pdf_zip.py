# -*- coding: utf-8 -*-
"""build_ec500_images_pdf_zip.py —— EC500 接线图三类图片 + 合并 PDF + 最终打包

输入（只读）：
  01_原参考素材/EC500_原中文接线图_截图02.png      → 图 a（中文脱敏原图 + 页眉页脚）
  03_CAD交付/ATS-EC500_Wiring_*.pdf              → 图 b（CAD 原文件导出的渲染图）
  名片：11_单据/ATS_Fabian_20261013/ATS_Cooper_Business_Card_WhatsApp_Swiss.png

输出：
  04_图片交付/  图a_中文脱敏原图.png / 图b_CAD渲染_EN|ES|ZH.png / 图c_含名片_EN.png
  05_PDF交付/   ATS-EC500_FSZ6_Wiring_Images_20261030.pdf（全部图片合并）
  07_打包/      ATS-EC500_FSZ6_Wiring_Delivery_20261030.zip（CAD + 图片 + 合并 PDF + 清单）

用法：python tools/build_ec500_images_pdf_zip.py
"""
from __future__ import annotations

import os
import sys
import zipfile
from pathlib import Path

import fitz
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from render_ec500_diagram import compose_frame          # noqa: E402  复用页眉页脚

ROOT = HERE.parent
PROJECT = None
for dp, dns, _ in os.walk(ROOT):
    for d in dns:
        if d.startswith('ATS-EC500_FSZ6_Wiring_Diagram_20261029'):
            PROJECT = Path(dp) / d
if PROJECT is None:
    raise SystemExit('找不到项目目录')

REF = PROJECT / '01_原参考素材'
CAD = PROJECT / '03_CAD交付'
IMG = PROJECT / '04_图片交付'
PDF = PROJECT / '05_PDF交付'
PKG = PROJECT / '07_打包'
for p in (IMG, PDF, PKG):
    p.mkdir(parents=True, exist_ok=True)

CARD_CANDIDATES = [
    ROOT / '11_单据' / 'ATS_Fabian_20261013' / 'ATS_Cooper_Business_Card_WhatsApp_Swiss.png',
    ROOT / '11_单据' / 'ATS_Fabian_20261013' / '_历史' / '_临时' / 'ATS_Cooper_Business_Card_WhatsApp_Swiss.png',
]


def find_card() -> Path | None:
    for c in CARD_CANDIDATES:
        if c.exists():
            return c
    return None


def fig_a() -> Path:
    """图 a：原中文接线图（内容原样保留）＋ 统一页眉页脚带。"""
    src = REF / 'EC500_原中文接线图_截图02.png'
    im = Image.open(src).convert('RGBA')
    out = compose_frame(im, 'zh')
    p = IMG / '图a_中文脱敏原图_ATS-EC500.png'
    out.save(p)
    return p


def fig_b() -> list[Path]:
    """图 b：CAD 导出渲染图。

    说明（实测）：厂家 DXF 的主体几何是 3DSOLID/REGION，ezdxf 的 matplotlib 后端渲染出来是空白，
    所以「CAD 出版件」直接用厂家自己导出的 PDF/SVG/PNG（见 03_CAD交付 内 _原厂CAD导出_*.pdf/svg），
    我们改版后的可编辑 DXF 另行交付（文字层已按新口径改写）。
    """
    made = []
    for stale in IMG.glob('图b_CAD渲染_*.png'):      # 旧方案（ezdxf 空白渲染）产物，清理
        stale.unlink()
    cadpng = {
        '中文': '中文原版', '英文': '英语版', '西语': '西语版',
    }
    for lang, key in cadpng.items():
        src = None
        for f in os.listdir(REF / 'EC500_CAD提取_20261021'):
            if f.endswith('.png') and key in f:
                src = REF / 'EC500_CAD提取_20261021' / f
                break
        if src is None:
            continue
        im = Image.open(src).convert('RGBA')
        out = compose_frame(im, 'zh' if lang == '中文' else ('en' if lang == '英文' else 'es'))
        p = IMG / ('图b_CAD导出渲染_%s.png' % lang)
        out.save(p)
        made.append(p)
    return made


def stage_cad_pdfs() -> list[Path]:
    """把厂家自己导出的 PDF/SVG 归入 03_CAD交付；删掉 ezdxf 生成的空白出版件（不进交付）。"""
    import shutil
    src_dir = REF / 'EC500_CAD提取_20261021'
    staged = []
    for f in sorted(os.listdir(src_dir)):
        if not (f.endswith('.pdf') or f.endswith('.svg')) or 'ASCII' in f:
            continue
        dst = CAD / ('原厂CAD导出_' + f)
        shutil.copyfile(src_dir / f, dst)
        staged.append(dst)
    for f in list(CAD.glob('ATS-EC500_Wiring_*.pdf')) + list(CAD.glob('ATS-EC500_Wiring_*.svg')):
        f.unlink()
    return staged


def fig_c(card: Path | None) -> Path | None:
    """图 c：EN 接线图 ＋ 电子名片 ＋ 联系方式。"""
    base = IMG / 'ATS-EC500_Wiring_Diagram_EN.png'      # 改版后的英文图（已带页眉页脚）
    if not base.exists() or card is None:
        return None
    wiring = Image.open(base).convert('RGBA')
    cardim = Image.open(card).convert('RGBA')
    cw = int(wiring.width * 0.52)
    ch = int(cw * cardim.height / cardim.width)
    cardim = cardim.resize((cw, ch), Image.LANCZOS)
    canvas = Image.new('RGBA', (wiring.width, wiring.height + ch + 8), (255, 255, 255, 255))
    canvas.paste(wiring, (0, 0))
    canvas.paste(cardim, ((wiring.width - cw) // 2, wiring.height + 8))
    out = IMG / '图c_含名片与联系方式_EN.png'
    canvas.save(out)
    return out


def merged_pdf() -> Path:
    files = sorted(IMG.glob('*.png'))
    doc = fitz.open()
    for f in files:
        img = fitz.open(str(f))
        rect = img[0].rect
        pdfbytes = img.convert_to_pdf()
        img.close()
        src = fitz.open('pdf', pdfbytes)
        page = doc.new_page(width=rect.width, height=rect.height)
        page.show_pdf_page(page.rect, src, 0)
        src.close()
    out = PDF / 'ATS-EC500_FSZ6_Wiring_Images_20261030.pdf'
    doc.save(out)
    doc.close()
    return out


def pack_zip() -> Path:
    out = PKG / 'ATS-EC500_FSZ6_Wiring_Delivery_20261030.zip'
    if out.exists():
        out.unlink()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for d in (CAD, IMG, PDF):
            for f in sorted(d.iterdir()):
                if f.is_file():
                    z.write(f, f'{d.name}/{f.name}')
    return out


def main() -> int:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    card = find_card()
    staged = stage_cad_pdfs()
    print('CAD 出版件（厂家导出）:', len(staged), '件')
    a = fig_a()
    print('图a:', a.name, a.stat().st_size // 1024, 'KB')
    for b in fig_b():
        print('图b:', b.name, b.stat().st_size // 1024, 'KB')
    c = fig_c(card)
    print('图c:', (c.name + '  (%d KB)' % (c.stat().st_size // 1024)) if c else '（缺名片素材，跳过）')
    p = merged_pdf()
    print('合并PDF:', p.name, p.stat().st_size // 1024, 'KB')
    z = pack_zip()
    with zipfile.ZipFile(z) as zf:
        names = zf.namelist()
    print('打包:', z.name, z.stat().st_size // 1024, 'KB', '| 内含', len(names), '件')
    for n in names:
        print('   -', n)
    return 0


if __name__ == '__main__':
    sys.exit(main())
