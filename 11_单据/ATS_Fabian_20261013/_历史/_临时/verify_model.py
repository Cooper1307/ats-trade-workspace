# -*- coding: utf-8 -*-
"""校验工作簿：公式求解（跨表引用 / SUM / ROUND / IF / OR），与独立算得的期望值逐格比对。"""
import re
from decimal import ROUND_HALF_UP, Decimal

import openpyxl

import sys
PATH = sys.argv[1] if len(sys.argv) > 1 else "CO01_订单财务核算与风险模型.xlsx"


def half_up(x, n=2):
    return Decimal(x).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP)


class Evaluator:
    def __init__(self, book):
        self.book = book
        self.cache = {}
        self.depth = 0

    def val(self, ref, sheet=None):
        sheet = sheet or self.book.active.title
        key = (sheet, ref)
        if key in self.cache:
            return self.cache[key]
        raw = self.book[sheet][ref].value
        if isinstance(raw, str) and raw.startswith("="):
            if self.depth > 20:
                raise RuntimeError("circular")
            self.depth += 1
            out = self.eval(raw, sheet)
            self.depth -= 1
        else:
            out = raw if raw not in ("", None) else 0.0
            if isinstance(out, str):
                try:
                    out = float(out)
                except ValueError:
                    pass
        self.cache[key] = out
        return out

    def expand_sum(self, expr, sheet):
        def repl(m):
            a, b = m.group(1), m.group(2)
            col = re.match(r"([A-Z]+)", a).group(1)
            r1, r2 = int(re.sub(r"[A-Z]", "", a)), int(re.sub(r"[A-Z]", "", b))
            return "(" + "+".join(f"{col}{r}" for r in range(r1, r2 + 1)) + ")"
        return re.sub(r"SUM\(([A-Z]+\d+):([A-Z]+\d+)\)", repl, expr)

    def eval(self, expr, sheet):
        e = expr.lstrip("=").replace("$", "")
        e = self.expand_sum(e, sheet)

        def sub(m):
            return repr(self.val(m.group(1), sheet))
        e = re.sub(r"(?:'([^']+)'|([^\s!+\-*/(),'=<>]+))!([A-Z]+\d+)", lambda m: repr(self.val(m.group(3), m.group(1))), e)
        e = re.sub(r"(?<![A-Z'])\b([A-Z]{1,2}\d{1,3})\b", sub, e)
        e = re.sub(r"(?<![<>=!])=(?![=])", "==", e)
        for k in ("IF(", "OR(", "AND(", "ROUNDUP(", "ROUND(", "MAX(", "MIN("):
            e = e.replace(k, {"IF(": "ifx(", "OR(": "orx(", "AND(": "andx(",
                              "ROUNDUP(": "rup(", "ROUND(": "hr(",
                              "MAX(": "maxx(", "MIN(": "minx("}[k])
        e = re.sub(r"(?<![\w.\"'])(\d+\.\d+|\d+)(?![\w.\"'])", r'DEC("\1")', e)
        out = eval(e, {"__builtins__": {}}, {
            "DEC": Decimal, "hr": half_up,
            "ifx": lambda c, a, b: a if c else b,
            "orx": lambda *a: any(a), "andx": lambda *a: all(a),
            "maxx": lambda *a: max(a), "minx": lambda *a: min(a),
            "rup": lambda x, n=0: Decimal(x).quantize(Decimal(1), rounding="ROUND_CEILING") if n == 0
            else Decimal(x).to_integral_value(rounding="ROUND_CEILING"),
        })
        try:
            return float(out)
        except (TypeError, ValueError):
            return out


EXPECT = {
    "财务核算全盘模型": {
        "F3": 371.17, "F4": 525.68, "F5": 1276.42, "F6": 3291.82, "F7": 5465.09,
        "D8": 24.41, "D9": 789.09, "F8": -163.99, "F9": 5301.11,
        "F15": 2120.00, "F19": 3246.50, "F22": 3804.54, "F24": 5924.54,
        "F25": 3181.11, "F26": -623.43, "F27": -0.117604,
        "D28": 2173.27, "F28": 53.27, "F29": 0.024513,
        "D30": 3291.82, "F30": -512.72,
    },
    "汇率敏感性压力测试": {
        "C3": 5409.78, "D3": 5247.45, "E3": 5924.54, "F3": -677.09, "G3": -0.129033,
        "C4": 5465.09, "D4": 5301.11, "E4": 5924.54, "F4": -623.43, "G4": -0.117604,
        "C5": 5474.86, "D5": 5310.58, "E5": 5924.54, "F5": -613.96, "G5": -0.115612,
        "C6": 5531.80, "D6": 5365.81, "E6": 5924.54, "F6": -558.73, "G6": -0.104127,
        "C7": 5613.15, "D7": 5444.72, "E7": 5924.54, "F7": -479.82, "G7": -0.088126,
        "B9": 7.508066, "C9": 0.117604,
    },
    "运费测算": {
        "B12": 40.27, "B13": 280.0, "B14": 40.5,
        "B15": "是", "B16": "是", "B17": "是", "B18": 1.0,
        "B19": 3057.75, "B20": 272.70, "B21": 3330.45,
        "B25": -358.05, "B26": 2.31298,
    },
        "第二单成本利润核算": {
        "B14": 420.00, "B17": 1180.00, "B18": 35.40, "B19": 1144.60,
        "B22": 5197.50, "B23": 787.50, "B24": 822.90, "B25": 357.10, "B26": 0.302627,
        "B30": 1104.00, "C30": 820.62, "D30": 283.38, "E30": 0.256685,
        "B31": 1180.00, "D31": 357.10,
        "B32": 1993.50, "C32": 1744.97, "D32": 248.53, "E32": 0.124671,
        "D36": 357.10, "D37": 351.09, "D38": 344.98, "D39": 338.79,
        "D40": 334.22, "D41": 299.90, "D42": 326.80, "D43": 334.37, "D44": 257.00,
        "B47": 4.5409, "B48": 2356.86, "B49": 31.2167,
    },}


bad = 0
wb = openpyxl.load_workbook(PATH)
print("SHEETS:", wb.sheetnames)
for sheet, cells in EXPECT.items():
    ev = Evaluator(wb)
    print(f"\n--- {sheet} ---")
    for ref, want in cells.items():
        got = ev.val(ref, sheet)
        if isinstance(want, str):
            ok = (got == want)
        else:
            ok = isinstance(got, (int, float)) and abs(got - want) <= max(0.011, abs(want) * 0.0002)
        if not ok:
            bad += 1
            print(f"  DIFF {ref}: 模型={got!r} 期望={want!r}")
print("\nRESULT:", "ALL MATCH" if bad == 0 else f"{bad} MISMATCH")



