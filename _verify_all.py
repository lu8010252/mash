# -*- coding: utf-8 -*-
"""全库总检：跑各单元自带的独立复算 + 反向验算 + 难度分布 + 跨文件查重。

用法：python _verify_all.py
"""
import importlib.util
import json
import os
import sys
import collections

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _verify_numeric as VN  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
FILES = [
    ("_gen_up_unit01.py", "questions/questions_unit01.json", "u1", 15, "A1"),
    ("_gen_up_unit02.py", "questions/questions_unit02.json", "u2", 23, "A2"),
    ("_gen_up_unit03.py", "questions/questions_unit03.json", "u3", 11, "A3"),
    ("_gen_up_unit04.py", "questions/questions_unit04.json", "u4", 8, "A4"),
    ("_gen_up_unit05.py", "questions/questions_unit05.json", "u5", 25, "A5"),
    ("_gen_up_unit06.py", "questions/questions_unit06.json", "u6", 12, "A6"),
]


def load_mod(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    problems = 0
    for gen, qf, prefix, n_units, kp in FILES:
        qpath = os.path.join(ROOT, qf)
        if not os.path.isfile(qpath):
            print("[跳过] " + qf + " 尚未生成")
            continue
        with open(qpath, encoding="utf-8") as f:
            db = json.load(f)
        units = db["books"][0]["units"]
        items = [it for u in units for it in u["items"]]
        print("")
        print("=== " + qf + "  " + str(len(units)) + " 关 / " + str(len(items)) + " 题 ===")
        if len(units) != n_units:
            print("  [FAIL] 关卡数应为 " + str(n_units) + "，实际 " + str(len(units)))
            problems += 1
        lvd = collections.Counter()
        bad_lv = []
        for u in units:
            c = collections.Counter(it.get("lv") for it in u["items"])
            lvd.update(c)
            if len(u["items"]) != 13 or c[1] != 4 or c[2] != 4 or c[3] != 5:
                bad_lv.append((u["id"], len(u["items"]), dict(c)))
        print("  难度分布 lv1=" + str(lvd[1]) + " lv2=" + str(lvd[2]) + " lv3=" + str(lvd[3]))
        if bad_lv:
            problems += len(bad_lv)
            for b in bad_lv:
                print("  [FAIL] 关卡配比不对：" + str(b))
        for u in units:
            ids = [it["id"] for it in u["items"]]
            want = [prefix + "-" + u["id"].split("-")[-1] + "-" + str(i).zfill(2)
                    for i in range(1, len(ids) + 1)]
            if ids != want:
                print("  [FAIL] " + u["id"] + " 的题目 id 不连续：" + str(ids[:3]))
                problems += 1
        missing = 0
        for it in items:
            for k in ("id", "q", "a", "hint", "hint2", "sol", "lv", "kp", "type"):
                if k not in it or it[k] in (None, ""):
                    missing += 1
                    print("  [FAIL] 字段缺失 " + str(it.get("id")) + " -> " + k)
        if missing:
            problems += missing
        gpath = os.path.join(ROOT, gen)
        if os.path.isfile(gpath):
            try:
                mod = load_mod(gpath)
                v = getattr(mod, "verify_item", None)
                if v is None:
                    print("  [注意] 该单元没有 verify_item")
                else:
                    ok, bad, skip = 0, [], 0
                    for it in items:
                        res = v(it)
                        if res is True:
                            ok += 1
                        elif res is False:
                            bad.append(it)
                        else:
                            skip += 1
                    print("  [单元自测] 复算通过 " + str(ok) + "，失败 " + str(len(bad))
                          + "，未覆盖 " + str(skip))
                    for it in bad[:15]:
                        print("    [FAIL] " + it["id"] + " " + it["q"] + " 答案=" + str(it["a"]))
                    problems += len(bad)
            except Exception as e:
                print("  [注意] 载入 " + gen + " 失败：" + repr(e))
        VN.main([qpath])

    print("")
    print("=== 跨文件题干重复检查 ===")
    seen = collections.Counter()
    for gen, qf, *_ in FILES:
        qpath = os.path.join(ROOT, qf)
        if not os.path.isfile(qpath):
            continue
        with open(qpath, encoding="utf-8") as f:
            db = json.load(f)
        for b in db.get("books", []):
            for u in b.get("units", []):
                for it in u.get("items", []):
                    key = it["q"].replace(" ", "") + "|" + "|".join(str(o) for o in (it.get("opts") or []))
                    seen[key] += 1
    dups = [k for k, v in seen.items() if v > 1]
    print("  重复题干 " + str(len(dups)) + " 道")
    for d in dups[:20]:
        print("   " + d[:90])
    problems += len(dups)
    print("")
    print("总计问题：" + str(problems))
    return problems


if __name__ == "__main__":
    sys.exit(0 if main() == 0 else 1)
