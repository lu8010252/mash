# -*- coding: utf-8 -*-
"""题库小修（幂等，可重复运行）：
1) 解析里的连续句号「。。」→「。」（根因已在 _gen_common.py 修掉，这里兜底）；
2) 三处跨关重复题干：只改措辞或数字，考点、答案、选项不变。
"""
import json, os

ROOT = r"E:\ai work\四年级数学"
QDIR = os.path.join(ROOT, "questions")

STEM_FIX = {
    ("questions_unit02.json", "u2-20-07"):
        "下面关于周长和面积单位的说法，正确的是（ ）",
    ("questions_dn_unit05.json", "b5-17-02"):
        "下面各式中，能表示加法结合律的是（ ）",
    ("questions_dn_unit07.json", "b7-15-01"):
        "0.35 里面有 35 个（ ）。",
    ("questions_dn_unit07.json", "b7-1-11"):
        "0.7 里面有 70 个（ ）。",
}

SOL_FIX = {
    ("questions_dn_unit07.json", "b7-1-11"):
        "0.7＝70×0.01，所以 0.7 里面有 70 个 0.01",
}

changed = []
dots = 0
for fn in sorted(os.listdir(QDIR)):
    if not fn.endswith(".json"):
        continue
    path = os.path.join(QDIR, fn)
    data = json.load(open(path, encoding="utf-8"))
    dirty = False
    for b in data.get("books", []):
        for u in b.get("units", []):
            for it in u.get("items", []):
                for key in ("q", "sol"):
                    s = it.get(key) or ""
                    if "。。" in s:
                        it[key] = s.replace("。。", "。")
                        dots += 1
                        dirty = True
                newq = STEM_FIX.get((fn, it.get("id")))
                if newq and it.get("q") != newq:
                    changed.append(fn + " " + it.get("id") + " 题干")
                    it["q"] = newq
                    dirty = True
                newsol = SOL_FIX.get((fn, it.get("id")))
                if newsol and newsol not in (it.get("sol") or ""):
                    changed.append(fn + " " + it.get("id") + " 解析")
                    it["sol"] = (it.get("sol") or "").replace("0.35＝35×0.01，所以 0.35 里面有 35 个 0.01", newsol)
                    dirty = True
    if dirty:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

print("修掉连续句号 " + str(dots) + " 处")
for c in changed:
    print("  [改动] " + c)
