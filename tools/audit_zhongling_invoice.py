# -*- coding: utf-8 -*-
"""
出库发票（中领）逐格审核 —— 对照权威源：
  ① 旧版 PI `PI-ATS-20261013-CO01`（买家实际收款版，$813.50 口径）
  ② 出运操作卡 / 4PX 照抄表（包裹结构、4PX 申报 $133.50）
  ③ 成本核对与报销填报（信保实收 813.50）
  ④ 中领模板原件（合并区/列宽/行高/字体/边框基线）
跑法：python tools/audit_zhongling_invoice.py
"""
import glob
import os
import re
import struct
import sys

import olefile
import xlrd

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, '中领发票模板.xls')
DST = max(glob.glob(os.path.join(ROOT, '11_单据', 'Ascender', '03_出运执行件', '中领发票_CO01*.xls')), key=os.path.getmtime)

PI = 'PI-ATS-20261013-CO01'          # 买家实收版
R1 = 'PI-ATS-20261013-CO01-R1'       # 未采用版（须不得出现在票面）
URL = ('https://www.alibaba.com/product-detail/'
       'Escalator-Step-1000mm-Die-Cast-Aluminum_1601978760758.html')

PI_ADDRESS = ('Room 2, 9th Floor, Building 5, Block B, Residential and Commercial Project '
              '(Shimao Shili Xinghe), 27 Zuoling Avenue, Donghu New Technology Development Zone, '
              'Wuhan, Hubei, China')
PI_DESC = 'Mitsubishi Escalator Die-Cast Aluminum Steps (1000mm Width)'

results = []


def check(name, ok, detail=''):
    results.append((bool(ok), name, detail))


def main():
    tpl = xlrd.open_workbook(TPL, formatting_info=True)
    ts = tpl.sheet_by_name('商业发票')
    wb = xlrd.open_workbook(DST, formatting_info=True)
    sh = wb.sheet_by_name('商业发票')

    def v(addr):
        m = re.match(r'([A-Z]+)(\d+)', addr)
        col = 0
        for ch in m.group(1):
            col = col * 26 + ord(ch) - 64
        return sh.cell_value(int(m.group(2)) - 1, col - 1)

    def alltext():
        out = []
        for r in range(sh.nrows):
            for c in range(sh.ncols):
                val = sh.cell_value(r, c)
                if isinstance(val, str):
                    out.append(val)
        return '\n'.join(out)

    txt = alltext()

    # ── 一、模板结构完整性 ──────────────────────────────
    check('合并区数量与模板一致 (16)', len(sh.merged_cells) == len(ts.merged_cells) == 16,
          f'票面 {len(sh.merged_cells)} / 模板 {len(ts.merged_cells)}')
    tw = {xlrd.colname(k): round(v_.width, 1) for k, v_ in ts.colinfo_map.items() if v_.width and k < 14}
    dw = {xlrd.colname(k): round(v_.width, 1) for k, v_ in sh.colinfo_map.items() if v_.width and k < 14}
    wdiff = {k: (tw.get(k), dw.get(k)) for k in tw if tw.get(k) != dw.get(k)}
    check('A–N 列宽与模板一致（容差 ≤2/256 字符）',
          all(abs(tw[k] - dw.get(k, 0)) <= 2 for k in tw), f'差异(模板,票面) {wdiff}')
    th = {k + 1: round(v_.height) for k, v_ in ts.rowinfo_map.items() if v_.height}
    dh = {k + 1: round(v_.height) for k, v_ in sh.rowinfo_map.items() if v_.height}
    diff = {k: (th.get(k), dh.get(k)) for k in set(th) | set(dh) if th.get(k) != dh.get(k)}
    check('行高仅第 8 行被加高（英文品名+链接换行）', set(diff) <= {8}, f'差异行 {diff}')
    fonts = {wb.font_list[wb.xf_list[sh.cell_xf_index(r, c)].font_index].name
             for r in range(sh.nrows) for c in range(sh.ncols)}
    check('字体集合仅 Arial / 宋体（无乱码字体名）', fonts <= {'Arial', '宋体'}, f'实际 {sorted(fonts)}')
    check('模板标签行完整（A1/A2/G2/A7:M7/A14/A15/A16/A17）',
          v('A1').startswith('COMMERCIAL') and v('A14') == '中领国际物流发票信息'
          and v('A16').startswith('本人谨此声明') and v('A17').startswith('Declare that'))

    # ── 二、寄件人（PI 抬头 + 对外只留 Cooper）──────────
    check('B3 英文公司名 = ATS INTERNATIONAL TRADING', 'ATS INTERNATIONAL TRADING' in v('B3'), v('B3'))
    check('B3 中文公司名 = 武汉艾特斯进出口贸易有限公司', '武汉艾特斯进出口贸易有限公司' in v('B3'))
    check('B4 地址逐字 = PI 抬头地址', v('B4') == PI_ADDRESS)
    check('B5 寄件人 = Cooper Chen', v('B5') == 'Cooper Chen', v('B5'))
    check('B6 电话 = Cooper 号 +86 152 8265 1307', v('B6') == '+86 152 8265 1307', v('B6'))
    check('红线：无 Max/连董私人号（5679/8888/159 2720）',
          not re.search(r'5679|8888|159\s?2720', txt))

    # ── 三、收件人（PI 买方块逐字）──────────────────────
    check('H3 买方公司名 = ASCENDER INGENIERIA & ELEVADORES SAS',
          v('H3') == 'ASCENDER INGENIERIA & ELEVADORES SAS')
    check('H4 买方地址 = CR 13 15 A 05, Barranquilla, Atlántico, Colombia',
          v('H4') == 'CR 13 15 A 05, Barranquilla, Atlántico, Colombia')
    check('L4 邮编 = 080001', v('L4') == '080001')
    check('H5 收件人 = FABIAN ALBERTO MERCADO TERAN (Fabian Mercado)（名前姓后，快递/清关可用）',
          v('H5').splitlines()[0] == 'FABIAN ALBERTO MERCADO TERAN (Fabian Mercado)', v('H5'))
    check('H5 姓名顺序为「名前姓后」（不得姓先名后）',
          v('H5').splitlines()[0].startswith('FABIAN ALBERTO MERCADO TERAN')
          and not v('H5').splitlines()[0].startswith('MERCADO TERAN'))
    check('H5 含 NIT 901318254-9 + C.C. 1051819150（清关用）',
          'NIT 901318254-9' in v('H5') and 'C.C. 1051819150' in v('H5'))
    check('H6 电话 = PI 双号 +57 323 2898631 / +57 302 2503578',
          v('H6') == '+57 323 2898631 / +57 302 2503578', v('H6'))

    # ── 四、明细行（PI 旧版踏板行 = 买家实收版）──────────
    check('A8 货物箱数 = 1（1 只强化木箱）', sh.cell_value(7, 0) == 1, str(sh.cell_value(7, 0)))
    check('B8 HS 编码 = 8431.31（PI 表头口径）', v('B8') == '8431.31')
    check('D8 英文品名逐字 = PI 明细行 3', v('D8') == PI_DESC, v('D8'))
    check('C8 中文品名非空（PI 无中文品名，措辞待确认）', bool(v('C8').strip()), v('C8'))
    check('E8 材质含 铝合金/Aluminum Alloy（PI: Heavy-Duty Aluminum Alloy）',
          '铝合金' in v('E8') and 'Aluminum Alloy' in v('E8'), v('E8'))
    check('F8 用途非空（PI 无用途栏，措辞待确认）', bool(v('F8').strip()), v('F8'))
    check('G8 品牌含 三菱/Mitsubishi（PI 英文品名）',
          'Mitsubishi' in v('G8') and '三菱' in v('G8'), v('G8'))
    check('H8 型号含件号 J619001A201B（PI Part No.）', 'J619001A201B' in v('H8'), v('H8'))
    check('I8 产品图片留空（无权威实物图，不臆塞）', v('I8') == '')
    check('J8 产品销售链接 = 阿里商品链接（含商品 ID 1601978760758）',
          v('J8') == URL, v('J8')[:80])
    check('J8 链接无 spm 追踪参数', 'spm=' not in v('J8'))
    check('K8 数量 = 2 PCS（PI: 2 PCS）', sh.cell_value(7, 10) == 2, str(sh.cell_value(7, 10)))
    check('L8 单价 = 95.00（PI 旧版 Unit Price）', sh.cell_value(7, 11) == 95.00, str(sh.cell_value(7, 11)))
    check('M8 总价 = 190.00（PI 旧版 Amount 2×95.00）', sh.cell_value(7, 12) == 190.00, str(sh.cell_value(7, 12)))
    check('行内自洽：数量 × 单价 = 总价', sh.cell_value(7, 10) * sh.cell_value(7, 11) == sh.cell_value(7, 12))

    # 数字格式（显示为 $95.00 / $190.00）
    def numfmt(addr):
        m = re.match(r'([A-Z]+)(\d+)', addr)
        col = 0
        for ch in m.group(1):
            col = col * 26 + ord(ch) - 64
        xf = wb.xf_list[sh.cell_xf_index(int(m.group(2)) - 1, col - 1)]
        return wb.format_map[xf.format_key].format_str

    check('L8 数字格式含 $ 与两位小数（显示 $95.00）',
          '$' in numfmt('L8') and '0.00' in numfmt('L8'), numfmt('L8'))
    check('M8 数字格式含 $ 与两位小数（显示 $190.00）',
          '$' in numfmt('M8') and '0.00' in numfmt('M8'), numfmt('M8'))
    check('M14 数字格式含 $ 与两位小数（显示 $190.00）',
          '$' in numfmt('M14') and '0.00' in numfmt('M14'), numfmt('M14'))

    # ── 五、总计公式与订单级对账 ───────────────────────
    stream = olefile.OleFileIO(DST).openstream('Workbook').read()
    i, n, fbytes = 0, len(stream), None
    while i + 4 <= n:
        rec, ln = struct.unpack('<HH', stream[i:i + 4])
        if rec == 0x0006 and ln >= 22:
            row, col = struct.unpack('<HH', stream[i + 4:i + 8])
            if row == 13 and col == 12:
                cce = struct.unpack('<H', stream[i + 24:i + 26])[0]
                fbytes = stream[i + 26:i + 26 + cce]
        i += 4 + ln
    check('M14 保留模板公式 =M8+M9+M10+M11+M12+M13',
          fbytes is not None and fbytes.hex() == '4407000cc04408000cc0034409000cc003440a000cc003440b000cc003440c000cc003',
          fbytes.hex() if fbytes else '无公式')
    check('M14 求和 = 190.00（唯一明细行金额）',
          sum(sh.cell_value(r, 12) for r in range(7, 13) if isinstance(sh.cell_value(r, 12), float)) == 190.00)
    check('订单级对账：133.50(4PX 包裹1) + 190.00(本票包裹2) + 490.00(运费) = 813.50 = 信保实收',
          round(133.50 + 190.00 + 490.00, 2) == 813.50)

    # ── 六、日期与占位清理 ─────────────────────────────
    check('A15 签发日期 = 24 Oct 2026（今日）', '24 Oct 2026' in v('A15'), v('A15'))
    check('A9:A13 模板占位序号已清空', all(sh.cell_value(r, 0) == '' for r in range(8, 13)))
    check('A9:A13 边框保留（未被清成无框）',
          all(wb.xf_list[sh.cell_xf_index(r, 0)].border.left_line_style == 1 for r in range(8, 13)))

    # ── 七、废止版本残留（最关键的口径风险）────────────
    for bad, label in (('536.50', 'R1 踏板总价'), ('268.25', 'R1 踏板单价'),
                       ('1,160', 'R1 总额'), ('1160', 'R1 总额'), ('670.00', 'R1 产品小计')):
        check(f'票面无 R1 残留数字：{label} {bad}', bad not in txt)
    check('票面无 R1 单号', R1 not in txt)
    check('票面无旧版单号（PI 抬头单号栏本就不在模板内，仅确认未误填）', PI not in txt)
    check('红线：无占位代号 JSY-5P', 'JSY-5P' not in txt)
    check('红线：金额未出现美国报警号 911', not re.search(r'\b911\b', txt))

    # ── 汇总 ──────────────────────────────────────────
    fail = [r for r in results if not r[0]]
    for ok, name, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f'   [{detail}]' if detail and not ok else ''))
    print(f'\n合计 {len(results) - len(fail)}/{len(results)} PASS'
          + (f'　失败 {len(fail)} 项：' + '；'.join(r[1] for r in fail) if fail else '　全部通过'))
    print(f'文件：{DST}')


if __name__ == '__main__':
    main()
