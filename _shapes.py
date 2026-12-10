# -*- coding: utf-8 -*-
"""统计各题库里输入题的「题干形状」（把数字换成 #），便于写独立复算规则。

用法：python _shapes.py [questions/questions_unitXX.json ...]
"""
import collections
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")


def shape(q):
    s = re.sub(r"\d+(?:\.\d+)?", "#", q)
    s = re.sub(r"[Ａ-Ｚａ-ｚ]+", "X", s)
    return s


for path in (sys.argv[1:] or ["questions/questions_unit01.json",
                               "questions/questions_unit02.json"]):
    with open(path, encoding="utf-8") as f:
        db = json.load(f)
    c = collections.Counter()
    sample = {}
    for b in db.get("books", []):
        for u in b.get("units", []):
            for it in u.get("items", []):
                if it.get("type") != "input":
                    continue
                sh = shape(it["q"])
                c[sh] += 1
                sample.setdefault(sh, (it["id"], it["q"], it["a"]))
    print(f"=== {path}  输入题形状 {len(c)} 种 ===")
    for sh, n in c.most_common():
        iid, q, a = sample[sh]
        print(f"  [{n:>3}] {sh}")
        print(f"        例 {iid} 答案={a}  {q}")
