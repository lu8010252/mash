# -*- coding: utf-8 -*-
"""小数与数值答案的「干净度」检查。

前端比对输入题答案用的是 Number(raw) === a，
所以**答案**和**计算结果里新产生的小数**必须是小数点后不超过 3 位的干净数值，
不能出现 0.30000000000000004 这种浮点误差尾巴，否则孩子输入 0.3 会被判错。

例外：题干里原本就带着的小数（例如「0.7 和 0.7001 相比」里的 0.7001）属于题目数据，
不是计算结果，不算不干净 —— 只要它原样出现在题干/选项里就跳过。

用法：python _check_decimal.py [questions/questions_*.json ...]
"""
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

NUM = re.compile(r"\d+\.\d+")


def main():
    files = sys.argv[1:]
    if not files:
        base = os.path.dirname(os.path.abspath(__file__))
        qdir = os.path.join(base, "questions")
        files = [os.path.join(qdir, f) for f in sorted(os.listdir(qdir)) if f.endswith(".json")]
    total = 0
    for f in files:
        if not os.path.isfile(f):
            continue
        db = json.load(io.open(f, encoding="utf-8"))
        n = 0
        for b in db["books"]:
            for u in b.get("units", []):
                for it in u.get("items", []):
                    a = it.get("a")
                    if isinstance(a, float):
                        if a != round(a, 3):
                            n += 1
                            print("  [" + it["id"] + "] 答案是浮点尾巴：" + repr(a) + " | " + it["q"][:50])
                        if abs(a) > 1e15:
                            n += 1
                            print("  [" + it["id"] + "] 答案数值异常大：" + repr(a))
                    # 题面自带的小数（题干 + 选项）不算不干净
                    given = set(NUM.findall(str(it.get("q", ""))))
                    given.update(NUM.findall(str(it.get("opts", ""))))
                    for s in NUM.findall(str(it.get("sol", ""))):
                        if s in given:
                            continue
                        v = float(s)
                        if v != round(v, 3):
                            n += 1
                            print("  [" + it["id"] + "] 解析里的小数不干净：" + s + " | " + it["q"][:50])
                    if isinstance(a, (int, float)) and a < 0:
                        n += 1
                        print("  [" + it["id"] + "] 答案为负：" + str(a) + " | " + it["q"][:50])
        print(os.path.basename(f) + ": " + str(n) + " 处问题")
        total += n
    print("合计 " + str(total) + " 处")
    return total


if __name__ == "__main__":
    sys.exit(0 if main() == 0 else 1)
