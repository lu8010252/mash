# -*- coding: utf-8 -*-
"""题库校验脚本：结构、题量、答案、字段齐全、hint 不泄题、独立重算算术题。"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
QF = os.path.join(ROOT, "questions", "questions_unit01.json")

errors = []
warns = []


def err(msg):
    errors.append(msg)


def warn(msg):
    warns.append(msg)


def main():
    with open(QF, encoding="utf-8") as f:
        raw = f.read()
    try:
        db = json.loads(raw)
    except Exception as e:
        print("JSON 解析失败：", e)
        sys.exit(1)
    print("[OK] JSON 合法")

    for key in ("meta", "books", "kp_names"):
        if key not in db:
            err(f"缺少顶层字段 {key}")
    units = db["books"][0]["units"]
    if len(units) != 15:
        err(f"关卡数应为 15，实际 {len(units)}")

    kp_expect = [f"A1-{i}" for i in range(1, 16)]
    seen_ids, seen_q, total, empty, missing_field, bad_type, dup = [], [], 0, 0, 0, 0, 0
    leak_num, leak_ans, sol_missing, arith_ok, arith_fail, arith_skip = 0, 0, 0, 0, 0, 0

    for idx, u in enumerate(units, 1):
        if u["id"] != f"u1-{idx}":
            err(f"关卡 id 应为 u1-{idx}，实际 {u['id']}")
        if u["points"] != [kp_expect[idx - 1]]:
            err(f"{u['id']} 知识点应为 {kp_expect[idx-1]}，实际 {u['points']}")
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
            else:
                a = it["a"]
                if isinstance(a, (int, float)) and str(a) not in str(it.get("sol", "")):
                    sol_missing += 1
                    err(f"{iid} sol 未包含答案 {a}")

            # 独立重算
            if t == "input":
                m = re.match(r"^(\d+) ÷ (\d+) = （ ）$", q)
                if m:
                    A, B = int(m.group(1)), int(m.group(2))
                    if a != A // B or A % B != 0:
                        arith_fail += 1
                        err(f"{iid} 算术复核失败：{q} 答案 {a}")
                    else:
                        arith_ok += 1
                elif re.match(r"^（ ）÷ (\d+) = (\d+)$", q):
                    B, C = int(re.match(r"^（ ）÷ (\d+) = (\d+)$", q).group(1)), int(re.match(r"^（ ）÷ (\d+) = (\d+)$", q).group(2))
                    if a != B * C:
                        arith_fail += 1
                        err(f"{iid} 算术复核失败：{q} 答案 {a}")
                    else:
                        arith_ok += 1
                elif re.match(r"^(\d+) ÷ (\d+) 的商是（ ）$", q):
                    mm = re.match(r"^(\d+) ÷ (\d+) 的商是（ ）$", q)
                    A, B = int(mm.group(1)), int(mm.group(2))
                    if a != A // B:
                        arith_fail += 1
                        err(f"{iid} 算术复核失败：{q} 答案 {a}")
                    else:
                        arith_ok += 1
                elif re.match(r"^(\d+) ÷ (\d+) 的余数是（ ）$", q):
                    mm = re.match(r"^(\d+) ÷ (\d+) 的余数是（ ）$", q)
                    A, B = int(mm.group(1)), int(mm.group(2))
                    if a != A % B or a >= B:
                        arith_fail += 1
                        err(f"{iid} 算术复核失败：{q} 答案 {a}")
                    else:
                        arith_ok += 1
                else:
                    arith_skip += 1

    if total < 120 or total > 210:
        err(f"总题数 {total} 不在 120-210 之间")
    if db["meta"].get("total_items") != total:
        err(f"meta.total_items={db['meta'].get('total_items')} 与实际 {total} 不符")

    print(f"[OK] 关卡 {len(units)} 个 / 总题数 {total}")
    print(f"[OK] 空答案 {empty} / 重复题 {dup} / 字段缺失 {missing_field} / 类型异常 {bad_type}")
    print(f"[OK] hint 泄题（题面数字 {leak_num} 处、正确选项 {leak_ans} 处）/ sol 缺答案 {sol_missing}")
    print(f"[OK] 独立重算算术题：通过 {arith_ok} 题，失败 {arith_fail} 题，应用题未自动复核 {arith_skip} 题")
    if warns:
        print("[注意]")
        for w in warns:
            print("  -", w)
    if errors:
        print(f"[FAIL] 共 {len(errors)} 个问题：")
        for e in errors[:60]:
            print("  -", e)
        sys.exit(1)
    print("[PASS] 全部校验通过")


if __name__ == "__main__":
    main()
