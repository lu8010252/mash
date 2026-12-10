# -*- coding: utf-8 -*-
"""上册「拔高档」重做公共框架。

每个单元一个脚本 _gen_up_hardNN.py，调用 rewrite_hard() 把该单元每一关的 5 道拔高题换掉。

纪律：
- 拔高题必须真难：满足「难度特征」至少两条（两步以上推理 / 错因分析 / 方案比较择优 /
  逆向求条件 / 变式对照 / 说理判断 / 估算与精确值对照）。
- 只用本单元已有题目体现的知识点，不超纲。
- 答案一律由 Python 计算后写入，不手写答案、不写表达式。
- hint / hint2 一律不含阿拉伯数字（会泄题）。
- 同一关 5 道题不能是同一个模板；同一单元内不同关尽量不要重复同一个模板。
- 替换时保留原来的 id 与 kp，lv 固定为 3；基础(lv=1) 与中等(lv=2) 一题不动。
"""
import json
import os
import random
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
QDIR = os.path.join(ROOT, "questions")
CN = ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十"]


def mk(t, q, a, hint, hint2, sol, opts=None):
    d = {"type": t, "q": q, "a": a, "hint": hint, "hint2": hint2, "sol": sol}
    if opts is not None:
        d["opts"] = opts
    d["lv"] = 3
    if re.search(r"\d", hint) or re.search(r"\d", hint2):
        raise SystemExit("提示语含数字会泄题：" + q)
    return d


def mk_choice(q, correct, distractors, hint, hint2, sol, rng=None):
    opts = []
    for x in distractors:
        if x != correct and x not in opts:
            opts.append(x)
    if correct not in opts:
        opts.append(correct)
    if rng is not None:
        rng.shuffle(opts)
    idx = opts.index(correct)
    # 解析末尾若已有句号就去掉，避免出现「。。正确选项是」
    full = sol.rstrip("。") + "。正确选项是“" + correct + "”，选第" + CN[idx] + "项。"
    return mk("choice", q, idx, hint, hint2, full, opts)


def _norm(s):
    return re.sub(r"\s+", "", s or "")


def hard_selfcheck(data, unit_file, all_bank_qs=None):
    """结构自检：4/4/5、提示无数字、解析带答案、题干不重复。"""
    bad = []
    bank = set()
    if all_bank_qs:
        bank = set(all_bank_qs)
    for b in data.get("books", []):
        for u in b.get("units", []):
            cnt = {}
            seen = set()
            for it in u.get("items", []):
                cnt[it.get("lv")] = cnt.get(it.get("lv"), 0) + 1
                q = _norm(it.get("q"))
                if q in seen:
                    bad.append(u["id"] + " 同关题干重复：" + it.get("q", "")[:40])
                seen.add(q)
                if q in bank:
                    bad.append(u["id"] + " 与全库其它题重复：" + it.get("q", "")[:40])
                if re.search(r"\d", it.get("hint", "") + it.get("hint2", "")):
                    bad.append(u["id"] + " 提示含数字：" + it.get("q", "")[:40])
                if not str(it.get("sol", "")).strip():
                    bad.append(u["id"] + " 缺解析")
                if it.get("type") == "choice":
                    if not isinstance(it.get("a"), int) or not (0 <= it["a"] < len(it.get("opts") or [])):
                        bad.append(u["id"] + " 选择题答案下标异常")
            if cnt.get(1) != 4 or cnt.get(2) != 4 or cnt.get(3) != 5:
                bad.append(u["id"] + " 难度构成不是 4/4/5：" + str(cnt))
    print("[" + unit_file + "] 自检问题数：" + str(len(bad)))
    for x in bad[:30]:
        print("   ", x)
    return bad


def bank_questions(exclude_file=None):
    """全库题干集合（去空白后），供查重。"""
    out = set()
    for fn in sorted(os.listdir(QDIR)):
        if not fn.endswith(".json"):
            continue
        if exclude_file and fn == exclude_file:
            continue
        try:
            d = json.load(open(os.path.join(QDIR, fn), encoding="utf-8"))
        except Exception:
            continue
        for b in d.get("books", []):
            for u in b.get("units", []):
                for it in u.get("items", []):
                    out.add(_norm(it.get("q")))
    return out


def rewrite_hard(unit_file, builder, seed=20261210):
    """把某单元每关的 5 道拔高题按 builder() 重写，原地写回 JSON。"""
    path = os.path.join(QDIR, unit_file)
    data = json.load(open(path, encoding="utf-8"))
    rng = random.Random(seed)
    other = bank_questions(exclude_file=unit_file)
    for b in data.get("books", []):
        for u in b.get("units", []):
            pos = [i for i, it in enumerate(u["items"]) if it.get("lv") == 3]
            if len(pos) != 5:
                raise SystemExit("关卡 " + u["id"] + " 拔高题不是 5 道")
            new = builder(u, rng)
            if not new or len(new) != 5:
                raise SystemExit("关卡 " + u["id"] + " builder 必须返回 5 道题")
            for p, it in zip(pos, new):
                old = u["items"][p]
                it["lv"] = 3
                it["id"] = old["id"]
                it["kp"] = old.get("kp", "")
                u["items"][p] = it
    bad = hard_selfcheck(data, unit_file, other)
    if bad:
        raise SystemExit("自检没过，未写盘")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    n = sum(len(u["items"]) for b in data.get("books", []) for u in b.get("units", []))
    print("已重写 " + path + "，题数 " + str(n))
