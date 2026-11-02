# -*- coding: utf-8 -*-
"""第二单（2 块三菱梯级，空运 FedEx）盈亏核算与敏感性。"""
from decimal import Decimal as D

R = lambda x: x.quantize(D("0.01"))
BASE = dict(fx=D("6.7180"), goods=D("1300"), dom=D("80"),
            fedex=D("3688.50"), pack=D("0"), unit=D("128.50"), bal=D("76"))


def calc(**kw):
    p = dict(BASE)
    p.update(kw)
    rev = p["unit"] * 2 + D("558.75") + p["bal"]
    rmb = p["goods"] + p["dom"] + p["fedex"] + p["pack"]
    fee = rev * D("0.03")
    profit = rev - rmb / p["fx"] - fee
    return rev, rmb, profit, profit / rev * 100


rows = [
    ("基准  FX6.718 / 运费3688.50 / 采购1300", {}),
    ("人民币升到 6.65", dict(fx=D("6.65"))),
    ("人民币升到 6.60", dict(fx=D("6.60"))),
    ("人民币升到 6.50", dict(fx=D("6.50"))),
    ("运费 +2KG (+151)", dict(fedex=D("3688.50") + D("151"))),
    ("运费 +5KG (+377.5)", dict(fedex=D("3688.50") + D("377.5"))),
    ("采购涨到 1500", dict(goods=D("1500"))),
    ("加木箱/包装 150", dict(pack=D("150"))),
    ("最差组合 6.50 +5KG +150", dict(fx=D("6.50"), fedex=D("3688.50") + D("377.5"), pack=D("150"))),
]

print("情景".ljust(40), "收入".rjust(9), "成本RMB".rjust(10), "净利".rjust(9), "净利率".rjust(9))
for name, kw in rows:
    rev, rmb, profit, pct = calc(**kw)
    print(name.ljust(40), str(R(rev)).rjust(9), str(R(rmb)).rjust(10),
          str(R(profit)).rjust(9), (str(R(pct)) + "%").rjust(9))

print()
rev95 = D("95") * 2 + D("558.75") + D("76")
cost = D("5068.50") / D("6.7180")
fee95 = rev95 * D("0.03")
print("若踏板仍报 95 : 收入", R(rev95), "净利", R(rev95 - cost - fee95),
      "净利率", R((rev95 - cost - fee95) / rev95 * 100), "%")

print()
rev2 = D("128.50") * 2 + D("558.75")
fee2 = rev2 * D("0.03")
print("不含76 单看本单 : 收入", R(rev2), "净利", R(rev2 - cost - fee2),
      "净利率", R((rev2 - cost - fee2) / rev2 * 100), "%")
print("不含76 汇率平衡点 :", R(D("5068.50") / (rev2 - fee2)))

print()
rev = D("128.50") * 2 + D("558.75") + D("76")
print("含76 汇率平衡点 :", R(D("5068.50") / (rev * D("0.97"))))
room = (rev * D("0.97")) * D("6.7180") - D("5068.50")
print("含76 运费可涨 :", "RMB", R(room), "≈", R(room / D("75.5")), "KG")
room2 = (rev2 * D("0.97")) * D("6.7180") - D("5068.50")
print("不含76 运费可涨 :", "RMB", R(room2), "≈", R(room2 / D("75.5")), "KG")
