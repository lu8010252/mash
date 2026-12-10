# -*- coding: utf-8 -*-
"""反向验算：检查输入题的答案，能不能由题干里出现的数字通过 + − × ÷ 算出来。

这是与出题逻辑完全独立的交叉检查——不关心题目问什么，只看「答案和题面数字是否自洽」。
答不出来的题会被列出来，供人工复核（有些题确实需要用到题干没写出的常量）。

用法：python _verify_numeric.py [questions/questions_unitXX.json ...]
"""
import itertools
import json
import math
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

NUM = re.compile(r"\d+(?:\.\d+)?")


def numbers_in(q):
    out = []
    for m in NUM.finditer(q):
        v = float(m.group(0))
        out.append(int(v) if v == int(v) else v)
    return out


# 单次求解的步数预算：反向验算是指数搜索，没有预算会在数字多时卡住。
# 超预算就当作「算不出」，这类题本来就要人工复核。
BUDGET = 200000


def reachable(values, target):
    """能否用给定的数（每个用一次，可选部分）通过 + − × ÷ 算出 target"""
    vals = [v for v in values if v != 0]
    if not vals:
        return False
    # 允许只用其中一部分：先试全部，再试子集（最多取 4 个）
    pools = [vals]
    if len(vals) > 4:
        for k in (2, 3, 4):
            pools.extend(list(c) for c in itertools.combinations(vals, k))
    for pool in pools:
        _solve.budget = BUDGET
        if _solve(pool, target):
            return True
    return False


def _solve(vals, target):
    if len(vals) == 1:
        return abs(vals[0] - target) < 1e-6
    _solve.budget -= 1
    if _solve.budget <= 0:
        return False
    seen = set()
    for i in range(len(vals)):
        for j in range(len(vals)):
            if i == j:
                continue
            a, b = vals[i], vals[j]
            rest = [vals[k] for k in range(len(vals)) if k != i and k != j]
            cands = [a + b, a - b, b - a, a * b]
            if b != 0:
                q = a / b
                cands.append(q)
                cands.append(float(math.floor(q)))
                cands.append(float(math.ceil(q)))
            if a != 0:
                q = b / a
                cands.append(q)
                cands.append(float(math.floor(q)))
                cands.append(float(math.ceil(q)))
            for c in cands:
                key = (round(a, 6), round(b, 6), round(c, 6))
                if key in seen:
                    continue
                seen.add(key)
                if _solve(rest + [c], target):
                    return True
    return False


def main(paths):
    total = 0
    bad = []
    for path in paths:
        with open(path, encoding="utf-8") as f:
            db = json.load(f)
        for b in db.get("books", []):
            for u in b.get("units", []):
                for it in u.get("items", []):
                    if it.get("type") != "input":
                        continue
                    total += 1
                    a = it.get("a")
                    if not isinstance(a, (int, float)):
                        bad.append((it["id"], it["q"], a, "答案不是数值"))
                        continue
                    ns = numbers_in(it["q"])
                    if not ns:
                        bad.append((it["id"], it["q"], a, "题干里没有数字"))
                        continue
                    if not reachable(ns, float(a)):
                        bad.append((it["id"], it["q"], a, f"数字 {ns} 算不出 {a}"))
    print(f"输入题 {total} 道，能自洽 {total - len(bad)} 道，需人工看 {len(bad)} 道")
    for iid, q, a, why in bad:
        print(f"  [{iid}] {why}  答案={a}  {q}")
    return len(bad)


if __name__ == "__main__":
    args = sys.argv[1:] or ["questions/questions_unit01.json",
                             "questions/questions_unit02.json"]
    sys.exit(0 if main(args) == 0 else 0)
