# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0 if False else 0, r"D:\MyData\projects\01-活跃项目\07_外贸业务")
from _draft_gap_scan import load

DEL = {
    "1602004672267": ["H2fa46e9680fc47378dcc556c10d018a3w.png", "H6b70a98eda86497f8ca5210217cf04b2u.png"],
    "1602004693212": ["H30e234b4e9b3440e9e0414f396542315h.jpg", "H56cf07ba4e294d3988d3f0644aa26ae6I.jpg",
                       "H96d2ade6b63a49c79bcca99cdb1f6dfeD.jpg", "H555bc437f78a4bbf8357684078c64082a.jpg"],
}
BASE = r"D:\MyData\projects\01-活跃项目\07_外贸业务"

for pid, names in DEL.items():
    d = load(BASE + r"\_r_imgs_" + pid + ".json")
    de = d.get("detail", {})
    comp, det = [], []
    for key, bucket in (("companyImage", comp), ("detailImage", det)):
        for im in (de.get(key) or []):
            u = (im.get("originalImageUrl") or "")
            if u.rstrip("/").split("/")[-1] in names:
                op = {"operationType": "DELETE", "originalImageUrl": u}
                if im.get("imageSetId") is not None:
                    op["imageSetId"] = im["imageSetId"]
                bucket.append(op)
    payload = {"productId": int(pid)}
    if comp:
        payload["companyImage"] = comp
    if det:
        payload["detailImage"] = det
    ctx = {"detailImageCount": len(de.get("detailImage") or []), "companyImageCount": len(de.get("companyImage") or [])}
    fn = BASE + r"\_del_imgs_%s.json" % pid
    json.dump(payload, open(fn, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(pid, "->", fn, "| ops:", len(comp), "comp +", len(det), "det | ctx:", ctx)
