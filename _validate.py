# -*- coding: utf-8 -*-
"""题库校验脚本：结构、题量、字段齐全、hint 不泄题、答案独立重算。

用法：
    python _validate.py                       # 校验第 1 单元（默认）
    python _validate.py questions/questions_unit02.json u2 23 A2
"""
import json
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))

errors = []
warns = []
skipped = []


def err(msg):
    errors.append(msg)


def warn(msg):
    warns.append(msg)


# ---------------------------------------------------------------- 长度/面积单位换算系数
LEN = {"厘米": 1, "分米": 10, "米": 100, "千米": 100000}
AREA = {"平方厘米": 1, "平方分米": 100, "平方米": 10000, "平方千米": 100000000}


def _pairs(q):
    """抽出题干里的「长 a 单位、宽 b 单位」"""
    out = []
    for m in re.finditer(r"长\s*(\d+)\s*(厘米|分米|米)、宽\s*(\d+)\s*(厘米|分米|米)", q):
        out.append((int(m.group(1)), m.group(2), int(m.group(3)), m.group(4)))
    return out


def recheck(it):
    """独立重算：返回 True=通过 / False=不通过 / None=无法自动复核"""
    q = it.get("q", "")
    a = it.get("a")
    if it.get("type") != "input":
        return None

    # ---- 第 1 单元：除法
    m = re.match(r"^(\d+) ÷ (\d+) = （ ）$", q)
    if m:
        A, B = int(m.group(1)), int(m.group(2))
        return a == A // B and A % B == 0
    m = re.match(r"^（ ）÷ (\d+) = (\d+)$", q)
    if m:
        B, C = int(m.group(1)), int(m.group(2))
        return a == B * C
    m = re.match(r"^(\d+) ÷ (\d+) 的商是（ ）$", q)
    if m:
        A, B = int(m.group(1)), int(m.group(2))
        return a == A // B
    m = re.match(r"^(\d+) ÷ (\d+) 的余数是（ ）$", q)
    if m:
        A, B = int(m.group(1)), int(m.group(2))
        return a == A % B and a < B

    # ---- 面积单位换算
    m = re.match(r"^(\d+) 平方米 = （ ）平方厘米$", q)
    if m:
        return a == int(m.group(1)) * 10000
    m = re.match(r"^(\d+) 平方米 = （ ）平方分米$", q)
    if m:
        return a == int(m.group(1)) * 100
    m = re.match(r"^(\d+) 平方分米 = （ ）平方厘米$", q)
    if m:
        return a == int(m.group(1)) * 100
    m = re.match(r"^(\d+) 平方分米 = （ ）平方米$", q)
    if m:
        return a == int(m.group(1)) // 100
    m = re.match(r"^(\d+) 平方厘米 = （ ）平方分米$", q)
    if m:
        return a == int(m.group(1)) // 100

    ps = _pairs(q)

    # ---- 拼小正方形
    m = re.search(r"用 (\d+) 个边长 (\d+) 厘米的小正方形", q)
    if m:
        n, side = int(m.group(1)), int(m.group(2))
        k = int(math.isqrt(n))
        if "拼成一条长条" in q and "周长相差" not in q:
            return a == 2 * (n * side + side)
        if "周长相差" in q:
            return a == 2 * (n * side + side) - 4 * k * side
        if "面积是（ ）平方厘米" in q:
            return a == n * side * side
        if "大正方形的周长是（ ）厘米" in q:
            return a == 4 * k * side
        if "图形的周长是（ ）厘米" in q:
            return a == 4 * k * side
        return None

    # ---- 缺口 / 剪角
    m = re.search(r"长 (\d+) 厘米、宽 (\d+) 厘米.*?深 (\d+) 厘米的缺口", q)
    if m:
        a1, b1, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return a == 2 * (a1 + b1) + 2 * d
    m = re.search(r"长 (\d+) 厘米、宽 (\d+) 厘米.*?长 (\d+) 厘米、宽 (\d+) 厘米的小长方形", q)
    if m:
        a1, b1 = int(m.group(1)), int(m.group(2))
        return a == 2 * (a1 + b1)

    # ---- 小路 / 洒水带
    m = re.search(r"长 (\d+) 米、宽 (\d+) 米.*?小路的宽是 (\d+) 米.*?花坛的面积是（ ）平方米", q)
    if m:
        a1, b1, t = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return a == (a1 - 2 * t) * (b1 - 2 * t)
    m = re.search(r"长 (\d+) 米、宽 (\d+) 米.*?洒水带宽是 (\d+) 米", q)
    if m:
        a1, b1, w = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return a == (a1 + 2 * w) * (b1 + 2 * w) - a1 * b1

    # ---- 地砖 / 每平方米用量
    m = re.search(r"长 (\d+) 米、宽 (\d+) 米.*?每块 (\d+) 平方米的地砖", q)
    if m:
        a1, b1, c = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return a == a1 * b1 // c
    m = re.search(r"长 (\d+) 米、宽 (\d+) 米.*?每平方米(浇|需要草皮|收白菜) (\d+) 千克", q)
    if m:
        a1, b1, w = int(m.group(1)), int(m.group(2)), int(m.group(4))
        return a == a1 * b1 * w

    # ---- 逆向
    m = re.match(r"^一个长方形的周长是 (\d+) 厘米，宽是 (\d+) 厘米，长是（ ）厘米$", q)
    if m:
        return a == int(m.group(1)) // 2 - int(m.group(2))
    m = re.match(r"^一个长方形的面积是 (\d+) 平方厘米，长是 (\d+) 厘米，宽是（ ）厘米$", q)
    if m:
        return a == int(m.group(1)) // int(m.group(2))
    m = re.match(r"^一个正方形的周长是 (\d+) 厘米，边长是（ ）厘米$", q)
    if m:
        return a == int(m.group(1)) // 4
    m = re.match(r"^一个正方形的面积是 (\d+) 平方厘米，边长是（ ）厘米$", q)
    if m:
        s = int(m.group(1))
        return a * a == s

    # ---- 放大
    m = re.search(r"边长是 (\d+) 厘米.*?扩大到原来的 (\d+) 倍.*?面积是（ ）平方厘米", q)
    if m:
        return a == (int(m.group(1)) * int(m.group(2))) ** 2

    # ---- 围栏 / 绳子
    m = re.match(r"^用一根长 (\d+) 厘米的绳子绕一个图形一周.*?周长是（ ）厘米$", q)
    if m:
        return a == int(m.group(1))
    m = re.match(r"^绕一个图形一周用了 (\d+) 厘米长的绳子.*?周长是（ ）厘米$", q)
    if m:
        return a == int(m.group(1))
    m = re.match(r"^用一根细线沿着一个图形的边绕一圈.*?细线长 (\d+) 厘米.*?周长是（ ）厘米$", q)
    if m:
        return a == int(m.group(1))

    # ---- 两条展开线段
    m = re.search(r"第一条长 (\d+) 厘米，第二条长 (\d+) 厘米，两条线段相差（ ）厘米", q)
    if m:
        return a == abs(int(m.group(1)) - int(m.group(2)))
    m = re.search(r"线段长 (\d+) 厘米，其中一条边长 (\d+) 厘米.*?那条边长 (\d+) 厘米，"
                  r"另外两条边长（ ）厘米", q)
    if m:
        return a == (int(m.group(1)) - int(m.group(2)) - int(m.group(3))) // 2

    # ---- 两个长方形比较
    if len(ps) == 2:
        (a1, u1, b1, v1), (a2, u2, b2, v2) = ps
        p1, p2 = 2 * (a1 + b1), 2 * (a2 + b2)
        s1, s2 = a1 * b1, a2 * b2
        if "周长相差" in q:
            return a == abs(p1 - p2)
        if "面积相差" in q:
            return a == abs(s1 - s2)
        return None

    # ---- 单个长方形
    if len(ps) == 1:
        a1, u, b1, v = ps[0]
        f = LEN[u]
        if "周长是（ ）" in q or "需要（ ）厘米长的绳子" in q or "需要栅栏（ ）米" in q \
                or "需要花边（ ）米" in q or "绕操场跑一圈是（ ）米" in q:
            m2 = re.search(r"（ ）(厘米|分米|米)", q)
            if m2:
                return a == 2 * (a1 + b1) * (f // LEN[m2.group(1)])
        if "面积是（ ）平方" in q:
            m2 = re.search(r"（ ）平方(厘米|分米|米)", q)
            if m2:
                return a * AREA["平方" + m2.group(1)] == a1 * b1 * f * f
        if "个小正方形" in q:
            return a == a1 * b1 * f * f
        if "面积大约是（ ）平方米" in q:
            return a == a1 * b1
        if "需要（ ）块地砖" in q:
            return None
        return None

    # ---- 正方形
    m = re.search(r"边长是 (\d+) 厘米", q)
    if m:
        s = int(m.group(1))
        if "周长是（ ）厘米" in q:
            return a == 4 * s
        if "面积是（ ）平方厘米" in q:
            return a == s * s
        if "面积是（ ）平方分米" in q:
            return a * 100 == s * s
        if "周长是（ ）分米" in q:
            return a == 4 * s * 10
    m = re.search(r"边长是 (\d+) 分米", q)
    if m:
        s = int(m.group(1))
        if "面积是（ ）平方分米" in q:
            return a == s * s
        if "面积是（ ）平方厘米" in q:
            return a * 100 == s * s
    m = re.search(r"边长是 (\d+) 米", q)
    if m:
        s = int(m.group(1))
        if "面积是（ ）平方米" in q:
            return a == s * s
    m = re.search(r"边长 (\d+) 米", q)
    if m:
        s = int(m.group(1))
        if "面积大约是（ ）平方米" in q:
            return a == s * s
    return None


def main():
    qf = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "questions", "questions_unit01.json")
    prefix = sys.argv[2] if len(sys.argv) > 2 else "u1"
    n_expect = int(sys.argv[3]) if len(sys.argv) > 3 else 15
    kp_prefix = sys.argv[4] if len(sys.argv) > 4 else "A1"

    with open(qf, encoding="utf-8") as f:
        raw = f.read()
    try:
        db = json.loads(raw)
    except Exception as e:
        print("JSON 解析失败：", e)
        sys.exit(1)
    print("[OK] JSON 合法：", os.path.basename(qf))

    for key in ("meta", "books", "kp_names"):
        if key not in db:
            err(f"缺少顶层字段 {key}")
    units = db["books"][0]["units"]
    if len(units) != n_expect:
        err(f"关卡数应为 {n_expect}，实际 {len(units)}")

    seen_ids, seen_q, total, empty, missing_field, bad_type, dup = [], [], 0, 0, 0, 0, 0
    leak_num, leak_ans, sol_missing, arith_ok, arith_fail, arith_skip = 0, 0, 0, 0, 0, 0

    for idx, u in enumerate(units, 1):
        if u["id"] != f"{prefix}-{idx}":
            err(f"关卡 id 应为 {prefix}-{idx}，实际 {u['id']}")
        kp_expect = f"{kp_prefix}-{idx}"
        if u["points"] != [kp_expect]:
            err(f"{u['id']} 知识点应为 {kp_expect}，实际 {u['points']}")
        if not re.match(r"^P\d+$", u["pages"]):
            err(f"{u['id']} pages 格式异常：{u['pages']}")
        items = u["items"]
        if not (8 <= len(items) <= 14):
            err(f"{u['id']} 题量 {len(items)} 不在 8-14 之间")
        total += len(items)

        for it in items:
            iid = it.get("id", "?")
            for fld in ("hint", "hint2", "sol"):
                if not str(it.get(fld, "")).strip():
                    err(f"{iid} 缺少 {fld}")
                    missing_field += 1
            if it.get("a") is None or (isinstance(it.get("a"), str) and not it.get("a").strip()):
                empty += 1
                err(f"{iid} 答案为空")
            t = it.get("type")
            if t not in ("input", "choice"):
                bad_type += 1
                err(f"{iid} type 异常：{t}")
            q = it.get("q", "")
            norm = re.sub(r"\s+", "", q) + "|" + "|".join(
                str(o) for o in (it.get("opts") or []))
            if norm in seen_q:
                dup += 1
                err(f"{iid} 题干重复：{q}")
            seen_q.append(norm)

            # hint 泄题检查
            h1, h2 = str(it.get("hint", "")), str(it.get("hint2", ""))
            qnums = set(re.findall(r"\d+", q))
            for o in it.get("opts", []) or []:
                qnums |= set(re.findall(r"\d+", str(o)))
            for h in (h1, h2):
                for n in qnums:
                    if re.search(r"(?<!\d)" + re.escape(n) + r"(?!\d)", h):
                        leak_num += 1
                        err(f"{iid} hint 含题面数字 {n}：{h}")
            if t == "choice":
                a = it["a"]
                opts = it.get("opts") or []
                if not isinstance(a, int) or not (0 <= a < len(opts)):
                    bad_type += 1
                    err(f"{iid} choice 答案下标非法：{a}")
                else:
                    right = str(opts[a])
                    for h in (h1, h2):
                        if right and right in h:
                            leak_ans += 1
                            err(f"{iid} hint 含正确选项：{h}")
                    if right not in str(it.get("sol", "")):
                        sol_missing += 1
                        err(f"{iid} sol 未包含正确选项")
                    if len(set(map(str, opts))) != len(opts):
                        err(f"{iid} 选项有重复")
            else:
                a = it["a"]
                if not isinstance(a, (int, float)):
                    err(f"{iid} input 答案不是数值：{a!r}")
                elif str(a) not in str(it.get("sol", "")):
                    sol_missing += 1
                    err(f"{iid} sol 未包含答案 {a}")

            # 独立重算
            ok = recheck(it)
            if ok is True:
                arith_ok += 1
            elif ok is False:
                arith_fail += 1
                err(f"{iid} 算术复核失败：{q} 答案 {it.get('a')}")
            else:
                arith_skip += 1
                skipped.append(f"{iid} {q}")

    if db["meta"].get("total_items") != total:
        err(f"meta.total_items={db['meta'].get('total_items')} 与实际 {total} 不符")

    # 跨文件重复
    qdir = os.path.join(ROOT, "questions")
    others = []
    for f in sorted(os.listdir(qdir)):
        if not f.endswith(".json") or os.path.join(qdir, f) == os.path.abspath(qf):
            continue
        try:
            with open(os.path.join(qdir, f), encoding="utf-8") as fh:
                d = json.load(fh)
        except Exception:
            continue
        for b in d.get("books", []):
            for u in b.get("units", []):
                for it in u.get("items", []):
                    others.append(re.sub(r"\s+", "", it.get("q", "")) + "|" + "|".join(
                        str(o) for o in (it.get("opts") or [])))
    cross = len(set(seen_q) & set(others))
    if cross:
        err(f"与其它题库文件重复的题目 {cross} 道")

    print(f"[OK] 关卡 {len(units)} 个 / 总题数 {total}")
    print(f"[OK] 空答案 {empty} / 重复题 {dup} / 字段缺失 {missing_field} / 类型异常 {bad_type}")
    print(f"[OK] hint 泄题（题面数字 {leak_num} 处、正确选项 {leak_ans} 处）/ sol 缺答案 {sol_missing}")
    print(f"[OK] 独立重算：通过 {arith_ok} 题，失败 {arith_fail} 题，未自动复核 {arith_skip} 题")
    print(f"[OK] 跨文件重复 {cross} 道")
    if warns:
        print("[注意]")
        for w in warns:
            print("  -", w)
    if skipped:
        print(f"[待人工复核] {len(skipped)} 题（已打印到 _verify_skipped.txt）")
        with open(os.path.join(ROOT, "_verify_skipped.txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(skipped))
    if errors:
        print(f"[FAIL] 共 {len(errors)} 个问题：")
        for e in errors[:80]:
            print("  -", e)
        sys.exit(1)
    print("[PASS] 全部校验通过")


if __name__ == "__main__":
    main()
