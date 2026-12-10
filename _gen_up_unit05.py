# -*- coding: utf-8 -*-
"""上册第 5 单元《多位数的认识》题库生成器

结构：每关 13 题 ＝ 基础 4 题（lv=1）＋中等 4 题（lv=2）＋拔高 5 题（lv=3）。
每关的 lv=1 / lv=2 各由两个 for 循环各出 2 题，lv=3 由 5 次拔高题生成调用产出。
答案一律由 Python 算好后写入 JSON；提示语里不出现任何阿拉伯数字。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gen_common import (mk, mk_choice, build, rng, TARGET_LV,
                         g_place_value, g_read_big, g_approx_num, g_compare_big,
                         g_rewrite_wan, g_rewrite_yi, g_encode_code, g_estimate_huge)

# ---------------------------------------------------------------- 汉字与数位
CN_DIGIT = "零一二三四五六七八九"
CN_NUM = {"零": 0, "一": 1, "二": 2, "三": 3, "四": 4,
          "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
CN_UNIT = {"十": 10, "百": 100, "千": 1000}
CN_BIG = {"万": 10000, "亿": 100000000}

POS_NAMES = ["个", "十", "百", "千", "万", "十万", "百万", "千万",
             "亿", "十亿", "百亿", "千亿"]

# 题干里的数位名称 ->（从右往左的位数，选项里的计数单位名称）
STEM_UNIT = {"个": 0, "一": 0, "十": 1, "百": 2, "千": 3, "万": 4,
             "十万": 5, "百万": 6, "千万": 7}

# 计数单位（名称用汉字，进率都是十）
UNIT_LIST = [("十", 10), ("百", 100), ("千", 1000), ("一万", 10000),
             ("十万", 100000), ("百万", 1000000), ("千万", 10000000),
             ("一亿", 100000000)]


def _read_group(x):
    """读一个级（1~9999）的字：末尾的零不读，中间的零只读一个"""
    s = str(x).rjust(4, "0")
    out, zero = "", False
    for i, ch in enumerate(s):
        v = int(ch)
        u = ["千", "百", "十", ""][i]
        if v == 0:
            if out:
                zero = True
            continue
        if zero:
            out += "零"
            zero = False
        if v == 1 and u == "十" and not out:
            out += "十"
        else:
            out += CN_DIGIT[v] + u
    return out


def cn_read(n):
    """整数 → 规范的汉字读法（亿级读「亿」，万级读「万」）"""
    if n == 0:
        return "零"
    yi = n // 100000000
    wan = (n // 10000) % 10000
    ge = n % 10000
    out = ""
    if yi:
        out += _read_group(yi) + "亿"
    if wan:
        if yi and wan < 1000:
            out += "零"
        out += _read_group(wan) + "万"
    if ge:
        if (yi or wan) and ge < 1000:
            out += "零"
        out += _read_group(ge)
    return out


def cn_to_num(s):
    """汉字读法 → 整数（verify_item 独立复算用）"""
    total = section = num = 0
    for ch in s:
        if ch in CN_NUM:
            num = CN_NUM[ch]
        elif ch in CN_UNIT:
            u = CN_UNIT[ch]
            if num == 0:
                num = 1
            section += num * u
            num = 0
        elif ch in CN_BIG:
            u = CN_BIG[ch]
            if num == 0 and section == 0:
                num = 1
            section = (section + num) * u
            total += section
            section = 0
            num = 0
    return total + section + num


def _round_half_up(n, base):
    """四舍五入（满五进一，不满五舍去）"""
    return (n + base // 2) // base


# ---------------------------------------------------------------- 题干去重
_USED = set()


def _key(it):
    return re.sub(r"\s+", "", it.get("q", "")) + "|" + "|".join(
        str(o) for o in (it.get("opts") or []))


def _mk_uniq(factory, tries=80):
    """生成一道题；题干（连同选项）与前面的题重复时重新生成"""
    stem = ""
    for _ in range(tries):
        it = factory()
        if it is None:
            continue
        stem = it.get("q", "")
        k = _key(it)
        if k not in _USED:
            _USED.add(k)
            return it
    raise SystemExit("无法生成不重复的题目：" + stem)


# ---------------------------------------------------------------- 基础题型
def f_place(lv=1, v=None):
    """数位：某个数位上的数字"""
    n = rng.randint(10000, 99999999)
    ds = str(n)
    pos = rng.randint(0, len(ds) - 1)
    unit = POS_NAMES[pos]
    digit = ds[len(ds) - 1 - pos]
    v = v or rng.choice(["A", "B"])
    q = {"A": f"在 {n} 中，{unit}位上的数字是（ ）",
         "B": f"数 {n} 的 {unit}位上是（ ）"}[v]
    bad = rng.sample([d for d in "0123456789" if d != digit], 3)
    return mk_choice(q, digit, bad,
                     "先看清这个数有几位，再从右边数出要问的那一位。",
                     "数位从右往左一位一位地排，越往左数位越高。",
                     f"{n} 从右往左数，第 {pos + 1} 位是{unit}位，这一位上的数字是 {digit}",
                     lv=lv)


def f_unit10(lv=1, v=None):
    """计数单位之间的进率"""
    v = v or rng.choice(["A", "B", "C"])
    if v == "A":
        name, val = rng.choice(UNIT_LIST)
        q = f"10 个{name}是（ ）"
        a = 10 * val
        sol = f"每相邻两个计数单位之间的进率是 10，10 个{name}是 {a}"
    elif v == "B":
        i = rng.randint(0, len(UNIT_LIST) - 2)
        bname, bval = UNIT_LIST[i + 1]
        sname, sval = UNIT_LIST[i]
        k = rng.randint(2, 9)
        q = f"{k} 个{bname}是（ ）个{sname}"
        a = k * (bval // sval)
        sol = f"1 个{bname}就是 10 个{sname}，所以 {k} 个{bname}是 {a} 个{sname}"
    else:
        name, val = rng.choice(UNIT_LIST)
        k = rng.randint(2, 9)
        q = f"{k} 个{name}是（ ）"
        a = k * val
        sol = f"{k} 个{name}就是 {k}×{val}＝{a}"
    return mk("input", q, a,
              "相邻两个计数单位之间的进率是十。",
              "先想清楚一个计数单位里有几个小一级的计数单位。",
              sol, lv=lv)


def f_wan_left(lv=1, v=None):
    """万位、亿位的位置"""
    v = v or rng.choice(["A", "B", "C"])
    if v == "A":
        k = rng.randint(5, 9)
        q = f"一个 {k} 位数的万位在（ ）位的左边一位"
        correct = "千位"
        bad = ["百位", "十位", "个位", "十万位"]
        sol = f"万位的左边一位是千位，{k} 位数里也有千位和万位"
    elif v == "B":
        k = rng.randint(9, 12)
        q = f"一个 {k} 位数的亿位在（ ）位的左边一位"
        correct = "千万位"
        bad = ["百万位", "万位", "千位", "十亿位"]
        sol = f"亿位的左边一位是千万位，{k} 位数里也有千万位和亿位"
    else:
        n = rng.randint(100000, 99999999)
        q = f"{n} 的万位在（ ）位的左边一位"
        correct = "千位"
        bad = ["百位", "十位", "个位", "十万位"]
        sol = f"{n} 的万位在千位的左边一位，所以选千位"
    return mk_choice(q, correct, bad,
                     "数位是一个挨一个排着的，记住相邻两位的次序。",
                     "想一想从小数位往大数位排下去会经过哪些数位。",
                     sol, lv=lv)


def f_read(lv=2, v=None):
    """读数：汉字读法"""
    n = rng.choice([rng.randint(10000, 99999), rng.randint(100000, 999999),
                    rng.randint(1000000, 9999999), rng.randint(10000000, 99999999),
                    rng.randint(100000000, 999999999)])
    correct = cn_read(n)
    ds = [cn_read(n - 1) if n > 1 else cn_read(n + 1), cn_read(n + 1)]
    if "零" in correct:
        ds.append(correct.replace("零", ""))
    else:
        ds.append(correct + "零")
    ds.append(cn_read(n + 2))
    v = v or rng.choice(["A", "B"])
    q = {"A": f"{n} 读作（ ）",
         "B": f"下面的数 {n} 读作（ ）"}[v]
    return mk_choice(q, correct, ds,
                     "先分级，再按级读，每级末尾的零不读，中间的零只读一个。",
                     "万级按个级的读法读，再在后面添上「万」。",
                     f"{n} 读作{correct}", lv=lv)


def f_write(lv=2, v=None):
    """写数：读法写成阿拉伯数字"""
    n = rng.choice([rng.randint(10000, 99999), rng.randint(100000, 999999),
                    rng.randint(1000000, 9999999), rng.randint(10000000, 99999999),
                    rng.randint(100000000, 999999999)])
    read = cn_read(n)
    v = v or rng.choice(["A", "B"])
    q = {"A": f"读作「{read}」的数是（ ）",
         "B": f"「{read}」这个数写作（ ）"}[v]
    return mk("input", q, n,
              "读数用汉字，写数用数字，要按级写。",
              "把读法分成亿级、万级、个级，分别写成数字再合起来。",
              f"{read}写作 {n}", lv=lv)


def f_cmp(lv=2, v=None):
    """大数的大小比较"""
    v = v or rng.choice(["A", "B"])
    if v == "A":
        a = rng.randint(10000, 99999)
        b = rng.randint(1000000, 99999999)
        q = f"{a} 和 {b} 比较，（ ）"
    else:
        a = rng.randint(100000, 9999999)
        b = rng.randint(100000, 9999999)
        while b == a:
            b = rng.randint(100000, 9999999)
        q = f"{a} 与 {b} 相比，（ ）"
    correct = "第一个数大" if a > b else "第二个数大"
    return mk_choice(q, correct,
                     ["第一个数大", "第二个数大", "两个数一样大"],
                     "先比位数，位数相同再从最高位比起。",
                     "从左往右一位一位地比，最先不一样的位就定了大小。",
                     f"{a} 和 {b} 比较，{correct}", lv=lv)


def f_approx_wan(lv=2, v=None):
    """省略万后面的尾数"""
    n = rng.randint(100000, 999999999)
    a = _round_half_up(n, 10000)
    d = (n // 1000) % 10
    v = v or rng.choice(["A", "B"])
    q = {"A": f"{n} 省略万后面的尾数，约是（ ）万",
         "B": f"省略 {n} 万后面的尾数，约是（ ）万"}[v]
    tip = "满五进一" if d >= 5 else "不满五舍去"
    sol = f"{n} 省略万后面的尾数，千位上的数字是 {d}，{tip}，约是 {a} 万"
    return mk("input", q, a,
              "看省略尾数的最高位，满五进一不满五舍去。",
              "先找出要省略的那一位，再看它后面那一位是几。",
              sol, lv=lv)


def f_approx_yi(lv=2, v=None):
    """省略亿后面的尾数"""
    n = rng.randint(100000000, 9999999999)
    a = _round_half_up(n, 100000000)
    d = (n // 10000000) % 10
    v = v or rng.choice(["A", "B"])
    q = {"A": f"{n} 省略亿后面的尾数，约是（ ）亿",
         "B": f"省略 {n} 亿后面的尾数，约是（ ）亿"}[v]
    tip = "满五进一" if d >= 5 else "不满五舍去"
    sol = f"{n} 省略亿后面的尾数，千万位上的数字是 {d}，{tip}，约是 {a} 亿"
    return mk("input", q, a,
              "看省略尾数的最高位，满五进一不满五舍去。",
              "先找出要省略的那一位，再看它后面那一位是几。",
              sol, lv=lv)


def f_rewrite_wan(lv=2, v=None):
    """用「万」改写"""
    k = rng.randint(12, 9999)
    n = k * 10000
    v = v or rng.choice(["B", "C"])
    q = {"B": f"把 {n} 改写成用「万」作单位的数是（ ）万",
         "C": f"{n} ＝（ ）万"}[v]
    return mk("input", q, k,
              "去掉末尾的四个零，再在后面写上「万」。",
              "改写只是写法变了，大小并没有变。",
              f"{n} 去掉末尾四个 0 是 {k}，所以 {n}＝{k} 万", lv=lv)


def f_rewrite_yi(lv=2, v=None):
    """用「亿」改写"""
    k = rng.randint(12, 9999)
    n = k * 100000000
    v = v or rng.choice(["B", "C"])
    q = {"B": f"把 {n} 改写成用「亿」作单位的数是（ ）亿",
         "C": f"{n} ＝（ ）亿"}[v]
    return mk("input", q, k,
              "去掉末尾的八个零，再在后面写上「亿」。",
              "改写只是写法变了，大小并没有变。",
              f"{n} 去掉末尾八个 0 是 {k}，所以 {n}＝{k} 亿", lv=lv)


def f_symbol(lv=2, v=None):
    """改写用等号，近似数用约等号"""
    v = v or rng.choice(["A", "B"])
    if v == "A":
        n = rng.randint(120000, 99999999)
        k = n // 10000
        q = f"把 {n} 改写成用「万」作单位的数，中间用（ ）连接"
        correct = "＝"
        bad = ["≈", "＜", "＞"]
        sol = f"改写只是写法变了，大小没有变，所以 {n}＝{k} 万"
    else:
        n = rng.randint(120000, 99999999)
        k = _round_half_up(n, 10000)
        q = f"把 {n} 省略万后面的尾数，中间用（ ）连接"
        correct = "≈"
        bad = ["＝", "＜", "＞"]
        sol = f"省略尾数得到的是近似数，大小变了，所以 {n}≈{k} 万"
    return mk_choice(q, correct, bad,
                     "要想清楚两个数的大小有没有变。",
                     "写法变了和大小变了，用的符号不一样。",
                     sol, lv=lv)


def f_high_place(lv=2, v=None):
    """几位数的最高位"""
    k = rng.randint(5, 12)
    correct = POS_NAMES[k - 1] + "位"
    bad = rng.sample([p + "位" for p in POS_NAMES if p + "位" != correct], 3)
    v = v or rng.choice(["A", "B"])
    q = {"A": f"一个 {k} 位数的最高位是（ ）",
         "B": f"{k} 位数，它的最高位在（ ）上"}[v]
    return mk_choice(q, correct, bad,
                     "最高位就是最左边的那一位。",
                     "数位从右往左排，越往左数位越高。",
                     f"{k} 位数的最高位在第 {k} 位，对应{correct}", lv=lv)


def f_pos_index(lv=2, v=None):
    """从右往左数，第几位是什么数位"""
    p = rng.randint(1, 12)
    correct = POS_NAMES[p - 1] + "位"
    bad = rng.sample([x + "位" for x in POS_NAMES if x + "位" != correct], 3)
    v = v or rng.choice(["A", "B"])
    q = {"A": f"从右往左数，第 {p} 个数位是（ ）",
         "B": f"从个位起数起，第 {p} 位是（ ）"}[v]
    return mk_choice(q, correct, bad,
                     "数位是有次序地排着的，要一级一级地数。",
                     "每四位就是一级，一级一级地往上数。",
                     f"从个位起每四位一级，第 {p} 位是{correct}", lv=lv)


def f_decimal(lv=2, v=None):
    """十进制计数法"""
    v = v or rng.choice(["A", "B", "C"])
    if v == "A":
        i = rng.randint(0, len(UNIT_LIST) - 2)
        q = f"{UNIT_LIST[i][0]}和{UNIT_LIST[i + 1][0]}这两个相邻计数单位之间的进率是（ ）"
        a = 10
        sol = f"{UNIT_LIST[i][0]}和{UNIT_LIST[i + 1][0]}是相邻的计数单位，进率是 10"
    elif v == "B":
        name, val = rng.choice(UNIT_LIST)
        q = f"十进制计数法中，10 个{name}是（ ）"
        a = 10 * val
        sol = f"十进制计数法中每相邻两个计数单位之间的进率是 10，10 个{name}是 {a}"
    else:
        name, val = rng.choice(UNIT_LIST)
        q = f"十进制计数法中，10 个{name}合（ ）"
        a = 10 * val
        sol = f"十进制计数法中每相邻两个计数单位之间的进率是 10，10 个{name}是 {a}"
    return mk("input", q, a,
              "十进制计数法里每相邻两个计数单位之间的进率都是十。",
              "数位排下去，每四位一级，一级比一级大十倍。",
              sol, lv=lv)


def f_group(lv=2, v=None):
    """亿级、万级、个级上的数"""
    v = v or rng.choice(["A", "B", "C"])
    if v == "A":
        n = rng.randint(100000, 9999999999)
        q = f"{n} 的万级上的数是（ ）"
        a = (n // 10000) % 10000
        name = "万级"
    elif v == "B":
        n = rng.randint(100000, 9999999999)
        q = f"{n} 的个级上的数是（ ）"
        a = n % 10000
        name = "个级"
    else:
        n = rng.randint(100000000, 9999999999)
        q = f"{n} 的亿级上的数是（ ）"
        a = n // 100000000
        name = "亿级"
    return mk("input", q, a,
              "从右往左每四位一级，先分好级再看。",
              "亿级、万级、个级各管四位数字。",
              f"{n} 分级后，{name}上的数是 {a}", lv=lv)


def f_compose(lv=1, v=None):
    """数的组成"""
    v = v or rng.choice(["A", "B"])
    if v == "A":
        a1, b1, c1, d1 = (rng.randint(1, 9) if i == 0 else rng.randint(0, 9)
                          for i in range(4))
        q = f"{a1} 个万、{b1} 个千、{c1} 个百和 {d1} 个一组成的数是（ ）"
        val = a1 * 10000 + b1 * 1000 + c1 * 100 + d1
        sol = f"按数位把它们合起来是 {val}"
    else:
        a1, b1, c1 = (rng.randint(1, 9) if i == 0 else rng.randint(0, 9)
                      for i in range(3))
        q = f"{a1} 个亿、{b1} 个万和 {c1} 个千组成的数是（ ）"
        val = a1 * 100000000 + b1 * 10000 + c1 * 1000
        sol = f"按数位把它们合起来是 {val}"
    return mk("input", q, val,
              "组成一个数，就是把各数位上的数合起来。",
              "先想清楚每个计数单位对应哪一位。",
              sol, lv=lv)


def f_zero_read(lv=1, v=None):
    """零的读法"""
    v = v or rng.choice(["A", "B", "C"])
    if v == "A":
        n = rng.randint(10100, 99899)
        q = f"读 {n} 时，中间的 0 的读法是（ ）"
        correct = "读作零"
        bad = ["不读出来", "读成两个零", "读作无"]
        h1 = "这一级末尾的数位和中间的数位，读法不一样。"
        h2 = "要分清是在一级的末尾，还是在级的中间。"
        sol = f"{n} 中间的 0 在这一级中间，读的时候要读出来，读作零"
    elif v == "B":
        n = rng.randint(10001, 99999) * 10
        q = f"读 {n} 时，末尾的 0 的读法是（ ）"
        correct = "不读"
        bad = ["要读出来", "只读一个零", "读作十"]
        h1 = "每一级末尾的那一位，读的时候要特别留意。"
        h2 = "想一想末尾那一位要不要读出来。"
        sol = f"{n} 末尾的 0 在这一级的末尾，读的时候不读出来"
    else:
        n = rng.randint(100000, 999999)
        q = f"读 {n} 时，中间连续的 0 的读法是（ ）"
        correct = "只读一个零"
        bad = ["都读出来", "都不读", "读成两个零"]
        h1 = "几个挨在一起的数位，读的时候要合起来。"
        h2 = "连续的零不要一个一个读出来。"
        sol = f"{n} 中间连续的 0 只读一个零"
    return mk_choice(q, correct, bad, h1, h2, sol, lv=lv)


def f_natural(lv=1, v=None):
    """自然数的含义"""
    v = v or rng.choice(["A", "B", "C", "D"])
    if v == "A":
        k = rng.randint(6, 30)
        q = f"在 0、1、2、3、……、{k} 这些数中，最小的自然数是（ ）"
        return mk("input", q, 0,
                  "自然数是从零开始往上一个一个数出来的。",
                  "先想一想数数是从几开始的。",
                  f"自然数从 0 开始，最小的自然数是 0", lv=lv)
    if v == "B":
        n = rng.randint(2, 99)
        q = f"在 {n} 只小鸟、{n} 朵花和 {n} 棵树上，数字 {n} 都表示（ ）"
        correct = "个数"
        bad = ["顺序", "位置", "大小"]
        sol = f"{n} 只小鸟、{n} 朵花、{n} 棵树，数字 {n} 表示的是物体的个数"
    elif v == "C":
        n = rng.randint(2, 99)
        q = f"「第 {n} 名」中的 {n} 表示的是（ ）"
        correct = "顺序"
        bad = ["个数", "数量", "大小"]
        sol = f"「第 {n} 名」说的是排在第几，数字 {n} 表示的是顺序"
    else:
        n = rng.randint(2, 99)
        q = f"{n} 既可以表示 {n} 个物体的个数，也可以表示排队的（ ）"
        correct = "顺序"
        bad = ["个数", "多少", "大小"]
        sol = f"{n} 既能表示 {n} 个物体的个数，也能表示排在第 {n} 个这样的顺序"
    return mk_choice(q, correct, bad,
                     "同样的数字放在不同的地方，意思可能不一样。",
                     "想一想这里说的是数量，还是次序。",
                     sol, lv=lv)


def _make_idnum():
    """生成一个校验位正确的十八位身份证号"""
    addr = rng.choice(["320106", "110108", "310104", "510107", "440305"])
    y = rng.randint(1940, 2010)
    m = rng.randint(1, 12)
    d = rng.randint(1,  28)
    seq = rng.randint(1, 999)
    body = addr + f"{y:04d}{m:02d}{d:02d}{seq:03d}"
    w = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mp = "10X98765432"
    s = sum(int(body[i]) * w[i] for i in range(17))
    return body + mp[s % 11], y, m, d, addr, seq


def f_encode(lv=1, v=None):
    """数字编码：身份证号每一位的含义"""
    idnum, y, m, d, addr, seq = _make_idnum()
    v = v or rng.choice(["A", "B", "C", "D"])
    if v == "A":
        q = f"身份证号 {idnum} 中的出生日期码表示（ ）"
        correct = f"{y} 年 {m} 月 {d} 日"
        bad = [f"{m} 月 {d} 日 {y} 年", f"{d} 日 {m} 月 {y} 年",
               f"{y} 年 {d} 日 {m} 月"]
        sol = f"身份证号 {idnum} 的出生日期码是 {y:04d}{m:02d}{d:02d}，表示 {correct}"
    elif v == "B":
        q = f"身份证号 {idnum} 的前 6 位是 {addr}，这 6 位表示（ ）"
        correct = "地址码"
        bad = ["出生日期码", "顺序码", "校验码"]
        sol = f"身份证号 {idnum} 的前 6 位 {addr} 是地址码"
    elif v == "C":
        dg = seq % 10
        q = f"身份证号 {idnum} 的第 17 位上的数字是 {dg}，它表示（ ）"
        correct = "男性" if dg % 2 else "女性"
        bad = ["男性", "女性", "无法确定"]
        sol = f"身份证号第 17 位是性别码，单数表示男性，双数表示女性，{dg} 表示{correct}"
    else:
        q = f"身份证号 {idnum} 的最后一位是（ ）"
        correct = "校验码"
        bad = ["性别码", "顺序码", "地址码"]
        sol = f"身份证号 {idnum} 的最后一位是校验码，用来检验前面各位是否正确"
    return mk_choice(q, correct, bad,
                     "身份证号每一段都有固定的含义，要按段去读。",
                     "身份证号的各段分别管着不同的信息，要按段去读。",
                     sol, lv=lv)


def f_code_design(lv=1, v=None):
    """设计编码方案"""
    v = v or rng.choice(["A", "B", "C", "D"])
    if v == "A":
        x = rng.randint(2, 3)
        y = rng.randint(2, 3)
        q = f"每个班用 {x} 位数字表示，班内序号用 {y} 位数字表示，这样一个学生的编号共（ ）位"
        a = x + y
        sol = f"编号由班级号和序号两部分组成，{x}＋{y}＝{a}（位）"
    elif v == "B":
        n = rng.randint(100, 9999)
        q = f"要给学生编号，一共有 {n} 名学生，序号至少要用（ ）位"
        a = len(str(n))
        sol = f"最大的序号是 {n}，{n} 是 {a} 位数，所以序号至少要用 {a} 位"
    elif v == "C":
        x, y, z = rng.randint(2, 4), rng.randint(1, 2), rng.randint(1, 2)
        q = f"一个日期用 {x} 位表示年份、{y} 位表示月份、{z} 位表示日期，一共需要（ ）位"
        a = x + y + z
        sol = f"年份、月份、日期各占 {x}、{y}、{z} 位，{x}＋{y}＋{z}＝{a}（位）"
    else:
        x, y, z, w = rng.randint(5, 7), 8, 3, 1
        q = (f"身份证号中用 {x} 位表示地址码、{y} 位表示出生日期码、"
             f"{z} 位表示顺序码、{w} 位表示校验码，共有（ ）位")
        a = x + y + z + w
        sol = f"{x}＋{y}＋{z}＋{w}＝{a}（位）"
    return mk("input", q, a,
              "设计编码要先想清楚要表达哪些信息，再分配位数。",
              "每一段信息占几位，把各段的位数加起来。",
              sol, lv=lv)


def f_measure_len(lv=1, v=None):
    """长度单位：尺、寸、丈"""
    v = v or rng.choice(["A", "B", "C"])
    if v == "A":
        k = rng.randint(2, 9)
        q = f"1 尺 ＝ 10 寸，{k} 尺合（ ）寸"
        a = k * 10
        sol = f"1 尺 ＝ 10 寸，{k} 尺就是 {k}×10＝{a}（寸）"
    elif v == "B":
        k = rng.randint(1, 9)
        q = f"1 尺 ＝ 10 寸，{k * 10} 寸合（ ）尺"
        a = k
        sol = f"1 尺 ＝ 10 寸，{k * 10} 寸合 {a} 尺"
    else:
        k = rng.randint(2, 9)
        q = f"1 丈 ＝ 10 尺，{k} 丈合（ ）尺"
        a = k * 10
        sol = f"1 丈 ＝ 10 尺，{k} 丈就是 {k}×10＝{a}（尺）"
    return mk("input", q, a,
              "先看题目给出的换算关系，再照着关系算。",
              "大单位换成小单位要乘进率，小单位换成大单位要除以进率。",
              sol, lv=lv)


def f_measure_mass(lv=1, v=None):
    """质量单位：斤、两"""
    v = v or rng.choice(["A", "B"])
    if v == "A":
        k = rng.randint(2, 9)
        q = f"1 斤 ＝ 16 两，{k} 斤合（ ）两"
        a = k * 16
        sol = f"1 斤 ＝ 16 两，{k} 斤就是 {k}×16＝{a}（两）"
    else:
        k = rng.randint(1, 9)
        q = f"1 斤 ＝ 16 两，{k * 16} 两合（ ）斤"
        a = k
        sol = f"1 斤 ＝ 16 两，{k * 16} 两合 {a} 斤"
    return mk("input", q, a,
              "先看题目给出的换算关系，再照着关系算。",
              "大单位换成小单位要乘进率，小单位换成大单位要除以进率。",
              sol, lv=lv)


def f_measure_cap(lv=1, v=None):
    """容量单位：石、斗、升"""
    v = v or rng.choice(["A", "B", "C"])
    if v == "A":
        k = rng.randint(2, 9)
        q = f"1 斗 ＝ 10 升，{k} 斗合（ ）升"
        a = k * 10
        sol = f"1 斗 ＝ 10 升，{k} 斗就是 {k}×10＝{a}（升）"
    elif v == "B":
        k = rng.randint(2, 9)
        q = f"1 石 ＝ 10 斗，{k} 石合（ ）斗"
        a = k * 10
        sol = f"1 石 ＝ 10 斗，{k} 石就是 {k}×10＝{a}（斗）"
    else:
        k = rng.randint(1, 9)
        q = f"1 斗 ＝ 10 升，{k * 10} 升合（ ）斗"
        a = k
        sol = f"1 斗 ＝ 10 升，{k * 10} 升就是 {k * 10}÷10＝{a}（斗）"
    return mk("input", q, a,
              "先看题目给出的换算关系，再照着关系算。",
              "容量单位里大单位装得更多，换算时别把方向搞反。",
              sol, lv=lv)


def f_measure_cls(lv=1, v=None):
    """古代计量单位的分类"""
    v = v or rng.choice(["A", "B", "C", "D"])
    sets = {"长度": ["尺", "寸", "丈"], "容量": ["升", "斗", "石"], "质量": ["斤", "两"]}
    if v == "A":
        group, wrong = "长度", ["升", "斤", "石"]
    elif v == "B":
        group, wrong = "容量", ["尺", "斤", "两"]
    elif v == "C":
        group, wrong = "质量", ["尺", "升", "石"]
    else:
        group, wrong = "长度", ["斗", "两", "石"]
    correct = rng.choice(sets[group])
    others = [x for x in wrong if x != correct]
    bad = rng.sample(others, min(3, len(others)))
    listed = bad + [correct]
    rng.shuffle(listed)
    q = f"在「{'、'.join(listed)}」这些单位中，属于{group}单位的是（ ）"
    return mk_choice(q, correct, bad,
                     "量长度、量多少、称轻重，用的是不同的单位。",
                     "想一想这个单位是用来量长度、量容量还是称质量的。",
                     f"「{'、'.join(listed)}」中，属于{group}单位的是{correct}", lv=lv)


def f_measure_cmp(lv=1, v=None):
    """不同朝代的同一单位大小不同"""
    v = v or rng.choice(["A", "B", "C"])
    if v == "A":
        x = rng.choice([22, 23, 24])
        y = rng.choice([30, 31, 32])
        q = (f"秦朝的 1 尺约合 {x} 厘米，宋朝的 1 尺约合 {y} 厘米，"
             f"两个朝代的 1 尺相差约（ ）厘米")
        a = abs(y - x)
        sol = f"同一件东西在不同时代大小不同，{y}－{x}＝{a}（厘米）"
    elif v == "B":
        x = rng.choice([180, 200, 220])
        y = rng.choice([v for v in (200, 220, 240) if v != x])
        q = (f"秦代的 1 升约合 {x} 毫升，汉代的 1 升约合 {y} 毫升，"
             f"两个朝代的 1 升相差约（ ）毫升")
        a = abs(y - x)
        sol = f"容量单位在不同时代也不一样，{y}－{x}＝{a}（毫升）"
    else:
        x = rng.choice([240, 250, 260])
        y = rng.choice([480, 500, 520])
        q = (f"秦汉时期 1 斤约合 {x} 克，唐宋时期 1 斤约合 {y} 克，"
             f"唐宋时期 1 斤约合秦汉时期 1 斤的（ ）倍")
        a = y // x
        sol = f"质量单位也随时代变化，{y}÷{x}＝{a}（倍）"
    return mk("input", q, a,
              "古代同一个单位在不同朝代的大小并不相同。",
              "先看清题目里给的两个数，再作比较。",
              sol, lv=lv)


def f_market(lv=1, v=None):
    """度量衡的统一"""
    v = v or rng.choice(["A", "B", "C", "D", "E"])
    if v == "A":
        k = rng.randint(2, 9)
        q = f"按 1929 年《度量衡法》的规定，{k} 米 ＝（ ）市尺"
        a = k * 3
        sol = f"《度量衡法》规定 1 米 ＝ 3 市尺，{k}×3＝{a}（市尺）"
    elif v == "B":
        k = rng.randint(2, 9)
        q = f"按 1929 年《度量衡法》的规定，{k} 千克 ＝（ ）市斤"
        a = k * 2
        sol = f"《度量衡法》规定 1 千克 ＝ 2 市斤，{k}×2＝{a}（市斤）"
    elif v == "C":
        k = rng.randint(2, 9)
        q = f"按 1929 年《度量衡法》的规定，{k} 市斤合（ ）克"
        a = k * 500
        sol = f"1 市斤 ＝ 500 克，{k}×500＝{a}（克）"
    elif v == "D":
        q = "统一度量衡单位以后，人们在买卖东西时最直接的好处是（ ）"
        a = "便于公平交易"
        return mk_choice(q, a, ["便于计算", "便于记忆", "便于书写"],
                         "大家用同一把尺子、同一杆秤，才不会吃亏。",
                         "想一想买卖双方用同一个单位衡量，结果会怎样。",
                         f"度量衡统一以后，各地的度量标准相同，{a}", lv=lv)
    else:
        k = rng.randint(2, 9)
        q = f"按 1929 年《度量衡法》的规定，{k} 米合（ ）厘米"
        a = k * 100
        sol = f"1 米 ＝ 100 厘米，{k}×100＝{a}（厘米）"
    return mk("input", q, a,
              "按国家统一的法定计量单位去换算。",
              "先看清规定里给出的换算关系，再照着关系算。",
              sol, lv=lv)


def f_estimate(lv=2, v=None):
    """大数推算"""
    v = v or rng.choice(["A", "B", "C"])
    if v == "A":
        per = rng.randint(4, 60)
        k = rng.randint(1000, 9000)
        q = f"一张纸大约重 {per} 克，照这样估计，{k} 张纸大约重（ ）克"
        a = per * k
        sol = f"{k} 张约是 {k} 个一千份，{per}×{k}＝{a}（克）"
    elif v == "B":
        per = rng.randint(20, 90)
        k = rng.randint(100, 900)
        q = f"每本练习本大约重 {per} 克，{k} 本大约重（ ）克"
        a = per * k
        sol = f"{per}×{k}＝{a}（克）"
    else:
        per = rng.randint(2, 20)
        k = rng.randint(100, 900)
        q = f"每辆卡车能装 {per} 吨货物，{k} 辆卡车大约能装（ ）吨"
        a = per * k
        sol = f"{per}×{k}＝{a}（吨）"
    return mk("input", q, a,
              "先算出一小份是多少，再按份数推算。",
              "张数、书本数都可以看成整百整千来推算。",
              sol, lv=lv)


def f_life(lv=2, v=None):
    """大数在生活中的应用"""
    v = v or rng.choice(["A", "B", "C", "D"])
    if v == "A":
        n = rng.randint(100000, 9999999)
        q = f"某地有 {n} 人，省略万后面的尾数约是（ ）万人"
        a = _round_half_up(n, 10000)
        sol = f"{n} 省略万后面的尾数，约是 {a} 万人"
    elif v == "B":
        k = rng.randint(2, 90)
        n = k * 1000
        q = f"一条公路全长 {n} 米，合（ ）千米"
        a = k
        sol = f"1 千米 ＝ 1000 米，{n}÷1000＝{a}（千米）"
    elif v == "C":
        per = rng.randint(20, 900)
        h = rng.randint(4, 24)
        q = f"一台机器每小时生产 {per} 个零件，{h} 小时生产（ ）个"
        a = per * h
        sol = f"{per}×{h}＝{a}（个）"
    else:
        k = rng.randint(12, 9999)
        n = k * 10000
        q = f"某市有 {n} 人，改写成用「万」作单位的数是（ ）万人"
        a = k
        sol = f"{n} 去掉末尾四个 0 是 {k}，所以 {n}＝{k} 万人"
    return mk("input", q, a,
              "生活中的大数要按题目要求改写或求近似数。",
              "先分清用的是等号还是约等号，再照着做。",
              sol, lv=lv)


def f_scale(lv=1, v=None):
    """感受一万有多大"""
    v = v or rng.choice(["A", "B", "C", "D", "E"])
    if v == "A":
        c = rng.choice([200, 250, 400])
        k = rng.randint(10, 60)
        q = f"跑道一圈 {c} 米，{k} 圈是（ ）米"
        a = c * k
        sol = f"{c}×{k}＝{a}（米）"
    elif v == "B":
        t = rng.choice([2, 3, 4, 5])
        k = rng.randint(20, 90)
        q = f"每辆卡车能装 {t} 吨货物，{k} 辆卡车能装（ ）吨"
        a = t * k
        sol = f"{t}×{k}＝{a}（吨）"
    elif v == "C":
        p = rng.choice([50, 100, 200, 250])
        q = f"一万个乒乓球装在每箱装 {p} 个的箱子里，要（ ）个箱子"
        a = 10000 // p
        sol = f"10000÷{p}＝{a}（个）"
    elif v == "D":
        p = rng.choice([100, 150, 200, 300])
        k = rng.randint(10, 90)
        q = f"一本故事书大约 {p} 页，{k} 本共有（ ）页"
        a = p * k
        sol = f"{p}×{k}＝{a}（页）"
    else:
        q = "一万米合（ ）千米"
        a = 10
        sol = "1 千米 ＝ 1000 米，10000÷1000＝10（千米）"
    return mk("input", q, a,
              "用熟悉的、数量大的东西去比一比，就知道一万有多大。",
              "先把熟悉的数量算出来，再看一万是它的多少倍。",
              sol, lv=lv)


# ---------------------------------------------------------------- 拔高题（lv=3）
CN = ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十"]


def g_place_value4(lv=3):
    """框架 g_place_value 的精简版：干扰项只留三个，其余不变"""
    it = g_place_value()
    opts = list(it.get("opts") or [])
    if len(opts) > 4:
        right = opts[it["a"]]
        others = [o for o in opts if o != right]
        rng.shuffle(others)
        keep = others[:3] + [right]
        rng.shuffle(keep)
        base = it["sol"].split("。正确选项是“")[0]
        it["opts"] = keep
        it["a"] = keep.index(right)
        it["sol"] = base + "。正确选项是“" + right + "”，选第" + CN[it["a"]] + "项。"
        it["lv"] = lv
    return it
def g5_read(lv=3, v=None):
    """拔高：分级读数"""
    n = rng.randint(100000000, 9999999999)
    correct = cn_read(n)
    ds = [cn_read(n - 1), cn_read(n + 1)]
    if "零" in correct:
        ds.append(correct.replace("零", ""))
    else:
        ds.append(correct + "零")
    ds.append(cn_read(n + 2))
    q = f"{n} 读作（ ）"
    return mk_choice(q, correct, ds,
                     "亿级、万级、个级要一级一级地读。",
                     "每级末尾的零不读，中间的零只读一个。",
                     f"{n} 读作{correct}", lv=lv)


def g5_write(lv=3, v=None):
    """拔高：由读法写数"""
    n = rng.randint(100000000, 9999999999)
    read = cn_read(n)
    q = f"读作「{read}」的数是（ ）"
    return mk("input", q, n,
              "亿级、万级、个级分别写成数字再合起来。",
              "每四位一级，各级对齐了写。",
              f"{read}写作 {n}", lv=lv)


def g5_approx(lv=3, v=None):
    """拔高：省略尾数求近似数"""
    n = rng.randint(1000000, 9999999999)
    if rng.random() < 0.5:
        a = _round_half_up(n, 10000)
        d = (n // 1000) % 10
        q = f"{n} 省略万后面的尾数，约是（ ）万"
        tip = "满五进一" if d >= 5 else "不满五舍去"
        sol = f"{n} 省略万后面的尾数，千位上的数字是 {d}，{tip}，约是 {a} 万"
    else:
        a = _round_half_up(n, 100000000)
        d = (n // 10000000) % 10
        q = f"{n} 省略亿后面的尾数，约是（ ）亿"
        tip = "满五进一" if d >= 5 else "不满五舍去"
        sol = f"{n} 省略亿后面的尾数，千万位上的数字是 {d}，{tip}，约是 {a} 亿"
    return mk("input", q, a,
              "看省略尾数的最高位，满五进一不满五舍去。",
              "先分好级，再看要省略的那一位后面是几。",
              sol, lv=lv)


def g5_cmp(lv=3, v=None):
    """拔高：大数比较"""
    a = rng.randint(100000, 9999999999)
    b = rng.randint(100000, 9999999999)
    while a == b:
        b = rng.randint(100000, 9999999999)
    correct = "第一个数大" if a > b else "第二个数大"
    q = f"{a} 和 {b} 比较，（ ）"
    return mk_choice(q, correct,
                     ["第一个数大", "第二个数大", "两个数一样大"],
                     "先比位数，位数相同再从最高位比起。",
                     "从左往右一位一位地比，最先不一样的位就定了大小。",
                     f"{a} 和 {b} 比较，{correct}", lv=lv)


def g5_encode(lv=3, v=None):
    """拔高：身份证编码的每一位"""
    idnum, y, m, d, addr, seq = _make_idnum()
    q = f"身份证号 {idnum} 的出生日期码是 {y:04d}{m:02d}{d:02d}，它表示（ ）"
    correct = f"{y} 年 {m} 月 {d} 日"
    bad = [f"{m} 月 {d} 日 {y} 年", f"{d} 日 {m} 月 {y} 年", f"{y} 年 {d} 日 {m} 月"]
    return mk_choice(q, correct, bad,
                     "出生日期码的位数是固定的，要按位去读。",
                     "出生日期码依次是年份、月份、日期。",
                     f"身份证号 {idnum} 中 {y:04d}{m:02d}{d:02d} 是出生日期码，表示 {correct}",
                     lv=lv)


def g5_measure(lv=3, v=None):
    """拔高：古代度量衡换算"""
    v = v or rng.choice(["A", "B", "C", "D"])
    if v == "A":
        k = rng.randint(2, 9)
        q = f"1 尺 ＝ 10 寸，{k} 尺合（ ）寸"
        a = k * 10
        sol = f"1 尺 ＝ 10 寸，{k}×10＝{a}（寸）"
    elif v == "B":
        k = rng.randint(1, 9)
        q = f"1 斤 ＝ 16 两，{k * 16} 两合（ ）斤"
        a = k
        sol = f"1 斤 ＝ 16 两，{k * 16}÷16＝{a}（斤）"
    elif v == "C":
        k = rng.randint(2, 9)
        q = f"1 石 ＝ 10 斗，{k} 石合（ ）斗"
        a = k * 10
        sol = f"1 石 ＝ 10 斗，{k}×10＝{a}（斗）"
    else:
        k = rng.randint(2, 9)
        q = f"1 斗 ＝ 10 升，{k * 10} 升合（ ）斗"
        a = k
        sol = f"1 斗 ＝ 10 升，{k * 10}÷10＝{a}（斗）"
    return mk("input", q, a,
              "题目给出的换算关系就是解题的依据。",
              "往小的单位换要乘进率，往大的单位换要除以进率。",
              sol, lv=lv)


def g5_pos(lv=3, v=None):
    """拔高：数位与计数单位"""
    n = rng.randint(100000, 9999999999)
    ds = str(n)
    pos = rng.randint(0, len(ds) - 1)
    unit = POS_NAMES[pos]
    digit = ds[len(ds) - 1 - pos]
    q = f"在 {n} 中，{unit}位上的数字是（ ）"
    bad = rng.sample([d for d in "0123456789" if d != digit], 3)
    return mk_choice(q, digit, bad,
                     "先看清这个数有几位，再数出要问的那一位。",
                     "从右往左一位一位地数，注意数位名称。",
                     f"{n} 从右往左第 {pos + 1} 位是{unit}位，这一位上的数字是 {digit}",
                     lv=lv)


def g5_rewrite(lv=3, v=None):
    """拔高：用万或亿改写"""
    if rng.random() < 0.5:
        k = rng.randint(12, 9999)
        n = k * 10000
        q = f"把 {n} 改写成用「万」作单位的数是（ ）万"
        sol = f"{n} 去掉末尾四个 0 是 {k}，所以 {n}＝{k} 万"
    else:
        k = rng.randint(12, 9999)
        n = k * 100000000
        q = f"把 {n} 改写成用「亿」作单位的数是（ ）亿"
        sol = f"{n} 去掉末尾八个 0 是 {k}，所以 {n}＝{k} 亿"
    return mk("input", q, k,
              "去掉末尾的零，再在后面写上「万」或者「亿」。",
              "改写只改变写法，大小并没有变。",
              sol, lv=lv)


def g5_life(lv=3, v=None):
    """拔高：生活中的大数"""
    n = rng.randint(100000, 99999999)
    a = _round_half_up(n, 10000)
    q = f"某地有 {n} 人，省略万后面的尾数约是（ ）万人"
    return mk("input", q, a,
              "省略尾数看的是最高的那一位。",
              "满五进一不满五舍去。",
              f"{n} 省略万后面的尾数，约是 {a} 万人", lv=lv)


# ---------------------------------------------------------------- 25 关
def gen_a5_1():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_unit10(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_unit10(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_wan_left(lv=2, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_wan_left(lv=2, v="C")))
    out.append(_mk_uniq(lambda: g_place_value4(lv=3)))
    out.append(_mk_uniq(g_rewrite_wan))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(g_compare_big))
    out.append(_mk_uniq(lambda: g5_approx(lv=3)))
    return out


def gen_a5_2():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_place(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_place(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_high_place(lv=2, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_high_place(lv=2, v="B")))
    out.append(_mk_uniq(lambda: g_place_value4(lv=3)))
    out.append(_mk_uniq(lambda: f_pos_index(lv=3, v="A")))
    out.append(_mk_uniq(lambda: f_read(lv=3, v="A")))
    out.append(_mk_uniq(lambda: f_write(lv=3, v="A")))
    out.append(_mk_uniq(g_compare_big))
    return out


def gen_a5_3():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_scale(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_scale(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_scale(lv=2, v="C")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_scale(lv=2, v="D")))
    out.append(_mk_uniq(lambda: f_estimate(lv=3, v="A")))
    out.append(_mk_uniq(lambda: g_place_value4(lv=3)))
    out.append(_mk_uniq(lambda: f_read(lv=3, v="B")))
    out.append(_mk_uniq(g_compare_big))
    out.append(_mk_uniq(lambda: g5_approx(lv=3)))
    return out


def gen_a5_4():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_unit10(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_unit10(lv=1, v="C")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_high_place(lv=2, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_place(lv=2, v="B")))
    out.append(_mk_uniq(lambda: g_place_value4(lv=3)))
    out.append(_mk_uniq(g_rewrite_wan))
    out.append(_mk_uniq(lambda: f_read(lv=3, v="A")))
    out.append(_mk_uniq(lambda: g5_cmp(lv=3)))
    out.append(_mk_uniq(lambda: f_high_place(lv=3, v="B")))
    return out


def gen_a5_5():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_compose(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_read(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_group(lv=2, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_group(lv=2, v="B")))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(lambda: g5_write(lv=3)))
    out.append(_mk_uniq(lambda: f_group(lv=3, v="A")))
    out.append(_mk_uniq(lambda: g_place_value4(lv=3)))
    out.append(_mk_uniq(g_compare_big))
    return out


def gen_a5_6():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_zero_read(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_zero_read(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_read(lv=2, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_zero_read(lv=2, v="C")))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(lambda: f_write(lv=3, v="A")))
    out.append(_mk_uniq(lambda: f_group(lv=3, v="C")))
    out.append(_mk_uniq(lambda: g5_pos(lv=3)))
    out.append(_mk_uniq(lambda: g5_cmp(lv=3)))
    return out


def gen_a5_7():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_unit10(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_unit10(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_wan_left(lv=2, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_unit10(lv=2, v="C")))
    out.append(_mk_uniq(lambda: g_place_value4(lv=3)))
    out.append(_mk_uniq(g_rewrite_yi))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(g_compare_big))
    out.append(_mk_uniq(lambda: f_approx_yi(lv=3)))
    return out


def gen_a5_8():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_compose(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_group(lv=1, v="C")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_group(lv=2, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_group(lv=2, v="B")))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(lambda: g5_write(lv=3)))
    out.append(_mk_uniq(lambda: f_group(lv=3, v="C")))
    out.append(_mk_uniq(g_rewrite_yi))
    out.append(_mk_uniq(g_compare_big))
    return out


def gen_a5_9():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_high_place(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_high_place(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_pos_index(lv=2, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_pos_index(lv=2, v="B")))
    out.append(_mk_uniq(lambda: f_high_place(lv=3, v="A")))
    out.append(_mk_uniq(lambda: g_place_value4(lv=3)))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(lambda: g5_write(lv=3)))
    out.append(_mk_uniq(lambda: g5_approx(lv=3)))
    return out


def gen_a5_10():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_decimal(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_decimal(lv=1, v="C")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_decimal(lv=2, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_unit10(lv=2, v="B")))
    out.append(_mk_uniq(lambda: g_place_value4(lv=3)))
    out.append(_mk_uniq(lambda: f_decimal(lv=3, v="B")))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(g_compare_big))
    out.append(_mk_uniq(g_rewrite_wan))
    return out


def gen_a5_11():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_natural(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_natural(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_natural(lv=2, v="C")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_natural(lv=2, v="D")))
    out.append(_mk_uniq(lambda: f_natural(lv=3, v="A")))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(lambda: g5_write(lv=3)))
    out.append(_mk_uniq(lambda: g_place_value4(lv=3)))
    out.append(_mk_uniq(g_compare_big))
    return out


def gen_a5_12():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_approx_wan(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_approx_yi(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_approx_wan(lv=2, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_approx_yi(lv=2, v="B")))
    out.append(_mk_uniq(lambda: g5_approx(lv=3)))
    out.append(_mk_uniq(lambda: f_approx_wan(lv=3, v="A")))
    out.append(_mk_uniq(lambda: f_approx_yi(lv=3, v="B")))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(g_compare_big))
    return out


def gen_a5_13():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_rewrite_wan(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_rewrite_yi(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_symbol(lv=2, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_approx_wan(lv=2, v="A")))
    out.append(_mk_uniq(g_rewrite_wan))
    out.append(_mk_uniq(g_rewrite_yi))
    out.append(_mk_uniq(lambda: f_symbol(lv=3, v="B")))
    out.append(_mk_uniq(lambda: g5_approx(lv=3)))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    return out


def gen_a5_14():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_encode(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_encode(lv=1, v="D")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_encode(lv=2, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_encode(lv=2, v="C")))
    out.append(_mk_uniq(lambda: g5_encode(lv=3)))
    out.append(_mk_uniq(lambda: f_encode(lv=3, v="A")))
    out.append(_mk_uniq(lambda: g5_write(lv=3)))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(lambda: g_place_value4(lv=3)))
    return out


def gen_a5_15():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_code_design(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_code_design(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_code_design(lv=2, v="C")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_code_design(lv=2, v="D")))
    out.append(_mk_uniq(lambda: f_code_design(lv=3, v="A")))
    out.append(_mk_uniq(lambda: g5_encode(lv=3)))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(lambda: g5_write(lv=3)))
    out.append(_mk_uniq(lambda: g_place_value4(lv=3)))
    return out


def gen_a5_16():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_cmp(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_cmp(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_cmp(lv=2, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_cmp(lv=2, v="B")))
    out.append(_mk_uniq(g_compare_big))
    out.append(_mk_uniq(lambda: g5_cmp(lv=3)))
    out.append(_mk_uniq(lambda: f_cmp(lv=3, v="A")))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(lambda: g_place_value4(lv=3)))
    return out


def gen_a5_17():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_rewrite_wan(lv=1, v="C")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_rewrite_yi(lv=1, v="C")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_rewrite_wan(lv=2, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_rewrite_yi(lv=2, v="B")))
    out.append(_mk_uniq(g_rewrite_wan))
    out.append(_mk_uniq(g_rewrite_yi))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(lambda: g5_cmp(lv=3)))
    out.append(_mk_uniq(lambda: g5_approx(lv=3)))
    return out


def gen_a5_18():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_place(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_unit10(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_cmp(lv=2, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_approx_wan(lv=2, v="A")))
    out.append(_mk_uniq(lambda: g5_pos(lv=3)))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(lambda: g5_cmp(lv=3)))
    out.append(_mk_uniq(lambda: g5_approx(lv=3)))
    out.append(_mk_uniq(g_rewrite_yi))
    return out


def gen_a5_19():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_read(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_write(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_group(lv=2, v="C")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_high_place(lv=2, v="B")))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(lambda: g5_write(lv=3)))
    out.append(_mk_uniq(lambda: f_group(lv=3, v="C")))
    out.append(_mk_uniq(lambda: f_high_place(lv=3, v="A")))
    out.append(_mk_uniq(g_rewrite_yi))
    return out


def gen_a5_20():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_write(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_read(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_read(lv=2, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_write(lv=2, v="A")))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(lambda: g5_write(lv=3)))
    out.append(_mk_uniq(lambda: f_group(lv=3, v="A")))
    out.append(_mk_uniq(lambda: f_high_place(lv=3, v="A")))
    out.append(_mk_uniq(lambda: g_place_value4(lv=3)))
    return out


def gen_a5_21():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_life(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_life(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_life(lv=2, v="C")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_life(lv=2, v="D")))
    out.append(_mk_uniq(lambda: f_estimate(lv=3, v="C")))
    out.append(_mk_uniq(lambda: g5_approx(lv=3)))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(g_compare_big))
    out.append(_mk_uniq(lambda: g_place_value4(lv=3)))
    return out


def gen_a5_22():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_measure_len(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_measure_mass(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_measure_len(lv=2, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_measure_mass(lv=2, v="B")))
    out.append(_mk_uniq(lambda: g5_measure(lv=3, v="A")))
    out.append(_mk_uniq(lambda: g5_measure(lv=3, v="B")))
    out.append(_mk_uniq(lambda: f_measure_cap(lv=3, v="A")))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    out.append(_mk_uniq(lambda: g_place_value4(lv=3)))
    return out


def gen_a5_23():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_measure_cls(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_measure_cls(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_measure_cls(lv=2, v="C")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_measure_cap(lv=2, v="A")))
    out.append(_mk_uniq(lambda: f_measure_cls(lv=3, v="D")))
    out.append(_mk_uniq(lambda: g5_measure(lv=3, v="C")))
    out.append(_mk_uniq(lambda: g5_measure(lv=3, v="D")))
    out.append(_mk_uniq(lambda: f_measure_len(lv=3, v="C")))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    return out


def gen_a5_24():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_measure_cmp(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_measure_len(lv=1, v="C")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_measure_cmp(lv=2, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_measure_mass(lv=2, v="A")))
    out.append(_mk_uniq(lambda: f_measure_cmp(lv=3, v="C")))
    out.append(_mk_uniq(lambda: g5_measure(lv=3, v="A")))
    out.append(_mk_uniq(lambda: g5_measure(lv=3, v="B")))
    out.append(_mk_uniq(lambda: f_measure_cap(lv=3, v="C")))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    return out


def gen_a5_25():
    out = []
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_market(lv=1, v="A")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_market(lv=1, v="B")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_market(lv=2, v="C")))
    for _ in range(2):
        out.append(_mk_uniq(lambda: f_market(lv=2, v="E")))
    out.append(_mk_uniq(lambda: f_market(lv=3, v="D")))
    out.append(_mk_uniq(lambda: f_market(lv=3, v="A")))
    out.append(_mk_uniq(lambda: f_measure_cmp(lv=3, v="A")))
    out.append(_mk_uniq(g_compare_big))
    out.append(_mk_uniq(lambda: g5_read(lv=3)))
    return out


GENS = {
    "A5-1": gen_a5_1, "A5-2": gen_a5_2, "A5-3": gen_a5_3, "A5-4": gen_a5_4,
    "A5-5": gen_a5_5, "A5-6": gen_a5_6, "A5-7": gen_a5_7, "A5-8": gen_a5_8,
    "A5-9": gen_a5_9, "A5-10": gen_a5_10, "A5-11": gen_a5_11, "A5-12": gen_a5_12,
    "A5-13": gen_a5_13, "A5-14": gen_a5_14, "A5-15": gen_a5_15, "A5-16": gen_a5_16,
    "A5-17": gen_a5_17, "A5-18": gen_a5_18, "A5-19": gen_a5_19, "A5-20": gen_a5_20,
    "A5-21": gen_a5_21, "A5-22": gen_a5_22, "A5-23": gen_a5_23, "A5-24": gen_a5_24,
    "A5-25": gen_a5_25,
}


# ---------------------------------------------------------------- 补位题
def fill_lv1():
    return _mk_uniq(lambda: f_place(lv=1, v="B"))


def fill_lv2():
    return _mk_uniq(lambda: f_cmp(lv=2, v="B"))


def fill_lv3():
    return _mk_uniq(lambda: g5_pos(lv=3))


# ---------------------------------------------------------------- 独立复算
def _right(it):
    if it.get("type") != "choice":
        return None
    opts = it.get("opts") or []
    a = it.get("a")
    if not isinstance(a, int) or not (0 <= a < len(opts)):
        return None
    return str(opts[a])


def verify_item(it):
    """独立复算：只从题干重新解析数字并重算，不复用出题时的变量。
    返回 True=一致 / False=不一致 / None=本函数不覆盖该题型。"""
    q = it.get("q", "")
    a = it.get("a")
    t = it.get("type")
    r = _right(it)

    # ---- 数位题
    m = re.match(r"^在 (\d+) 中，([零一二三四五六七八九十百千万亿个]+)位上的数字是（ ）$", q)
    if not m:
        m = re.match(r"^数 (\d+) 的 ([零一二三四五六七八九十百千万亿个]+)位上是（ ）$", q)
    if m:
        n = int(m.group(1))
        unit = m.group(2)
        if unit not in STEM_UNIT:
            return None
        pos = STEM_UNIT[unit]
        ds = str(n)
        if pos >= len(ds):
            return None
        digit = ds[len(ds) - 1 - pos]
        opt_unit = "一" if unit in ("个", "一") else unit
        if r is not None:
            return r in (digit, f"{digit} 个 {opt_unit}")
        return a == int(digit)

    # ---- 计数单位换算
    m = re.match(r"^10 个([零一二三四五六七八九十百千万亿]+)是（ ）$", q)
    if m:
        return a == 10 * cn_to_num(m.group(1))
    m = re.match(r"^(\d+) 个([零一二三四五六七八九十百千万亿]+)是（ ）$", q)
    if m:
        return a == int(m.group(1)) * cn_to_num(m.group(2))
    m = re.match(r"^(\d+) 个([零一二三四五六七八九十百千万亿]+)是（ ）个([零一二三四五六七八九十百千万亿]+)$", q)
    if m:
        k = int(m.group(1))
        big, small = cn_to_num(m.group(2)), cn_to_num(m.group(3))
        if small == 0 or big % small:
            return None
        return a == k * (big // small)

    # ---- 万位、亿位的位置
    if re.match(r"^一个 \d+ 位数的万位在（ ）位的左边一位$", q):
        return r == "千位" if r is not None else None
    if re.match(r"^一个 \d+ 位数的亿位在（ ）位的左边一位$", q):
        return r == "千万位" if r is not None else None
    if re.match(r"^\d+ 的万位在（ ）位的左边一位$", q):
        return r == "千位" if r is not None else None

    # ---- 大数比较
    m = re.match(r"^(\d+) 和 (\d+) 比较，（ ）$", q)
    if not m:
        m = re.match(r"^(\d+) 与 (\d+) 相比，（ ）$", q)
    if m:
        x, y = int(m.group(1)), int(m.group(2))
        want = ("第一个数大" if x > y else
                ("第二个数大" if x < y else "两个数一样大"))
        return r == want if r is not None else None

    # ---- 用万、亿改写
    m = re.match(r"^(\d+) 改写成用「万」作单位的数是（ ）$", q)
    if m:
        return r == f"{int(m.group(1)) // 10000} 万" if r is not None else None
    m = re.match(r"^(\d+) 改写成用「亿」作单位的数是（ ）$", q)
    if m:
        return r == f"{int(m.group(1)) // 100000000} 亿" if r is not None else None
    m = re.match(r"^把 (\d+) 改写成用「万」作单位的数是（ ）万$", q)
    if m:
        return a == int(m.group(1)) // 10000
    m = re.match(r"^把 (\d+) 改写成用「亿」作单位的数是（ ）亿$", q)
    if m:
        return a == int(m.group(1)) // 100000000
    m = re.match(r"^(\d+) ＝（ ）万$", q)
    if m:
        return a == int(m.group(1)) // 10000
    m = re.match(r"^(\d+) ＝（ ）亿$", q)
    if m:
        return a == int(m.group(1)) // 100000000

    # ---- 省略尾数求近似数
    m = re.match(r"^(\d+) 省略万后面的尾数，约是（ ）万$", q)
    if not m:
        m = re.match(r"^省略 (\d+) 万后面的尾数，约是（ ）万$", q)
    if m:
        return a == _round_half_up(int(m.group(1)), 10000)
    m = re.match(r"^(\d+) 省略亿后面的尾数，约是（ ）亿$", q)
    if not m:
        m = re.match(r"^省略 (\d+) 亿后面的尾数，约是（ ）亿$", q)
    if m:
        return a == _round_half_up(int(m.group(1)), 100000000)
    m = re.match(r"^某地有 (\d+) 人，省略万后面的尾数约是（ ）万人$", q)
    if m:
        return a == _round_half_up(int(m.group(1)), 10000)

    # ---- 读数、写数
    m = re.match(r"^(\d+) 读作（ ）$", q)
    if not m:
        m = re.match(r"^下面的数 (\d+) 读作（ ）$", q)
    if m:
        return r == cn_read(int(m.group(1))) if r is not None else None
    m = re.match(r"^读作「(.+)」的数是（ ）$", q)
    if not m:
        m = re.match(r"^「(.+)」这个数写作（ ）$", q)
    if m:
        return a == cn_to_num(m.group(1))

    # ---- 最高位与数位顺序
    m = re.match(r"^一个 (\d+) 位数的最高位是（ ）$", q)
    if not m:
        m = re.match(r"^(\d+) 位数，它的最高位在（ ）上$", q)
    if m:
        k = int(m.group(1))
        if not (1 <= k <= len(POS_NAMES)):
            return None
        return r == POS_NAMES[k - 1] + "位" if r is not None else None
    m = re.match(r"^从右往左数，第 (\d+) 个数位是（ ）$", q)
    if not m:
        m = re.match(r"^从个位起数起，第 (\d+) 位是（ ）$", q)
    if m:
        p = int(m.group(1))
        if not (1 <= p <= len(POS_NAMES)):
            return None
        return r == POS_NAMES[p - 1] + "位" if r is not None else None

    # ---- 分级
    m = re.match(r"^(\d+) 的(万|个|亿)级上的数是（ ）$", q)
    if m:
        n = int(m.group(1))
        if m.group(2) == "万":
            return a == (n // 10000) % 10000
        if m.group(2) == "个":
            return a == n % 10000
        return a == n // 100000000

    # ---- 数的组成
    m = re.match(r"^(\d+) 个万、(\d+) 个千、(\d+) 个百和 (\d+) 个一组成的数是（ ）$", q)
    if m:
        v = (int(m.group(1)) * 10000 + int(m.group(2)) * 1000 +
             int(m.group(3)) * 100 + int(m.group(4)))
        return a == v
    m = re.match(r"^(\d+) 个亿、(\d+) 个万和 (\d+) 个千组成的数是（ ）$", q)
    if m:
        v = (int(m.group(1)) * 100000000 + int(m.group(2)) * 10000 +
             int(m.group(3)) * 1000)
        return a == v

    # ---- 十进制计数法
    m = re.match(r"^十进制计数法中，10 个([零一二三四五六七八九十百千万亿]+)是（ ）$", q)
    if m:
        return a == 10 * cn_to_num(m.group(1))
    m = re.match(r"^十进制计数法中，10 个([零一二三四五六七八九十百千万亿]+)合（ ）$", q)
    if m:
        return a == 10 * cn_to_num(m.group(1))
    if re.match(r"^.+?和.+?这两个相邻计数单位之间的进率是（ ）$", q):
        return a == 10

    # ---- 自然数
    m = re.match(r"^在 0、1、2、3、……、\d+ 这些数中，最小的自然数是（ ）$", q)
    if m:
        return a == 0
    m = re.match(r"^在 \d+ 只小鸟、\d+ 朵花和 \d+ 棵树上，数字 \d+ 都表示（ ）$", q)
    if m:
        return r == "个数" if r is not None else None
    m = re.match(r"^「第 \d+ 名」中的 \d+ 表示的是（ ）$", q)
    if m:
        return r == "顺序" if r is not None else None
    m = re.match(r"^\d+ 既可以表示 \d+ 个物体的个数，也可以表示排队的（ ）$", q)
    if m:
        return r == "顺序" if r is not None else None

    # ---- 零的读法
    m = re.match(r"^读 \d+ 时，中间的 0 的读法是（ ）$", q)
    if m:
        return r == "读作零" if r is not None else None
    m = re.match(r"^读 \d+ 时，末尾的 0 的读法是（ ）$", q)
    if m:
        return r == "不读" if r is not None else None
    m = re.match(r"^读 \d+ 时，中间连续的 0 的读法是（ ）$", q)
    if m:
        return r == "只读一个零" if r is not None else None

    # ---- 数字编码
    m = re.match(r"^身份证号 (\d+) 中的出生日期码表示（ ）$", q)
    if m:
        idnum = m.group(1)
        return r == (f"{idnum[6:10]} 年 {int(idnum[10:12])} 月 "
                     f"{int(idnum[12:14])} 日") if r is not None else None
    m = re.match(r"^身份证号 (\d+) 的出生日期码是 (\d{8})，它表示（ ）$", q)
    if m:
        b = m.group(2)
        return r == f"{b[:4]} 年 {int(b[4:6])} 月 {int(b[6:])} 日" if r is not None else None
    m = re.match(r"^身份证号 (\d+) 的前 6 位是 \d+，这 6 位表示（ ）$", q)
    if m:
        return r == "地址码" if r is not None else None
    m = re.match(r"^身份证号 (\d+) 的第 17 位上的数字是 (\d)，它表示（ ）$", q)
    if m:
        want = "男性" if int(m.group(2)) % 2 else "女性"
        return r == want if r is not None else None
    m = re.match(r"^身份证号 (\d+) 的最后一位是（ ）$", q)
    if m:
        return r == "校验码" if r is not None else None

    # ---- 设计编码方案
    m = re.match(r"^每个班用 (\d+) 位数字表示，班内序号用 (\d+) 位数字表示，这样一个学生的编号共（ ）位$", q)
    if m:
        return a == int(m.group(1)) + int(m.group(2))
    m = re.match(r"^要给学生编号，一共有 (\d+) 名学生，序号至少要用（ ）位$", q)
    if m:
        return a == len(str(int(m.group(1))))
    m = re.match(r"^一个日期用 (\d+) 位表示年份、(\d+) 位表示月份、(\d+) 位表示日期，一共需要（ ）位$", q)
    if m:
        return a == int(m.group(1)) + int(m.group(2)) + int(m.group(3))
    m = re.match(r"^身份证号中用 (\d+) 位表示地址码、(\d+) 位表示出生日期码、(\d+) 位表示顺序码、(\d+) 位表示校验码，共有（ ）位$", q)
    if m:
        return a == (int(m.group(1)) + int(m.group(2)) +
                     int(m.group(3)) + int(m.group(4)))

    # ---- 古代度量衡换算
    m = re.match(r"^1 (\S+) ＝ (\d+) (\S+)，(\d+) (\S+)合（ ）(\S+)$", q)
    if m:
        left, mul, right, k, q_unit, r_unit = m.groups()
        k, mul = int(k), int(mul)
        if q_unit == left and r_unit == right:
            return a == k * mul
        if q_unit == right and r_unit == left:
            if k % mul:
                return None
            return a == k // mul
        return None

    # ---- 不同朝代的单位大小
    m = re.match(r"^秦朝的 1 尺约合 (\d+) 厘米，宋朝的 1 尺约合 (\d+) 厘米，两个朝代的 1 尺相差约（ ）厘米$", q)
    if m:
        return a == abs(int(m.group(1)) - int(m.group(2)))
    m = re.match(r"^秦代的 1 升约合 (\d+) 毫升，汉代的 1 升约合 (\d+) 毫升，两个朝代的 1 升相差约（ ）毫升$", q)
    if m:
        return a == abs(int(m.group(1)) - int(m.group(2)))
    m = re.match(r"^秦汉时期 1 斤约合 (\d+) 克，唐宋时期 1 斤约合 (\d+) 克，唐宋时期 1 斤约合秦汉时期 1 斤的（ ）倍$", q)
    if m:
        x, y = int(m.group(1)), int(m.group(2))
        if y % x:
            return None
        return a == y // x

    # ---- 度量衡统一
    m = re.match(r"^按 1929 年《度量衡法》的规定，(\d+) 米 ＝（ ）市尺$", q)
    if m:
        return a == int(m.group(1)) * 3
    m = re.match(r"^按 1929 年《度量衡法》的规定，(\d+) 千克 ＝（ ）市斤$", q)
    if m:
        return a == int(m.group(1)) * 2
    m = re.match(r"^按 1929 年《度量衡法》的规定，(\d+) 市斤合（ ）克$", q)
    if m:
        return a == int(m.group(1)) * 500
    m = re.match(r"^按 1929 年《度量衡法》的规定，(\d+) 米合（ ）厘米$", q)
    if m:
        return a == int(m.group(1)) * 100
    if re.match(r"^统一度量衡单位以后.*（ ）$", q):
        return r == "便于公平交易" if r is not None else None

    # ---- 单位分类
    m = re.match(r"^在「(.+)」这些单位中，属于(长度|容量|质量)单位的是（ ）$", q)
    if m:
        if r is None:
            return None
        groups = {"长度": {"尺", "寸", "丈"}, "容量": {"升", "斗", "石"},
                  "质量": {"斤", "两"}}
        listed = set(m.group(1).split("、"))
        hit = [u for u in listed if u in groups[m.group(2)]]
        return len(hit) == 1 and r == hit[0]

    # ---- 大数推算与生活应用
    m = re.match(r"^一张纸大约重 (\d+) 克，照这样估计，(\d+) 张纸大约重（ ）克$", q)
    if m:
        return a == int(m.group(1)) * int(m.group(2))
    m = re.match(r"^每本练习本大约重 (\d+) 克，(\d+) 本大约重（ ）克$", q)
    if m:
        return a == int(m.group(1)) * int(m.group(2))
    m = re.match(r"^每辆卡车能装 (\d+) 吨货物，(\d+) 辆卡车大约能装（ ）吨$", q)
    if m:
        return a == int(m.group(1)) * int(m.group(2))
    m = re.match(r"^跑道一圈 (\d+) 米，(\d+) 圈是（ ）米$", q)
    if m:
        return a == int(m.group(1)) * int(m.group(2))
    m = re.match(r"^每辆卡车能装 (\d+) 吨货物，(\d+) 辆卡车能装（ ）吨$", q)
    if m:
        return a == int(m.group(1)) * int(m.group(2))
    m = re.match(r"^一万个乒乓球装在每箱装 (\d+) 个的箱子里，要（ ）个箱子$", q)
    if m:
        return a == 10000 // int(m.group(1))
    m = re.match(r"^一本故事书大约 (\d+) 页，(\d+) 本共有（ ）页$", q)
    if m:
        return a == int(m.group(1)) * int(m.group(2))
    if q == "一万米合（ ）千米":
        return a == 10
    m = re.match(r"^一条公路全长 (\d+) 米，合（ ）千米$", q)
    if m:
        return a == int(m.group(1)) // 1000
    m = re.match(r"^一台机器每小时生产 (\d+) 个零件，(\d+) 小时生产（ ）个$", q)
    if m:
        return a == int(m.group(1)) * int(m.group(2))
    m = re.match(r"^某市有 (\d+) 人，改写成用「万」作单位的数是（ ）万人$", q)
    if m:
        return a == int(m.group(1)) // 10000

    # ---- 改写与近似数的符号
    m = re.match(r"^把 (\d+) 改写成用「万」作单位的数，中间用（ ）连接$", q)
    if m:
        return r == "＝" if r is not None else None
    m = re.match(r"^把 (\d+) 省略万后面的尾数，中间用（ ）连接$", q)
    if m:
        return r == "≈" if r is not None else None

    return None


if __name__ == "__main__":
    build("A5", 25, "五 多位数的认识", "P67–P93", "questions_unit05.json",
          GENS, seed=20260501, title="苏教版四年级数学 · 上册第 5 单元",
          fillers={1: [fill_lv1], 2: [fill_lv2], 3: [fill_lv3]},
          verifier=verify_item)
