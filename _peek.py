# -*- coding: utf-8 -*-
"""按「题干形状」抽样审读选择题：同一形状只看一道代表题。

用法：python _peek.py questions/questions_unitXX.json
"""
import collections
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")


def shape(q):
    return re.sub(r"\d+(?:\.\d+)?", "#", q)


path = sys.argv[1]
only_choice = "--choice" in sys.argv
with open(path, encoding="utf-8") as f:
    db = json.load(f)
groups = collections.OrderedDict()
for b in db.get("books", []):
    for u in b.get("units", []):
        for it in u.get("items", []):
            if only_choice and it["type"] != "choice":
                continue
            if not only_choice and it["type"] != "input":
                continue
            sh = shape(it["q"])
            groups.setdefault(sh, []).append(it)
for sh, lst in groups.items():
    it = lst[0]
    print(f"[{len(lst):>2}] {sh}")
    print(f"    {it['id']}  {it['q']}")
    if it["type"] == "choice":
        print(f"    正确={it['opts'][it['a']]}")
        print(f"    其他={[o for i, o in enumerate(it['opts']) if i != it['a']]}")
    else:
        print(f"    答案={it['a']}  sol: {it['sol'][:90]}")
print(f"\n形状数 {len(groups)}")
