# 临时探针：新一批导出的时间线 + 尾部内容（用完即删）
import json, os

D = r"d:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材\AI导出\Google AI studio导出\202609161453"

def txt(c):
    if not isinstance(c, dict):
        return str(c)
    parts = c.get("parts")
    joined = "".join(p.get("text", "") for p in parts if isinstance(p, dict)) if isinstance(parts, list) else ""
    direct = c.get("text") if isinstance(c.get("text"), str) else ""
    return direct if len(direct) >= len(joined) else joined

files = [f for f in sorted(os.listdir(D)) if os.path.isfile(os.path.join(D, f))]
out = os.path.join(os.environ["TEMP"], "ai_new.txt")
with open(out, "w", encoding="utf-8") as fh:
    for f in files:
        with open(os.path.join(D, f), "r", encoding="utf-8", errors="replace") as fp:
            d = json.load(fp)
        ch = d.get("chunkedPrompt", {}).get("chunks", [])
        si = (d.get("systemInstruction") or {}).get("text", "")
        times = [c.get("createTime") for c in ch if isinstance(c, dict) and c.get("createTime")]
        fh.write("=" * 100 + "\n")
        fh.write(f"FILE: {f}\n  chunks={len(ch)}  time: {times[0] if times else '-'} -> {times[-1] if times else '-'}\n")
        fh.write(f"  systemInstruction={'有(' + str(len(si)) + '字)' if si else '无'}\n")
        users = [(i, c) for i, c in enumerate(ch) if isinstance(c, dict) and (c.get("role") or "").lower() == "user"]
        if users:
            i, c = users[0]
            fh.write(f"\n  [首 user #{i}] {c.get('createTime','')[:19]}\n  {txt(c)[:500]}\n")
        fh.write(f"\n  --- 全部 user 消息 ---\n")
        for i, c in users:
            t = txt(c).strip().replace("\n", " ")
            fh.write(f"  [{i:04d}] {c.get('createTime','')[:19]} ({len(t)}字) {t[:200]}\n")
        models = [(i, c) for i, c in enumerate(ch) if isinstance(c, dict) and (c.get("role") or "").lower().startswith("model") and not c.get("isThought")]
        if models:
            i, c = models[-1]
            t = txt(c)
            fh.write(f"\n  --- 最后 1 条 model #{i} ({len(t)}字) 全文/尾部 ---\n{t[:4000]}\n")
print(out, os.path.getsize(out))
