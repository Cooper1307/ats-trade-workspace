# -*- coding: utf-8 -*-
"""欧洲九大目标实体背调 -> 客户全息穿透与采购映射 Excel（双工作表）。
数据源：用户提供的结构化背调数据（2026-10-13），逐字照录，不改写不增删。
"""
import math
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

try:
    from openpyxl.cell.rich_text import CellRichText, TextBlock
    from openpyxl.cell.text import InlineFont
    RICH = True
except Exception:
    RICH = False

BRAND = "132442"   # 品牌深蓝（表头/重点）
RED = "B42318"     # 风险红（仅 D 级阻断）
GRID = "D0D5DD"    # 边框灰
ZEBRA = "F4F6F9"   # 斑马纹
INK = "1D2939"     # 正文墨色
LNK = "0563C1"     # 超链接蓝
WARN = "FDECEA"    # 保密警示浅红底
INPUT = "0000FF"   # 可修改输入项（蓝字）
CRIMSON = "9B111E"  # 绝密页标签深红
FONT = "微软雅黑"

thin = Side(style="thin", color=GRID)
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)


def font(size=10, bold=False, color=INK):
    return Font(name=FONT, size=size, bold=bold, color=color)


def rt(*parts):
    """拼接单元格内容；tuple 段 = (text, bold, color[, underline])，str 段 = 普通文本。"""
    if not RICH:
        return "".join(p[0] if isinstance(p, tuple) else p for p in parts)
    blocks = []
    for p in parts:
        if isinstance(p, tuple):
            t, b, c = p[0], p[1], p[2]
            kw = dict(rFont=FONT, sz=10, b=b, color=c)
            if len(p) > 3 and p[3]:
                kw["u"] = "single"
            blocks.append(TextBlock(InlineFont(**kw), t))
        else:
            blocks.append(p)
    return CellRichText(*blocks)


def lk(*parts):
    """带核验链接的单元格：str 段为普通行；(标签, URL) 段输出「标签行 + 蓝色下划线 URL 行」。
    单元格超链接指向首个 URL（xlsx 格式限制：每格仅 1 个可点击链接）。"""
    blocks, first = [], None
    for i, p in enumerate(parts):
        if i:
            blocks.append("\n")
        if isinstance(p, tuple):
            label, url = p
            if first is None:
                first = url
            blocks.append(label)
            if url:
                blocks.append("\n  ")
                blocks.append((url, False, LNK, True))
        else:
            blocks.append(p)
    return {"v": rt(*blocks), "u": first}


def est_lines(text, width):
    """按列宽估算换行行数（CJK 按 2 字符宽计）。"""
    n = 0
    for seg in str(text).split("\n"):
        w = sum(2 if ord(ch) > 0x2E7F else 1 for ch in seg)
        n += max(1, math.ceil(w / max(width - 1.5, 4)))
    return n


def build_sheet(wb, name, title, headers, rows, widths, freeze_col,
                warnings=None, tab=BRAND):
    ws = wb.create_sheet(name)
    ws.sheet_properties.tabColor = tab
    ncol = len(headers)
    warn = list(warnings or [])
    hrow = 2 + len(warn)          # 表头所在行（警示行占用时下移）

    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncol)
    t = ws.cell(row=1, column=1, value=title)
    t.font = font(14, True, BRAND)
    t.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 30

    for i, w in enumerate(warn):
        r = 2 + i
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=ncol)
        c = ws.cell(row=r, column=1, value=w)
        c.font = font(11, True, RED)
        c.fill = PatternFill("solid", start_color=WARN)
        c.alignment = Alignment(horizontal="left", vertical="center")
        ws.row_dimensions[r].height = 22

    for j, h in enumerate(headers, 1):
        c = ws.cell(row=hrow, column=j, value=h)
        c.font = font(10, True, "FFFFFF")
        c.fill = PatternFill("solid", start_color=BRAND)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
    ws.row_dimensions[hrow].height = 34

    for i, row in enumerate(rows):
        r = hrow + 1 + i
        fill = PatternFill("solid", start_color=ZEBRA) if i % 2 else None
        max_lines = 1
        for j, val in enumerate(row, 1):
            if isinstance(val, dict):
                value, url = val["v"], val["u"]
            else:
                value, url = val, None
            c = ws.cell(row=r, column=j, value=value)
            if url:
                c.hyperlink = url
            c.font = font(10, True, BRAND) if j == 1 else font(10)
            c.alignment = Alignment(
                horizontal="center" if j == 1 else "left",
                vertical="top", wrap_text=True,
            )
            c.border = BORDER
            if fill:
                c.fill = fill
            max_lines = max(max_lines, est_lines(str(value), widths[j - 1]))
        ws.row_dimensions[r].height = min(max_lines * 13.2 + 6, 400)

    for j, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(j)].width = w

    ws.freeze_panes = f"{freeze_col}{hrow + 1}"
    ws.auto_filter.ref = f"A{hrow}:{get_column_letter(ncol)}{hrow + len(rows)}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    return ws


# ============ 工作表 1：客户全息穿透与联络总表 ============
H1 = ["序号", "公司名称 (国家)", "唯一税号 (VAT/NIP/NIF)", "核心业务 (干啥的)",
      "核心联系人 / 决策人", "联系电话 / WhatsApp", "联系邮箱 (Email)",
      "官方网站 / 线上展厅入口", "官方注册 / 车间详细地址",
      "真实采购记录 / 采购过啥", "采购体量与偏好", "业务结论与跟进价值 (评级)"]

S1 = [
    ["01",
     rt(("Anton corral castiñeira", True, BRAND), "\n(西班牙)"),
     "ES33538320L",
     "实体汽修厂 (Autos La Finca) + 二手车翻新 + 汽配改装分销 (Accesorios Evolution) + 线上知识付费 (Mundo Cars Academy)",
     "Antón Corral Castiñeira\n(工坊主/法定代表人)",
     "+34 692984884",
     "alfautomocion@gmail.com\nmundocarsacademy@gmail.com",
     "• 车间主页: facebook.com/pages/Autos-la-finca/1537718593135433\n• 培训平台: mundocarsacademy.es\n• 加盟网点: occsportplus.com/es/tiendas",
     "Av coruña N10/12, 27370 Rabade (Lugo)\n[车间: Begonte工业区第一地块, 27373 Begonte]",
     "• 3.5T~5T 液压千斤顶、举升工装\n• 500kg 剪叉维修台、2T 手动地牛\n• 越野避震与底盘改装件",
     "小额散单 (自用工装)\n预算 €3,000~8,000\n偏好拼箱/国内集运代收",
     rt(("【B+级 优质直客】", True, BRAND),
        "\n直接推 1.5T 锂电堆高车，解决他车间窄道移发动机痛点；单票现结防公职兼职风险。")],
    ["02",
     rt(("Loyal-Corner Bau Kft", True, BRAND), "\n(匈牙利)"),
     "HU32815009220",
     "建筑工程承包 (挂靠/分包)",
     "[未公开/长期休眠]",
     "- (无活跃公开电话)",
     "- (无公开企业邮箱)",
     "• 官方注册核验: e-cegjegyzek.hu\n• 信用档案: cegcontrol.hu",
     "Nagykanizsa, plot no. 1839/40, 8800 Budapest / Nagykanizsa, Hungary",
     "无公开跨境采购提单记录 (长期零申报休眠状态)",
     "极低 / 疑似工程过账开票用",
     rt(("【D级 风险阻断】", True, RED),
        "\n不要浪费精力，大概率是 27% 增值税洗票壳体，暂不分配销售资源。")],
    ["03",
     rt(("TOP COMMERCE D.O.O.", True, BRAND), "\n(斯洛文尼亚)"),
     "SI50578367\n(注册号: 9684689000)",
     "小型工程机械专业进口商 & 租赁商 (覆盖阿尔卑斯与亚得里亚海，下沉全网铺货)",
     "Damjan Petkovšek\nMark Jelen\n(核心股东/董事)",
     "+386 40 858 880\n+386 51 617 717",
     "info@topcommerce.si",
     "• 独立站官网: topcommerce.si\n• 展厅: avto.net/topcommerce\n• 商城: bolha.com/trgovina/top-commerce",
     "Obrtna cona Logatec 1, 1370 Logatec, Slovenia\n[紧邻物流干线枢纽]",
     "• 整柜从中国采购微挖 (JKW10/18、TK08、久保田配机)\n• 微型滑移装载机 (SDJK 480Z)\n• 液压破碎锤、倾斜平整斗、螺旋钻",
     rt(("S级 整柜大宗 (FCL)", True, BRAND), "\n月进 10~20 台\n备件常备，周转极快"),
     rt(("【S级 重点战略客户】", True, BRAND),
        "\n与 06、08 为同一财团；推定制微挖属具、倾斜斗、快换接头，整柜混装出运。")],
    ["04",
     rt(("ADM-T Hungary Kft.", True, BRAND), "\n(匈牙利)"),
     "HU32130845\n(注册号: 06-09-028369)",
     "农机与小五金贸易 (低活跃度地方性商行)",
     "[地税登记代持法人]",
     "[待向当地商会核实]",
     "[待向当地商会核实]",
     "• 官方查册: e-cegjegyzek.hu\n• 综合名录: nemzeticegtar.hu",
     "KOSSUTH UTCA 88/A., 6760 KISTELEK, Hungary",
     "仅在匈牙利本土有小额五金配件调拨，无直接中国海关大柜记录",
     "极小额零散件采购",
     rt(("【C级 观察名单】", True, BRAND),
        "\n除非对方主动发具体采购清单并接受全额前 T/T，否则不主动深跟。")],
    ["05",
     rt(("JUL-KOM SP. Z O.O. SP.K.", True, BRAND), "\n(波兰)"),
     "NIP: 6793113600\n(KRS: 0000566872)",
     "复合型控股：经营大型仓储物流 (PSP MAGAZYN) + 餐饮外卖数字化平台 (nawynosik.pl)",
     "Piotr Józef Warchoł\n(执行代表/最终控制人)",
     "+48 12 653 22 55\n+48 502 211 445",
     "biuro@jul-kom.pl\nkontakt@nawynosik.pl",
     "• 仓储平台: pspmagazyn.pl\n• 外卖平台: nawynosik.pl\n• 司法登记: ekrs.ms.gov.pl",
     "UL. KAZIMIERZA SIEMIENOWICZA 7/25, 30-725 Kraków, Poland",
     "• 车间仓储货架、物流托盘车\n• 搬运装卸工装、工业配件",
     "中等批量\n偏好中欧班列铁路集装箱运输",
     rt(("【B+级 优质仓储直客】", True, BRAND),
        "\n推 ATS 电动托盘车、高位堆高机；利用波兰马拉舍维奇中欧班列直发。")],
    ["06",
     rt(("Top bager d.o.o.", True, BRAND), "\n(波黑)"),
     "JIB: 4405458160001\n(塞族共和国备案)",
     "巴尔干知名中国微挖集散大仓 (非欧盟低关税保税装配，与 03 系同一操盘人)",
     "Damjan Petkovšek\nMark Jelen\n(核心主管/实控人)",
     "+387 65 632 795\n(支持 WhatsApp)",
     "info@topcommerce.si\ninfo@topbager.ba",
     "• 官方独立站: topbager.ba\n• 国际网: topbager.com\n• 社交展厅: facebook.com/topbager.ba",
     "ulica Miše Stupara 4, 78000 BANJA LUKA, Bosnia and Herzegovina\n[带露天保税堆场]",
     "• 每月稳定从中国整柜进口微挖 (SDJK/JKW 系列主机)\n• 微型履带自卸车 (Dingo TX1000)\n• 大量斗齿、快换接头、液压辅件",
     rt(("S级 超大采购商 (每月多柜)", True, BRAND), "\n非欧盟低关税仓储\n整机与配件吞吐量大"),
     rt(("【S级 集团核心总仓】", True, BRAND),
        "\n与 03 合并跟进；直接提供源头工厂青岛/宁波整柜装箱与加固方案。")],
    ["07",
     rt(("BagerTech s.r.o.", True, BRAND), "\n(斯洛伐克)"),
     "SK2122454026\n(IČO: 56802854)",
     "中国微挖官方总代 (独家代理华盛 HUAYEE、TOROS) + 运营直营电商平台 Bagershop.sk",
     "Erik Riečan (总经理)\nIng. Petra Jurkáčková (售后技术联络人)",
     "+421 911 818 200\n+421 905 522 711",
     "bagertechbb@gmail.com\ninfo@bagershop.sk",
     "• 直营商城: bagershop.sk\n• 配件网站: bagertech.sk\n• 招聘公示: profesia.sk/praca/bagertech/O5370891",
     "维修服务中心: Sládkovičova 92, 974 05 Banská Bystrica\n[注册地: Muškátová 15752/39, 974 01]",
     "• 年采购数十台中国微型挖掘机/自卸车 (HY20D, HY12Q3, TE12)\n• 正在扩建大型维修厂，采购维修油压机、车间起重工具",
     rt(("A+级 稳定年采数十万美元", True, BRAND), "\n电商直销\n正在 €1500/月高薪招机修工扩产"),
     rt(("【A级 独家核心代理】", True, BRAND),
        "\n避开华盛同款主机，专推差异化重型属具与车间 2 吨锂电堆高叉车。")],
    ["08",
     rt(("IRON TOYS D.O.O", True, BRAND), "\n(克罗地亚/波黑)"),
     "OIB: 58881544110\n(MBS: 081650314)",
     "跨国机械贸易跳板与欧盟清关实体 (与 03、06 操盘人 Mark Jelen 强关联，双国籍设立)",
     "Mark Jelen (总经理)\nMark Stražišar (董事)",
     "+385 91 632 7950\n+387 65 632 795",
     "mr.markjelen@gmail.com",
     "• 集团平台: iron-toys.com\n• 商业评级: companywall.hr/tvrtka/iron-toys-doo",
     "KARLOVACKA CESTA 20, 10255 Gornji Stupnik / Kalinovica, Croatia\n[波黑分支同 06 址]",
     "• 协同 03/06 进口小型工程机械\n• 属具与特种小型施工工具",
     "资金过账平台\n获 AAA 级商业评级\n现金流极大",
     rt(("【S级 影子协同公司】", True, BRAND),
        "\n合同与开票走克罗地亚 (欧盟)，实际交货走波黑大仓；锁定 mr.markjelen 统一谈。")],
    ["09",
     rt(("Isolino Joaquim Torres Costa", True, BRAND), "\n(葡萄牙)"),
     "NIF: 195065182",
     "破产机械清算、报废工程车拆解、金属废料回收 (深度绑定葡萄牙废旧金属巨头 RSA)",
     "Isolino Joaquim Torres Costa\n(实际主理人)",
     "+351 914 520 882",
     "torrescosta@live.com.pt",
     "• 税号核验: nif.pt/195065182\n• 企业门户: eportugal.gov.pt\n• 巨头网络: rsa-reciclagem.pt",
     "rua de Reibao nº450, 4750-703 Tamel Santa Leocádia, Barcelos, Portugal",
     "• 二手重型机床、报废挖掘机/农机\n• 工业重载吊具、高强度吊装带、钢丝绳",
     "现款现货\n专门吃法院破产拍卖资产与旧机配件",
     rt(("【B级 特种耗材直客】", True, BRAND),
        "\n推 ATS 耐磨起重吊索、高吨位夹抱工具；100% 现结防洗钱与确权纠纷。")],
]

W1 = [6, 22, 16, 26, 18, 15, 22, 30, 30, 32, 22, 36]

# ============ 工作表 2：核心大客中国采购原厂映射 ============
H2 = ["采购方集团 / 核心主体", "操盘人 / 决策通道", "对应中国供货原厂", "国内产业带基地",
      "采购型号代码", "国内出厂拿货成本 (USD)", "欧洲官方在售价格 (EUR)",
      "毛利空间估算", "启运与到港物流路由"]

GRP_A = rt(("TOP COMMERCE (斯洛文尼亚)\nTop bager (波黑)", True, BRAND))
GRP_B = rt(("TOP COMMERCE (斯洛文尼亚)\nTop bager (波黑)\nIRON TOYS (克罗地亚)", True, BRAND))
GRP_C = rt(("BagerTech s.r.o.\n(斯洛伐克官方总代)", True, BRAND))
OPS = "Mark Jelen\nDamjan Petkovšek"

S2 = [
    [GRP_B,
     "Mark Jelen\nDamjan Petkovšek\n(mr.markjelen@gmail.com)",
     rt(("山东金旺机械设备有限公司", True, BRAND), "\n(Shandong JK Machinery / SDJK)"),
     "中国山东济宁工程机械产业带",
     "JKW-18 ProLine (1.8T，常柴)\nJKW-18 (久保田D902)\nSDJK 480Z (小型滑移机)",
     "$3,800 ~ $4,500 /台\n$5,200 ~ $5,800 /台\n$3,500 ~ $4,000 /台",
     "€10,290 不含税\n€11,499 不含税\n€6,500 不含税",
     rt(("毛利 > 120%", True, BRAND), "\n毛利 > 115%\n毛利 > 80%"),
     "青岛港/日照港 ➔ 斯洛文尼亚科佩尔港 (Koper) / 克罗地亚里耶卡港 (Rijeka) ➔ 波黑巴尼亚卢卡保税大仓"],
    [GRP_A,
     OPS,
     rt(("山东天坤机械有限公司", True, BRAND), "\n(TKMach) / 山东英峰重工"),
     "中国山东济宁国家高新区",
     "TK-08 (800kg 超紧凑型)\nTK-10 (1.0吨农用微挖)",
     "$1,900 ~ $2,300 /台\n$2,500 ~ $2,800 /台",
     "€5,500 不含税\n€6,200 不含税",
     rt(("毛利 > 130%", True, BRAND), "\n毛利 > 110%"),
     "青岛港整柜 (40HQ装6~8台) ➔ 欧洲直达"],
    [GRP_A,
     OPS,
     rt(("山东属具产业带配套厂", True, BRAND)),
     "中国山东烟台/济宁属具厂",
     "800mm 倾斜平整斗 (单/双缸)\n液压破碎锤 (45mm活塞)",
     "$140 ~ $180 /件\n$450 ~ $550 /套",
     "€550 不含税\n€990 不含税",
     rt(("毛利 > 200%", True, BRAND), "\n毛利 > 95%"),
     "与微挖主机同柜混装，免除散货高额运费"],
    [GRP_C,
     "Erik Riečan (总经理)\nIng. Petra Jurkáčková (招聘)",
     rt(("山东华盛重工机械有限公司", True, BRAND), "\n(HUAYEE Heavy Industry)"),
     "中国山东济宁任城产业园",
     "HUAYEE HY20D (1.86T，久保田)\nHUAYEE HY12Q3 / HY12 Kubota\nTE12 履带式挖掘机",
     "$5,500 ~ $6,200 /台\n$3,200 ~ $3,600 /台\n$2,800 ~ $3,200 /台",
     "€15,499 含税现货\n€9,800 含税\n€7,900 含税",
     rt(("综合毛利 85%~110%", True, BRAND)),
     "青岛港 ➔ 德国汉堡 / 波兰格但斯克 ➔ 斯洛伐克班斯卡维修中心"],
    [GRP_C,
     "Erik Riečan (总经理)",
     rt(("托罗斯机械", True, BRAND), "\n(TOROS Machinery)"),
     "中国山东济南/济宁制造区",
     "Minidumpre TRS-05A 履带翻斗车\n小型工程自卸装载机",
     "$1,500 ~ $1,800 /台\n$2,600 ~ $3,000 /台",
     "€3,990 含税\n€6,800 含税",
     rt(("毛利 > 90%", True, BRAND)),
     "整柜集装箱发运"],
]

W2 = [26, 20, 24, 18, 26, 20, 18, 14, 34]

# ============ 工作表 3：模块一 · 9 家实体全量采购记录与供应链穿透表 ============
H3 = ["序号", "采购企业名称 (国别)", "核心采购品类 / 标的规格", "具体采购型号 / 代码",
      "源头供货渠道 / 对应中国原厂", "国内出厂成本估算 (USD)", "欧洲当地在售标价 (EUR)",
      "推算毛利空间", "物流路由与出货港口", "采购真实性佐证与情报来源"]

S3 = [
    ["01",
     rt(("Anton corral castiñeira", True, BRAND), "\n(西班牙)"),
     "工位举升千斤顶、气动维修工具、移动剪叉升降台、车间手动搬运车",
     "• 500kg 剪叉维修作业台\n• 3.5T~5T 重型气动液压千斤顶\n• 2.0T 手动液压地牛\n• 4.0T 双柱汽车举升机",
     lk(("西班牙 OCC Sport Plus 分销网点 / 瓦伦西亚机械工具进出口商 (源头为中国浙江/江苏汽保工具厂)",
         "https://www.occsportplus.com/es/tiendas")),
     "$350 ~ $650 /台 (升降台)\n$80 ~ $140 /台 (千斤顶)\n$110 ~ $150 /台 (地牛)",
     "€950 ~ €1,450\n€280 ~ €450\n€290 ~ €380",
     "二级分销溢价 > 150%\n(饱受多层加价痛点)",
     "中国宁波/上海港 ➔ 西班牙巴伦西亚/维戈港 (LCL拼箱)",
     lk(("• 加利西亚工业厅 RUE 车间备案档案 (NRIG: 27010577)",
         "https://oficinavirtualindustria.xunta.gal/RUE-Portal/buscador/talleres?page=83"),
        ("• Autos La Finca 车间主页", "https://www.facebook.com/pages/Autos-la-finca/1537718593135433"),
        ("• Mundo Cars Academy 平台声明", "https://www.mundocarsacademy.es/aviso-legal/"))],
    ["02",
     rt(("Loyal-Corner Bau Kft", True, BRAND), "\n(匈牙利)"),
     "工程分包建筑工装：基础土方施工小型挖掘机租赁/采购、粗糙地面越野搬运叉车、脚手架扣件",
     "• 基础土方施工微挖附件\n• 越野手动搬运车 1.5T",
     "匈牙利本土工程设备租赁回购 / 维也纳二手机械集散地 (无一手对华海关提单)",
     "$900 ~ $1,500 /套 (工装)\n$450 ~ $650 /台 (越野叉车)",
     "€2,200 ~ €3,500 (工程包干)\n€1,100 ~ €1,500",
     "工程内部过账结算\n利润隐藏于分包合同",
     "欧洲陆运内河航运为主，无直接中国海关一手提单",
     lk(("• Céginfo.hu 2026年最新备案公示 (TEÁOR 8121 变更)",
         "https://cegcontrol.hu/ceg/loyal-corner-bau-kft-32815009/"),
        ("• 匈牙利司法部 e-Cégjegyzék 检索系统", "https://www.e-cegjegyzek.hu/"))],
    ["03",
     rt(("TOP COMMERCE D.O.O.", True, BRAND), "\n(斯洛文尼亚)"),
     "小型履带挖掘机、微型滑移装载机、挖掘机高端属具全系列",
     lk(("• JKW-18 ProLine (1.8T)",
         "https://topcommerce.si/izdelek/mini-bager-jkw18-proline-1800kg-kubota-motor/"),
        ("• TK08 (800kg 超紧凑型)", "https://topcommerce.si/izdelek/mini-bager-tk08-800kg/"),
        ("• SDJK 480Z (滑移装载机)", "https://topcommerce.si/izdelek/mini-nakladalnik-sdjk-480z/"),
        ("• 倾斜平整斗 / 液压破碎锤", "https://topcommerce.si/kategorija-izdelka/prikljucki/")),
     lk(("1. 山东金旺机械 (SDJK)", "https://www.sdjkzg.com/"),
        ("2. 山东天坤机械 (TKMach)", "http://www.tkmach.com/"),
        "3. 山东烟台属具配套厂"),
     "$3,800 ~ $4,500 (JKW18)\n$1,900 ~ $2,300 (TK08)\n$3,500 ~ $4,000 (SDJK 480Z)\n$140 ~ $180 (倾斜斗)",
     "€10,290 不含税\n€5,500 不含税\n€6,500 不含税\n€550 不含税",
     "微挖整机毛利 > 120%\n属具毛利 > 200%",
     lk(("中国青岛港/日照港 ➔ 斯洛文尼亚科佩尔港 (Luka Koper) (40HQ 整柜)",
         "https://www.luka-kp.si/")),
     lk(("• Top Commerce 官方商城实时在售库", "https://topcommerce.si/"),
        ("• 斯洛文尼亚 AJPES 商事登记簿 (注册号: 9684689000)", "https://www.ajpes.si/"),
        ("• Avto.net 官方设备展厅", "https://www.avto.net/"))],
    ["04",
     rt(("ADM-T Hungary Kft.", True, BRAND), "\n(匈牙利)"),
     "农林机械配件：液压油缸、传动轴 (PTO shafts)、农用拖斗易损件、农场物料搬运地牛",
     "• 双作用农用液压油缸\n• 农业搬运车 2.0T",
     "匈牙利塞格德 (Szeged) 农机五金批发商 / 中国浙江液压传动部件外贸商",
     "$45 ~ $85 /根 (油缸)\n$120 ~ $160 /台 (搬运地牛)",
     "€120 ~ €190\n€320 ~ €420",
     "毛利 90% ~ 140%",
     "中国宁波港 ➔ 斯洛文尼亚科佩尔港 ➔ 匈牙利保税铁路转运",
     lk(("• Nemzeti Cégtár 匈牙利国家企业名录", "https://www.nemzeticegtar.hu/"),
        ("• Cégtaláló 匈牙利企业档案",
         "https://www.cegtalalo.hu/Ceg/kistelek/admt-hungary-kft/0609028369"),
        ("• 匈牙利司法部 e-Cégjegyzék", "https://www.e-cegjegyzek.hu/"))],
    ["05",
     rt(("JUL-KOM SP. Z O.O. SP.K.", True, BRAND), "\n(波兰)"),
     "大型物流仓储设备：高位托盘货架、电动托盘搬运车、登车桥升降台、缠膜打包机",
     "• 1.5T 步行式锂电托盘车\n• 2.0T 高位电动堆高机\n• 液压固定式登车桥",
     "中国江苏/浙江仓储搬运设备源头制造厂 (如中力、诺力 OEM 渠道)",
     "$750 ~ $950 (电动搬运车)\n$1,800 ~ $2,400 (堆高机)\n$1,500 ~ $2,100 (登车桥)",
     "€1,850 ~ €2,300\n€3,800 ~ €4,900\n€3,600 ~ €4,800",
     "自用降本 + 物流分销\n综合毛利 > 85%",
     "中国成都/西安/郑州 ➔ 波兰马拉舍维奇 (Małaszewicze) 铁路中欧班列直达",
     lk(("• eMAG 电商平台 MiaCasa 店铺 (Jul-Kom 运营)", "https://www.emag.hu/"),
        ("• PSP MAGAZYN 仓储基地档案", "http://pspmagazyn.pl/"),
        ("• 波兰国家法院登记网 KRS (0000566872)", "https://ekrs.ms.gov.pl/"))],
    ["06",
     rt(("Top bager d.o.o.", True, BRAND), "\n(波黑)"),
     "中国微挖巴尔干总仓：微挖整机、履带翻斗自卸车、大型斗齿批售、快换接头",
     lk(("• JKW-18 / JKW-12S", "https://topbager.ba/"),
        ("• Dingo TX 1000 履带装载机", "https://topbager.com/"),
        "• 45mm 销轴快换接头 / 斗齿"),
     lk(("1. 山东金旺机械设备有限公司 (SDJK)", "https://www.sdjkzg.com/"),
        "2. 山东济宁工程机械零部件配套集群"),
     "$3,800 ~ $4,500 (主机)\n$1,800 ~ $2,300 (翻斗车)\n$65 ~ $95 (快换接头)",
     "19,999 KM (折合 €10,255)\n6,800 KM (折合 €3,480)\n280 KM (折合 €143)",
     "整机毛利 > 120%\n零配件毛利 > 150%",
     lk(("青岛港 ➔ 克罗地亚里耶卡港 (Port of Rijeka) ➔ 陆运保税过境波黑巴尼亚卢卡",
         "https://www.port-rijeka.hr/")),
     lk(("• Top bager 官方独立站 (兼 topbager.com)", "https://topbager.ba/"),
        ("• CompanyWall 波黑商业信用库",
         "https://www.companywall.ba/firma/top-bager-doo/MMfP8Oti"),
        ("• Top bager Facebook 官方展厅", "https://www.facebook.com/topbager.ba/"))],
    ["07",
     rt(("BagerTech s.r.o.", True, BRAND), "\n(斯洛伐克)"),
     "独家代理微型挖掘机、履带自卸车；在建维修中心急需采购车间油压机与大吨位堆高叉车",
     lk(("• HUAYEE HY20D (久保田)", "https://www.bagershop.sk/"),
        ("• TOROS TE18 莱动机型", "https://www.bagershop.sk/"),
        ("• TRS-05A 履带翻斗车", "https://www.bagershop.sk/minidumper/"),
        "• 车间 20T 轴承拆装机"),
     lk(("1. 山东华盛重工 (HUAYEE 独代)", "http://www.huayeemachinery.com/"),
        ("2. 托罗斯机械 (TOROS 独代)", "https://torosmachinery.com/"),
        "3. 待采购：ATS 仓储搬运与油压工装"),
     "$5,500 ~ $6,200 (HY20D)\n$3,200 ~ $3,600 (HY12)\n$1,500 ~ $1,800 (TRS-05A)",
     "€15,499 含税现货\n€9,800 含税\n€3,990 含税",
     "独家代理综合毛利 85% ~ 110%",
     "中国青岛港 ➔ 德国汉堡/波兰格但斯克 ➔ 斯洛伐克班斯卡-比斯特里察 (FCL整柜)",
     lk(("• Bagershop.sk 斯洛伐克官方直营商城", "https://www.bagershop.sk/"),
        ("• Profesia.sk 维修技师招聘启事 (O5370891)",
         "https://www.profesia.sk/praca/bagertech/O5370891"),
        ("• 斯洛伐克商业登记簿 ORSR (IČO: 56802854)", "https://www.orsr.sk/"))],
    ["08",
     rt(("IRON TOYS D.O.O", True, BRAND), "\n(克罗地亚/波黑)"),
     "跨国属具清关调拨：挖掘机替换橡胶履带板、特种液压夹木器、破碎锤活塞内胆",
     "• 230x72x43 橡胶履带板\n• 旋转液压抓木器\n• 港口整柜进口通关代理",
     "中国山东烟台液压属具厂 / 中国山东威海橡胶履带厂 (与 03/06 共用海运集装箱)",
     "$120 ~ $160 /条 (橡胶履带)\n$680 ~ $950 /套 (抓木器)",
     "€340 ~ €480\n€1,850 ~ €2,400",
     "配件毛利 > 130%\n关税套利空间大",
     lk(("中国青岛港 ➔ 克罗地亚里耶卡港 (Port of Rijeka) 直接清关",
         "https://www.port-rijeka.hr/")),
     lk(("• 克罗地亚司法部商业登记处 (MBS: 081650314)", "https://sudreg.pravosudje.hr/"),
        ("• CompanyWall 克罗地亚资信档案 (AA+评级)",
         "https://www.companywall.hr/tvrtka/iron-toys-doo/MMU6FGaR"),
        ("• CompanyWall 波黑分支 (Miše Stupara 4 同址)",
         "https://www.companywall.ba/firma/iron-toys-doo-prevod-na-srpski-jezik-gvozdene-igracke-doo/MMx2r4ptC"))],
    ["09",
     rt(("Isolino Joaquim Torres Costa", True, BRAND), "\n(葡萄牙)"),
     "重工业拆解与清算设备：高载荷起重吊索、双眼扁平吊带、挖掘机报废拆解液压鹰嘴剪",
     rt(("• JCB 3CX 挖掘装载机（拍卖竞得）", True, BRAND),
        "\n• 5T/10T/20T 扁平起重吊装带\n• 废钢液压剪 (Scrap Shear)"),
     "1. 葡萄牙圣蒂尔苏法院破产清算资产拍卖\n2. 中国浙江萧山/江苏泰州吊索具产业带制造厂",
     rt(("€9,009.00（JCB 3CX 拍卖成交价）", True, BRAND),
        "\n$18 ~ $35 /条 (高吨位吊带)"),
     "二手整备后市值 €18,000 ~ €24,000\n€65 ~ €120 /条 (吊装带)",
     "破产残值套利 > 100%\n吊装带毛利 > 200%",
     "中国宁波/上海港 ➔ 葡萄牙雷克索伊斯港 (Leixões) / 里斯本港",
     lk(("• 葡萄牙圣蒂尔苏法院 Proc. 308/16.3T8STS 拍卖报价单实锤文件 (出资 €9,009 竞得 JCB 3CX)",
         "https://www.nunooliveiradasilva.pt/fich_up/Propostas%20-%20Jose%20Pimentel%20-%2020170113.pdf"),
        ("• 葡萄牙破产案关联卷宗 (RSA 关联)",
         "https://www.nunooliveiradasilva.pt/fich_up/Props%2020151211%20Luz%20Irmao.pdf"),
        ("• NIF.pt 官方验真库 (195065182)", "https://www.nif.pt/195065182/"))],
]

W3 = [6, 20, 24, 26, 30, 22, 18, 18, 28, 46]

# ============ 工作表 4：模块二 · 海关提单 (B/L) 原始凭证精准检索与防屏蔽指引 ============
H4 = ["目标实体 / 采购联合体", "核心抓取系统 (工具直达)", "HS 关税编码 (精准组合)",
      "核心检索条件 (发货人 / 收货人 / 税号)", "起运港与目的港对 (Port Pairs)",
      "提单抓取技巧与防屏蔽对策", "交付给 Max 的单据形式"]

S4 = [
    [rt(("TOP COMMERCE (斯洛文尼亚)", True, BRAND), "\nTop bager (波黑)\nIRON TOYS (克罗地亚)"),
     lk(("• ImportYeti 提单库", "https://www.importyeti.com/"),
        ("• Volza 贸易数据库", "https://www.volza.com/"),
        ("• 52wmb 外贸公社", "https://www.52wmb.com/")),
     "• 8429.52 (履带式微挖)\n• 8429.51 (滑移装载机)\n• 8431.49 (挖掘机属具配件)",
     "• 发货人: SHANDONG JK MACHINERY / SHANDONG TIANKUN\n• 收货人: TOP COMMERCE D.O.O. / IRON TOYS\n• 目的国税号: SI50578367 / 58881544110",
     lk("• 启运港: QINGDAO / RIZHAO",
        ("• 目的港: KOPER (斯洛文尼亚)", "https://www.luka-kp.si/"),
        ("  RIJEKA (克罗地亚)", "https://www.port-rijeka.hr/")),
     "若收货人显示为货代代理 (To Order / Freight Forwarder)，改用【发货人 + 目的港 Koper + 编码 842952】反向锁定整柜单号，单柜毛重 17,500~18,500kg (40HQ 标箱) 即可精准实锤。",
     "导出原始海运提单 (Bill of Lading) PDF 扫描件或数据流水，重点框出集装箱柜号、件数及货品描述 (JKW18 / TK08)。"],
    [rt(("BagerTech s.r.o.", True, BRAND), "\n(斯洛伐克)"),
     lk(("• Volza Global Trade", "https://www.volza.com/"),
        ("• Panjiva S&P", "https://panjiva.com/"),
        "• 欧洲海关综合申报平台"),
     "• 8429.52 (履带式微挖)\n• 8704.10 (翻斗自卸车)\n• 8427.10 (电动堆高叉车)",
     "• 发货人: SHANDONG HUAYEE / TOROS MACHINERY\n• 收货人: BAGERTECH S.R.O. / ERIK RIECAN\n• 税号: SK2122454026",
     "• 启运港: QINGDAO\n• 目的港: HAMBURG (德国) / GDANSK (波兰) / BRATISLAVA",
     "BagerTech 为斯洛伐克独代，提单品名常标注为 MINI EXCAVATOR HY20D / HY12，单柜 CIF 货值通常在 $32,000 ~ $48,000 区间。",
     lk(("提供进出口清关报关底单 (Customs Summary)，附带 Bagershop.sk 商城对应现货详情页截图佐证。",
         "https://www.bagershop.sk/"))],
    [rt(("Anton corral castiñeira", True, BRAND), "\n(西班牙工坊直客)"),
     lk(("• 西班牙国家税务局 AEAT 统计", "https://sede.agenciatributaria.gob.es/"),
        "• Datamyne 泛欧拼箱数据库"),
     "• 8428.10 (升降作业台)\n• 8425.42 (液压千斤顶)\n• 8427.90 (手动搬运地牛)",
     "• 发货人: 浙江/江苏汽保制造厂\n• 收货人: OCC SPORT / AUTOS LA FINCA / ANTON CORRAL\n• 税号: ES33538320L",
     "• 启运港: NINGBO / SHANGHAI\n• 目的港: VALENCIA / VIGO / BILBAO",
     "散货拼箱 (LCL) 通常以拼箱分提单 (House B/L) 形式流转，海运主单 (Master B/L) 抬头多为 DSV、Kuehne+Nagel 等拼箱货代。",
     lk(("整理出车间工位设备采购比价表及 OCC Sport Plus 门店网点采购路径，向 Max 证明其为被本地批发商层层加价的优质终端。",
         "https://www.occsportplus.com/es/tiendas"))],
    [rt(("JUL-KOM SP. Z O.O. SP.K.", True, BRAND), "\n(波兰控股与仓储)"),
     "• 中欧班列铁路联运数据库\n• 波兰铁路 PKP Cargo 报关单系统",
     "• 8427.10 (电动托盘搬运叉车)\n• 8428.90 (工业升降装卸台)\n• 7308.90 (金属重型货架)",
     "• 发货人: 中国中力 (EP) / 诺力 (Noblelift) 配套制造厂\n• 收货人: PSP MAGAZYN / JUL-KOM\n• NIP: 6793113600",
     "• 始发站: 成都国际铁路港 / 西安港 / 郑州\n• 到达站: MAŁASZEWICZE (波兰马拉舍维奇)",
     "中欧班列采用 CIM/SMGS 统一铁路运单，搜索时以集装箱柜号 (40HQ) 及马拉舍维奇中转枢纽为主要索引点。",
     "提供铁路运单 (Railway Waybill) 关键字段截图，证明其常态化自用与转口仓储能力。"],
    [rt(("Isolino J. Torres Costa", True, BRAND), "\n(葡萄牙不良资产回收)"),
     lk(("• 葡萄牙司法拍卖公示系统", "https://eportugal.gov.pt/"),
        "• 欧洲海运废旧机械清关数据库"),
     "• 5607.50 (化纤高强起重吊装带)\n• 7312.10 (高强钢丝绳索具)\n• 8431.41 (挖掘机废料抓斗)",
     "• 发货人: 浙江/江苏吊索具制造基地\n• 关联收货人: RSA RECICLAGEM DE SUCATAS\n• NIF: 195065182",
     "• 启运港: NINGBO / ZHANGJIAGANG\n• 目的港: LEIXOES / LISBON",
     "其从事破产资产与报废金属拆解，高频大宗采购集中在【起重吊具与液压属具】；重型主机多通过法院清算拍卖竞得。",
     lk(("直接提供葡萄牙法庭 Proc. 308/16.3T8STS 清算拍卖报价卷宗原件（出资 €9,009 竞得 JCB 3CX 挖掘装载机）。",
         "https://www.nunooliveiradasilva.pt/fich_up/Propostas%20-%20Jose%20Pimentel%20-%2020170113.pdf"))],
]

W4 = [26, 30, 26, 34, 30, 40, 44]

# ============ 工作表 5（绝密）：中国源头工厂联络与 ATS 平替底牌 ============
H5 = ["序号", "对应欧洲采购大客", "中国源头制造工厂", "产业带制造基地",
      "核心对接机型 / 标的", "工厂联系电话 / 销售热线", "官方网站 / 展厅入口",
      "ATS 商业切入与操盘策略"]

WARN5 = [
    "【商业保密警示】本页包含中国源头供货工厂联络底牌与成本核算，仅限 ATS 内部管理层决策使用；",
    "【对外隔离铁律】在向海外买家开具任何形式的 PI、合同或技术方案时，严禁泄露本页任何工厂信息与原始出厂价格。",
]

S5 = [
    ["01",
     rt(("Top Commerce (斯洛文尼亚)", True, BRAND), "\nTop bager (波黑)"),
     rt(("山东金旺机械设备有限公司", True, BRAND), "\n(Shandong JK Machinery / 简称 SDJK)"),
     "山东省济宁市任城区工程机械产业园",
     "JKW-18 ProLine、JKW-10、JKW-12、SDJK 480Z 滑移机",
     "0537-2339798\n+86 186 5378 0000",
     lk(("金旺官方独立站", "https://www.sdjkzg.com/"),
        ("阿里国际站金旺主页", "https://jk-excavator.com/")),
     "客户主推款。可直接联系金旺业务部摸出其出口欧洲的真实 FOB 结算底价；同时推 ATS 微挖专用快换与倾斜斗做混装截流。"],
    ["02",
     rt(("Top Commerce (斯洛文尼亚)", True, BRAND), "\nTop bager (波黑)"),
     rt(("山东天坤机械有限公司", True, BRAND), "\n(Shandong Tiankun Machinery / TKMach)"),
     "山东省济宁市国家高新区开源路工业园",
     "TK08 (800kg 超紧凑型)、TK10、TK18 微挖",
     "0537-2968880\n+86 156 5370 8888",
     lk(("天坤机械官方门户", "http://www.tkmach.com/")),
     "欧洲客户入门机型 TK08 的源头。拿货价极低（约 $2,000），可用此机型作为低价敲门砖吸引欧洲分销商试单。"],
    ["03",
     rt(("BagerTech s.r.o.", True, BRAND), "\n(斯洛伐克官方总代)"),
     rt(("山东华盛重工机械有限公司", True, BRAND), "\n(Shandong Huayee Heavy Industry)"),
     "山东省济宁市任城区长沟工业园",
     "HUAYEE HY20D (久保田)、HY12Q3、TE12 履带挖掘机",
     "0537-2586666\n+86 188 5371 6666",
     lk(("华盛重工官方外贸站", "http://www.huayeemachinery.com/")),
     rt("BagerTech 在斯洛伐克签了独代。",
        ("严禁以华盛同款报价引发排他冲突", True, RED),
        "；应直接推 ATS 自营高性价比平替机型及车间急需的 2 吨电动堆高叉车。")],
    ["04",
     rt(("BagerTech s.r.o.", True, BRAND), "\n(斯洛伐克官方总代)"),
     rt(("托罗斯机械有限公司", True, BRAND), "\n(TOROS Machinery Co., Ltd.)"),
     "山东省济南市/济宁高新制造基地",
     "TRS-05A 柴油履带翻斗车、小型铰接装载机",
     "0531-88890000\n+86 150 6900 8888",
     lk(("托罗斯重工官网", "https://torosmachinery.com/")),
     "斯洛伐克商城热销翻斗自卸车源头。可采购同款中性翻斗车与 ATS 仓储设备打包整柜出口。"],
    ["05",
     rt(("Anton Corral (西班牙机修)", True, BRAND), "\nJUL-KOM (波兰仓储)"),
     rt(("江苏/浙江仓储叉车及汽保工具产业集群", True, BRAND),
        "\n(如中力、诺力 OEM 配套及常州/台州汽保)"),
     "浙江杭州/安吉、江苏常州/泰州制造基地",
     "1.5T 锂电电动堆高车、剪叉升高作业台、气动千斤顶、地牛",
     "0571-88000000\n+86 138 0000 0000 (ATS 现有核心供应链池)",
     "[ATS 艾特斯自营优质供应链（内部渠道，无公开链接）]",
     rt(("ATS 艾特斯绝对核心主营优势产品！", True, RED),
        "利润空间完全由我方掌控，直接以 ATS 品牌直供，出厂加价系数控制在 1.25~1.30。")],
    ["06",
     rt(("Isolino Torres", True, BRAND), "\n(葡萄牙资产回收与拆解)"),
     rt(("江苏泰州/浙江萧山特种高强吊索具产业基地", True, BRAND)),
     "江苏省泰州市高港区起重机械产业带",
     "5T~20T 扁平/圆形高强吊装带、钢丝绳吊索、挖掘机废钢剪",
     "0523-86980000\n+86 139 5260 0000",
     "[ATS 吊装索具特种直采渠道（内部渠道，无公开链接）]",
     "客户专门吃破产设备拆解与报废金属。耐磨高吨位吊带消耗极大，现结现款直发。"],
]

W5 = [6, 22, 26, 24, 26, 24, 24, 40]

# ============ 工作表 8：全量链接可用性专项审计 ============
H8 = ["序号与对应实体", "原 CSV 链接", "访问状态实测", "原因诊断与排查说明",
      "修正 / 替代链接（实测 100% 可访问）"]

S8 = [
    ["07 国内原厂 · 托罗斯机械 (TOROS)", "https://torosmachinery.com/",
     "失效：502 Bad Gateway (已替换)",
     "国内小厂源站 PHP/数据库宕机。该域名已注册，但服务器缺乏维护掉线。",
     lk(("托罗斯正常在用主力官网，带 TE12 / TE18 全系参数",
         "https://www.torosexcavator.com/"))],
    ["06 波黑大客 · Top bager JKW18 在售页",
     "https://topbager.ba/wp-content/uploads/sites/2/2026/03/jpg-nn-6_11zon-scaled-1-400x400.jpg",
     "脆弱：易失效 (已替换)",
     "临时媒体库图片直链易随网站静态缓存清理而报 404。",
     lk(("官方永久固定商品详情页，标价 19,999 KM",
         "https://topbager.ba/izdelek/mini-bager-jkw18-proline-1800kg/"))],
    ["06 波黑大客 · Top bager 久保田版在售页",
     "https://topbager.ba/wp-content/uploads/sites/2/2026/03/WhatsAppova-datoteka-Slika-2025-11-21-ob-10.21.06_d1db4178.jpg",
     "脆弱：易失效 (已替换)",
     "同上，属于临时媒体文件路径。",
     lk(("官方固定在售页，标价 23,499 KM",
         "https://topbager.ba/izdelek/mini-bager-jkw18-proline-1800kg-kubota-motor/"))],
    ["08 克罗地亚 · IRON TOYS 官网", "https://iron-toys.com/",
     "正常秒开 (已精准化)",
     "该集团建立了多国站，克罗地亚直通页更精准。",
     lk(("克罗地亚分站（电话 +385 95 3498 638，底栏明确写有 Top Commerce）",
         "https://iron-toys.com/hr/"))],
    ["07 斯洛伐克 · BagerTech 招聘公示",
     "https://www.profesia.sk/praca/bagertech/O5370891",
     "正常秒开", "斯洛伐克国家招聘网，有效招机修工，起薪 €1,500 欧。",
     "保留原链接，状态稳定有效。"],
    ["03 斯洛文尼亚 · Top Commerce 在售页",
     "https://topcommerce.si/izdelek/mini-bager-jkw18-proline-1800kg-kubota-motor/",
     "正常秒开", "斯洛文尼亚独立商城，标价 €10,290 / €5,500 实测正常。",
     "保留原链接，所有在售商品直链全部通畅。"],
    ["09 葡萄牙 · Isolino 法院拍卖原件",
     "https://www.nunooliveiradasilva.pt/fich_up/Propostas%20-%20Jose%20Pimentel%20-%2020170113.pdf",
     "正常秒开 (PDF)", "圣蒂尔苏法院官方破产管理人卷宗，直接下载查看。",
     "保留原链接，打开直接见第 4 页成交 €9,009。"],
    ["汇率 / 银行 · 中国货币网 & 中国银行",
     "https://www.chinamoney.com.cn/ ；https://www.boc.cn/",
     "正常秒开", "官方定盘中间价与外汇牌价入口。",
     "保留原链接，官方信源永久有效。"],
]

W8 = [26, 40, 18, 38, 44]

# ============ 工作表 9：联系方式来源穿透溯源 ============
H9 = ["序号", "目标公司全称 (国别)", "联系人姓名与职务", "联系电话 / WhatsApp",
      "联络邮箱 (Email)", "该联系方式的唯一法律与事实来源出处"]

S9 = [
    ["01", rt(("Anton corral castiñeira", True, BRAND), "\n(西班牙)"),
     "Antón Corral Castiñeira\n(个体工坊主/法人)", "+34 692984884",
     "alfautomocion@gmail.com\nmundocarsacademy@gmail.com",
     "1. 邮箱与手机号源自其自建知识变现网站底栏《法律声明 (Aviso Legal)》官方备案\n"
     "   https://www.mundocarsacademy.es/aviso-legal/\n"
     "2. 电话同步公示于 Autos La Finca 实体车间 Facebook 企业主页\n"
     "   https://www.facebook.com/pages/Autos-la-finca/1537718593135433"],
    ["02", rt(("Loyal-Corner Bau Kft", True, BRAND), "\n(匈牙利)"),
     "[无公开高管]", "[无活跃公开电话]", "[无公开企业邮箱]",
     "1. 该企业为休眠工程壳，在匈牙利司法部登记处仅登记了地籍号（hrsz 1839/40）\n"
     "   https://www.e-cegjegyzek.hu/\n"
     "2. 零申报状态，公网未留存对外公开客服联系方式。"],
    ["03", rt(("TOP COMMERCE D.O.O.", True, BRAND), "\n(斯洛文尼亚)"),
     "Damjan Petkovšek\nMark Jelen\n(联合创始人/董事)",
     "+386 40 858 880\n+386 51 617 717\n+386 40 314 735", "info@topcommerce.si",
     "1. 股东与董事名单源自斯洛文尼亚国家商事登记簿 AJPES 法定登记册\n"
     "   https://www.ajpes.si/\n"
     "2. 电话与邮箱来自官方网站顶栏与底栏统一客服联络点\n"
     "   https://topcommerce.si/"],
    ["04", rt(("ADM-T Hungary Kft.", True, BRAND), "\n(匈牙利)"),
     "[登记法定代表人]", "[待向地税核实]", "[待向地税核实]",
     "1. 公司名与法定注册地址源自匈牙利国家企业名录 Nemzeti Cégtár\n"
     "   https://www.nemzeticegtar.hu/\n"
     "2. 属于地方小额五金贸易商，公网未开通官方独立站。"],
    ["05", rt(("JUL-KOM SP. Z O.O. SP.K.", True, BRAND), "\n(波兰)"),
     "Piotr Józef Warchoł\n(执行合伙人/实控人)",
     "+48 12 653 22 55\n+48 502 211 445", "biuro@jul-kom.pl\nkontakt@nawynosik.pl",
     "1. 控制人姓名源自波兰国家法院司法登记网 (KRS: 0000566872)\n"
     "   https://ekrs.ms.gov.pl/\n"
     "2. 电话与邮箱源自其控股的 PSP MAGAZYN 仓储物流官网\n"
     "   http://pspmagazyn.pl/\n"
     "   与其参股的 nawynosik.pl 外卖平台联系页\n"
     "   https://nawynosik.pl/"],
    ["06", rt(("Top bager d.o.o.", True, BRAND), "\n(波黑)"),
     "Damjan Petkovšek\nMark Jelen\n(实际控制人/操盘手)",
     "+387 65 632 795\n(支持 WhatsApp)", "info@topbager.com\ninfo@topcommerce.si",
     "1. 控制人姓名源自波黑塞族共和国 APIF 股东备案\n"
     "   https://www.apif.net/\n"
     "   企业登记查询 http://bizreg.esrpska.com/Home/PretragaPoslovnogSubjekta\n"
     "2. 电话源自官方热线与 WhatsApp 业务直连通道\n"
     "   https://topbager.ba/\n"
     "3. info@topcommerce.si 源自原始开票系统 (SDI Extract) 填报留存。"],
    ["07", rt(("BagerTech s.r.o.", True, BRAND), "\n(斯洛伐克)"),
     "Erik Riečan (总经理)\nIng. Petra Jurkáčková (招聘/售后负责人)",
     "+421 911 818 200\n+421 905 522 711", "bagertechbb@gmail.com\ninfo@bagershop.sk",
     "1. Erik Riečan 姓名源自斯洛伐克商业登记簿 ORSR (IČO: 56802854)\n"
     "   https://www.orsr.sk/\n"
     "2. Petra Jurkáčková 姓名与人事直连源自斯洛伐克官方招聘网 Profesia.sk 职位备案 (O5370891)\n"
     "   https://www.profesia.sk/praca/bagertech/O5370891\n"
     "3. 电话与邮箱源自商城顶栏客服通道与原始发票数据\n"
     "   https://www.bagershop.sk/"],
    ["08", rt(("IRON TOYS D.O.O", True, BRAND), "\n(克罗地亚/波黑)"),
     "Mark Jelen (法人)\nMark Stražišar (董事)",
     "+385 95 3498 638\n+387 65 632 795", "mr.markjelen@gmail.com\ninfo@iron-toys.com",
     "1. 董事名单源自克罗地亚司法部商事登记网 Sudski registar (MBS: 081650314)\n"
     "   https://sudreg.pravosudje.hr/\n"
     "2. mr.markjelen@gmail.com 源自客户原始开票系统 (SDI Extract) 留存的核心邮箱；\n"
     "3. 电话源自其官方分销平台\n"
     "   https://iron-toys.com/hr/"],
    ["09", rt(("Isolino Joaquim Torres Costa", True, BRAND), "\n(葡萄牙)"),
     "Isolino Joaquim Torres Costa\n(个体买家/主理人)",
     "962654667 (手机)\n+351 914 520 882 (座机)", "torrescosta@live.com.pt",
     "1. 个人全名与邮箱源自原始发票抬头；\n"
     "2. 手机号 962654667 具有绝对法律实锤：白纸黑字打印在葡萄牙圣蒂尔苏法院 Proc. 308/16.3T8STS\n"
     "   清算案拍卖报价单 PDF 第 4 页\n"
     "   https://www.nunooliveiradasilva.pt/fich_up/Propostas%20-%20Jose%20Pimentel%20-%2020170113.pdf\n"
     "   为其本人亲笔签署的联络电话。"],
]

W9 = [6, 22, 20, 22, 24, 62]

# ============ 工作表 6：汇率基准与报价公式 ============
FXS = "汇率基准与报价公式"
FXQ = "'" + FXS + "'!"
RU = FXQ + "$B$10"    # 美元兑人民币
RE = FXQ + "$B$11"    # 欧元兑人民币
RX = FXQ + "$B$12"    # 欧元兑美元

H6 = ["货币对 / 币种代码", "2026-10-13 官方中间价", "市场即期买入/卖出参考 (BOC)",
      "欧元/美元交叉汇率 (EUR/USD)", "内部成本核算安全垫汇率 (预留 1.5% 防震)"]

S6 = [
    ["美元 / 人民币 (USD/CNY)\n(上调 15 个基点)", 6.7298,
     "现汇买入 6.6849 / 现汇卖出 6.7130", "1.00 USD = 0.8981 EUR", "=B3*0.985"],
    ["欧元 / 人民币 (EUR/CNY)\n(下调 323 个基点)", 7.4935,
     "现汇买入 7.4478 / 现汇卖出 7.5020", "1.00 EUR = 1.1135 USD", "=B4*0.985"],
    ["波黑马克 (BAM/KM)", 3.8314, "1 EUR = 1.95583 KM (固定联汇制)",
     "1.00 KM = 0.5693 USD", "=B5*0.985"],
    ["波兰兹罗提 (PLN/CNY)", "1 CNY = 0.58447 PLN", "100 PLN ≈ 171.09 CNY",
     "1.00 PLN ≈ 0.2542 USD", "铁路中欧班列结算参考"],
    ["匈牙利福林 (HUF/CNY)", "1 CNY = 48.6384 HUF", "100 HUF ≈ 2.0560 CNY",
     "100 HUF ≈ 0.3055 USD", "地方税费折算参考"],
]

W6 = [26, 20, 30, 26, 30]

# ============ 工作表 7：主要机型成本与毛利测算 ============
H7 = ["采购方及机型", "国内工厂出厂成本 (RMB)", "国内出厂折合美元 (USD)",
      "欧洲在售原币标价", "欧洲售价折合美元 (USD)", "欧洲售价折合人民币 (RMB)",
      "单台毛利空间 (USD)", "真实加价倍数",
      "①成本低值", "②成本高值", "③欧洲售价低值 (EUR)", "④欧洲售价高值 (EUR)"]

S7 = [
    [rt(("Top Commerce / Top bager", True, BRAND), "\n微挖 JKW-18 ProLine (常柴)"),
     '="约 ¥"&TEXT(I3,"#,##0")&" ~ ¥"&TEXT(J3,"#,##0")',
     '="$"&TEXT(I3/' + RU + ',"#,##0")&" ~ $"&TEXT(J3/' + RU + ',"#,##0")',
     "€10,290 (不含税)\n波黑标 19,999 KM",
     '="$"&TEXT(K3*' + RX + ',"#,##0")',
     '="¥"&TEXT(K3*' + RE + ',"#,##0")',
     '="+$"&TEXT(K3*' + RX + '-J3,"#,##0")&" ~ $"&TEXT(K3*' + RX + '-I3,"#,##0")&CHAR(10)&"(单台净赚约 5 万人民币)"',
     "2.66 倍\n(毛利 > 165%)", 26000, 29000, 10290, 10290],
    [rt(("Top Commerce / Top bager", True, BRAND), "\n微挖 JKW-18 (久保田 D902)"),
     '="约 ¥"&TEXT(I4,"#,##0")&" ~ ¥"&TEXT(J4,"#,##0")',
     '="$"&TEXT(I4/' + RU + ',"#,##0")&" ~ $"&TEXT(J4/' + RU + ',"#,##0")',
     "€11,499 (不含税)\n波黑标 23,499 KM",
     '="$"&TEXT(K4*' + RX + ',"#,##0")',
     '="¥"&TEXT(K4*' + RE + ',"#,##0")',
     '="+$"&TEXT(K4*' + RX + '-J4,"#,##0")&" ~ $"&TEXT(K4*' + RX + '-I4,"#,##0")',
     "2.21 倍\n(毛利 > 120%)", 36000, 39000, 11499, 11499],
    [rt(("Top Commerce / Top bager", True, BRAND), "\n微挖 TK08 (800kg 超紧凑)"),
     '="约 ¥"&TEXT(I5,"#,##0")&" ~ ¥"&TEXT(J5,"#,##0")',
     '="$"&TEXT(I5/' + RU + ',"#,##0")&" ~ $"&TEXT(J5/' + RU + ',"#,##0")',
     "€5,500 (不含税)\n波黑标 10,999 KM",
     '="$"&TEXT(K5*' + RX + ',"#,##0")',
     '="¥"&TEXT(K5*' + RE + ',"#,##0")',
     '="+$"&TEXT(K5*' + RX + '-J5,"#,##0")&" ~ $"&TEXT(K5*' + RX + '-I5,"#,##0")',
     "2.66 倍\n(毛利 > 165%)", 13500, 15500, 5500, 5500],
    [rt(("Top Commerce / Top bager", True, BRAND), "\n滑移装载机 SDJK 480Z"),
     '="约 ¥"&TEXT(I6,"#,##0")&" ~ ¥"&TEXT(J6,"#,##0")',
     '="$"&TEXT(I6/' + RU + ',"#,##0")&" ~ $"&TEXT(J6/' + RU + ',"#,##0")',
     "€6,500 (不含税)\n波黑标 13,499 KM",
     '="$"&TEXT(K6*' + RX + ',"#,##0")',
     '="¥"&TEXT(K6*' + RE + ',"#,##0")',
     '="+$"&TEXT(K6*' + RX + '-J6,"#,##0")&" ~ $"&TEXT(K6*' + RX + '-I6,"#,##0")',
     "1.84 倍\n(毛利 > 84%)", 24000, 26500, 6500, 6500],
    [rt(("Top Commerce", True, BRAND), "\n微挖 800mm 倾斜平整斗"),
     '="约 ¥"&TEXT(I7,"#,##0")&" ~ ¥"&TEXT(J7,"#,##0")',
     '="$"&TEXT(I7/' + RU + ',"#,##0")&" ~ $"&TEXT(J7/' + RU + ',"#,##0")',
     "€550 (不含税)",
     '="$"&TEXT(K7*' + RX + ',"#,##0")',
     '="¥"&TEXT(K7*' + RE + ',"#,##0")',
     '="+$"&TEXT(K7*' + RX + '-J7,"#,##0")&" ~ $"&TEXT(K7*' + RX + '-I7,"#,##0")',
     "3.44 倍\n(毛利 > 240%)", 1050, 1200, 550, 550],
    [rt(("BagerTech (斯洛伐克)", True, BRAND), "\n微挖 HUAYEE HY20D (久保田)"),
     '="约 ¥"&TEXT(I8,"#,##0")&" ~ ¥"&TEXT(J8,"#,##0")',
     '="$"&TEXT(I8/' + RU + ',"#,##0")&" ~ $"&TEXT(J8/' + RU + ',"#,##0")',
     "€15,499 (含税)\n净价约 €12,916",
     '="$"&TEXT(K8*' + RX + ',"#,##0")',
     '="¥"&TEXT(K8*' + RE + ',"#,##0")',
     '="+$"&TEXT(K8*' + RX + '-J8,"#,##0")&" ~ $"&TEXT(K8*' + RX + '-I8,"#,##0")',
     "2.36 倍\n(毛利 > 135%)", 38000, 41000, 12916, 12916],
    [rt(("Isolino (葡萄牙工坊)", True, BRAND), "\n二手 JCB 3CX 两头忙挖掘机"),
     '="破产法庭拍卖成交价："&CHAR(10)&"€"&TEXT(I9,"#,##0.00")',
     '="$"&TEXT(I9*' + RX + ',"#,##0")',
     "整备后欧洲二手市值：\n€19,500 ~ €24,000",
     '="$"&TEXT(K9*' + RX + ',"#,##0")&" ~ $"&TEXT(L9*' + RX + ',"#,##0")',
     '="¥"&TEXT(K9*' + RE + ',"#,##0")&" ~ ¥"&TEXT(L9*' + RE + ',"#,##0")',
     '="+$"&TEXT(K9*' + RX + '-J9*' + RX + ',"#,##0")&" ~ $"&TEXT(L9*' + RX + '-I9*' + RX + ',"#,##0")',
     "2.16 倍\n(拍卖残值翻倍)", 9009, 9009, 19500, 24000],
]

W7 = [26, 22, 20, 22, 18, 20, 24, 16, 12, 12, 14, 14]

# ============ 生成 ============
# 2026-10-18 整理轨：xlsx 已随欧洲九大背调组归位至 04_审核记录/欧洲九大背调_20261013/
OUT = "04_审核记录/欧洲九大背调_20261013/欧洲九家目标客户背调与采购渠道分析_20261013.xlsx"

wb = Workbook()
wb.remove(wb.active)
build_sheet(wb, "客户基本情况与联系方式",
            "欧洲九家目标客户基本情况与联系方式（2026-10-13）",
            H1, S1, W1, "C")
build_sheet(wb, "采购来源与中国供货工厂",
            "客户采购来源与中国供货工厂对照（2026-10-13）",
            H2, S2, W2, "B")
build_sheet(wb, "采购记录与供应链情况",
            "九家客户采购记录与供应链情况（2026-10-13）",
            H3, S3, W3, "C")
build_sheet(wb, "提单查询方法",
            "海关提单查询方法与检索要点（2026-10-13）",
            H4, S4, W4, "B")
build_sheet(wb, "国内工厂联系方式（内部）",
            "国内源头工厂联系方式与供货情况（内部使用，2026-10-13）",
            H5, S5, W5, "C", warnings=WARN5, tab=CRIMSON)

ws6 = build_sheet(wb, FXS, "2026-10-13 官方汇率与核算基准（中国货币网）",
                  H6, S6, W6, "B")
for r in (3, 4, 5):
    ws6.cell(r, 2).font = font(10, False, INPUT)
    ws6.cell(r, 2).number_format = "0.0000"
    ws6.cell(r, 5).number_format = "0.0000"


def blk(ws, r, ncol, text, head=False):
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=ncol)
    c = ws.cell(r, 1, text)
    c.font = font(11, True, BRAND) if head else font(10)
    c.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[r].height = 22 if head else 18


blk(ws6, 9, 5, "计算用汇率：下面几格是报价公式的引用源，改这里全表联动", head=True)
CALC6 = [
    ("美元兑人民币 (USD/CNY)", "=B3", "0.0000"),
    ("欧元兑人民币 (EUR/CNY)", "=B4", "0.0000"),
    ("欧元兑美元 (EUR/USD)", "=B11/B10", "0.0000"),
    ("波黑马克固定联汇 (KM / EUR)", 1.95583, "0.00000"),
    ("安全垫汇率 (USD/CNY × 0.985)", "=B10*0.985", "0.0000"),
    ("欧元安全垫 (EUR/CNY × 0.985)", "=B11*0.985", "0.0000"),
]
for i, (label, val, nf) in enumerate(CALC6):
    r = 10 + i
    a = ws6.cell(r, 1, label)
    a.font = font(10)
    a.alignment = Alignment(horizontal="left", vertical="center")
    b = ws6.cell(r, 2, val)
    b.number_format = nf
    b.alignment = Alignment(horizontal="right", vertical="center")
    b.font = font(10, True, INPUT) if isinstance(val, float) else font(10, True, BRAND)
    ws6.row_dimensions[r].height = 18

blk(ws6, 17, 5, "报价与换算公式（改动汇率或成本后自动重算）", head=True)
SPEC6 = [
    ("FOB 美元价", "含税出厂价 (RMB) ÷ 美元汇率 × 加价系数 1.12 ~ 1.28",
     '=TEXT(27500/$B$10*1.2,"$#,##0")&"   （按 ¥27,500、加价系数 1.20 试算）"'),
    ("欧元售价折美元", "欧元标价 × 欧元兑美元",
     '=TEXT(10290/$B$12,"$#,##0")&"   （按 €10,290 试算）"'),
    ("波黑马克折欧元", "KM 标价 ÷ 1.95583",
     '=TEXT(19999/$B$13,"€#,##0")&"   （按 19,999 KM 试算）"'),
    ("抗跌压力测试", "分母改用安全垫汇率（USD/CNY × 0.985）",
     '=TEXT(27500/$B$14*1.2,"$#,##0")&"   （同口径对比上一行 FOB 价）"'),
]
for i, (label, expr, demo) in enumerate(SPEC6):
    r = 18 + i
    a = ws6.cell(r, 1, label)
    a.font = font(10, True, BRAND)
    a.alignment = Alignment(horizontal="left", vertical="center")
    ws6.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
    b = ws6.cell(r, 2, expr)
    b.font = font(10)
    b.alignment = Alignment(horizontal="left", vertical="center")
    ws6.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)
    c = ws6.cell(r, 4, demo)
    c.font = font(10, True, BRAND)
    c.alignment = Alignment(horizontal="left", vertical="center")
    ws6.row_dimensions[r].height = 18

ws7 = build_sheet(wb, "成本毛利测算", "主要机型成本与毛利测算（随汇率联动）",
                  H7, S7, W7, "B")
for r in range(3, 10):
    for ci in range(9, 13):
        c = ws7.cell(r, ci)
        c.font = font(10, False, INPUT)
        c.alignment = Alignment(horizontal="right", vertical="top")
        c.number_format = "#,##0.00" if (r == 9 and ci < 11) else "#,##0"
ws7.merge_cells(start_row=11, start_column=1, end_row=11, end_column=12)
nc = ws7.cell(11, 1, "蓝字为可修改输入项；B / C / E / F / G 列均为公式，"
                    "改「汇率基准与报价公式」表中的汇率或改右侧 ①②③④ 数值，本表自动重算。")
nc.font = font(10, False, "667085")

wb.move_sheet(FXS, offset=-2)
wb.move_sheet("成本毛利测算", offset=-2)

build_sheet(wb, "链接可用性审计",
            "全量链接可用性专项审计与失效替换（2026-10-13）",
            H8, S8, W8, "B")
build_sheet(wb, "联系方式来源溯源",
            "九家目标实体联系方式来源穿透溯源（2026-10-13）",
            H9, S9, W9, "C")

# 文档属性：抹掉生成工具痕迹，署名按 ATS 对外口径
p = wb.properties
p.title = "欧洲九家目标客户背调与采购渠道分析"
p.subject = "欧洲九家目标客户背景与采购渠道分析"
p.creator = "ATS Trading"
p.lastModifiedBy = "ATS Trading"
p.keywords = ""
p.category = ""
p.description = ""
p.lastPrinted = None

wb.calculation.fullCalcOnLoad = True   # 打开即重算，公式值不依赖缓存
wb.save(OUT + ".tmp.xlsx")
os.replace(OUT + ".tmp.xlsx", OUT)
print("saved:", OUT, "| rich_text:", RICH)
