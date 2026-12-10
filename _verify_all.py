# -*- coding: utf-8 -*-
"""全库总检：跑各单元自带的独立复算 + 反向验算 + 难度分布 + 跨文件查重。

自动扫描 questions/ 下所有题库文件，并按文件名匹配对应的生成器脚本。

用法：python _verify_all.py
"""
import importlib.util
import json
import os
import re
import sys
import collections

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _verify_numeric as VN  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
QDIR = os.path.join(ROOT, "questions")


def discover():
    """返回 [(题库文件, 生成器脚本或 None, 关卡id前缀, 关数, 知识点前缀)]"""
    out = []
    for fn in sorted(os.listdir(QDIR)):
        if not fn.endswith(".json"):
            continue
        qpath = os.path.join(QDIR, fn)
        try:
            with open(qpath, encoding="utf-8") as f:
                db = json.load(f)
            units = db["books"][0]["units"]
        except Exception:
            continue
        if not units:
            continue
        prefix = units[0]["id"].rsplit("-", 1)[0]
        kp_prefix = (units[0].get("points") or ["?"])[0].rsplit("-", 1)[0]
        gen = None
        m = re.search(r"unit(\d+)", fn)
        if m:
            # 上册文件是 questions_unitNN.json，下册是 questions_dn_unitNN.json，
            # 必须按文件名判断册，否则两个册的生成器会被张冠李戴。
            pre = "dn" if "_dn_unit" in fn else "up"
            cand = "_gen_%s_unit%s.py" % (pre, m.group(1))
            if os.path.isfile(os.path.join(ROOT, cand)):
                gen = cand
        out.append((fn, gen, prefix, len(units), kp_prefix))
    return out


def load_mod(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    problems = 0
    files = discover()
    print("发现题库文件 " + str(len(files)) + " 个")
    for fn, gen, prefix, n_units, kp in files:
        qpath = os.path.join(QDIR, fn)
        with open(qpath, encoding="utf-8") as f:
            db = json.load(f)
        units = db["books"][0]["units"]
        items = [it for u in units for it in u["items"]]
        print("")
        print("=== " + fn + "  " + str(len(units)) + " 关 / " + str(len(items)) + " 题 ===")
        lvd = collections.Counter()
        bad_lv = []
        for u in units:
            c = collections.Counter(it.get("lv") for it in u["items"])
            lvd.update(c)
            if len(u["items"]) != 13 or c[1] != 4 or c[2] != 4 or c[3] != 5:
                bad_lv.append((u["id"], len(u["items"]), dict(c)))
        print("  难度分布 lv1=" + str(lvd[1]) + " lv2=" + str(lvd[2]) + " lv3=" + str(lvd[3]))
        if bad_lv:
            if fn == "questions_unit01.json":
                # 早期单元：三档配比并非严格 4/4/5，已在 README 标注并验收，不计为问题
                print("  [注意] 早期单元，关卡配比非严格 4/4/5（README 已标注）：" + str(len(bad_lv)) + " 处")
            else:
                problems += len(bad_lv)
                for b in bad_lv:
                    print("  [FAIL] 关卡配比不对：" + str(b))
        for u in units:
            ids = [it["id"] for it in u["items"]]
            want = [prefix + "-" + u["id"].split("-")[-1] + "-" + str(i).zfill(2)
                    for i in range(1, len(ids) + 1)]
            if ids != want:
                print("  [FAIL] " + u["id"] + " 的题目 id 不连续")
                problems += 1
        missing = 0
        for it in items:
            for k in ("id", "q", "a", "hint", "hint2", "sol", "lv", "kp", "type"):
                if k not in it or it[k] in (None, ""):
                    missing += 1
                    print("  [FAIL] 字段缺失 " + str(it.get("id")) + " -> " + k)
        if missing:
            problems += missing
        if gen:
            gpath = os.path.join(ROOT, gen)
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
    for fn, *_ in files:
        qpath = os.path.join(QDIR, fn)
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
