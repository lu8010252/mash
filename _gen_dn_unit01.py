# -*- coding: utf-8 -*-
"""下册第 1 单元《认识多位数》题库生成器

结构：每关 13 题 ＝ 基础 4 题（lv=1）＋ 中等 4 题（lv=2）＋ 拔高 5 题（lv=3）。

纪律：
  * 答案一律由 Python 计算后写入 JSON，不手写答案、不把表达式当答案。
  * 每题都带 hint / hint2 / sol；提示语里不出现任何阿拉伯数字（防泄题）。
  * 汉字读法全部用汉字（不出现「5 百 6 十 8」这种混写）；万级最高位是「一十」时
    写成「十万」「十三万」这样的规范形式。
  * 四舍五入用整数运算（(n + base // 2) // base），不用 Python 的 round（银行家舍入）。
  * 改写用等号、求近似数用约等号，题干要能看出是改写还是求近似数。
  * verify_item 只从题干重新解析并复算，覆盖率必须百分之百（未覆盖 0 题）。
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gen_common import mk, mk_choice, build, rng, TARGET_LV

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_FILE = os.path.join(ROOT, "questions", "questions_dn_unit01.json")

# ---------------------------------------------------------------- 汉字与数位
CN_DIGIT = "零一二三四五六七八九"
CN_NUM = {"零": 0, "一": 1, "二": 2, "三": 3, "四": 4,
          "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
CN_SMALL = {"十": 10, "百": 100, "千": 1000}
CN_BIG = {"万": 10000, "亿": 100000000}

# 数位名称（从右往左）
POS = ["个", "十", "百", "千", "万", "十万", "百万", "千万",
       "亿", "十亿", "百亿", "千亿"]

# 计数单位（名称 → 大小）
UNIT = [("一", 1), ("十", 10), ("百", 100), ("千", 1000), ("万", 10000),
        ("十万", 100000), ("百万", 1000000), ("千万", 10000000),
        ("亿", 100000000)]
UNIT_VAL = dict(UNIT)

# 常用提示语（不能出现阿拉伯数字）
H_POS = "先看清这个数有几位，再从右边数出要问的那一位。"
H_POS2 = "数位从右往左一位一位地排，越往左数位越高。"
H_RATE = "相邻两个计数单位之间的进率是十。"
H_RATE2 = "每相邻两个计数单位之间的进率都是十。"
H_CNT = "先看这个数里有几个这样的计数单位。"
H_CNT2 = "用这个计数单位去数一数。"
H_CMP = "先比位数，位数相同再从最高位比起。"
H_CMP2 = "从左往右一位一位地比，最先不一样的位就定了大小。"
H_APX = "看省略尾数的最高位，满五进一不满五舍去。"
H_APX2 = "先找到要省略的那一位，再看它后面那一位是几。"
H_RW = "改写只是写法变了，大小并没有变。"
H_RW2 = "去掉末尾的零，再在后面写上「万」或者「亿」。"
H_SYM = "写法变了和大小变了，用的符号不一样。"
H_SYM2 = "要想清楚两个数的大小有没有变。"
H_READ = "先分级，再按级读，每级末尾的零不读，中间的零只读一个。"
H_READ2 = "万级按个级的读法读，再在后面添上「万」。"
H_WRITE = "读数用汉字，写数用数字，要按级写。"
H_WRITE2 = "把读法分成亿级、万级、个级，分别写成数字再合起来。"
H_GROUP = "从右往左每四位一级，先分好级再看。"
H_GROUP2 = "亿级、万级、个级各管四位数字。"
H_ZERO = "要分清是在一级的末尾，还是在级的中间。"
H_ZERO2 = "每一级末尾的那一位和中间的几位，读法不一样。"
H_CODE = "身份证号每一位都有固定的含义，要按段去读。"
H_CODE2 = "身份证号的各段分别管着不同的信息。"
H_DESIGN = "设计编码要先想清楚要表达哪些信息，再分配位数。"
H_DESIGN2 = "每一段信息占几位，把各段的位数加起来。"
H_BIN = "二进制只有两个数字，逢二进一。"
H_BIN2 = "二进制的进率是二，不是十。"
H_ORDER = "数位是一个挨一个排着的，记住相邻两位的次序。"
H_ORDER2 = "数位从右往左排，每四位就是一级。"


# ---------------------------------------------------------------- 读数与四舍五入
def _read_group(x, lead_zero=False):
    """读一个级（0~9999）：末尾的零不读，中间的零只读一个。
    lead_zero=True 表示本级前面已经说过一个级间零，此时「一十」的「一」不能省。"""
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
        if v == 1 and u == "十" and not out and not lead_zero:
            out += "十"
        else:
            out += CN_DIGIT[v] + u
    return out


def cn_read(n):
    """整数 → 规范的汉字读法（亿级读「亿」，万级读「万」）。"""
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
            out += _read_group(wan, lead_zero=True) + "万"
        else:
            out += _read_group(wan) + "万"
    if ge:
        if (yi or wan) and ge < 1000:
            out += "零"
            out += _read_group(ge, lead_zero=True)
        else:
            out += _read_group(ge)
    return out


def cn_to_num(s):
    """汉字读法 → 整数（verify_item 独立复算用）。"""
    total = section = num = 0
    for ch in s:
        if ch in CN_NUM:
            num = CN_NUM[ch]
        elif ch in CN_SMALL:
            u = CN_SMALL[ch]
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


def round_half_up(n, base):
    """四舍五入（满五进一，不满五舍去）；base 必须是十的幂且不小于十。"""
    return (n + base // 2) // base


def to_bin(d):
    return format(d, "b")


# ---------------------------------------------------------------- 题目去重
_USED = set()


def _key(it):
    return re.sub(r"\s+", "", it.get("q", "")) + "|" + "|".join(
        str(o) for o in (it.get("opts") or []))


def U(factory, tries=80):
    """生成一道题；题干（连同选项）与前面的题重复时换参数重试。"""
    for _ in range(tries):
        it = factory()
        if it is None:
            continue
        k = _key(it)
        if k not in _USED:
            _USED.add(k)
            return it
    raise SystemExit("无法生成不重复的题目")


def _rand_num(digits, zero=False):
    """digits 位数（首位非零）的整数；zero=True 时中间放一个 0。"""
    n = rng.randint(10 ** (digits - 1), 10 ** digits - 1)
    if zero:
        ds = list(str(n))
        ds[rng.randint(1, digits - 2)] = "0"
        n = int("".join(ds))
    return n


def _pick_bad(cands, correct, k=3):
    out = []
    for c in cands:
        if c != correct and c not in out:
            out.append(c)
    rng.shuffle(out)
    return out[:k]


def _read_bad(n, correct):
    """读数题的干扰项：漏读零、多读零、级名错、一十不规范等。"""
    out = []
    if "零" in correct:
        out.append(correct.replace("零", ""))
    else:
        out.append(correct + "零")
    out.append(correct.replace("万", "千"))
    if "一十" in correct:
        out.append(correct.replace("一十", "十"))
    else:
        m = re.search(r"十[零一二三四五六七八九]*[万亿]", correct)
        if m:
            out.append(correct[:m.start()] + "一" + correct[m.start():])
    out.append(cn_read(n + 1))
    if n > 1:
        out.append(cn_read(n - 1))
    res = []
    for d in out:
        if d != correct and d not in res:
            res.append(d)
    return res[:3]


def _make_idnum():
    """生成一个校验位正确的十八位身份证号。"""
    addr = rng.choice(["320106", "110108", "310104", "510107", "440305", "320111"])
    y = rng.randint(1920, 2015)
    m = rng.randint(1, 12)
    d = rng.randint(1, 28)
    seq = rng.randint(1, 999)
    body = addr + f"{y:04d}{m:02d}{d:02d}{seq:03d}"
    w = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mp = "10X98765432"
    s = sum(int(body[i]) * w[i] for i in range(17))
    return body + mp[s % 11]


# ================================================================ 基础题型
def q_digit(lv=1):
    """某数位上的数字"""
    n = _rand_num(rng.choice([6, 7, 8, 9, 10, 11, 12]))
    pos = rng.randrange(len(POS))
    while pos >= len(str(n)):
        pos = rng.randrange(len(POS))
    digit = int(str(n)[len(str(n)) - 1 - pos])
    return mk("input",
              f"{n} 的{POS[pos]}位上的数字是（ ）", digit,
              H_POS, H_POS2,
              f"{n} 从右往左数，第 {pos + 1} 位是{POS[pos]}位，这一位上的数字是 {digit}",
              lv=lv)


def q_digit_choice(lv=2):
    """分级后某一位上的数字（选择）"""
    n = _rand_num(rng.choice([9, 10, 11, 12]))
    pos = rng.randrange(1, len(str(n)))
    digit = str(n)[len(str(n)) - 1 - pos]
    correct = digit
    bad = [d for d in "0123456789" if d != digit]
    rng.shuffle(bad)
    return mk_choice(f"把 {n} 分级后，{POS[pos]}位上的数字是（ ）", correct, bad[:3],
                     H_GROUP, H_GROUP2,
                     f"{n} 分级后，{POS[pos]}位上的数字是 {digit}", lv=lv)


def q_howmany(lv=1, unit=None):
    """这个数相当于多少个某个计数单位"""
    u = unit or rng.choice(["万", "十万", "百万", "千万", "亿"])
    v = UNIT_VAL[u]
    k = rng.randint(2, 99)
    n = k * v
    return mk("input",
              f"{n} 是（ ）个{u}", k,
              H_CNT, H_CNT2,
              f"1 个{u}是 {v}，{n}÷{v}＝{k}，所以 {n} 是 {k} 个{u}", lv=lv)


def q_x10(lv=1, unit=None):
    """相邻计数单位之间的进率"""
    u = unit or rng.choice([x for x, _ in UNIT])
    v = UNIT_VAL[u]
    return mk("input",
              f"10 个{u}合起来是（ ）", 10 * v,
              H_RATE, H_RATE2,
              f"每相邻两个计数单位之间的进率是 10，10 个{u}是 {10 * v}", lv=lv)


def q_convert(lv=2, ua=None, ub=None):
    """大计数单位换成小计数单位"""
    order = ["一", "十", "百", "千", "万", "十万", "百万", "千万", "亿"]
    if ua is None:
        i = rng.randrange(1, len(order) - 1)
        ua, ub = order[i], order[rng.randrange(0, i)]
    a, b = UNIT_VAL[ua], UNIT_VAL[ub]
    k = rng.randint(2, 9)
    if a % b:
        return None
    return mk("input",
              f"{k} 个{ua}是（ ）个{ub}", k * (a // b),
              "大单位换成小单位要乘进率。",
              "先想清楚一个大的计数单位里有几个小的计数单位。",
              f"1 个{ua}是 {a // b} 个{ub}，{k} 个{ua}是 {k * (a // b)} 个{ub}", lv=lv)


def q_sum_units(lv=2, ua=None, ub=None):
    """两个计数单位的和"""
    ua = ua or rng.choice(["万", "十万", "百万", "千万", "亿"])
    ub = ub or rng.choice(["万", "十万", "百万", "千万", "亿"])
    a, b = UNIT_VAL[ua], UNIT_VAL[ub]
    k, l = rng.randint(1, 9), rng.randint(1, 9)
    return mk("input",
              f"{k} 个{ua}和{l} 个{ub}合起来是（ ）", k * a + l * b,
              "把两部分按数位合起来。",
              "先算出每一部分是多少，再相加。",
              f"{k} 个{ua}是 {k * a}，{l} 个{ub}是 {l * b}，"
              f"{k * a}＋{l * b}＝{k * a + l * b}", lv=lv)


def q_compose3(lv=1, units=None):
    """三个计数单位组成的数"""
    us = units or rng.sample(["万", "十万", "百万", "千万", "亿"], 3)
    ns = [rng.randint(1, 9) for _ in range(3)]
    val = sum(ns[i] * UNIT_VAL[us[i]] for i in range(3))
    return mk("input",
              f"由 {ns[0]} 个{us[0]}、{ns[1]} 个{us[1]}和 {ns[2]} 个{us[2]}组成的数是（ ）", val,
              "组成一个数，就是把各数位上的数合起来。",
              "先想清楚每个计数单位对应哪一位。",
              f"{ns[0]} 个{us[0]}是 {ns[0] * UNIT_VAL[us[0]]}，"
              f"{ns[1]} 个{us[1]}是 {ns[1] * UNIT_VAL[us[1]]}，"
              f"{ns[2]} 个{us[2]}是 {ns[2] * UNIT_VAL[us[2]]}，合起来是 {val}", lv=lv)


def q_compose4(lv=2, units=None):
    """四个计数单位组成的数"""
    us = units or rng.sample(["万", "十万", "百万", "千万", "亿"], 4)
    ns = [rng.randint(1, 9) for _ in range(4)]
    val = sum(ns[i] * UNIT_VAL[us[i]] for i in range(4))
    return mk("input",
              f"由 {ns[0]} 个{us[0]}、{ns[1]} 个{us[1]}、{ns[2]} 个{us[2]}"
              f"和 {ns[3]} 个{us[3]}组成的数是（ ）", val,
              "组成一个数，就是把各数位上的数合起来。",
              "先想清楚每个计数单位对应哪一位。",
              f"{ns[0]} 个{us[0]}是 {ns[0] * UNIT_VAL[us[0]]}，"
              f"{ns[1]} 个{us[1]}是 {ns[1] * UNIT_VAL[us[1]]}，"
              f"{ns[2]} 个{us[2]}是 {ns[2] * UNIT_VAL[us[2]]}，"
              f"{ns[3]} 个{us[3]}是 {ns[3] * UNIT_VAL[us[3]]}，合起来是 {val}", lv=lv)


def q_compose_yi(lv=3):
    """由亿、万、千三部分组成的数"""
    a, b, c = rng.randint(1, 9), rng.randint(0, 9), rng.randint(0, 9)
    val = a * 100000000 + b * 10000 + c * 1000
    return mk("input",
              f"一个数由 {a} 个亿、{b} 个万和 {c} 个千组成，这个数写作（ ）", val,
              "先想清楚亿、万、千各对应哪一位。",
              "亿级上的数乘一亿，万级上的数乘一万，再加起来。",
              f"{a} 个亿是 {a * 100000000}，{b} 个万是 {b * 10000}，"
              f"{c} 个千是 {c * 1000}，合起来是 {val}", lv=lv)


def q_level(lv=2, level=None):
    """某一级上的数"""
    lv_name = level or rng.choice(["个级", "万级", "亿级"])
    if lv_name == "个级":
        n = _rand_num(rng.choice([6, 7, 8, 9]))
        a = n % 10000
    elif lv_name == "万级":
        n = _rand_num(rng.choice([6, 7, 8, 9, 10]))
        a = (n // 10000) % 10000
    else:
        n = _rand_num(rng.choice([9, 10, 11, 12]))
        a = n // 100000000
    if a == 0:
        return None
    return mk("input",
              f"{n} 的{lv_name}上的数是（ ）", a,
              H_GROUP, H_GROUP2,
              f"{n} 分级后，{lv_name}上的数是 {a}", lv=lv)


def q_read(lv=1, digits=8, zero=False, phr=0):
    """读数（选择）"""
    n = _rand_num(digits, zero)
    correct = cn_read(n)
    bad = _read_bad(n, correct)
    if len(bad) < 3:
        return None
    q = f"{n} 的读法是（ ）" if phr == 0 else f"用汉字读出 {n} 是（ ）"
    return mk_choice(q, correct, bad, H_READ, H_READ2,
                     f"{n} 读作{correct}", lv=lv)


def q_write(lv=2, digits=9, zero=False, phr=0):
    """写数（读法写成数字）"""
    n = _rand_num(digits, zero)
    read = cn_read(n)
    q = f"「{read}」写成数字是（ ）" if phr == 0 else \
        f"「{read}」这个数用阿拉伯数字写出来是（ ）"
    return mk("input", q, n,
              H_WRITE, H_WRITE2,
              f"{read}写作 {n}", lv=lv)


def q_zero_read(lv=2, kind=None):
    """零的读法规则"""
    kind = kind or rng.choice(["中间", "末尾", "连续"])
    if kind == "中间":
        head = rng.randint(10, 99)
        c3 = rng.randint(1, 9)
        c5 = rng.randint(1, 9)
        c6 = rng.randint(1, 9)
        n = head * 10000 + c3 * 1000 + c5 * 10 + c6
        correct = "读作零"
        bad = ["不读出来", "读成两个零", "读作无"]
        sol = f"{n} 的个级中间有一个 0，读的时候要读出来，读作零"
    elif kind == "末尾":
        n = rng.randint(10001, 99999) * 10
        correct = "不读"
        bad = ["要读出来", "只读一个零", "读作十"]
        sol = f"{n} 末尾的 0 在个级的最后一位，读的时候不读出来"
    else:
        head = rng.randint(10, 99)
        c3 = rng.randint(1, 9)
        c6 = rng.randint(1, 9)
        n = head * 10000 + c3 * 1000 + c6
        correct = "只读一个零"
        bad = ["都读出来", "都不读", "读成两个零"]
        sol = f"{n} 中间连续的 0 只读一个零"
    return mk_choice(f"读 {n} 时，{kind}的零读作（ ）", correct, bad,
                     H_ZERO, H_ZERO2, sol, lv=lv)


def q_cmp_symbol(lv=1, same_digits=True):
    """用符号连接两个大数"""
    if same_digits:
        d = rng.choice([7, 8, 9, 10, 11, 12])
        a = _rand_num(d)
        b = _rand_num(d)
        while b == a:
            b = _rand_num(d)
    else:
        a = _rand_num(rng.choice([6, 7, 8]))
        b = _rand_num(rng.choice([9, 10, 11, 12]))
    correct = "＞" if a > b else ("＜" if a < b else "＝")
    return mk_choice(f"{a} 和 {b} 中间应填（ ）", correct,
                     ["＞", "＜", "＝"],
                     H_CMP, H_CMP2,
                     f"{a} 和 {b} 比较，中间应填{correct}", lv=lv)


def q_which_larger(lv=2):
    """四个数中哪个最大（题干里带上四个数，便于独立复算）"""
    base = _rand_num(rng.choice([7, 8, 9]))
    cands = {base}
    guard = 0
    while len(cands) < 4 and guard < 200:
        guard += 1
        v = base + rng.randint(-999, 999)
        if v > 0:
            cands.add(v)
    cands = sorted(cands)[:4]
    correct = str(max(cands))
    bad = [str(x) for x in cands if str(x) != correct]
    q = "在 " + "、".join(str(x) for x in cands) + " 中，最大的数是（ ）"
    return mk_choice(q, correct, bad,
                     H_CMP, H_CMP2,
                     f"这四个数中最大的是 {correct}", lv=lv)


def q_which_bigger(lv=3):
    """两个数中较大的那个"""
    d = rng.choice([8, 9, 10, 11, 12])
    a = _rand_num(d)
    b = _rand_num(d)
    while b == a:
        b = _rand_num(d)
    correct = str(max(a, b))
    bad = _pick_bad([str(x) for x in (a - 1, b + 1, a + 10, b - 10)],
                     correct, 3)
    return mk_choice(f"{a} 和 {b} 中，较大的数是（ ）", correct, bad,
                     H_CMP, H_CMP2,
                     f"{a} 和 {b} 相比，较大的是 {correct}", lv=lv)


def q_approx_wan(lv=1, tail=None):
    """省略万后面的尾数"""
    if tail is None:
        n = rng.randint(1000000, 99999999)
    else:
        n = rng.randint(100, 9999) * 10000 + tail
    a = round_half_up(n, 10000)
    return mk("input",
              f"求 {n} 的近似数（精确到万位）是（ ）万", a,
              H_APX, H_APX2,
              f"{n} 省略万后面的尾数，千位上的数字是 {(n // 1000) % 10}，"
              f"满五进一不满五舍去，约是 {a} 万", lv=lv)


def q_approx_yi(lv=2):
    """省略亿后面的尾数"""
    n = rng.randint(100000000, 99999999999)
    a = round_half_up(n, 100000000)
    return mk("input",
              f"求 {n} 的近似数（精确到亿位）是（ ）亿", a,
              H_APX, H_APX2,
              f"{n} 省略亿后面的尾数，千万位上的数字是 {(n // 10000000) % 10}，"
              f"满五进一不满五舍去，约是 {a} 亿", lv=lv)


def q_approx_qian(lv=2):
    """省略千后面的尾数"""
    n = rng.randint(100000, 99999999)
    a = round_half_up(n, 1000)
    return mk("input",
              f"求 {n} 的近似数（精确到千位）是（ ）千", a,
              H_APX, H_APX2,
              f"{n} 省略千后面的尾数，百位上的数字是 {(n // 100) % 10}，"
              f"满五进一不满五舍去，约是 {a} 千", lv=lv)


def q_rewrite_wan1(lv=1):
    """改写成用「万」作单位的数"""
    k = rng.randint(12, 9999)
    n = k * 10000
    return mk("input",
              f"把 {n} 改写成用「万」作单位的数是（ ）万", k,
              H_RW, H_RW2,
              f"{n} 去掉末尾四个 0 是 {k}，所以 {n}＝{k} 万", lv=lv)


def q_rewrite_wan2(lv=2):
    """改写成用「万」作单位的数（另一种说法）"""
    k = rng.randint(12, 9999)
    n = k * 10000
    return mk("input",
              f"{n} 用「万」作单位改写是（ ）万", k,
              H_RW, H_RW2,
              f"{n} 去掉末尾四个 0 是 {k}，所以 {n}＝{k} 万", lv=lv)


def q_rewrite_yi1(lv=1):
    """改写成用「亿」作单位的数"""
    k = rng.randint(12, 9999)
    n = k * 100000000
    return mk("input",
              f"把 {n} 改写成用「亿」作单位的数是（ ）亿", k,
              H_RW, H_RW2,
              f"{n} 去掉末尾八个 0 是 {k}，所以 {n}＝{k} 亿", lv=lv)


def q_rewrite_yi2(lv=2):
    """改写成用「亿」作单位的数（另一种说法）"""
    k = rng.randint(12, 9999)
    n = k * 100000000
    return mk("input",
              f"{n} 用「亿」作单位改写是（ ）亿", k,
              H_RW, H_RW2,
              f"{n} 去掉末尾八个 0 是 {k}，所以 {n}＝{k} 亿", lv=lv)


def q_sym_rewrite(lv=2):
    """改写用等号（数字取整万数，改写才成立）"""
    k = rng.randint(12, 9999)
    n = k * 10000
    return mk_choice(f"把 {n} 改写成用「万」作单位的数，中间用（ ）连接", "＝",
                     ["≈", "＜", "＞"],
                     H_SYM, H_SYM2,
                     f"改写只是写法变了，大小没有变，所以 {n}＝{k} 万", lv=lv)


def q_sym_rewrite_yi(lv=2):
    """改写成用「亿」作单位的数，中间用等号"""
    k = rng.randint(12, 9999)
    n = k * 100000000
    return mk_choice(f"把 {n} 改写成用「亿」作单位的数，中间用（ ）连接", "＝",
                     ["≈", "＜", "＞"],
                     H_SYM, H_SYM2,
                     f"改写只是写法变了，大小没有变，所以 {n}＝{k} 亿", lv=lv)


def q_rewrite_choice_yi(lv=3):
    """改写成用「亿」作单位的数（选择）"""
    k = rng.randint(12, 9999)
    n = k * 100000000
    correct = f"{k} 亿"
    bad = _pick_bad([f"{k + 1} 亿", f"{k - 1} 亿", f"{n // 10000} 万",
                     f"{k} 万"], correct, 3)
    return mk_choice(f"把 {n} 改写成用「亿」作单位的数是（ ）", correct, bad,
                     H_RW, H_RW2,
                     f"{n}＝{k}×100000000＝{k} 亿", lv=lv)


def q_sym_approx(lv=2):
    """求近似数用约等号"""
    n = rng.randint(120000, 99999999)
    return mk_choice(f"求 {n} 的近似数（精确到万位），中间用（ ）连接", "≈",
                     ["＝", "＜", "＞"],
                     H_SYM, H_SYM2,
                     f"省略尾数得到的是近似数，大小变了，所以 {n}≈{round_half_up(n, 10000)} 万",
                     lv=lv)


def q_rewrite_choice(lv=3):
    """改写成用「万」作单位的数（选择）"""
    k = rng.randint(12, 9999)
    n = k * 10000
    correct = f"{k} 万"
    bad = _pick_bad([f"{k + 1} 万", f"{k - 1} 万", f"{n // 1000} 千",
                     f"{k} 千", f"{k * 10} 万"], correct, 3)
    return mk_choice(f"把 {n} 改写成用「万」作单位的数是（ ）", correct, bad,
                     H_RW, H_RW2,
                     f"{n}＝{k}×10000＝{k} 万", lv=lv)


def q_approx_choice(lv=3):
    """省略万后面的尾数（选择）"""
    n = rng.randint(100000, 99999999)
    a = round_half_up(n, 10000)
    correct = f"{a} 万"
    bad = _pick_bad([f"{a + 1} 万", f"{a - 1} 万", f"{n // 10000} 万",
                     f"{n // 1000} 千"], correct, 3)
    return mk_choice(f"把 {n} 省略万后面的尾数，它的近似数是（ ）", correct, bad,
                     H_APX, H_APX2,
                     f"{n} 省略万后面的尾数约是{correct}", lv=lv)


def q_approx_meaning(lv=1):
    """近似数的含义"""
    n = rng.randint(100000, 99999999)
    m = round_half_up(n, 10000) * 10000
    return mk_choice(f"{n} ≈ {m}，右边的数是左边的数的（ ）", "近似数",
                     ["准确数", "倍数", "商"],
                     "省略尾数以后，得到的数和原来的数并不完全一样大。",
                     "这种数表示的是大概的多少，和准确的值不一样。",
                     f"{m} 是 {n} 的近似数，两者很接近，但并不完全相等", lv=lv)


def q_nearest_wan(lv=2):
    """与某个数最接近的整万数"""
    n = rng.randint(10000, 99999999)
    a = round_half_up(n, 10000)
    return mk("input",
              f"下面各数中，与 {n} 最接近的整万数是（ ）万", a,
              H_APX, H_APX2,
              f"{n} 省略万后面的尾数约是 {a} 万，也就是 {a * 10000}，"
              f"它与 {n} 只相差 {abs(n - a * 10000)}，是最接近的整万数", lv=lv)


def q_approx_vs_rewrite(lv=3):
    """改写与近似数的辨析"""
    k = rng.randint(100, 9999)
    tail = rng.choice([0, 800, 1200, 4500, 5000, 7300, 9900])
    n = k * 10000 + tail
    if tail == 0:
        correct = "与改写后的数相等"
    elif tail < 5000:
        correct = "比改写后的数小"
    else:
        correct = "比改写后的数大"
    frac = f"{n % 10000:04d}".rstrip("0")
    exact = f"{k}.{frac} 万" if frac else f"{k} 万"
    return mk_choice(
        f"把 {n} 改写成用「万」作单位的数，与省略万后面的尾数得到的近似数相比，近似数（ ）",
        correct,
        ["比改写后的数大", "比改写后的数小", "与改写后的数相等"],
        "改写是准确值，近似数是四舍五入后得到的。",
        "先算出改写后的准确数，再算出近似数，比一比。",
        f"{n} 改写成用「万」作单位的数是 {exact}，"
        f"省略万后面的尾数约是 {round_half_up(n, 10000)} 万，近似数{correct}", lv=lv)


def q_rewrite_then_compare(lv=3):
    """两个数都改写成「万」后比较"""
    a = rng.randint(120, 9999) * 10000
    b = rng.randint(120, 9999) * 10000
    while b == a:
        b = rng.randint(120, 9999) * 10000
    return mk("input",
              f"把 {a} 和 {b} 都改写成用「万」作单位的数，较大的一个用「万」作单位是（ ）万",
              max(a, b) // 10000,
              "改写只是写法变了，两个数的大小关系不变。",
              "先把两个数都写成用「万」作单位的数，再比大小。",
              f"{a}＝{a // 10000} 万，{b}＝{b // 10000} 万，"
              f"较大的是 {max(a, b) // 10000} 万", lv=lv)


def q_two_step_rate(lv=3):
    """两级进率连用"""
    return mk("input",
              "10 个一万是十万，那么 10 个十万是（ ）", 1000000,
              "相邻两个计数单位之间的进率是十，要连着用两次。",
              "先由一万进到十万，再由十万进到百万。",
              "10 个一万是 100000，10 个十万是 100000×10＝1000000", lv=lv)


def q_two_step_rate_yi(lv=3):
    """两级进率连用（亿级）"""
    return mk("input",
              "10 个一千万是一亿，那么 10 个一亿是（ ）", 1000000000,
              "相邻两个计数单位之间的进率是十，要连着用两次。",
              "先由一千万进到一亿，再由一亿进到十亿。",
              "10 个一千万是 100000000，10 个一亿是 100000000×10＝1000000000", lv=lv)


def q_diff_units(lv=3):
    """两个计数单位相减"""
    a = rng.randint(2, 9)
    b = rng.randint(1, 9)
    return mk("input",
              f"{a} 个千万比{b} 个百万多（ ）", a * 10000000 - b * 1000000,
              "先把每一部分换算成同一个计数单位，再相减。",
              "先算出两部分的多少，再比一比相差多少。",
              f"{a} 个千万是 {a * 10000000}，{b} 个百万是 {b * 1000000}，"
              f"相差 {a * 10000000 - b * 1000000}", lv=lv)


def q_highest(lv=2, k=None):
    """最高位在哪个数位上"""
    k = k or rng.randint(5, 12)
    if k > len(POS):
        return None
    correct = POS[k - 1] + "位"
    bad = _pick_bad([p + "位" for p in POS if p + "位" != correct], correct, 3)
    return mk_choice(f"一个 {k} 位数的最高位是（ ）位", correct, bad,
                     "最高位就是最左边的那一位。",
                     "数位从右往左排，越往左数位越高。",
                     f"{k} 位数的最高位在第 {k} 位，对应{correct}", lv=lv)


def q_pos_index(lv=2, p=None):
    """从右往左数，第几个数位"""
    p = p or rng.randint(5, 12)
    correct = POS[p - 1] + "位"
    bad = _pick_bad([x + "位" for x in POS if x + "位" != correct], correct, 3)
    return mk_choice(f"整数的数位顺序表中，从右往左数起，第 {p} 个数位是（ ）", correct, bad,
                     "数位是有次序地排着的，要一级一级地数。",
                     "每四位就是一级，一级一级地往上数。",
                     f"从个位起每四位一级，第 {p} 位是{correct}", lv=lv)


def q_pos_right(lv=1, pos=None):
    """某数位的右边一位"""
    pos = pos or rng.choice(POS[1:])
    i = POS.index(pos)
    correct = POS[i - 1] + "位"
    bad = _pick_bad([p + "位" for p in POS if p + "位" != correct], correct, 3)
    return mk_choice(f"在整数的数位顺序表中，{pos}位的右边一位是（ ）", correct, bad,
                     H_ORDER, H_ORDER2,
                     f"{pos}位的右边一位是{correct}", lv=lv)


def q_pos_left(lv=1, pos=None):
    """某数位的左边一位"""
    pos = pos or rng.choice(POS[1:])
    i = POS.index(pos)
    correct = POS[i + 1] + "位"
    bad = _pick_bad([p + "位" for p in POS if p + "位" != correct], correct, 3)
    return mk_choice(f"在整数的数位顺序表中，{pos}位的左边一位是（ ）", correct, bad,
                     H_ORDER, H_ORDER2,
                     f"{pos}位的左边一位是{correct}", lv=lv)


def q_wan_level_count(lv=1):
    """万级有几个数位"""
    return mk_choice("万级从万位到千万位一共有（ ）个数位", "4",
                     ["3", "5", "6"],
                     "每一级都有四个数位。",
                     "从个位起每四位一级，一级就是四个数位。",
                     "万级包括万位、十万位、百万位、千万位，一共 4 个数位", lv=lv)


def q_count_to_wan(lv=2):
    """从个位数到万位有几个数位"""
    return mk("input", "从个位起数到万位，一共有（ ）个数位", 5,
              "个位、十位、百位、千位、万位要一个一个数出来。",
              "从个位起一位一位往上数，数到万位为止。",
              "个位、十位、百位、千位、万位，一共 5 个数位", lv=lv)


def q_all_positions(lv=2):
    """三个级一共有多少个数位"""
    return mk("input", "亿级、万级、个级一共有（ ）个数位", 12,
              "每一级都有四个数位。",
              "三个级各管四位数，把位数加起来。",
              "每级 4 个数位，3 个级一共 4×3＝12 个数位", lv=lv)


def q_place_ratio(lv=3):
    """相邻大数位上的 1 相差几倍"""
    return mk("input", "千亿位上的 1 比亿位上的 1 大（ ）倍", 100,
              "相邻两个计数单位之间的进率是十，连着用两次就是百。",
              "从亿位到千亿位中间隔了十万位和百亿位。",
              "亿位到十亿位进 1 次，十亿位到百亿位进 1 次，"
              "百亿位到千亿位再进 1 次，共 100 倍", lv=lv)


def q_four_digits_max(lv=3):
    """最低四个数位上的数合起来最大是多少"""
    return mk("input", "一个 12 位数，最低的四个数位上的数合起来最多是（ ）", 9999,
              "每一位上的数最大就是九。",
              "个位、十位、百位、千位，每一位最大都是九。",
              "个位、十位、百位、千位上的数最大都是 9，"
              "合起来最多是 9＋9＋9＋9＝9999", lv=lv)


# ---------------------------------------------------------------- 编码题
def q_id_birth(lv=1, phr=0):
    """身份证的出生日期"""
    idnum = _make_idnum()
    y, m, d = int(idnum[6:10]), int(idnum[10:12]), int(idnum[12:14])
    correct = f"{y} 年 {m} 月 {d} 日"
    bad = _pick_bad([f"{y} 年 {d} 月 {m} 日", f"{y} 月 {m} 日 {d} 年",
                     f"{d} 年 {m} 月 {y} 年"], correct, 3)
    q = (f"身份证号 {idnum} 的出生日期是（ ）" if phr == 0
         else f"身份证号 {idnum} 的出生日期码表示（ ）")
    return mk_choice(q, correct, bad, H_CODE, H_CODE2,
                     f"身份证号 {idnum} 的第 7 位到第 14 位是出生日期码，"
                     f"即 {idnum[6:10]} 年 {idnum[10:12]} 月 {idnum[12:14]} 日，"
                     f"表示 {correct}", lv=lv)


def q_id_year(lv=3):
    """身份证的出生年份"""
    idnum = _make_idnum()
    y = int(idnum[6:10])
    return mk("input",
              f"身份证号 {idnum} 的出生年份是（ ）年", y,
              "出生日期码在地址码之后，前四位是年份。",
              "从左往右数，前六位是地址码，接着四位是年份。",
              f"身份证号 {idnum} 的第 7 位到第 10 位是 {idnum[6:10]}，"
              f"表示出生年份 {y}", lv=lv)


def q_id_part(lv=2):
    """身份证第 7 位到第 14 位是什么"""
    idnum = _make_idnum()
    return mk_choice(f"身份证号 {idnum} 的第 7 位到第 14 位是（ ）", "出生日期码",
                     ["地址码", "顺序码", "校验码"],
                     H_CODE, H_CODE2,
                     f"身份证号前 6 位是地址码，第 7 位到第 14 位是出生日期码，"
                     f"所以 {idnum} 的第 7 位到第 14 位是出生日期码", lv=lv)


def q_id_last(lv=1):
    """身份证的最后一位"""
    idnum = _make_idnum()
    return mk_choice(f"身份证号 {idnum} 的最后一位是（ ）", "校验码",
                     ["性别码", "顺序码", "地址码"],
                     H_CODE, H_CODE2,
                     f"身份证号最后一位是校验码，用来检验前面各位有没有写错，"
                     f"所以 {idnum} 的最后一位是校验码", lv=lv)


def q_id_sex(lv=2):
    """身份证的性别码"""
    idnum = _make_idnum()
    dg = int(idnum[16])
    correct = "男性" if dg % 2 else "女性"
    bad = _pick_bad(["男性", "女性", "无法确定"], correct, 2)
    return mk_choice(f"身份证号 {idnum} 中第 17 位上的数字是 {dg}，它表示（ ）",
                     correct, bad, H_CODE, H_CODE2,
                     f"身份证号第 17 位是性别码，单数表示男性，双数表示女性，"
                     f"{dg} 表示{correct}", lv=lv)


def q_id_len(lv=1):
    """身份证一共有多少位"""
    return mk("input",
              "身份证号中用 6 位表示地址码、8 位表示出生日期码、3 位表示顺序码"
              "和 1 位表示校验码，共（ ）位", 18,
              "把各段占的位数加起来。",
              "每一段信息占几位，把各段的位数加起来。",
              "6＋8＋3＋1＝18（位）", lv=lv)


def q_id_century(lv=3):
    """身份证出生年份属于哪个世纪"""
    idnum = _make_idnum()
    y = int(idnum[6:10])
    correct = f"{y // 100 + 1} 世纪"
    bad = _pick_bad(["20 世纪", "21 世纪", "19 世纪"], correct, 3)
    return mk_choice(f"身份证号 {idnum} 的出生年份是 {y} 年，这一年是（ ）",
                     correct, bad, H_CODE, H_CODE2,
                     f"身份证号 {idnum} 的出生日期码是 {idnum[6:10]}，"
                     f"即 {y} 年，{y // 100 + 1} 世纪就是从 {y // 100 * 100} 年到 "
                     f"{y // 100 * 100 + 99} 年", lv=lv)


def q_id_span(lv=3):
    """身份证各段一共占多少位"""
    idnum = _make_idnum()
    return mk("input",
              f"身份证号 {idnum} 的前 6 位是地址码，第 7 位到第 14 位是出生日期码，"
              f"那么顺序码和校验码一共有（ ）位", 4,
              "把各段占的位数加起来，再和总位数比一比。",
              "先算出前面两段占了几位，再用总位数减去它们。",
              f"身份证号一共 18 位，地址码占 6 位，出生日期码占 8 位，"
              f"顺序码和校验码一共占 18－6－8＝4（位）", lv=lv)


def q_phone_area(lv=2):
    """电话号码的区号"""
    area = rng.choice(["010", "021", "075", "051"])
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return mk_choice(f"电话号码 {area}-{rest} 中，前 3 位是（ ）", "区号",
                     ["用户号码", "分机号", "短号"],
                     "电话号码分成前后两部分，各有各的意思。",
                     "想一想前几位说明打到哪里，后几位说明打给谁。",
                     f"电话号码 {area}-{rest} 中，前 3 位 {area} 是区号，"
                     f"后面 8 位是用户号码", lv=lv)


def q_phone_user(lv=3):
    """电话号码的用户号码"""
    area = rng.choice(["010", "021", "075", "051"])
    rest = "".join(str(rng.randint(0, 9)) for _ in range(8))
    return mk_choice(f"电话号码 {area}-{rest} 中，后 8 位表示（ ）", "用户号码",
                     ["区号", "顺序码", "校验码"],
                     "电话号码分成前后两部分，各有各的意思。",
                     "想一想前几位说明打到哪里，后几位说明打给谁。",
                     f"电话号码 {area}-{rest} 中，前 3 位 {area} 是区号，"
                     f"后面 8 位 {rest} 是用户号码", lv=lv)


def q_code_design(lv=1):
    """编号方案共多少位"""
    x, y = rng.randint(1, 3), rng.randint(2, 4)
    return mk("input",
              f"用 {x} 位表示班号、用 {y} 位表示班内序号，一个学生的编号共（ ）位",
              x + y,
              H_DESIGN, H_DESIGN2,
              f"编号由班号和班内序号两部分组成，{x}＋{y}＝{x + y}（位）", lv=lv)


def q_code_seq(lv=1):
    """序号至少要用几位"""
    n = rng.randint(100, 9999)
    a = len(str(n))
    return mk("input",
              f"一共有 {n} 名学生，序号至少要用（ ）位", a,
              "序号要能把每一个学生都区分开。",
              "看最大的序号是几位数。",
              f"最大的序号是 {n}，{n} 是 {a} 位数，所以序号至少要用 {a} 位", lv=lv)


def q_code_school(lv=3):
    """全校人数（给全校学生编号前要先知道有多少人）"""
    a, b, c = rng.randint(4, 8), rng.randint(6, 12), rng.randint(35, 55)
    return mk("input",
              f"某校有 {a} 个年级，每个年级 {b} 个班，每班 {c} 人，全校共有（ ）人",
              a * b * c,
              "先算每个年级有多少人，再算全校有多少人。",
              "先按「每个年级」算一层，再乘年级数。",
              f"每个年级有 {b} 个班，共 {b}×{c}＝{b * c} 人，"
              f"全校有 {a}×{b * c}＝{a * b * c} 人", lv=lv)


def q_code_total(lv=3):
    """编号最多能表示多少人"""
    x, y, z = rng.randint(1, 2), rng.randint(1, 3), rng.randint(1, 3)
    a = 10 ** (x + y + z)
    return mk("input",
              f"一个编号由 {x} 位年级、{y} 位班级和 {z} 位序号组成，"
              f"这个编号最多能表示（ ）名学生", a,
              "每一位能写的数字有多少种，要一位一位地乘起来。",
              "每一位有十种可能，三个部分合起来能表示多少种组合。",
              f"每一位都有 10 种可能，一共 {x + y + z} 位，"
              f"所以最多能表示 10 的 {x + y + z} 次方＝{a} 名学生", lv=lv)


# ---------------------------------------------------------------- 二进制
def q_bin_carry(lv=1):
    """二进制的进率"""
    return mk("input", "二进制中逢（ ）进一", 2,
              H_BIN, H_BIN2,
              "二进制只有 0 和 1 两个数字，所以逢 2 进一", lv=lv)


def q_bin_add(lv=1):
    """二进制加法"""
    a, b = rng.choice([(1, 1), (1, 0), (0, 1)])
    return mk("input",
              f"在二进制中，{a} 加 {b} 等于十进制的（ ）", a + b,
              H_BIN, H_BIN2,
              f"二进制中 {a} 加 {b} 等于 {a + b}，写成二进制是 "
              f"{to_bin(a + b)}", lv=lv)


def q_bin_to10(lv=2, bits=None):
    """二进制数转十进制"""
    b = bits or format(rng.randint(5, 60), "b")
    v = int(b, 2)
    parts = [str(2 ** i) for i, ch in enumerate(reversed(b)) if ch == "1"]
    return mk("input",
              f"二进制数 {b} 表示十进制数（ ）", v,
              "二进制数是按二的进位写的，要一位一位地换算。",
              "把每一位上的数字乘上它对应的进位，再加起来。",
              f"二进制数 {b} 从右往左各位的进位依次是 1、2、4、8、……，"
              f"其中是 1 的各位表示 {'、'.join(parts)}，加起来是 {v}", lv=lv)


def q_10tobin(lv=2):
    """十进制数转二进制"""
    d = rng.randint(5, 60)
    correct = to_bin(d)
    bad = _pick_bad([to_bin(d + 1), to_bin(d - 1), to_bin(d + 2),
                     to_bin(max(d - 2, 1))], correct, 3)
    return mk_choice(f"十进制数 {d} 用二进制表示是（ ）", correct, bad,
                     "二进制是逢二进一，可以不断除以二取余数。",
                     "把十进制数不断除以二，余数倒着排起来就是二进制数。",
                     f"十进制数 {d} 用二进制表示是 {correct}", lv=lv)


def q_bin_sum10(lv=3):
    """两个二进制数的和（十进制）"""
    b1 = format(rng.randint(3, 40), "b")
    b2 = format(rng.randint(3, 40), "b")
    return mk("input",
              f"二进制数 {b1} 和二进制数 {b2} 的和用十进制数表示是（ ）",
              int(b1, 2) + int(b2, 2),
              "先把两个二进制数都换成十进制数，再相加。",
              "二进制数要一位一位地换算成十进制数。",
              f"二进制数 {b1} 是 {int(b1, 2)}，二进制数 {b2} 是 {int(b2, 2)}，"
              f"和是 {int(b1, 2) + int(b2, 2)}", lv=lv)


def q_bin_sumbin(lv=3):
    """两个二进制数的和（二进制）"""
    b1 = format(rng.randint(3, 40), "b")
    b2 = format(rng.randint(3, 40), "b")
    s = int(b1, 2) + int(b2, 2)
    correct = to_bin(s)
    bad = _pick_bad([to_bin(s + 1), to_bin(s - 1), to_bin(s + 2)], correct, 3)
    return mk_choice(f"二进制数 {b1} 和二进制数 {b2} 的和用二进制表示是（ ）",
                     correct, bad, H_BIN, H_BIN2,
                     f"二进制数 {b1} 是 {int(b1, 2)}，二进制数 {b2} 是 {int(b2, 2)}，"
                     f"和是 {s}，写成二进制是 {correct}", lv=lv)


# ================================================================ 各关题目
def gen_b1_1():
    """认识万级的数"""
    return [
        U(lambda: q_x10(1, "万")),
        U(lambda: q_x10(1, "十万")),
        U(lambda: q_x10(1, "百万")),
        U(lambda: q_wan_level_count(1)),
        U(lambda: q_sum_units(2, "十万", "万")),
        U(lambda: q_convert(2, "千万", "万")),
        U(lambda: q_highest(2, 6)),
        U(lambda: q_howmany(2, "万")),
        U(lambda: q_two_step_rate(3)),
        U(lambda: q_compose4(3, ["千万", "百万", "十万", "千"])),
        U(lambda: q_compose3(3, ["千万", "十万", "千"])),
        U(lambda: q_diff_units(3)),
        U(lambda: q_howmany(3, "万")),
    ]


def gen_b1_2():
    """整数的数位顺序"""
    return [
        U(lambda: q_pos_right(1, "亿")),
        U(lambda: q_pos_left(1, "万")),
        U(lambda: q_highest(1, 9)),
        U(lambda: q_pos_index(1, 9)),
        U(lambda: q_highest(2, 11)),
        U(lambda: q_pos_right(2, "千亿")),
        U(lambda: q_count_to_wan(2)),
        U(lambda: q_all_positions(2)),
        U(lambda: q_highest(3, 12)),
        U(lambda: q_place_ratio(3)),
        U(lambda: q_four_digits_max(3)),
        U(lambda: q_digit_choice(3)),
        U(lambda: q_pos_index(3, 12)),
    ]


def gen_b1_3():
    """多位数的读法"""
    return [
        U(lambda: q_read(1, 6)),
        U(lambda: q_read(1, 7)),
        U(lambda: q_read(1, 6, True)),
        U(lambda: q_read(1, 7, True)),
        U(lambda: q_read(2, 9)),
        U(lambda: q_read(2, 10)),
        U(lambda: q_write(2, 9)),
        U(lambda: q_write(2, 10, True)),
        U(lambda: q_read(3, 12)),
        U(lambda: q_read(3, 11, True, 1)),
        U(lambda: q_write(3, 11, True, 1)),
        U(lambda: q_zero_read(3, "连续")),
        U(lambda: q_zero_read(3, "中间")),
    ]


def gen_b1_4():
    """大数的组成"""
    return [
        U(lambda: q_compose3(1, ["千万", "万", "百"])),
        U(lambda: q_compose3(1, ["百万", "十万", "千"])),
        U(lambda: q_compose4(1, ["千万", "十万", "万", "百"])),
        U(lambda: q_howmany(1, "万")),
        U(lambda: q_compose3(2, ["亿", "万", "千"])),
        U(lambda: q_compose4(2, ["千万", "百万", "十万", "千"])),
        U(lambda: q_level(2, "万级")),
        U(lambda: q_level(2, "个级")),
        U(lambda: q_compose_yi(3)),
        U(lambda: q_compose4(3, ["千万", "百万", "万", "千"])),
        U(lambda: q_sum_units(3, "千万", "百万")),
        U(lambda: q_diff_units(3)),
        U(lambda: q_digit_choice(3)),
    ]


def gen_b1_5():
    """认识计数单位「亿」"""
    return [
        U(lambda: q_x10(1, "千万")),
        U(lambda: q_x10(1, "亿")),
        U(lambda: q_howmany(1, "千万")),
        U(lambda: q_howmany(1, "亿")),
        U(lambda: q_sum_units(2, "亿", "千万")),
        U(lambda: q_convert(2, "亿", "千万")),
        U(lambda: q_level(2, "亿级")),
        U(lambda: q_highest(2, 10)),
        U(lambda: q_two_step_rate_yi(3)),
        U(lambda: q_compose3(3, ["亿", "万", "千"])),
        U(lambda: q_howmany(3, "亿")),
        U(lambda: q_digit_choice(3)),
        U(lambda: q_compose_yi(3)),
    ]


def gen_b1_6():
    """二进制计数法"""
    return [
        U(lambda: q_bin_carry(1)),
        U(lambda: q_bin_add(1)),
        U(lambda: q_bin_add(1)),
        U(lambda: q_bin_to10(1)),
        U(lambda: q_bin_to10(2)),
        U(lambda: q_10tobin(2)),
        U(lambda: q_10tobin(2)),
        U(lambda: q_bin_to10(2)),
        U(lambda: q_bin_to10(3, "11011")),
        U(lambda: q_10tobin(3)),
        U(lambda: q_bin_sum10(3)),
        U(lambda: q_bin_sumbin(3)),
        U(lambda: q_bin_to10(3, "100000")),
    ]


def gen_b1_7():
    """多位数的写法"""
    return [
        U(lambda: q_write(1, 8)),
        U(lambda: q_write(1, 9)),
        U(lambda: q_compose3(1, ["千万", "万", "千"])),
        U(lambda: q_write(1, 10, False, 1)),
        U(lambda: q_write(2, 11, True, 1)),
        U(lambda: q_compose4(2, ["亿", "万", "千", "百"])),
        U(lambda: q_howmany(2, "万")),
        U(lambda: q_level(2, "万级")),
        U(lambda: q_write(3, 12, False, 1)),
        U(lambda: q_write(3, 12, True, 1)),
        U(lambda: q_compose4(3, ["千万", "十万", "千", "百"])),
        U(lambda: q_sum_units(3, "千万", "十万")),
        U(lambda: q_digit_choice(3)),
    ]


def gen_b1_8():
    """亿以内数的读写"""
    return [
        U(lambda: q_read(1, 8)),
        U(lambda: q_read(1, 9)),
        U(lambda: q_write(1, 8)),
        U(lambda: q_write(1, 9)),
        U(lambda: q_read(2, 9, True)),
        U(lambda: q_read(2, 10)),
        U(lambda: q_write(2, 9, True)),
        U(lambda: q_zero_read(2, "中间")),
        U(lambda: q_zero_read(3, "末尾")),
        U(lambda: q_read(3, 10, True)),
        U(lambda: q_read(3, 10, True, 1)),
        U(lambda: q_write(3, 10, True)),
        U(lambda: q_digit_choice(3)),
    ]


def gen_b1_9():
    """大数的大小比较"""
    return [
        U(lambda: q_cmp_symbol(1)),
        U(lambda: q_cmp_symbol(1)),
        U(lambda: q_cmp_symbol(1, False)),
        U(lambda: q_which_larger(1)),
        U(lambda: q_cmp_symbol(2)),
        U(lambda: q_cmp_symbol(2)),
        U(lambda: q_which_larger(2)),
        U(lambda: q_which_bigger(2)),
        U(lambda: q_rewrite_then_compare(3)),
        U(lambda: q_which_bigger(3)),
        U(lambda: q_cmp_symbol(3)),
        U(lambda: q_cmp_symbol(3, False)),
        U(lambda: q_which_larger(3)),
    ]


def gen_b1_10():
    """近似数的含义"""
    return [
        U(lambda: q_approx_meaning(1)),
        U(lambda: q_approx_meaning(1)),
        U(lambda: q_nearest_wan(1)),
        U(lambda: q_nearest_wan(1)),
        U(lambda: q_nearest_wan(2)),
        U(lambda: q_approx_choice(2)),
        U(lambda: q_rewrite_choice(2)),
        U(lambda: q_approx_meaning(2)),
        U(lambda: q_approx_vs_rewrite(3)),
        U(lambda: q_nearest_wan(3)),
        U(lambda: q_approx_choice(3)),
        U(lambda: q_rewrite_choice(3)),
        U(lambda: q_approx_wan(3)),
    ]


def gen_b1_11():
    """四舍五入求近似数"""
    return [
        U(lambda: q_approx_wan(1)),
        U(lambda: q_approx_wan(1)),
        U(lambda: q_approx_qian(1)),
        U(lambda: q_approx_yi(2)),
        U(lambda: q_approx_wan(2)),
        U(lambda: q_approx_qian(2)),
        U(lambda: q_approx_meaning(2)),
        U(lambda: q_approx_wan(3, 5000)),
        U(lambda: q_approx_wan(3, 4999)),
        U(lambda: q_approx_yi(1)),
        U(lambda: q_approx_qian(3)),
        U(lambda: q_approx_choice(3)),
        U(lambda: q_approx_vs_rewrite(3)),
    ]


def gen_b1_12():
    """改写成用「万」作单位"""
    return [
        U(lambda: q_rewrite_wan1(1)),
        U(lambda: q_rewrite_wan1(1)),
        U(lambda: q_rewrite_wan2(1)),
        U(lambda: q_rewrite_wan2(2)),
        U(lambda: q_rewrite_wan1(2)),
        U(lambda: q_rewrite_choice(2)),
        U(lambda: q_sym_rewrite(2)),
        U(lambda: q_level(1, "万级")),
        U(lambda: q_rewrite_then_compare(3)),
        U(lambda: q_rewrite_choice(3)),
        U(lambda: q_rewrite_wan1(3)),
        U(lambda: q_rewrite_wan2(3)),
        U(lambda: q_sym_rewrite(3)),
    ]


def gen_b1_13():
    """改写成用「亿」作单位"""
    return [
        U(lambda: q_rewrite_yi1(1)),
        U(lambda: q_rewrite_yi1(1)),
        U(lambda: q_rewrite_yi2(1)),
        U(lambda: q_rewrite_yi2(2)),
        U(lambda: q_rewrite_yi1(2)),
        U(lambda: q_rewrite_yi2(2)),
        U(lambda: q_level(1, "亿级")),
        U(lambda: q_sym_rewrite_yi(2)),
        U(lambda: q_rewrite_then_compare(3)),
        U(lambda: q_rewrite_yi1(3)),
        U(lambda: q_rewrite_yi2(3)),
        U(lambda: q_rewrite_choice_yi(3)),
        U(lambda: q_sym_rewrite_yi(3)),
    ]


def gen_b1_14():
    """改写与近似的区别"""
    return [
        U(lambda: q_sym_rewrite(1)),
        U(lambda: q_sym_approx(1)),
        U(lambda: q_rewrite_choice(1)),
        U(lambda: q_approx_choice(1)),
        U(lambda: q_approx_vs_rewrite(2)),
        U(lambda: q_sym_rewrite_yi(2)),
        U(lambda: q_sym_approx(2)),
        U(lambda: q_rewrite_choice(2)),
        U(lambda: q_approx_vs_rewrite(3)),
        U(lambda: q_approx_vs_rewrite(3)),
        U(lambda: q_rewrite_choice(3)),
        U(lambda: q_approx_choice(3)),
        U(lambda: q_sym_approx(3)),
    ]


def gen_b1_15():
    """大数知识的整理"""
    return [
        U(lambda: q_digit(1)),
        U(lambda: q_level(1)),
        U(lambda: q_highest(1)),
        U(lambda: q_x10(1)),
        U(lambda: q_read(2, 10)),
        U(lambda: q_cmp_symbol(2)),
        U(lambda: q_approx_wan(2)),
        U(lambda: q_rewrite_wan1(2)),
        U(lambda: q_read(3, 12)),
        U(lambda: q_rewrite_then_compare(3)),
        U(lambda: q_approx_vs_rewrite(3)),
        U(lambda: q_digit_choice(3)),
        U(lambda: q_compose4(3, ["千万", "百万", "万", "千"])),
    ]


def gen_b1_16():
    """数字编码的含义"""
    return [
        U(lambda: q_id_birth(1)),
        U(lambda: q_id_last(1)),
        U(lambda: q_id_len(1)),
        U(lambda: q_id_part(1)),
        U(lambda: q_id_sex(2)),
        U(lambda: q_id_birth(2, 1)),
        U(lambda: q_phone_area(2)),
        U(lambda: q_phone_user(2)),
        U(lambda: q_id_year(3)),
        U(lambda: q_id_sex(3)),
        U(lambda: q_id_birth(3)),
        U(lambda: q_id_span(3)),
        U(lambda: q_id_century(3)),
    ]


def gen_b1_17():
    """设计编码方案"""
    return [
        U(lambda: q_code_design(1)),
        U(lambda: q_code_seq(1)),
        U(lambda: q_code_design(1)),
        U(lambda: q_code_seq(1)),
        U(lambda: q_code_total(2)),
        U(lambda: q_code_design(2)),
        U(lambda: q_code_seq(2)),
        U(lambda: q_code_total(2)),
        U(lambda: q_code_total(3)),
        U(lambda: q_code_design(3)),
        U(lambda: q_code_seq(3)),
        U(lambda: q_code_total(3)),
        U(lambda: q_code_school(3)),
    ]


GENS = {
    "B1-1": gen_b1_1, "B1-2": gen_b1_2, "B1-3": gen_b1_3, "B1-4": gen_b1_4,
    "B1-5": gen_b1_5, "B1-6": gen_b1_6, "B1-7": gen_b1_7, "B1-8": gen_b1_8,
    "B1-9": gen_b1_9, "B1-10": gen_b1_10, "B1-11": gen_b1_11,
    "B1-12": gen_b1_12, "B1-13": gen_b1_13, "B1-14": gen_b1_14,
    "B1-15": gen_b1_15, "B1-16": gen_b1_16, "B1-17": gen_b1_17,
}


# ---------------------------------------------------------------- 补位题
def fill_lv1():
    return U(lambda: q_digit(1))


def fill_lv2():
    return U(lambda: q_rewrite_wan1(2))


def fill_lv3():
    return U(lambda: q_read(3))


# ================================================================ 独立复算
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
    r = _right(it)

    # ---- 某数位上的数字
    m = re.match(r"^(\d+) 的(个|十|百|千|万|十万|百万|千万|亿|十亿|百亿|千亿)"
                 r"位上的数字是（ ）$", q)
    if m:
        n = int(m.group(1))
        pos = POS.index(m.group(2))
        ds = str(n)
        if pos >= len(ds):
            return None
        return a == int(ds[len(ds) - 1 - pos])

    # ---- 分级后某一位上的数字
    m = re.match(r"^把 (\d+) 分级后，(个|十|百|千|万|十万|百万|千万|亿|十亿|百亿|千亿)"
                 r"位上的数字是（ ）$", q)
    if m:
        n = int(m.group(1))
        pos = POS.index(m.group(2))
        ds = str(n)
        if pos >= len(ds):
            return None
        return r == ds[len(ds) - 1 - pos] if r is not None else None

    # ---- 这个数相当于多少个计数单位
    m = re.match(r"^(\d+) 是（ ）个(一|十|百|千|万|十万|百万|千万|亿)$", q)
    if m:
        n, u = int(m.group(1)), m.group(2)
        v = UNIT_VAL[u]
        if n % v:
            return None
        return a == n // v

    # ---- 相邻计数单位的进率
    m = re.match(r"^10 个(一|十|百|千|万|十万|百万|千万|亿)合起来是（ ）$", q)
    if m:
        return a == 10 * UNIT_VAL[m.group(1)]

    # ---- 大单位换成小单位
    m = re.match(r"^(\d+) 个(一|十|百|千|万|十万|百万|千万|亿)是（ ）个"
                 r"(一|十|百|千|万|十万|百万|千万|亿)$", q)
    if m:
        k = int(m.group(1))
        big, small = UNIT_VAL[m.group(2)], UNIT_VAL[m.group(3)]
        if small == 0 or big % small:
            return None
        return a == k * (big // small)

    # ---- 两个计数单位合起来
    m = re.match(r"^(\d+) 个(一|十|百|千|万|十万|百万|千万|亿)和(\d+) 个"
                 r"(一|十|百|千|万|十万|百万|千万|亿)合起来是（ ）$", q)
    if m:
        return a == (int(m.group(1)) * UNIT_VAL[m.group(2)] +
                     int(m.group(3)) * UNIT_VAL[m.group(4)])

    # ---- 三个计数单位组成一个数
    m = re.match(r"^由 (\d+) 个(一|十|百|千|万|十万|百万|千万|亿)、(\d+) 个"
                 r"(一|十|百|千|万|十万|百万|千万|亿)和 (\d+) 个"
                 r"(一|十|百|千|万|十万|百万|千万|亿)组成的数是（ ）$", q)
    if m:
        return a == (int(m.group(1)) * UNIT_VAL[m.group(2)] +
                     int(m.group(3)) * UNIT_VAL[m.group(4)] +
                     int(m.group(5)) * UNIT_VAL[m.group(6)])

    # ---- 四个计数单位组成一个数
    m = re.match(r"^由 (\d+) 个(一|十|百|千|万|十万|百万|千万|亿)、(\d+) 个"
                 r"(一|十|百|千|万|十万|百万|千万|亿)、(\d+) 个"
                 r"(一|十|百|千|万|十万|百万|千万|亿)和 (\d+) 个"
                 r"(一|十|百|千|万|十万|百万|千万|亿)组成的数是（ ）$", q)
    if m:
        return a == (int(m.group(1)) * UNIT_VAL[m.group(2)] +
                     int(m.group(3)) * UNIT_VAL[m.group(4)] +
                     int(m.group(5)) * UNIT_VAL[m.group(6)] +
                     int(m.group(7)) * UNIT_VAL[m.group(8)])

    # ---- 由亿、万、千三部分组成的数
    m = re.match(r"^一个数由 (\d+) 个亿、(\d+) 个万和 (\d+) 个千组成，"
                 r"这个数写作（ ）$", q)
    if m:
        return a == (int(m.group(1)) * 100000000 + int(m.group(2)) * 10000 +
                     int(m.group(3)) * 1000)

    # ---- 某一级上的数
    m = re.match(r"^(\d+) 的(个级|万级|亿级)上的数是（ ）$", q)
    if m:
        n = int(m.group(1))
        if m.group(2) == "个级":
            return a == n % 10000
        if m.group(2) == "万级":
            return a == (n // 10000) % 10000
        return a == n // 100000000

    # ---- 读数
    m = re.match(r"^(\d+) 的读法是（ ）$", q)
    if not m:
        m = re.match(r"^用汉字读出 (\d+) 是（ ）$", q)
    if m:
        return r == cn_read(int(m.group(1))) if r is not None else None

    # ---- 写数
    m = re.match(r"^「(.+)」写成数字是（ ）$", q)
    if not m:
        m = re.match(r"^「(.+)」这个数用阿拉伯数字写出来是（ ）$", q)
    if m:
        return a == cn_to_num(m.group(1))

    # ---- 零的读法
    m = re.match(r"^读 (\d+) 时，(中间|末尾|连续)的零读作（ ）$", q)
    if m:
        want = {"中间": "读作零", "末尾": "不读", "连续": "只读一个零"}[m.group(2)]
        return r == want if r is not None else None

    # ---- 大小比较（填符号）
    m = re.match(r"^(\d+) 和 (\d+) 中间应填（ ）$", q)
    if m:
        x, y = int(m.group(1)), int(m.group(2))
        want = "＞" if x > y else ("＜" if x < y else "＝")
        return r == want if r is not None else None

    # ---- 四个数中最大 / 两个数中较大
    m = re.match(r"^在 (\d+)、(\d+)、(\d+)、(\d+) 中，最大的数是（ ）$", q)
    if m:
        vals = [int(m.group(i)) for i in range(1, 5)]
        return r == str(max(vals)) if r is not None else None
    m = re.match(r"^(\d+) 和 (\d+) 中，较大的数是（ ）$", q)
    if m:
        x, y = int(m.group(1)), int(m.group(2))
        return r == str(max(x, y)) if r is not None else None

    # ---- 四舍五入求近似数
    m = re.match(r"^求 (\d+) 的近似数（精确到万位）是（ ）万$", q)
    if m:
        return a == round_half_up(int(m.group(1)), 10000)
    m = re.match(r"^求 (\d+) 的近似数（精确到亿位）是（ ）亿$", q)
    if m:
        return a == round_half_up(int(m.group(1)), 100000000)
    m = re.match(r"^求 (\d+) 的近似数（精确到千位）是（ ）千$", q)
    if m:
        return a == round_half_up(int(m.group(1)), 1000)
    m = re.match(r"^下面各数中，与 (\d+) 最接近的整万数是（ ）万$", q)
    if m:
        return a == round_half_up(int(m.group(1)), 10000)

    # ---- 改写成用「万」「亿」作单位的数
    m = re.match(r"^把 (\d+) 改写成用「万」作单位的数是（ ）万$", q)
    if not m:
        m = re.match(r"^(\d+) 用「万」作单位改写是（ ）万$", q)
    if m:
        return a == int(m.group(1)) // 10000
    m = re.match(r"^把 (\d+) 改写成用「亿」作单位的数是（ ）亿$", q)
    if not m:
        m = re.match(r"^(\d+) 用「亿」作单位改写是（ ）亿$", q)
    if m:
        return a == int(m.group(1)) // 100000000

    # ---- 改写用等号，求近似数用约等号
    m = re.match(r"^把 (\d+) 改写成用「万」作单位的数，中间用（ ）连接$", q)
    if m:
        return r == "＝" if r is not None else None
    m = re.match(r"^求 (\d+) 的近似数（精确到万位），中间用（ ）连接$", q)
    if m:
        return r == "≈" if r is not None else None
    m = re.match(r"^把 (\d+) 改写成用「亿」作单位的数，中间用（ ）连接$", q)
    if m:
        return r == "＝" if r is not None else None

    # ---- 改写与近似数（选择）
    m = re.match(r"^把 (\d+) 改写成用「万」作单位的数是（ ）$", q)
    if m:
        n = int(m.group(1))
        return r == f"{n // 10000} 万" if r is not None else None
    m = re.match(r"^把 (\d+) 省略万后面的尾数，它的近似数是（ ）$", q)
    if m:
        n = int(m.group(1))
        return r == f"{round_half_up(n, 10000)} 万" if r is not None else None
    m = re.match(r"^把 (\d+) 改写成用「亿」作单位的数是（ ）$", q)
    if m:
        n = int(m.group(1))
        return r == f"{n // 100000000} 亿" if r is not None else None

    # ---- 近似数的含义
    m = re.match(r"^(\d+) ≈ (\d+)，右边的数是左边的数的（ ）$", q)
    if m:
        return r == "近似数" if r is not None else None

    # ---- 改写与近似数的辨析
    m = re.match(r"^把 (\d+) 改写成用「万」作单位的数，与省略万后面的尾数"
                 r"得到的近似数相比，近似数（ ）$", q)
    if m:
        n = int(m.group(1))
        tail = n % 10000
        if tail == 0:
            want = "与改写后的数相等"
        elif tail < 5000:
            want = "比改写后的数小"
        else:
            want = "比改写后的数大"
        return r == want if r is not None else None

    # ---- 两个数都改写成「万」后比较
    m = re.match(r"^把 (\d+) 和 (\d+) 都改写成用「万」作单位的数，"
                 r"较大的一个用「万」作单位是（ ）万$", q)
    if m:
        return a == max(int(m.group(1)), int(m.group(2))) // 10000

    # ---- 两级进率连用
    if q == "10 个一万是十万，那么 10 个十万是（ ）":
        return a == 1000000
    if q == "10 个一千万是一亿，那么 10 个一亿是（ ）":
        return a == 1000000000

    # ---- 两个计数单位相减
    m = re.match(r"^(\d+) 个千万比(\d+) 个百万多（ ）$", q)
    if m:
        return a == int(m.group(1)) * 10000000 - int(m.group(2)) * 1000000

    # ---- 数位顺序
    m = re.match(r"^一个 (\d+) 位数的最高位是（ ）位$", q)
    if m:
        k = int(m.group(1))
        if not (1 <= k <= len(POS)):
            return None
        return r == POS[k - 1] + "位" if r is not None else None
    m = re.match(r"^整数的数位顺序表中，从右往左数起，第 (\d+) 个数位是（ ）$", q)
    if m:
        p = int(m.group(1))
        if not (1 <= p <= len(POS)):
            return None
        return r == POS[p - 1] + "位" if r is not None else None
    m = re.match(r"^在整数的数位顺序表中，(个|十|百|千|万|十万|百万|千万|亿|十亿|百亿|千亿)"
                 r"位的右边一位是（ ）$", q)
    if m:
        i = POS.index(m.group(1))
        if i == 0:
            return None
        return r == POS[i - 1] + "位" if r is not None else None
    m = re.match(r"^在整数的数位顺序表中，(个|十|百|千|万|十万|百万|千万|亿|十亿|百亿|千亿)"
                 r"位的左边一位是（ ）$", q)
    if m:
        i = POS.index(m.group(1))
        if i == len(POS) - 1:
            return None
        return r == POS[i + 1] + "位" if r is not None else None
    if q == "万级从万位到千万位一共有（ ）个数位":
        return r == "4" if r is not None else None
    if q == "从个位起数到万位，一共有（ ）个数位":
        return a == 5
    if q == "亿级、万级、个级一共有（ ）个数位":
        return a == 12
    if q == "千亿位上的 1 比亿位上的 1 大（ ）倍":
        return a == 100
    if q == "一个 12 位数，最低的四个数位上的数合起来最多是（ ）":
        return a == 9999

    # ---- 数字编码：身份证
    m = re.match(r"^身份证号 ([0-9X]+) 的出生日期是（ ）$", q)
    if not m:
        m = re.match(r"^身份证号 ([0-9X]+) 的出生日期码表示（ ）$", q)
    if m:
        idnum = m.group(1)
        if len(idnum) != 18:
            return None
        want = f"{int(idnum[6:10])} 年 {int(idnum[10:12])} 月 {int(idnum[12:14])} 日"
        return r == want if r is not None else None
    m = re.match(r"^身份证号 ([0-9X]+) 的出生年份是（ ）年$", q)
    if m:
        idnum = m.group(1)
        if len(idnum) != 18:
            return None
        return a == int(idnum[6:10])
    m = re.match(r"^身份证号 ([0-9X]+) 的第 7 位到第 14 位是（ ）$", q)
    if m:
        return r == "出生日期码" if r is not None else None
    m = re.match(r"^身份证号 ([0-9X]+) 的出生年份是 (\d+) 年，这一年是（ ）$", q)
    if m:
        idnum, y = m.group(1), int(m.group(2))
        if len(idnum) != 18:
            return None
        return r == f"{y // 100 + 1} 世纪" if r is not None else None
    m = re.match(r"^身份证号 ([0-9X]+) 的前 (\d+) 位是地址码，第 (\d+) 位到第 (\d+) 位"
                 r"是出生日期码，那么顺序码和校验码一共有（ ）位$", q)
    if m:
        idnum = m.group(1)
        if len(idnum) != 18:
            return None
        addr, lo, hi = int(m.group(2)), int(m.group(3)), int(m.group(4))
        return a == 18 - addr - (hi - lo + 1)
    m = re.match(r"^身份证号 ([0-9X]+) 的最后一位是（ ）$", q)
    if m:
        return r == "校验码" if r is not None else None
    m = re.match(r"^身份证号 ([0-9X]+) 中第 17 位上的数字是 (\d)，它表示（ ）$", q)
    if m:
        want = "男性" if int(m.group(2)) % 2 else "女性"
        return r == want if r is not None else None
    if q == ("身份证号中用 6 位表示地址码、8 位表示出生日期码、3 位表示顺序码"
             "和 1 位表示校验码，共（ ）位"):
        return a == 18

    # ---- 数字编码：电话号码
    m = re.match(r"^电话号码 (\d+)-(\d+) 中，前 3 位是（ ）$", q)
    if m:
        return r == "区号" if r is not None else None
    m = re.match(r"^电话号码 (\d+)-(\d+) 中，后 8 位表示（ ）$", q)
    if m:
        return r == "用户号码" if r is not None else None

    # ---- 设计编码方案
    m = re.match(r"^用 (\d+) 位表示班号、用 (\d+) 位表示班内序号，"
                 r"一个学生的编号共（ ）位$", q)
    if m:
        return a == int(m.group(1)) + int(m.group(2))
    m = re.match(r"^一共有 (\d+) 名学生，序号至少要用（ ）位$", q)
    if m:
        return a == len(str(int(m.group(1))))
    m = re.match(r"^某校有 (\d+) 个年级，每个年级 (\d+) 个班，每班 (\d+) 人，"
                 r"全校共有（ ）人$", q)
    if m:
        return a == int(m.group(1)) * int(m.group(2)) * int(m.group(3))
    m = re.match(r"^一个编号由 (\d+) 位年级、(\d+) 位班级和 (\d+) 位序号组成，"
                 r"这个编号最多能表示（ ）名学生$", q)
    if m:
        return a == 10 ** (int(m.group(1)) + int(m.group(2)) + int(m.group(3)))

    # ---- 二进制计数法
    if q == "二进制中逢（ ）进一":
        return a == 2
    m = re.match(r"^在二进制中，(\d) 加 (\d) 等于十进制的（ ）$", q)
    if m:
        return a == int(m.group(1)) + int(m.group(2))
    m = re.match(r"^二进制数 ([01]+) 表示十进制数（ ）$", q)
    if m:
        return a == int(m.group(1), 2)
    m = re.match(r"^十进制数 (\d+) 用二进制表示是（ ）$", q)
    if m:
        return r == format(int(m.group(1)), "b") if r is not None else None
    m = re.match(r"^二进制数 ([01]+) 和二进制数 ([01]+) 的和用十进制数表示是（ ）$", q)
    if m:
        return a == int(m.group(1), 2) + int(m.group(2), 2)
    m = re.match(r"^二进制数 ([01]+) 和二进制数 ([01]+) 的和用二进制表示是（ ）$", q)
    if m:
        s = int(m.group(1), 2) + int(m.group(2), 2)
        return r == format(s, "b") if r is not None else None

    return None


# ================================================================ 主流程
def _fix_textbook():
    """框架里 textbook 写死成上册，这里改成本单元的教材信息。"""
    with open(OUT_FILE, encoding="utf-8") as f:
        db = json.load(f)
    db["meta"]["textbook"] = ("苏教版 义务教育教科书 数学 "
                              "四年级下册（2022 年版课程标准修订）")
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)
    return db


def _coverage_check(db):
    """覆盖率自检：verify_item 必须对每一道题都给出结论（不能有「未覆盖」）。"""
    n_none = 0
    for u in db["books"][0]["units"]:
        for it in u["items"]:
            if verify_item(it) is None:
                n_none += 1
                print("  [未覆盖]", it["id"], it["q"])
    print(f"[覆盖] verify_item 未覆盖 {n_none} 题")
    if n_none:
        raise SystemExit("verify_item 覆盖率不足，请补齐复算分支")


if __name__ == "__main__":
    build("B1", 17, "一 认识多位数", "P1–P19", "questions_dn_unit01.json",
          GENS, seed=20260701, title="苏教版四年级数学 · 下册第 1 单元",
          fillers={1: [fill_lv1], 2: [fill_lv2], 3: [fill_lv3]},
          verifier=verify_item, book_id="dn", book_name="四年级下册",
          id_prefix="b1")
    _coverage_check(_fix_textbook())
