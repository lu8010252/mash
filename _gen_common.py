# -*- coding: utf-8 -*-
"""第 3~6 单元题库生成器的公共框架。

各单元文件只写「每关出哪些题」，框架部分（出题函数、难度配平、去重、写盘）都在这里。

纪律：
- 每题答案一律由 Python 计算后写入 JSON 数值，不手写答案、不写表达式。
- 每题必须带 hint / hint2 / sol；提示语里不允许出现任何阿拉伯数字（会泄题）。
- 难度：每关固定 4 基础(lv=1) + 4 中等(lv=2) + 5 拔高(lv=3)。
"""
import json
import math
import os
import random
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
MAP_FILE = os.path.join(ROOT, "知识点地图.md")
OUT_DIR = os.path.join(ROOT, "questions")

PER_UNIT = 13
TARGET_LV = {1: 4, 2: 4, 3: 5}
CN = ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十"]
rng = random.Random(0)


# ---------------------------------------------------------------- 基础工具
def _mark(d):
    f = sys._getframe(2)
    d["_src"] = (f.f_code.co_name, f.f_lineno)
    return d


def mk(t, q, a, hint, hint2, sol, opts=None, lv=None):
    d = {"type": t, "q": q, "a": a, "hint": hint, "hint2": hint2, "sol": sol}
    if opts is not None:
        d["opts"] = opts
    if lv is not None:
        d["lv"] = lv
    if re.search(r"\d", hint) or re.search(r"\d", hint2):
        raise SystemExit("提示语含数字会泄题：" + q)
    return _mark(d)


def mk_choice(q, correct, distractors, hint, hint2, sol, lv=None):
    opts = []
    for d in distractors:
        if d != correct and d not in opts:
            opts.append(d)
    opts.append(correct)
    rng.shuffle(opts)
    idx = opts.index(correct)
    full = sol.rstrip("。") + "。正确选项是“" + correct + "”，选第" + CN[idx] + "项。"
    d = mk("choice", q, idx, hint, hint2, full, opts, lv=lv)
    f = sys._getframe(1)
    d["_src"] = (f.f_code.co_name, f.f_lineno)
    return d


def parse_map(prefix, n):
    """从知识点地图读取 prefix-1 … prefix-n"""
    with open(MAP_FILE, encoding="utf-8") as f:
        text = f.read()
    rows = {}
    pat = re.compile(
        r"^\|\s*(" + re.escape(prefix) + r"-\d+)\s*\|\s*([^|]+?)\s*\|\s*(P\d+)\s*\|\s*([^|]*?)\s*\|\s*$", re.M)
    for m in pat.finditer(text):
        rows[m.group(1)] = {"kp": m.group(1), "name": m.group(2),
                            "page": int(m.group(3)[1:]), "core": m.group(4)}
    missing = [f"{prefix}-{i}" for i in range(1, n + 1) if f"{prefix}-{i}" not in rows]
    if missing:
        raise SystemExit("知识点地图缺少：" + ",".join(missing))
    return rows


def assign_levels(items):
    """显式 lv 优先；否则 g_* 产出记 lv=3，其余按调用行号分组（第一组 lv=1，其余 lv=2）。"""
    groups = {}
    for it in items:
        name, line = it.pop("_src")
        if "lv" in it:
            continue
        groups.setdefault(name, []).append((line, it))
    for name, lst in groups.items():
        if name.startswith("g_"):
            for _, it in lst:
                it["lv"] = 3
        else:
            lst.sort(key=lambda x: x[0])
            first = lst[0][0]
            for line, it in lst:
                it["lv"] = 1 if line == first else 2
    return items


def item_key(it):
    return re.sub(r"\s+", "", it.get("q", "")) + "|" + "|".join(
        str(o) for o in (it.get("opts") or []))


def build(kp_prefix, n_units, chapter, chapter_pages, out_file, gens, seed, title,
          fillers=None, verifier=None, book_id="up", book_name="四年级上册",
          id_prefix=None):
    """按关卡生成题库并写盘。

    fillers：{lv: [可调用对象]}，用来把每关补齐到 4/4/5；每个都应返回一道题。
    verifier：可选的独立复算函数 verify_item(it) -> True/False/None，
              由各单元文件自己实现（只从题干重新解析，不复用出题时的变量）。
    book_id / book_name：写进 books[0]，上册 "up"、下册 "dn"。
    id_prefix：关卡 id 前缀，默认 "u" + 知识点前缀末位（小写）；下册用 "b1"…"b8"。
    """
    uid = id_prefix or ("u" + kp_prefix[-1].lower())
    rng.seed(seed)
    kps = parse_map(kp_prefix, n_units)
    units = []
    seen = set()
    for i in range(1, n_units + 1):
        kp = f"{kp_prefix}-{i}"
        info = kps[kp]
        items = []
        for it in gens[kp]():
            if it is None:
                continue
            k = item_key(it)
            if k in seen:
                continue
            seen.add(k)
            items.append(it)

        # 难度配平：多的退，少的补
        for lv in (1, 2, 3):
            have = [it for it in items if it.get("lv") == lv]
            if len(have) > TARGET_LV[lv]:
                for it in have[TARGET_LV[lv]:]:
                    seen.discard(item_key(it))
                drop = set(id(x) for x in have[TARGET_LV[lv]:])
                items = [it for it in items if id(it) not in drop]
        guard = 0
        while guard < 400:
            need = None
            for lv in (1, 2, 3):
                have = sum(1 for it in items if it.get("lv") == lv)
                if have < TARGET_LV[lv]:
                    need = lv
                    break
            if need is None:
                break
            guard += 1
            pool = (fillers or {}).get(need) or []
            if not pool:
                break
            it = pool[guard % len(pool)]()
            if it is None:
                continue
            k = item_key(it)
            if k in seen:
                continue
            seen.add(k)
            items.append(it)

        items.sort(key=lambda it: it.get("lv", 2))
        items = items[:PER_UNIT]
        assign_levels(items)
        for n, it in enumerate(items, 1):
            it["id"] = f"{uid}-{i}-{n:02d}"
            it["kp"] = kp
        units.append({
            "id": f"{uid}-{i}",
            "name": info["name"],
            "chapter": chapter,
            "chapter_pages": chapter_pages,
            "pages": f"P{info['page']}",
            "points": [kp],
            "kp_names": [info["name"]],
            "items": items,
        })

    total = sum(len(u["items"]) for u in units)
    payload = {
        "meta": {
            "title": title,
            "textbook": "苏教版 义务教育教科书 数学 四年级%s（2022 年版课程标准修订）"
                    % ("上册" if book_id == "up" else "下册"),
            "version": f"{kp_prefix.lower()}-v1",
            "total_items": total,
        },
        "books": [{"id": book_id, "name": book_name, "units": units}],
        "kp_names": {kp: kps[kp]["name"] for kp in sorted(kps)},
    }

    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, out_file)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    if verifier is not None:
        bad, ok_n, skip_n = [], 0, 0
        for u in units:
            for it in u["items"]:
                try:
                    res = verifier(it)
                except Exception as e:
                    res = False
                    it["_verify_error"] = repr(e)
                if res is True:
                    ok_n += 1
                elif res is False:
                    bad.append(f"{it['id']} {it['q']} 答案={it.get('a')}")
                else:
                    skip_n += 1
        print(f"[复算] 自动复核通过 {ok_n} 题，失败 {len(bad)} 题，未覆盖 {skip_n} 题")
        for b in bad[:40]:
            print("  [FAIL]", b)
        if bad:
            raise SystemExit("独立复算有失败项，请修正后重跑")

    print(f"已生成 {path}")
    print(f"关卡数 {len(units)}，总题数 {total}")
    for u in units:
        lv = {}
        for it in u["items"]:
            lv[it["lv"]] = lv.get(it["lv"], 0) + 1
        print(f"  {u['id']:<7} {u['name']:<18} {u['pages']:<5} "
              f"{len(u['items'])} 题  lv1={lv.get(1, 0)} lv2={lv.get(2, 0)} lv3={lv.get(3, 0)}")


# ================================================================ 通用拔高题型
def g_mul_inverse():
    """已知积和一个乘数，求另一个乘数"""
    a = rng.randint(3, 24)
    b = rng.randint(12, 89)
    p = a * b
    return mk("input",
              f"{a} × （ ）＝{p}", b,
              "积除以已知的那个乘数。",
              "乘法和除法互为逆运算。",
              f"{p}÷{a}＝{b}", lv=3)


def g_mul_pair():
    """一个乘法算式写出两个除法算式"""
    a = rng.randint(4, 36)
    b = rng.randint(3, 18)
    p = a * b
    return mk("input",
              f"已知 {a} × {b} ＝{p}，那么 {p} ÷ {a} ＝（ ）", b,
              "用积除以其中一个乘数。",
              "乘法算式可以写出两个除法算式。",
              f"{p}÷{a}＝{b}", lv=3)


def g_multiple_of():
    """甲是乙的几倍"""
    b = rng.randint(3, 24)
    k = rng.randint(2, 9)
    a = b * k
    return mk("input",
              f"甲数是 {a}，乙数是 {b}，甲数是乙数的（ ）倍", k,
              "看甲数里有几个乙数。",
              "用甲数除以乙数。",
              f"{a}÷{b}＝{k}，所以甲数是乙数的 {k} 倍", lv=3)


def g_price_inverse():
    """由总价和数量求单价"""
    price = rng.randint(3, 48)
    n = rng.randint(4, 25)
    total = price * n
    return mk("input",
              f"买 {n} 本同样的笔记本一共要 {total} 元，每本（ ）元", price,
              "总价除以数量就是单价。",
              "用一共的钱除以买的本数。",
              f"{total}÷{n}＝{price}（元）", lv=3)


def g_speed_inverse():
    """由路程和时间求速度"""
    speed = rng.randint(40, 120)
    t = rng.randint(3, 12)
    dist = speed * t
    return mk("input",
              f"一辆汽车 {t} 小时行了 {dist} 千米，它每小时行（ ）千米", speed,
              "路程除以时间就是速度。",
              "用一共走的路除以走的时间。",
              f"{dist}÷{t}＝{speed}（千米）", lv=3)


def g_uniform_price():
    """归一问题：先求一份是多少"""
    per = rng.randint(4, 30)
    n1 = rng.randint(3, 9)
    k = rng.randint(2, 6)
    v1 = per * n1
    return mk("input",
              f"买 {n1} 支同样的笔要 {v1} 元，照这样计算，买 {n1 * k} 支要（ ）元",
              per * n1 * k,
              "先算出一支要多少钱，再算买这些要多少钱。",
              "同样多支笔，要的钱就按支数成倍地多。",
              f"每支 {v1}÷{n1}＝{per}（元），{n1 * k} 支要 {per}×{n1 * k}＝{per * n1 * k}（元）", lv=3)


def g_two_step():
    """两步计算的实际问题"""
    a = rng.randint(3, 12)
    b = rng.randint(4, 15)
    c = rng.randint(2, 9)
    mid = a * b
    return mk("input",
              f"每箱有 {b} 瓶牛奶，买了 {a} 箱，又买来 {c} 瓶，"
              f"一共有（ ）瓶牛奶", mid + c,
              "先算买来的有多少，再把新买的加上。",
              "把「每箱多少」和「买了几箱」配成一组先算。",
              f"{a}×{b}＝{mid}（瓶），{mid}＋{c}＝{mid + c}（瓶）", lv=3)


def g_mixed_order():
    """混合运算顺序"""
    a = rng.randint(2, 9)
    b = rng.randint(2, 9)
    c = rng.randint(2, 9)
    # d 必须小于前半部分，保证结果是正数（小学题不出负数）
    d = rng.randint(1, a * b + c - 1)
    ans = a * b + c - d
    return mk("input",
              f"{a} × {b} ＋ {c} － {d} ＝（ ）", ans,
              "先算乘除，再算加减。",
              "同级运算从左往右依次算。",
              f"{a}×{b}＝{a * b}，{a * b}＋{c}＝{a * b + c}，{a * b + c}－{d}＝{ans}", lv=3)


def g_bracket_small():
    """含小括号的运算"""
    a = rng.randint(3, 12)
    b = rng.randint(2, 9)
    c = rng.randint(2, 9)
    ans = (a + b) * c
    return mk("input",
              f"（ {a} ＋ {b} ）× {c} ＝（ ）", ans,
              "括号里的先算。",
              "先算出括号里的和，再去乘后面的数。",
              f"（{a}＋{b}）＝{a + b}，{a + b}×{c}＝{ans}", lv=3)


def g_bracket_mid():
    """含中括号的运算"""
    a = rng.randint(2, 9)
    b = rng.randint(2, 9)
    c = rng.randint(2, 9)
    # d 必须小于括号乘积，保证结果是正数（小学题不出负数）
    d = rng.randint(1, a * (b + c) - 1)
    ans = a * (b + c) - d
    return mk("input",
              f"{a} × （ {b} ＋ {c} ）－ {d} ＝（ ）", ans,
              "括号里的先算。",
              "先算中括号里的和，再乘再减。",
              f"（{b}＋{c}）＝{b + c}，{a}×{b + c}＝{a * (b + c)}，"
              f"{a * (b + c)}－{d}＝{ans}", lv=3)


def g_composite_expr():
    """列综合算式：两步合成一道"""
    a = rng.randint(3, 12)
    b = rng.randint(2, 9)
    c = rng.randint(2, 9)
    mid = a * b
    if c >= mid:
        return g_composite_expr()
    ans = mid - c
    return mk("input",
              f"每盒有 {b} 块饼干，买了 {a} 盒，又吃掉了 {c} 块，"
              f"现在还剩（ ）块饼干", ans,
              "先算买来多少块，再减去吃掉的。",
              "用乘法和减法合成一道算式。",
              f"（{a}×{b}）－{c}＝{mid}－{c}＝{ans}（块）", lv=3)


def g_place_value():
    """数位与计数单位"""
    n = rng.randint(10000, 9999999)
    ds = str(n)
    pos = rng.randint(0, len(ds) - 1)
    names = ["个", "十", "百", "千", "万", "十万", "百万", "千万"]
    units = ["一", "十", "百", "千", "万", "十万", "百万", "千万"]
    digit = ds[len(ds) - 1 - pos]
    correct = f"{digit} 个 {units[pos]}"
    opts = [f"{d} 个 {units[pos]}" for d in "123456789" if d != digit]
    return mk_choice(
        f"在 {n} 中，{units[pos]}位上的数字是（ ）",
        correct,
        opts,
        "先看清这个数有几位，再数出要问的那一位。",
        "从右往左一位一位地数。",
        f"{n} 从右往左第 {pos + 1} 位是 {units[pos]}位，数字是 {digit}",
        lv=3)


def cn_digit(v):
    """0-9 转汉字数字"""
    return "零一二三四五六七八九"[v]


def cn4(x):
    """0-9999 按四位分级读成汉字（全汉字，不混阿拉伯数字）"""
    d = str(x).zfill(4)
    units = ["", "十", "百", "千"]
    out, zero = "", False
    for i, ch in enumerate(d):
        v = int(ch)
        u = units[3 - i]
        if v == 0:
            zero = True
            continue
        if zero and out:
            out += "零"
        zero = False
        out += cn_digit(v) + u
    return out


def g_read_big():
    """读数写数（读法全用汉字）"""
    n = rng.randint(10000, 99999999)
    ds = str(n)
    if len(ds) <= 4:
        n = n * 1000
        ds = str(n)
    wan = int(ds[:-4]) if len(ds) > 4 else 0
    ge = int(ds[-4:])
    read = ""
    if wan:
        head = cn4(wan)
        if head.startswith("一十"):
            head = head[1:]
        read += head + "万"
        if ge and ge < 1000:
            read += "零"
    if ge:
        read += cn4(ge)
    correct = read
    opts = [read.replace("零", ""), "零" + read, read + "零", read.replace("万", "千")]
    opts = [o for o in opts if o != correct]
    return mk_choice(f"{n} 读作（ ）", correct, opts,
                     "先分级，再按级读。",
                     "万级按个级的读法读，再在后面加上「万」。",
                     f"{n} 读作{correct}", lv=3)


def g_approx_num():
    """四舍五入求近似数（整数运算，不受 Python 银行家舍入影响）"""
    to = rng.choice(["万", "亿"])
    if to == "万":
        n = rng.randint(100000, 99999999)
        rem = n % 10000
        v = n // 10000 + (1 if rem >= 5000 else 0)
        correct = f"{v} 万"
        opts = [f"{v + 1} 万", f"{max(v - 1, 0)} 万",
                f"{n // 10000} 万", f"{n // 1000} 千"]
    else:
        n = rng.randint(100000000, 99999999999)
        rem = n % 100000000
        v = n // 100000000 + (1 if rem >= 50000000 else 0)
        correct = f"{v} 亿"
        opts = [f"{v + 1} 亿", f"{max(v - 1, 0)} 亿",
                f"{n // 100000000} 亿", f"{n // 10000} 万"]
    opts = [o for o in opts if o != correct]
    return mk_choice(f"{n} 省略{to}后面的尾数，约是（ ）", correct, opts,
                     "看省略尾数的最高位，满五进一不满五舍去。",
                     "先找到要省略的那一位，再看它后面那一位。",
                     f"{n} 省略{to}后面的尾数约是{correct}", lv=3)


def g_compare_big():
    """大数的大小比较"""
    n1 = rng.randint(100000, 9999999)
    n2 = rng.randint(100000, 9999999)
    while n1 == n2:
        n2 = rng.randint(100000, 9999999)
    correct = "第一个数大" if n1 > n2 else "第二个数大"
    return mk_choice(f"{n1} 和 {n2} 比较，（ ）", correct,
                     ["第一个数大", "第二个数大", "两个数一样大"],
                     "先看位数，位数相同就从最高位比起。",
                     "从左往右一位一位地比。",
                     f"{n1} 与 {n2} 比较，{correct}", lv=3)


def g_rewrite_wan():
    """用「万」改写"""
    k = rng.randint(12, 9999)
    n = k * 10000
    correct = f"{k} 万"
    opts = [f"{k} 亿", f"{n // 1000} 千", f"{k + 1} 万"]
    opts = [o for o in opts if o != correct]
    return mk_choice(f"{n} 改写成用「万」作单位的数是（ ）", correct, opts,
                     "去掉末尾四个零，写上「万」。",
                     "末尾的四个零去掉，再在后面添上「万」。",
                     f"{n}＝{k}×10000＝{k} 万", lv=3)


def g_rewrite_yi():
    """用「亿」改写"""
    k = rng.randint(12, 9999)
    n = k * 100000000
    correct = f"{k} 亿"
    opts = [f"{k} 万", f"{n // 10000} 万", f"{k + 1} 亿"]
    opts = [o for o in opts if o != correct]
    return mk_choice(f"{n} 改写成用「亿」作单位的数是（ ）", correct, opts,
                     "去掉末尾八个零，写上「亿」。",
                     "末尾的八个零去掉，再在后面添上「亿」。",
                     f"{n}＝{k}×100000000＝{k} 亿", lv=3)


def g_encode_code():
    """数字编码：身份证号里的出生日期（18 位：前 6 位地址码、中 8 位出生日期码）"""
    year = rng.randint(1960, 2015)
    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    addr = "".join(str(rng.randint(0, 9)) for _ in range(6))
    tail = "".join(str(rng.randint(0, 9)) for _ in range(4))
    code = addr + f"{year}{month:02d}{day:02d}" + tail
    correct = f"{year} 年 {month} 月 {day} 日"
    opts = [f"{year} 年 {day} 月 {month} 日", f"{year} 月 {month} 日 {day} 年",
            f"{day} 年 {month} 月 {year} 日"]
    opts = [o for o in opts if o != correct]
    return mk_choice(f"身份证号 {code} 中的出生日期是（ ）", correct, opts,
                     "身份证号每一位都有固定含义。",
                     "前六位是地址码，接着的八位是出生日期码。",
                     f"{code} 的第 7 位到第 14 位是出生日期码，"
                     f"即 {year} 年 {month} 月 {day} 日",
                     lv=3)


def g_mul_3x2():
    """三位数乘两位数的笔算"""
    a = rng.randint(112, 989)
    b = rng.randint(12, 89)
    return mk("input",
              f"{a} × {b} ＝（ ）", a * b,
              "先用个位上的数去乘，再用十位上的数去乘，最后错位相加。",
              "也可以先估一估积大约是多少，再算准确值。",
              f"{a}×{b}＝{a * b}", lv=3)


def g_mul_zero():
    """乘数中间或末尾有 0"""
    a = rng.randint(105, 989)
    k = rng.randint(2, 9)
    m = rng.choice([10, 20, 30, 40, 50])
    if rng.random() < 0.5:
        return mk("input", f"{a} × {m} ＝（ ）", a * m,
                  "末尾的零先不算，最后补上。",
                  "先把前面两位数乘起来，再在积的末尾添零。",
                  f"{a}×{m}＝{a * (m // 10)}×10＝{a * m}", lv=3)
    return mk("input", f"{a} × {k * 10} ＋ {a} × {k} ＝（ ）", a * (k * 10 + k),
              "两个乘法分别算出来，再相加。",
              "也可以先把后面两个数加起来再乘。",
              f"{a}×{k * 10}＝{a * k * 10}，{a}×{k}＝{a * k}，"
              f"{a * k * 10}＋{a * k}＝{a * (k * 10 + k)}", lv=3)


def g_calc_key():
    """计算器按键"""
    a = rng.randint(12, 98)
    b = rng.randint(2, 9)
    correct = "先按数字键，再按乘号键，再按数字键，最后按等号键"
    opts = ["先按等号键，再按数字键和乘号键",
            "先按乘号键，再按数字键，最后按等号键",
            "只按数字键，不需要按运算键和等号键"]
    return mk_choice(f"用计算器算 {a} × {b}，按键的顺序是（ ）", correct, opts,
                     "计算器有自己的按键顺序。",
                     "想一想一个完整的算式要按哪几个键。",
                     "先按数字键，再按乘号键，再按第二个数字键，最后按等号键", lv=3)


def g_law_pattern():
    """乘法分配律推算"""
    a = rng.randint(12, 48)
    b = rng.randint(3, 9)
    c = rng.randint(2, 9)
    ans = a * b + a * c
    return mk("input",
              f"{a} × {b} ＋ {a} × {c} ＝（ ）", ans,
              "两个乘法里都有相同的因数。",
              "先找出相同的因数，再把另一个因数加起来。",
              f"{a}×（{b}＋{c}）＝{a}×{b + c}＝{ans}", lv=3)


def g_estimate_huge():
    """大数推算估计（张数取整千份，解答里的等式才成立）"""
    per = rng.randint(4, 60)
    k = rng.randint(1, 9) * 1000
    return mk("input",
              f"一张纸大约重 {per} 克，照这样估计，{k} 张纸大约重（ ）克", per * k,
              "先算一小组的重量，再按倍数推算。",
              "把张数看成一千份来推算。",
              f"{k} 张是 {k // 1000} 个一千份，{per}×{k // 1000}＝{per * (k // 1000)}（克），"
              f"再乘 {k // 1000} 个一千份是 {per * k}（克）", lv=3)


def g_price_compare():
    """两种方案比总价"""
    p1 = rng.randint(3, 25)
    p2 = p1 + rng.randint(1, 6)
    n1 = rng.randint(4, 12)
    n2 = rng.randint(4, 12)
    t1, t2 = p1 * n1, p2 * n2
    if t1 == t2:
        return g_price_compare()
    correct = "第一种方案便宜" if t1 < t2 else "第二种方案便宜"
    return mk_choice(
        f"第一种买法：每件 {p1} 元，买 {n1} 件；第二种买法：每件 {p2} 元，买 {n2} 件。"
        f"哪种买法更省钱（ ）",
        correct,
        ["第一种方案便宜", "第二种方案便宜", "两种一样贵"],
        "分别算出两种买法一共要多少钱。",
        "总价＝单价×数量。",
        f"第一种 {p1}×{n1}＝{t1}（元），第二种 {p2}×{n2}＝{t2}（元），{correct}",
        lv=3)


def g_speed_compare():
    """两种走法比时间"""
    v1 = rng.randint(40, 90)
    v2 = v1 + rng.randint(5, 25)
    dist = rng.randint(6, 20) * 60
    if dist % v1 or dist % v2:
        return g_speed_compare()
    t1, t2 = dist // v1, dist // v2
    correct = "甲先到" if t1 < t2 else "乙先到"
    return mk_choice(
        f"甲每小时走 {v1} 米，乙每小时走 {v2} 米，两人走 {dist} 米，"
        f"谁先到（ ）",
        correct,
        ["甲先到", "乙先到", "同时到"],
        "先算各自走完这些路要多少时间。",
        "路程÷速度＝时间。",
        f"甲要 {dist}÷{v1}＝{t1}（小时），乙要 {dist}÷{v2}＝{t2}（小时），{correct}",
        lv=3)
