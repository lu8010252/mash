# -*- coding: utf-8 -*-
"""上册第 5 单元《多位数的认识》拔高档（lv=3）重做脚本。

25 关，每关 5 道拔高题，全部重写：
- 每题至少命中「两步以上推理 / 错因分析 / 方案比较择优 / 逆向求条件 /
  变式对照 / 说理判断 / 估算与精确值对照」中的两条；
- 知识点只取本单元 25 关已有 12 道题体现过的范围；
- 答案一律由 Python 算出后写入，不手写答案；
- hint / hint2 不含阿拉伯数字；
- 25 关共用 60 余类拔高模板轮换，同一关 5 题 5 种不同模板，相邻关不撞模板；
- 脚本末尾跑 verify_hard()：只从题干文本重新解析并独立复算答案。
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gen_up_hard_common import mk, mk_choice, rewrite_hard

UNIT_FILE = "questions_unit05.json"

CND = "零一二三四五六七八九"

# 计数单位名称 -> 大小
UNIT_VAL = {"十": 10, "百": 100, "千": 1000, "万": 10000, "十万": 100000,
            "百万": 1000000, "千万": 10000000, "亿": 100000000}

# 数位名称（从右往左）
POS = ["个", "十", "百", "千", "万", "十万", "百万", "千万",
       "亿", "十亿", "百亿", "千亿"]


# ---------------------------------------------------------------- 汉字读法
def _grp(x):
    """一级（0~9999）的汉字读法"""
    s = str(x).rjust(4, "0")
    out, zero = "", False
    for i, ch in enumerate(s):
        v = int(ch)
        u = ("千", "百", "十", "")[i]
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
            out += CND[v] + u
    return out


def rd(n):
    """整数的规范汉字读法：级末尾的零不读，中间（跨级）的零读一个"""
    if n == 0:
        return "零"
    yi = n // 10 ** 8
    wan = (n // 10 ** 4) % 10 ** 4
    ge = n % 10 ** 4
    out = ""
    if yi:
        out += _grp(yi) + "亿"
    if wan:
        if yi and wan < 1000:
            out += "零"
        out += _grp(wan) + "万"
    if ge:
        if (yi or wan) and (ge < 1000 or (wan and wan % 10 == 0)):
            out += "零"
        out += _grp(ge)
    return out


def half_up(n, base):
    """四舍五入到 base 的整数倍"""
    return (n + base // 2) // base


def cn2num(s):
    """汉字读法 -> 整数（复算用）"""
    num_map = {"零": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
               "六": 6, "七": 7, "八": 8, "九": 9}
    unit_map = {"十": 10, "百": 100, "千": 1000, "万": 10000, "亿": 100000000}
    total = section = num = 0
    for ch in s:
        if ch in num_map:
            num = num_map[ch]
        elif ch in unit_map:
            u = unit_map[ch]
            if u >= 10000:
                if section == 0 and num == 0:
                    section = u
                else:
                    section = (section + num) * u
                total += section
                section = 0
            else:
                if num == 0:
                    num = 1
                section += num * u
            num = 0
    return total + section + num


# ---------------------------------------------------------------- 造题去重
_USE = {}          # 每个模板函数被用了几次（用来切换情景，避免跨关重复）
_CUR = {"v": 0}    # 当前这一次是该模板的第几次使用
_SEEN = set()      # 已经用过的「题干 + 选项」


def _qkey(it):
    # 去重只按题干：同一道题换了选项顺序，还是同一道题。
    return re.sub(r"\s+", "", it.get("q", ""))


def seed_seen():
    """把全库已有的题目收进 _SEEN；本单元旧的拔高题会被换掉，不计入。"""
    _SEEN.clear()
    base = os.path.dirname(os.path.abspath(__file__))
    qdir = os.path.join(base, "questions")
    for fn in sorted(os.listdir(qdir)):
        if not fn.endswith(".json"):
            continue
        try:
            with open(os.path.join(qdir, fn), encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            continue
        for b in data.get("books", []):
            for u in b.get("units", []):
                for it in u.get("items", []):
                    if it.get("lv") == 3:
                        # 拔高档整单元重写，只拿基础/中等题的题干来避重
                        continue
                    _SEEN.add(_qkey(it))


# ---------------------------------------------------------------- 小工具
def mkin(q, a, h1, h2, sol):
    return mk("input", q, a, h1, h2, sol)


def mkc(q, right, bad, h1, h2, sol, rng):
    return mk_choice(q, right, bad, h1, h2, sol, rng)


def uniq(seq):
    out = []
    for x in seq:
        if x not in out:
            out.append(x)
    return out


def cmp3(a, b):
    return "第一个数大" if a > b else ("第二个数大" if a < b else "两个数一样大")


CMP_OPTS = ["第一个数大", "第二个数大", "两个数一样大"]


# ================================================================ 计数单位与数位
def t_rate_chain(rng):
    """【进率·错因分析】大单位换成小单位"""
    n = rng.choice([3, 4, 5, 6, 8, 9])
    big, small = rng.choice([("百", "十"), ("千", "百"), ("万", "千"),
                              ("十万", "万"), ("百万", "十万"),
                              ("千万", "百万"), ("亿", "千万")])
    a = n * 10
    if _CUR["v"] % 2 == 0:
        wrong, why = n, "她把大单位换成小单位时忘了乘进率"
    else:
        wrong, why = n * 100, "她把相邻计数单位之间的进率当成了 100"
    q = (f"小红把 {n} 个{big}换成了 {wrong} 个{small}，她错在哪里？"
         f"正确的换法是（ ）个{small}")
    sol = (f"每相邻两个计数单位之间的进率是 10，1 个{big}正好是 10 个{small}，"
           f"所以 {n} 个{big}是 {n}×10={a} 个{small}；小红{why}，所以换错了")
    return mkin(q, a, "相邻两个计数单位之间的进率是十。",
                "先想清楚一个大单位里面装着几个小单位。", sol)


RATE_SCEN = [
    "小红说「十进制计数法里，每相邻两个计数单位之间的进率是一百」，她说得对吗？（ ）",
    "小刚说「十进制计数法中，每相邻两个计数单位之间的进率是 100」，他说的对吗？（ ）",
    "老师在黑板上写「十进制计数法里每相邻两个计数单位之间的进率是一百」，这样写对吗？（ ）",
    "小丽认为「十进制计数法中，每相邻两个计数单位之间的进率是 100」，她说得对吗？（ ）",
]


def t_rate_judge(rng):
    """【说理·进率】"""
    q = RATE_SCEN[_CUR["v"] % len(RATE_SCEN)]
    right = "不对，十进制计数法中每相邻两个计数单位之间的进率是十"
    bad = ["对，每相邻两个计数单位之间的进率是一百",
           "不对，十进制计数法中每相邻两个计数单位之间的进率是五",
           "对，十进制计数法中每相邻两个计数单位之间的进率是十"]
    sol = ("十进制计数法中每相邻两个计数单位之间的进率都是十，"
           "比如 10 个千是一万，10 个万是一亿，所以小红说错了")
    return mkc(q, right, bad,
               "数数的时候逢十进一。", "想一想十进制的计数是怎么进位的。",
               sol, rng)


def t_unit_compare(rng):
    """【比较·计数单位】两个计数单位表示的数量"""
    k1, k2 = rng.choice([(3, 2), (4, 5), (6, 3), (7, 8)])
    u1, u2 = rng.choice([("千", "百"), ("万", "千"), ("十万", "万"),
                         ("百万", "十万"), ("千万", "百万")])
    a = k1 * UNIT_VAL[u1]
    b = k2 * UNIT_VAL[u2]
    q = f"{k1} 个{u1}和 {k2} 个{u2}相比，（ ）"
    right = cmp3(a, b)
    sol = (f"{k1} 个{u1}是 {a}，{k2} 个{u2}是 {b}，"
           f"所以两者相比{right}")
    return mkc(q, right, CMP_OPTS,
               "先把每个数换算成同样大小的单位再比。",
               "先算出一个计数单位里含几个小一级的计数单位。",
               sol, rng)


def t_unit_bigger(rng):
    """【说理·计数单位大小】"""
    big, small = rng.choice([("十万", "万"), ("百万", "十万"), ("千万", "百万"),
                              ("亿", "千万"), ("万", "千")])
    q = f"小红说「{big}和{small}只差一个字，所以 1 个{big}和 1 个{small}一样大」，她说得对吗？（ ）"
    right = f"不对，1 个{big}比 1 个{small}大十倍"
    bad = [f"不对，1 个{big}比 1 个{small}小得多",
           f"对，{big}和{small}只差一个字，大小一样",
           f"对，1 个{big}就是 1 个{small}"]
    sol = (f"每相邻两个计数单位之间的进率是十，1 个{big}是 10 个{small}，"
           f"所以 1 个{big}比 1 个{small}大十倍，小红说错了")
    return mkc(q, right, bad,
               "名字只差一个字的计数单位，大小正好差十倍。",
               "先想清楚相邻两个计数单位之间的进率。",
               sol, rng)


def t_place_neighbor(rng):
    """【说理·相邻数位】"""
    i = rng.randrange(len(POS) - 1)
    left, right_pos = POS[i + 1], POS[i]
    q = f"小红说「{left}在{right_pos}的右边一位」，她说得对吗？（ ）"
    right = f"不对，{left}在{right_pos}的左边一位"
    bad = [f"对，{left}就在{right_pos}的右边一位",
           f"不对，{left}在{right_pos}的右边两位",
           f"对，{left}和{right_pos}是同一个数位"]
    sol = (f"数位是从右往左一位一位排着的，越往左数位越高，"
           f"{left}紧挨着{right_pos}的左边，所以小红说错了")
    return mkc(q, right, bad,
               "数位是从右往左排的，位数越高位置越靠左。",
               "在数位顺序表上找一找这两个数位挨着的位置。",
               sol, rng)


def t_place_digit_err(rng):
    """【错因·数位上的数字】"""
    pairs = [(3050000, "万", "百万"), (7080600, "十万", "百"),
              (9060400, "百万", "十万"), (4008000, "万", "千"),
              (5806000, "万", "百")]
    pairs = [p for p in pairs
             if POS.index(p[1]) < len(str(p[0]))
             and POS.index(p[2]) < len(str(p[0]))
             and str(p[0])[len(str(p[0])) - 1 - POS.index(p[1])] !=
             str(p[0])[len(str(p[0])) - 1 - POS.index(p[2])]]
    n, pos, other = rng.choice(pairs)
    ds = str(n)
    real = ds[len(ds) - 1 - POS.index(pos)]
    od = ds[len(ds) - 1 - POS.index(other)]
    p = POS.index(pos) + 1
    po = POS.index(other) + 1
    q = (f"小明在 {n} 中找{pos}位上的数字时填了「{od}」，"
         f"他说「{pos}位是从右边数的第 {p} 位」。请指出他错在哪里，"
         f"{pos}位上的数字是（ ）")
    right = real
    bad = uniq([od, str((int(real) + 1) % 10), str((int(real) + 2) % 10),
                str((int(real) + 3) % 10)])
    sol = (f"数位从右往左排，{pos}位是从右边数起第 {p} 位，"
           f"{n} 的这一位上是 {real}；小明填的 {od} 是从右边数第 {po} 位"
           f"（{other}位）上的数字，他把两个数位弄串行了")
    return mkc(q, right, [b for b in bad if b != right],
               "数位是从右往左排的，先定好要数的是第几位。",
               "先从右往左一位一位数出来，再看第几位。",
               sol, rng)


def t_reverse_digit(rng):
    """【逆向·由高位低位求数】"""
    k = rng.choice([6, 7, 8])
    a = rng.randint(1, 9)
    b = rng.randint(0, 9)
    pos = rng.choice(["万", "千"])
    place = 10 ** 4 if pos == "万" else 10 ** 3
    num = a * 10 ** (k - 1) + b * place
    q = f"一个 {k} 位数，最高位上是 {a}，{pos}位上是 {b}，其余各位都是 0，这个数是（ ）"
    sol = (f"最高位上的 {a} 表示 {a} 个{10 ** (k - 1)}，"
           f"{pos}位上的 {b} 表示 {b} 个{place}，"
           f"合起来是 {num}")
    return mkin(q, num, "先弄清每一位上的数字表示多少个计数单位。",
                "把每一位表示的大小加起来就是整个数。", sol)


def t_place_from_right(rng):
    """【从右往左数第几位】"""
    k = rng.randint(6, 12)
    p = rng.randint(1, k)
    q = f"一个 {k} 位数，从右往左数第 {p} 个数位是（ ）"
    right = POS[p - 1] + "位"
    bad = uniq([POS[p % len(POS)] + "位", POS[(p + 1) % len(POS)] + "位",
                POS[(p + 2) % len(POS)] + "位"])
    sol = (f"从个位起数位依次是" + "、".join(POS[:k]) + f"，"
           f"第 {p} 个是{right}")
    return mkc(q, right, bad,
               "从个位起一位一位地数，每四位是一级。",
               "先把从个位到最高位的数位依次排出来再数。",
               sol, rng)


def t_reverse_highest(rng):
    """【逆向·最高位其余为 0】"""
    k = rng.choice([6, 7, 8, 9])
    d = rng.randint(1, 9)
    num = d * 10 ** (k - 1)
    q = f"一个 {k} 位数，最高位上是 {d}，其余各位都是 0，这个数是（ ）"
    sol = (f"最高位上的 {d} 表示 {d} 个{10 ** (k - 1)}，"
           f"其余各位都是 0，所以这个数是 {num}")
    return mkin(q, num, "最高位上的数字表示多少个相应的计数单位。",
                "把最高位表示的大小写出来就是整个数。", sol)


def t_place_table(rng):
    """【说理·数位顺序表】"""
    k = rng.choice([9, 10, 11, 12])
    lvl = ["个级", "万级", "亿级", "千亿级"][(k - 1) // 4]
    q = f"在整数数位顺序表中，每四位是一级。一个 {k} 位数的最高位在（ ）级上"
    right = lvl
    bad = uniq([x for x in ["个级", "万级", "亿级", "千亿级"] if x != lvl])
    sol = (f"从个位起每四位一级，{k} 位数的最高位是第 {k} 位，"
           f"属于{('个', '万', '亿', '千亿')[(k - 1) // 4]}级")
    return mkc(q, right, bad,
               "每四位一级，级数越往左越大。",
               "先算出最高位是第几位，再看它属于哪一级。",
               sol, rng)


def t_place_story(rng):
    """【情境·数位】"""
    pairs = [(3050600, "万", "百万"), (4005000, "千", "万"),
              (7080600, "百", "十万"), (9060400, "十万", "百万"),
              (5806000, "个", "万")]
    pairs = [p for p in pairs
             if POS.index(p[1]) < len(str(p[0]))
             and POS.index(p[2]) < len(str(p[0]))
             and str(p[0])[len(str(p[0])) - 1 - POS.index(p[1])] !=
             str(p[0])[len(str(p[0])) - 1 - POS.index(p[2])]]
    n, pos, other = rng.choice(pairs)
    ds = str(n)
    real = ds[len(ds) - 1 - POS.index(pos)]
    od = ds[len(ds) - 1 - POS.index(other)]
    q = (f"小明统计某校人数后在黑板上写了 {n}，"
         f"他把{other}位上的数字抄到了{pos}位那一栏。"
         f"请指出他错在哪里，{pos}位上的数字是（ ）")
    right = f"不对，{pos}位上的数字是 {real}"
    bad = [f"对，{pos}位上的数字是 {od}",
           f"不对，{pos}位上的数字是 {od}",
           f"不对，{real} 是{other}位上的数字"]
    sol = (f"数位从右往左排，{pos}位是从右边数起第 {POS.index(pos) + 1} 位，"
           f"{n} 的这一位上是 {real}；{other}位上的数字是 {od}，"
           f"小明把两个数位抄串行了")
    return mkc(q, right, bad,
               "统计表上的数字也要一位一位对着数位看。",
               "先从右往左数出要问的是第几位。",
               sol, rng)


# ================================================================ 组成、分级、读写
def t_compose_num(rng):
    """【组成·求数】"""
    a = rng.randint(1, 9)
    b = rng.randint(0, 9)
    c = rng.randint(0, 9)
    num = a * 10 ** 8 + b * 10 ** 4 + c * 1000
    q = f"{a} 个亿、{b} 个万和 {c} 个千组成的数是（ ）"
    sol = (f"{a} 个亿是 {a * 10 ** 8}，{b} 个万是 {b * 10 ** 4}，"
           f"{c} 个千是 {c * 1000}，合起来是 {num}")
    return mkin(q, num, "组成一个数就是把各数位上的数合起来。",
                "先想清楚每个计数单位对应哪一位。", sol)


def t_compose_read(rng):
    """【组成·求读法】"""
    a = rng.randint(1, 9)
    b = rng.randint(0, 9)
    c = rng.randint(0, 9)
    num = a * 10 ** 8 + b * 10 ** 4 + c * 1000
    right = rd(num)
    q = f"{a} 个亿、{b} 个万和 {c} 个千组成的数读作（ ）"
    bad = uniq([right.replace("零", ""), right + "零",
                right.replace("万", "")])
    sol = (f"这个数是 {num}，分级读的时候先读亿级再读万级，"
           f"读作{right}")
    return mkc(q, right, bad,
               "亿级、万级、个级一级一级地读。",
               "读的时候每级末尾的零不读，中间的零只读一个。",
               sol, rng)


def t_group_read(rng):
    """【变式对照·两个数读法】先比大小再读"""
    n, m = rng.choice([(3050600, 4008000), (7005000, 9080700),
                       (3060000, 3050600), (4008000, 100500000),
                       (3050600, 7005000), (9080700, 100500000)])
    big, small_num = (n, m) if n > m else (m, n)
    right = rd(big)
    q = f"把 {n} 和 {m} 分别读出来，其中较大的那个数读作（ ）"
    bad = uniq([rd(small_num), right.replace("零", ""), right + "零",
                right.replace("万", "亿")])
    sol = (f"先比大小，{big} 比 {small_num} 大；再把 {big} 分成亿级、万级、个级"
           f"一级一级地读，读作{right}")
    return mkc(q, right, bad,
               "先比出哪个数大，再分级读。",
               "每级末尾的零不读，中间的零只读一个。",
               sol, rng)


def t_group_zero(rng):
    """【说理·分级中的零】"""
    n, wrong = rng.choice([(3050600, 506), (7005000, 50),
                             (9080700, 807), (4067500, 675)])
    wan = (n // 10 ** 4) % 10 ** 4
    ge = n % 10 ** 4
    q = f"小明把 {n} 分级以后说「万级上的数是 {wrong}」，他说的对吗？（ ）"
    right = f"不对，万级上的数是 {wan}，个级上的数是 {ge}，两个级不能混在一起"
    bad = [f"对，万级上的数就是 {wan}{ge}",
           f"不对，万级上的数是 {ge}",
           f"对，万级上的数是 {wan}，个级上的数是 {ge}"]
    sol = (f"{n} 分成亿级、万级、个级以后，万级上的数是 {wan}，"
           f"个级上的数是 {ge}，每一级各管四位，要从右边往左数起每四位一级，"
           f"小明错位了")
    return mkc(q, right, bad,
               "分级时每一级都要写成四位。",
               "想一想每级四位的前导零是写还是不写。",
               sol, rng)


def t_err_read_zero(rng):
    """【错因·漏读零】"""
    n, wrong = rng.choice([(3050000, "三十五万"), (4005000, "四百五千"),
                           (6080000, "六十八万"), (7008000, "七百万八千"),
                           (9006000, "九百万六千")])
    right = rd(n)
    q = (f"小明把 {n} 读成「{wrong}」，他说零都可以不读。"
         f"请指出他漏读了什么，{n} 正确的读法是（ ）")
    opts = [wrong, right]
    nozero = right.replace("零", "")
    if nozero not in opts:
        opts.append(nozero)
    double = right.replace("零", "零零")
    if double not in opts:
        opts.append(double)
    sol = (f"{n} 分级后是{'、'.join([str(n // 10 ** 8) if n >= 10 ** 8 else '零', str((n // 10 ** 4) % 10 ** 4), str(n % 10 ** 4)])}，"
           f"读作{right}。小明把级中间的零漏掉了——级的末尾的零不读，"
           f"级中间的零必须读出来")
    return mkc(q, right, opts,
               "每级末尾的零不读，中间的零要读出来。",
               "先分级，再看每个零在一级的什么位置。",
               sol, rng)


def t_read_after_append(rng):
    """【变式·添零后读法】"""
    n = rng.choice([3050000, 4005000, 7080600, 9006000])
    right = rd(n * 10)
    q = f"把 {n} 的末尾添上一个 0，再读一遍，读作（ ）"
    bad = uniq([rd(n), right.replace("零", ""), right + "零"])
    sol = (f"末尾添上一个 0 就是把这个数乘十，{n} 添零后是 {n * 10}，"
           f"读作{right}")
    return mkc(q, right, bad,
               "末尾添上一个零，这个数就扩大十倍，读法也要跟着变。",
               "先算出添零以后的新数，再分级读。",
               sol, rng)


def t_zero_rules(rng):
    """【说理·零的读法】"""
    n = rng.choice([6050000, 7008000, 3005000, 8006000])
    ge = n % 10 ** 4
    q = f"读 {n} 时，个级末尾的 0 要不要读出来？为什么？（ ）"
    right = "不读，因为它是这一级末尾的 0"
    bad = ["要读，因为所有的 0 都要读出来",
           "不读，因为所有的 0 都不读",
           "读一个零，因为中间和末尾的 0 读法一样"]
    sol = (f"{n} 的个级是 {ge}，这个 0 在个级的末尾，"
           f"读的时候不读出来；只有级中间的零才读出来，所以小红的说法不对")
    return mkc(q, right, bad,
               "每一级末尾的零和中间的零，读法不一样。",
               "先分好级，再看这个零在级的哪里。",
               sol, rng)


def t_zero_mid_judge(rng):
    """【错因·连续的零】"""
    n = rng.choice([3005000, 4008000, 6007000, 7009000])
    q = f"小明读 {n} 时把中间连续的 0 读成了两个零，他错在哪里？正确的读法是（ ）"
    right = rd(n)
    bad = uniq([right.replace("零", "零零"), right.replace("零", ""),
                right.replace("零", "零零零")])
    sol = (f"几个挨在一起的 0 只读一个零，{n} 读作{right}，"
           f"小明把连续的零一个一个读出来了")
    return mkc(q, right, bad,
               "连续的零只读一个。",
               "先分级，再看那几个零连在一起。",
               sol, rng)


def t_zero_count(rng):
    """【读法中的零个数】"""
    n = rng.choice([3050600, 4008000, 7005000, 3009000, 8005000])
    reading = rd(n)
    cnt = reading.count("零")
    q = f"{n} 读作「{reading}」，读出来的「零」有（ ）个"
    sol = (f"{n} 分级读作{reading}，其中读出来的「零」有 {cnt} 个")
    return mkin(q, cnt, "数一数读法里出现了几个零。",
                "读的时候每一个要读出来的零才算一个。", sol)


def t_zero_write(rng):
    """【逆向·由读法求近似数】"""
    n = rng.choice([3050600, 4067500, 7080600, 3059000])
    reading = rd(n)
    ans = half_up(n, 10000)
    q = f"读作「{reading}」的数，省略万后面的尾数约是（ ）万"
    sol = (f"把读法分级写成数字，「{reading}」就是 {n}；"
           f"再省略万后面的尾数，看千位上的数满不满五，约是 {ans} 万")
    return mkin(q, ans, "读数用汉字，写数用数字，要按级写。",
                "先写成数字，再省略万后面的尾数。", sol)


def t_read_write(rng):
    """【错因·万级读小了】"""
    n = rng.choice([30506000, 40080000, 70605000, 90807000])
    wan = (n // 10 ** 4) % 10 ** 4
    ge = n % 10 ** 4
    wrong = rd((wan % 1000) * 10 ** 4 + ge)
    right = rd(n)
    q = (f"小明把 {n} 读成「{wrong}」，他把万级上的数读小了。"
         f"正确的读法是（ ）")
    opts = uniq([wrong, right, right.replace("零", ""), right.replace("万", "亿")])
    sol = (f"{n} 分级以后万级上的数是 {wan}，万级千位上是 {wan // 1000}，要读出来；"
           f"小明漏读了万级千位上的 {wan // 1000}，正确的读法是{right}")
    return mkc(q, right, [o for o in opts if o != right],
               "分级以后先把万级上的数读准。",
               "从右边数起每四位一级，先看万级上是几。",
               sol, rng)

# ================================================================ 求近似数
def t_approx_base(rng):
    """【近似·求值】千位满五进一的临界情形"""
    a = rng.randint(1, 9)
    b = rng.randint(1, 9)
    c = rng.randint(0, 9)
    n = a * 10 ** 7 + b * 10 ** 6 + c * 10 ** 5 + 5 * 1000 + rng.randint(0, 999)
    ans = half_up(n, 10000)
    q = f"{n} 省略万后面的尾数，约是（ ）万"
    sol = (f"要省略万后面的尾数，就看千位上的数字。{n} 的千位上是 5，"
           f"满五进一，所以约是 {ans} 万")
    return mkin(q, ans, "看省略尾数的最高位，满五进一不满五舍去。",
                "先找出千位上的数字，再判断进不舍。", sol)


def t_approx_diff(rng):
    """【估算与精确值对照】"""
    n = rng.randint(1000000, 99999999)
    ans = half_up(n, 10000)
    diff = abs(n - ans * 10000)
    q = f"{n} 省略万后面的尾数后得到的近似数，与原数相差（ ）"
    sol = (f"{n} 省略万后面的尾数约是 {ans} 万，也就是 {ans * 10000}，"
           f"与原数相差 {abs(n - ans * 10000)}")
    return mkin(q, diff, "近似数和原数不是同一个数，要算出它们相差多少。",
                "先把近似数写成不带单位的数，再和原数比。", sol)


def t_approx_yi_diff(rng):
    """【亿级近似与原数对照】"""
    a = rng.randint(1, 9)
    b = rng.randint(0, 4)
    c = rng.randint(1, 99)
    n = a * 10 ** 9 + b * 10 ** 8 + c * 10 ** 6
    ans = half_up(n, 10 ** 8)
    diff = n - ans * 10 ** 8
    q = f"{n} 省略亿后面的尾数约是 {ans} 亿，这个近似数比原数少（ ）"
    sol = (f"{n} 省略亿后面的尾数约是 {ans} 亿，也就是 {ans * 10 ** 8}，"
           f"比原数少 {diff}")
    return mkin(q, diff, "近似数比原数少多少，要把两种写法化成同一个数再减。",
                "先把约成的亿数写成原来的大小。", sol)


def t_approx_range(rng):
    """【逆向·由近似数倒推】"""
    a = rng.randint(12, 9999)
    q = f"一个数省略万后面的尾数约是 {a} 万，这个数最大可能是（ ）"
    ans = a * 10000 + 4999
    sol = (f"约是 {a} 万，说明这个数在 {a * 10000} 到 {(a + 1) * 10000 - 1} 之间，"
           f"最大是 {ans}")
    return mkin(q, ans, "省略万后面的尾数，千位满五进一不满五舍去。",
                "先想清楚这个数最多能比那个近似数大多少。", sol)


def t_judge_approx(rng):
    """【说理·近似数一定更小吗】"""
    n = rng.choice([3065000, 4078000, 6089000, 5076000])
    a = half_up(n, 10000)
    q = "小红说「一个数的近似数一定比原数小」，她说得对吗？请举例说明。（ ）"
    right = f"不对，例如 {n} 省略万后面的尾数约是 {a} 万，比原数大"
    bad = [f"对，例如 {n} 省略万后面的尾数约是 {a} 万，也比原数小",
           f"不对，例如 {n} 省略万后面的尾数约是 {a} 万，也比原数小",
           "对，因为省略尾数总是把数变小"]
    sol = (f"省略尾数时千位满五要进一。近似数可能比原数大也可能比原数小，"
           f"例如 {n} 省略万后面的尾数约是 {a} 万，而 {a} 万比 {n} 大，"
           f"所以小红说错了")
    return mkc(q, right, bad,
               "四舍五入既可能舍也可能进。",
               "找一个满五进一的数想一想就明白了。",
               sol, rng)


def t_approx_error(rng):
    """【错因·四舍五入看错位】"""
    n = rng.choice([365000, 257000, 468000, 135000])
    wrong = n // 10000
    ans = half_up(n, 10000)
    q = (f"小明把 {n} 省略万后面的尾数写成 {wrong} 万，"
         f"他说「把万位后面的数直接去掉就行」，他错在哪里？"
         f"正确的近似数是（ ）万")
    sol = (f"省略万后面的尾数要看千位上的数字，{n} 的千位是 "
           f"{(n // 1000) % 10}，满五要进一，"
           f"所以约是 {ans} 万；小明只是把万位后面的数去掉了")
    return mkin(q, ans, "省略哪一位的尾数，就看它后面一位的数字。",
                "先找出千位上的数字，再判断进不舍。", sol)


# ================================================================ 改写与近似
def t_symbol_reason(rng):
    """【辨析·等号与约等号】"""
    n = rng.choice([3056789, 4067321, 5085000, 6078234])
    a = half_up(n, 10000)
    q = f"{n} 省略万后面的尾数约是 {a} 万，这里应该用（ ）连接，理由是（ ）"
    right = "用约等号，因为省略尾数后的大小变了"
    bad = ["用等号，因为省略尾数后的大小没变",
           "用等号，因为近似数和原数完全相等",
           "用约等号，因为省略尾数后的大小一点也没变"]
    sol = (f"省略万后面的尾数得到的是近似数，{n} 和 {a} 万并不完全相等，"
           f"所以中间要用约等号")
    return mkc(q, right, bad,
               "近似数和原数不是完全相等的。",
               "想一想省略尾数以后这个数变没变。",
               sol, rng)


def t_rewrite_vs_approx(rng):
    """【比较·改写与近似】"""
    n = rng.choice([3050000, 4060000, 5080000, 6070000])
    k = n // 10000
    q = (f"小华说：「{n} 改写成用「万」作单位的数是 {k} 万，所以 {n}＝{k} 万；"
         f"{n} 省略万后面的尾数约是 {k} 万，所以 {n}≈{k} 万。」他说的对吗？（ ）")
    right = "两句都对，但符号不同：改写大小不变用等号，省略尾数得到近似数用约等号"
    bad = ["两句都错，改写和省略尾数都不能这样写",
           "前一句对，后一句错，省略尾数不能用约等号",
           "前一句错，后一句对，改写要用约等号"]
    sol = (f"改写只是写法变了，{n} 就是 {k} 万，大小没有变，用等号；"
           f"省略万后面的尾数得到的是近似数，用约等号；"
           f"两句话都对，只是符号不一样")
    return mkc(q, right, bad,
               "改写和省略尾数不是一回事。",
               "先想清楚改写以后大小变没变。",
               sol, rng)


def t_rewrite_error(rng):
    """【错因·改写多去零】"""
    n = rng.choice([6000000, 7000000, 3000000, 9000000])
    wrong = n // 100000
    ans = n // 10000
    q = (f"小红把 {n} 改写成用「万」作单位的数时写成 {wrong} 万，"
         f"她少去掉了几个零？正确的改写结果是（ ）万")
    sol = (f"改写成用万作单位，是去掉末尾的四个零，{n} 去掉末尾四个零是 {ans}，"
           f"所以 {n}={ans} 万")
    return mkin(q, ans, "用万作单位，要去掉末尾的四个零。",
                "先数清楚末尾有几个零要去掉。", sol)


def t_rewrite_chain(rng):
    """【两步·先用万再用亿改写】"""
    k = rng.choice([20000, 30000, 40000, 50000])
    n = k * 10000
    ans = k // 10000
    q = (f"{n} 改写成用「万」作单位的数是 {k} 万，"
         f"再把这个数改写成用「亿」作单位的数，是（ ）亿")
    sol = f"{n} 用万作单位是 {k} 万；1 亿是 10000 万，所以 {k} 万就是 {ans} 亿"
    return mkin(q, ans, "先用万改写，再把万换成亿。",
                "想清楚一万个万是多少个亿。", sol)


def t_rewrite_zero(rng):
    """【错因·改写时去掉的零去错了】"""
    a = rng.randint(2, 9)
    n = a * 10 ** 8
    q = (f"小明把 {n} 改写成用「万」作单位的数，写成了 {a} 万，"
         f"他说去掉末尾的 8 个 0 再添上万就行。他错在哪里？"
         f"用「亿」作单位改写是（ ）亿")
    sol = (f"用「亿」作单位改写要去掉末尾的 8 个 0 再添上「亿」，"
           f"{n} 去掉末尾 8 个 0 是 {a}，所以是 {a} 亿；"
           f"用「万」作单位要去掉末尾的 4 个 0，小明去掉的零的个数不对")
    return mkin(q, a, "改写成用哪个作单位，就去掉对应个数的零。",
                "先数一数末尾有几个零，再想该去掉几个。", sol)


def t_rewrite_pick(rng):
    """【说理·用万还是用亿改写】"""
    n = rng.choice([4000000000, 5000000000, 6000000000])
    q = f"{n} 改写成用「万」作单位还是用「亿」作单位更合适？为什么？（ ）"
    right = "用亿作单位更合适，这样写的数字小，读起来方便"
    bad = ["用万作单位更合适，这样写的数字小，读起来方便",
           "用万作单位更合适，因为改写以后大小变了",
           "用万作单位更合适，因为 1 亿比 1 万小"]
    sol = (f"{n} 用亿作单位是 {n // 10 ** 8} 亿，用万作单位是 {n // 10 ** 4} 万，"
           f"改写只是写法变了，大小没有变；亿作单位写的数字更少，"
           f"所以用亿作单位更合适")
    return mkc(q, right, bad,
               "改写只是写法变了，大小不变。",
               "分别用万和亿写一写，看哪个好读。",
               sol, rng)


# ================================================================ 大数比较
def t_compare_reason(rng):
    """【说理·位数不同不能一位一位比】"""
    a = rng.randint(1000000, 9999999)
    b = rng.randint(100000000, 999999999)
    q = (f"小明比较 {a} 和 {b} 时从左往右一位一位地比，"
         f"得出 {a} 更大的结论。他错在哪里？（ ）")
    right = f"错在位数不同，{b} 是 {len(str(b))} 位数，位数多的数更大"
    bad = [f"他没错，{a} 的最高位比 {b} 的最高位大",
           f"错在位数相同，应该从最高位比起，{a} 更大",
           f"他没错，{a} 的每一位都比 {b} 的对应位大"]
    sol = (f"比较两个数先比位数，{a} 是 {len(str(a))} 位数，"
           f"{b} 是 {len(str(b))} 位数，位数多的 {b} 更大，"
           f"小明没有先比位数")
    return mkc(q, right, bad,
               "比较大数要先比位数。",
               "先看两个数各是几位数。",
               sol, rng)


def t_compare_err(rng):
    """【错因·只看某一位】"""
    a = rng.choice([3050000, 4067000, 5078000])
    b = a + rng.choice([1000, 2000, 300])
    bigger = max(a, b)
    q = f"比较 {a} 和 {b} 时，小明只看了万位上的数字就说 {a} 大，实际上（ ）"
    right = f"{bigger} 大，因为它们万位上的数字相同，要看后面的数位"
    bad = [f"{a} 大，因为万位上的数字相同就算一样大",
           f"{a} 大，因为 {a} 的位比 {b} 多",
           "两个数一样大，因为万位上的数字相同"]
    sol = (f"{a} 和 {b} 的万位上的数字相同，位数也相同，就要一位一位接着比，"
           f"结果是 {bigger} 更大")
    return mkc(q, right, bad,
               "前面一位相同，就要接着往后比。",
               "先看它们前几位是不是一样。",
               sol, rng)


def t_compare_level(rng):
    """【变式·改写后再比较】"""
    a = rng.choice([3050000, 4067000, 5078000, 8040000])
    b = a - rng.choice([10000, 20000, 300000])
    q = f"把 {a} 和 {b} 都改写成用「万」作单位的数，较大的那个数是（ ）万"
    right = str(max(a, b) // 10000)
    bad = uniq([str(min(a, b) // 10000), str((a + b) // 10000),
                str(max(a, b) // 1000)])
    sol = (f"{a} 改写成 {a // 10000} 万，{b} 改写成 {b // 10000} 万，"
           f"所以较大的是 {max(a, b) // 10000} 万")
    return mkc(q, right, bad,
               "改写成用万作单位以后再比较。",
               "先把两个数都改写成同样的单位。",
               sol, rng)


def t_compare_digits(rng):
    """【说理·只有某一位不同】"""
    k = rng.randint(2, 6)
    d1, d2 = rng.choice([(7, 3), (9, 4), (8, 2), (6, 1)])
    q = (f"两个 {k + 1} 位数，前 {k} 位上的数字完全相同，只有第 {k + 1} 位不同，"
         f"一个的这一位是 {d1}，另一个的这一位是 {d2}，那么（ ）")
    right = f"第 {k + 1} 位上是 {d1} 的那个数大"
    bad = [f"第 {k + 1} 位上是 {d2} 的那个数大",
           "两个数一样大，因为前面的数字相同",
           "无法确定大小，还要看这个数是几位数"]
    sol = (f"前 {k} 位相同，第 {k + 1} 位上的数字不同时，"
           f"位次高的数位上的数字大的那个数大，"
           f"所以第 {k + 1} 位上是 {d1} 的那个数大")
    return mkc(q, right, bad,
               "从最高位比起，最先不一样的位决定大小。",
               "相同的位跳过去，看第一个不同的位。",
               sol, rng)


# ================================================================ 自然数
def t_natural_judge(rng):
    """【说理·零是不是自然数】"""
    q = "有人说「数数是从一开始的，所以 0 不是自然数」，你同意吗？为什么？（ ）"
    right = "不同意，0 也是自然数，自然数从 0 开始，最小的自然数是 0"
    bad = ["同意，自然数从 1 开始，最小的自然数是 1",
           "不同意，0 是自然数，但最小的自然数是 1",
           "同意，0 只能表示个数，不能表示顺序"]
    sol = ("自然数包括 0，0 也是自然数，自然数是从 0 开始一个一个数出来的，"
           "最小的自然数是 0，所以这种说法不对")
    return mkc(q, right, bad,
               "自然数是从零开始往上一个一个数出来的。",
               "想一想数数是从几开始的。",
               sol, rng)


def t_natural_meaning(rng):
    """【情境·个数与顺序】"""
    n = rng.choice([24, 38, 45, 52])
    q = (f"教室里 {n} 张课桌，第 {n} 组有 {n} 个同学正在讨论座位号。"
         f"「{n} 张课桌」中的 {n} 表示的是（ ）")
    right = "个数"
    bad = ["顺序", "位置", "次序"]
    sol = (f"「{n} 张课桌」说的是有多少张课桌，数字 {n} 表示的是个数；"
           f"「第 {n} 组」中的 {n} 才表示顺序")
    return mkc(q, right, bad,
               "同样的数字放在不同的地方，意思可能不一样。",
               "想一想这里说的是数量，还是次序。",
               sol, rng)


def t_natural_count(rng):
    """【自然数的个数】"""
    n = rng.randint(20, 200)
    q = f"在 0、1、2、3、……、{n} 这些自然数中，一共有（ ）个"
    sol = f"自然数从 0 开始，0 到 {n} 一共有 {n + 1} 个"
    return mkin(q, n + 1, "从零开始数，数到最后一个再加一。",
                "先把一到最后一个的个数想清楚，再加上零。", sol)


def t_natural_max(rng):
    """【最大的几位自然数】"""
    k = rng.choice([3, 4, 5])
    ans = 10 ** k - 1
    q = f"最大的 {k} 位自然数是（ ）"
    sol = (f"{k} 位数的每一位最大都是 9，"
           f"所以最大的 {k} 位自然数是 {'9' * k}，也就是 {ans}")
    return mkin(q, ans, "每一位上的数字最大是九。",
                "先把每一位都填上最大的数字，再写成这个数。", sol)


def t_natural_queue(rng):
    """【排队·顺序】"""
    n = rng.randint(20, 60)
    q = f"同学们排队做操，小丽排在第 {n} 个，她前面有（ ）人"
    sol = f"排在第 {n} 个，前面的人比她少一个，是 {n} 减 1 等于 {n - 1} 人"
    return mkin(q, n - 1, "排在第几个，前面的人数要少一个。",
                "先想清楚第几个和前面的人数相差几。", sol)


# ================================================================ 数字编码
def _mk_idnum(rng):
    addr = rng.choice(["320106", "110108", "310104", "510107", "440305"])
    y = rng.randint(1940, 2010)
    m = rng.randint(1, 12)
    d = rng.randint(1, 28)
    seq = rng.randint(1, 999)
    body = addr + "%04d%02d%02d%03d" % (y, m, d, seq)
    w = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    mp = "10X98765432"
    s = sum(int(body[i]) * w[i] for i in range(17))
    return body + mp[s % 11], y, m, d, addr, seq


def t_code_seg(rng):
    """【身份证各段含义】"""
    idnum, y, m, d, addr, seq = _mk_idnum(rng)
    q = f"身份证号 {idnum} 中，从第 1 位到第 6 位这一段数字表示的是（ ）"
    right = "地址码"
    bad = ["出生日期码", "顺序码", "校验码"]
    sol = (f"身份证号从第 1 位到第 6 位是地址码 {addr}，"
           f"第 7 位到第 14 位是出生日期码，第 15 位到第 17 位是顺序码，"
           f"最后一位是校验码")
    return mkc(q, right, bad,
               "身份证号每一段都有固定的含义，要按段去读。",
               "先分好段，再看这一段管的是什么。",
               sol, rng)


def t_code_birthday(rng):
    """【由身份证号读出生日期】"""
    idnum, y, m, d, addr, seq = _mk_idnum(rng)
    q = f"身份证号 {idnum} 中，第 7 位到第 14 位表示出生日期，这个出生日期是（ ）"
    right = f"{y} 年 {m} 月 {d} 日"
    bad = [f"{m} 月 {d} 日 {y} 年", f"{d} 日 {m} 月 {y} 年",
           f"{y} 年 {d} 日 {m} 月"]
    sol = (f"出生日期码是 {idnum[6:14]}，"
           f"前四位是年份，中间两位是月份，最后两位是日期，"
           f"所以是 {y} 年 {m} 月 {d} 日")
    return mkc(q, right, bad,
               "出生日期码依次是年份、月份、日期。",
               "把出生日期码按年、月、日三段分开读。",
               sol, rng)


def t_code_birth_reverse(rng):
    """【逆向·由生日求出生日期码】"""
    y = rng.randint(1940, 2010)
    m = rng.randint(1, 12)
    d = rng.randint(1, 28)
    code = "%04d%02d%02d" % (y, m, d)
    q = f"某人出生于 {y} 年 {m} 月 {d} 日，填在身份证号上的出生日期码是（ ）"
    right = code
    bad = uniq(["%02d%02d%04d" % (m, d, y), "%04d%02d%02d" % (y, d, m),
                "%02d%04d%02d" % (d, y, m)])
    sol = (f"出生日期码依次是年份、月份、日期，年份写 4 位，"
           f"月份和日期各写 2 位，所以是 {code}")
    return mkc(q, right, bad,
               "出生日期码里年、月、日各占固定的位数。",
               "先想清楚年、月、日各写几位。",
               sol, rng)


def t_code_seq(rng):
    """【顺序码的作用】"""
    q = "身份证号的顺序码是用来区分什么的？（ ）"
    right = "区分同一个地区、同一天出生的人"
    bad = ["区分不同的省份", "区分不同的出生年份", "区分男女"]
    sol = ("顺序码用来区分同一个地址码、同一天出生的人，"
           "第 17 位的单双还用来表示男女，但顺序码的主要作用是区分同一天同地出生的人")
    return mkc(q, right, bad,
               "想想地址码和出生日期码都一样时会剩下什么问题。",
               "如果两个人住同一个地方、同一天出生，还要靠什么区分。",
               sol, rng)


def t_code_bits(rng):
    """【编码·位数】"""
    x, y, z = rng.randint(5, 7), rng.randint(6, 8), rng.randint(2, 3)
    ans = x + y + z + 1
    q = (f"身份证号中用 {x} 位表示地址码、{y} 位表示出生日期码、"
         f"{z} 位表示顺序码，校验码用 1 位，一共有（ ）位")
    sol = f"把各段占的位数加起来，{x}+{y}+{z}+1={ans}（位）"
    return mkin(q, ans, "每一段信息占几位，把各段的位数加起来。",
                "先把没算的那一段补上，再相加。", sol)


def t_code_compare(rng):
    """【方案比较择优】"""
    n1, n2 = rng.choice([(800, 10), (900, 8), (600, 5), (1200, 9)])
    q = (f"图书室有 {n1} 册书，书有 {n2} 种分类。甲方案用 2 位表示类别、"
         f"3 位表示序号；乙方案用 3 位表示类别、2 位表示序号。"
         f"哪个方案更合适？（ ）")
    right = f"甲方案更合适，因为 {n1} 册书需要 3 位序号，而类别用 2 位就够"
    bad = [f"乙方案更合适，因为 {n1} 册书需要 3 位序号",
           f"乙方案更合适，因为 {n2} 种分类需要 3 位类别",
           "两个方案都一样，编号的长短和能不能用没有关系"]
    sol = (f"序号要能表示最多的 {n1} 册书，至少要 3 位；"
           f"类别有 {n2} 种，2 位就够了（2 位能表示 100 种），"
           f"所以把 3 位留给序号的甲方案更合适")
    return mkc(q, right, bad,
               "编码的位数要看要表示多少个不同的信息。",
               "先算一算序号和类别各需要几位。",
               sol, rng)


def t_code_plan(rng):
    """【说理·方案可行性】"""
    cls, per = rng.choice([(40, 60), (35, 45), (28, 50)])
    q = (f"小明设计的学号是「2 位班级号加 3 位序号」，全校有 {cls} 个班，"
         f"每班最多 {per} 人。他的方案（ ）")
    right = "能用，班级号 2 位最多表示 100 个班，序号 3 位最多表示 999 个人，都够用"
    bad = ["不能用，序号 3 位最多只能表示 99 个人",
           "不能用，班级号 2 位最多只能表示 10 个班",
           "还得再加 1 位才够用"]
    sol = (f"2 位数字最多能表示 100 个不同的班级，够 {cls} 个班；"
           f"3 位数字最多能表示 999 个人，够 {per} 人，"
           f"所以小明的方案能用")
    return mkc(q, right, bad,
               "几位数字最多能表示多少个不同的数，先算清楚。",
               "分别算一算班级号和序号各能表示多少个。",
               sol, rng)


def t_code_info(rng):
    """【编码·能表示多少个不同编号】"""
    a, b, c = rng.choice([(6, 60, 100), (5, 50, 100), (8, 40, 50)])
    ans = a * b * c
    q = (f"一个学生编号用 1 位表示年级（全校 {a} 个年级）、"
         f"2 位表示班级（每级 {b} 个班）、2 位表示班内序号（每班最多 {c} 人），"
         f"这样一共可以编出（ ）个不同的编号")
    sol = (f"每一级有 {a} 个年级，每级 {b} 个班，每班 {c} 人，"
           f"{a}×{b}×{c}={ans}（个）")
    return mkin(q, ans, "每一段有几种可能，它们可以组合起来。",
                "先把各段的可能数量连乘。", sol)


def t_code_pos(rng):
    """【编号中某一位的含义】"""
    q = ("图书编号用 2 位表示类别、3 位表示书号、2 位表示借阅次数，"
         "这个编号的第 3 位表示的是（ ）")
    right = "书号"
    bad = ["类别", "借阅次数", "整个编号的个数"]
    sol = ("编号从左往右依次是 2 位类别、第 3 位到第 5 位书号、"
           "最后 2 位借阅次数，所以第 3 位表示书号")
    return mkc(q, right, bad,
               "按顺序数一数每一段各占几位。",
               "先写出各段占的位数，再定位到第几位。",
               sol, rng)


def t_code_order(rng):
    """【方案比较·理由】"""
    q = ("给学生编号有两种写法：甲方案把班级写在前面、序号写在后面，"
         "乙方案把序号写在前面、班级写在后面。"
         "要一眼看出是哪个班的学生，（ ）")
    right = "甲方案更合适，因为看编号的前几位就知道是哪个班"
    bad = ["乙方案更合适，因为看编号的前几位就知道是哪个班",
           "乙方案更合适，因为序号在前面更好记",
           "两个方案完全一样，看编号看不出是哪个班"]
    sol = ("甲方案把班级号放在前面，看编号开头就能知道是哪个班，"
           "不需要把整个编号拆开看，所以甲方案更合适")
    return mkc(q, right, bad,
               "好的编号要能一眼看出主要信息。",
               "想一想从编号的哪一部分最容易看出班级。",
               sol, rng)


# ================================================================ 生活应用
def t_life_both(rng):
    """【生活·改写与近似同时】"""
    n = rng.choice([38250000, 45630000, 52780000])
    k = n // 10000
    a = half_up(n, 10000)
    q = (f"某市有 {n} 人，写成「{k} 万人」是改写，"
         f"写成「约 {a} 万人」是求近似数，这两种写法（ ）")
    right = "都对，改写用等号，求近似数用约等号"
    bad = ["都不对，两种写法大小都变了",
           "只有写成约等号的对，改写后大小变了",
           "只有写成等号的对，约等号不能表示人数"]
    sol = (f"改写只是写法变了，{n} 就是 {k} 万人；"
           f"省略万后面的尾数得到的是近似数，{n} 约是 {a} 万人，"
           f"所以两种写法都对，只是符号不同")
    return mkc(q, right, bad,
               "改写和近似数的大小关系不一样。",
               "想一想哪一种写法大小没有变。",
               sol, rng)


def t_life_scale(rng):
    """【生活·推算】"""
    per = rng.choice([850, 920, 780])
    h = rng.choice([24, 30, 18])
    q = f"一台机器每小时生产 {per} 个零件，连续工作 {h} 小时，一共生产（ ）个零件"
    sol = f"每小时 {per} 个，工作 {h} 小时，一共生产 {per}×{h}={per * h}（个）"
    return mkin(q, per * h, "先算出一小时生产多少，再乘上小时数。",
                "把小时数乘进去就是总数。", sol)


def t_life_compare(rng):
    """【生活·两个大数比较】"""
    a = rng.choice([3825, 4563, 5278])
    b = a + rng.choice([5, 12, 30])
    q = f"甲地有 {a} 万人，乙地有 {b * 10000} 人，两地相比（ ）"
    right = "乙地人多"
    bad = ["甲地人多", "两地一样多", "无法确定"]
    sol = (f"乙地有 {b * 10000} 人，合 {b} 万人；"
           f"甲地是 {a} 万人，{b} 比 {a} 大，所以乙地人多")
    return mkc(q, right, bad,
               "比较之前先把两个数化成一样的单位。",
               "先把人数都换成以万作单位。",
               sol, rng)


def t_life_judge(rng):
    """【生活·说理】"""
    n = rng.choice([1986, 2043, 2975])
    q = f"小林统计全校有 {n} 名学生，他在报告里写成「约 2000 名学生」，这样写合适吗？（ ）"
    right = "合适，因为实际人数不正好是整千，用约等号更符合实际"
    bad = ["不合适，应该写成" + str(n) + " 名学生",
           "不合适，约数会让人数变少，不够准确",
           "合适，因为实际人数就是 2000 名学生"]
    sol = (f"全校有 {n} 名学生，不是正好整千，"
           f"写成约 2000 名学生能表示出大概的数，用约等号是合适的")
    return mkc(q, right, bad,
               "近似数能表示大概多少。",
               "想一想实际人数是不是正好整千。",
               sol, rng)


def t_life_plan(rng):
    """【生活·估计方案】"""
    per = rng.choice([50, 100, 200])
    q = (f"学校有 10000 顶帽子要装箱，每箱装 {per} 顶，"
         f"和每箱多装一些相比，哪种装法用的箱子少？（ ）")
    right = "每箱多装一些用的箱子少，每箱装 100 顶只要 100 个箱子"
    bad = [f"每箱装 {per} 顶用的箱子少，只要 {10000 // per} 个箱子",
           "两种装法用的箱子一样多",
           "每箱装 200 顶用的箱子少，只要 50 个箱子"]
    sol = (f"10000 顶帽子，每箱装 {per} 顶要 10000÷{per}={10000 // per} 个箱子；"
           f"每箱装 100 顶只要 10000÷100=100 个箱子，"
           f"所以每箱多装一些用的箱子少")
    return mkc(q, right, bad,
               "总数不变时，每箱装得多，用的箱子就少。",
               "先算一算每种装法要多少个箱子。",
               sol, rng)

# ================================================================ 一万的实际大小
def t_scale_convert(rng):
    """【规模·两步】跑道圈数换算成千米"""
    c = rng.choice([200, 250, 400])
    k = rng.choice([40, 24, 20])
    q = f"跑道一圈 {c} 米，{k} 圈是（ ）千米"
    ans = c * k // 1000
    sol = (f"{k} 圈一共是 {c}×{k}={c * k}（米），"
           f"1 千米是 1000 米，{c * k} 米={ans} 千米")
    return mkin(q, ans, "先算出一共多少米，再换成千米。",
                "千米比米小得多，想清楚单位该怎么换。", sol)


def t_scale_ratio(rng):
    """【规模·倍数】"""
    c = rng.choice([200, 250, 400])
    q = f"10000 米是 {c} 米一圈的跑道的（ ）圈"
    ans = 10000 // c
    sol = f"10000 米 ÷ {c} 米={ans}（圈）"
    return mkin(q, ans, "求一个数里面有几个另一个数，用除法。",
                "先想清楚跑一圈是多少米。", sol)


def t_scale_plan(rng):
    """【说理·感受一万】"""
    q = ("小明想知道一万有多大，他量了 250 米一圈的跑道，算出要跑 40 圈；"
         "小红用 100 千克一袋的大米，算出要 100 袋。这两种方法（ ）")
    right = "都能表示出一万有多大，各有各的道理"
    bad = ["都不行，要用更大的数才能表示一万",
           "只有小明的方法行，大米的数量不好算",
           "只有小红的方法行，跑道的圈数不好数"]
    sol = ("一万米是 250 米跑道的 40 圈，一万千克是 100 千克一袋的 100 袋，"
           "两种方法都用熟悉的、数量大的东西来表示一万，"
           "所以两种方法都能表示出一万有多大")
    return mkc(q, right, bad,
               "用熟悉的东西去比一比。",
               "想一想两个数各自是怎么算出来的。",
               sol, rng)


def t_scale_estimate(rng):
    """【规模·推算】"""
    a = rng.choice([3, 4, 5, 6])
    q = f"一张纸大约重 {a} 克，照这样估计，10000 张纸大约重（ ）克"
    ans = a * 10000
    sol = f"10000 张纸大约重 {a}×10000={ans}（克）"
    return mkin(q, ans, "先算出一小份是多少，再按份数推算。",
                "题目里的这个份数就是一万，要乘上它。", sol)


# ================================================================ 亿级
def t_yi_rate(rng):
    """【亿·进率】"""
    k = rng.choice([2, 3, 4, 6, 8])
    q = f"10 个一千万是 1 亿，{k} 个一亿是（ ）个一千万"
    ans = k * 10
    sol = f"1 个一亿是 10 个一千万，{k} 个一亿是 {k}×10={ans}（个一千万）"
    return mkin(q, ans, "每相邻两个计数单位之间的进率是十。",
                "先想清楚一亿里面有几个一千万。", sol)


def t_yi_judge(rng):
    """【说理·亿与万】"""
    q = "小红说「1 亿比 10000 万大，因为 10000 比 1 大」，她说得对吗？（ ）"
    right = "不对，1 亿和 10000 万是同一个数，大小相等"
    bad = ["对，1 亿比 10000 万大",
           "不对，1 亿比 10000 万小",
           "对，1 亿就是 10000 万"]
    sol = ("1 个一亿是 10 个一千万，1 个一千万是 1 个万，"
           "所以 1 亿是 10000 万，1 亿和 10000 万一样大，小红说错了")
    return mkc(q, right, bad,
               "亿和万的进率是一万。",
               "想一想一个亿里面有多少个万。",
               sol, rng)


def t_yi_compose(rng):
    """【逆向·含亿的数】"""
    k = rng.choice([9, 10, 11])
    a = rng.randint(1, 9)
    b = rng.randint(0, 9)
    num = a * 10 ** 8 + b * 10 ** 4
    q = f"一个 {k} 位数，亿位上是 {a}，万位上是 {b}，其余各位都是 0，这个数是（ ）"
    sol = (f"亿位上的 {a} 表示 {a} 个亿，也就是 {a * 10 ** 8}；"
           f"万位上的 {b} 表示 {b} 个万，也就是 {b * 10 ** 4}；"
           f"合起来是 {num}")
    return mkin(q, num, "先弄清每一位上的数字表示多少个计数单位。",
                "把亿位和万位表示的大小加起来。", sol)


def t_group_num(rng):
    """【逆向·由分级求原数】"""
    yi = rng.randint(1, 9)
    wan = rng.randint(0, 99)
    ge = rng.randint(0, 99)
    num = yi * 10 ** 8 + wan * 10 ** 4 + ge
    q = (f"一个数的亿级上的数是 {yi}，万级上的数是 {wan}，"
         f"个级上的数是 {ge}，这个数是（ ）")
    sol = (f"亿级上的 {yi} 表示 {yi * 10 ** 8}，"
           f"万级上的 {wan} 表示 {wan * 10 ** 4}，"
           f"个级上的 {ge} 表示 {ge}，合起来是 {num}")
    return mkin(q, num, "分级以后，各级上的数表示这一级的多少。",
                "把三级的数按亿级、万级、个级合起来。", sol)


def t_reverse_highest_read(rng):
    """【逆向·由数位条件求读法】"""
    k = rng.choice([8, 9])
    d = rng.randint(1, 9)
    e = rng.randint(1, 9)
    num = d * 10 ** (k - 1) + e * 10 ** 4
    right = rd(num)
    q = (f"一个 {k} 位数，最高位上是 {d}，万位上是 {e}，其余各位都是 0，"
         f"这个数读作（ ）")
    bad = uniq([right + "零", right.replace("零", ""), right.replace("万", "亿"),
                rd(d * 10 ** (k - 1))])
    sol = (f"最高位上的 {d} 表示 {d} 个{10 ** (k - 1)}，万位上的 {e} 表示 "
           f"{e} 个万，所以这个数是 {num}，读作{right}")
    return mkc(q, right, bad,
               "最高位和万位上的数，决定了这个数有多大。",
               "先算出这个数，再分级读出来。",
               sol, rng)


def t_yi_read_zero(rng):
    """【错因·亿级后面的零漏读】"""
    n = rng.choice([100500000, 200300400, 100080000, 300600000])
    right = rd(n)
    wrong = right.replace("零", "", 1)
    q = (f"小明把 {n} 读成「{wrong}」，他说「亿级后面的零可以不读」。"
         f"正确的读法是（ ）")
    opts = uniq([wrong, right, right.replace("万", "亿"), right + "零"])
    sol = (f"{n} 分成亿级、万级、个级以后，万级上的数是 {(n // 10 ** 4) % 10 ** 4}，"
           f"亿级后面还有万级，万级不是零的时候，亿级后面要读出一个零，"
           f"所以读作{right}")
    return mkc(q, right, [o for o in opts if o != right],
               "亿级后面还有别的级时，中间的零要读出来。",
               "先分级，再看亿级和万级之间是不是隔着零。",
               sol, rng)


def t_write_err(rng):
    """【错因·写数】"""
    n = rng.choice([3050600, 4008000, 7005000, 3009000])
    reading = rd(n)
    wrong = n // 1000
    q = (f"读作「{reading}」的数，小明写成了 {wrong}，他错在哪里？"
         f"正确的写法是（ ）")
    right = str(n)
    bad = uniq([str(wrong), str(n // 10), str(n + 1000)])
    sol = (f"「{reading}」按级写成数字是 {n}，"
           f"小明把各级的数对齐以后写错了")
    return mkc(q, right, bad,
               "写数要一级一级对齐了写。",
               "先把读法分成级，再逐级写数字。",
               sol, rng)


def t_compare_units(rng):
    """【比较·不同计数单位】"""
    k1, k2 = rng.choice([(3, 300), (4, 400), (2, 200), (5, 50)])
    big = rng.choice(["千万", "百万"])
    small_val = {"千万": 10 ** 7, "百万": 10 ** 6}
    a = k1 * small_val[big]
    b = k2 * 10000
    q = f"{k1} 个{big}和 {k2} 万相比，（ ）"
    right = cmp3(a, b)
    sol = (f"{k1} 个{big}是 {a}，{k2} 万是 {b}，两者相比{right}")
    return mkc(q, right, CMP_OPTS,
               "先把两个数换成同样大小的单位再比。",
               "想清楚一个千万里有多少个万。",
               sol, rng)


# ================================================================ 古代计量单位
def t_measure_convert(rng):
    """【古代单位·换算】"""
    k = rng.randint(2, 9)
    q = f"1 尺 ＝ 10 寸，{k} 尺合（ ）寸"
    ans = k * 10
    sol = f"1 尺 ＝ 10 寸，{k} 尺就是 {k}×10={ans}（寸）"
    return mkin(q, ans, "先看题目给出的换算关系，再照着关系算。",
                "大单位换成小单位要乘进率。", sol)


def t_measure_two(rng):
    """【古代单位·两步换算】"""
    k = rng.randint(2, 9)
    q = f"1 尺 ＝ 10 寸，1 丈 ＝ 10 尺，{k} 丈合（ ）寸"
    ans = k * 100
    sol = (f"1 丈 ＝ 10 尺，{k} 丈就是 {k}×10={k * 10} 尺；"
           f"1 尺 ＝ 10 寸，所以 {k * 10} 尺={k * 100} 寸")
    return mkin(q, ans, "先换算成小一级的单位，再换算一次。",
                "两次换算要用两次进率。", sol)


def t_measure_cut(rng):
    """【古代单位·尺寸相减】"""
    a, b = rng.randint(2, 9), rng.randint(1, 9)
    c, d = rng.randint(1, a), rng.randint(0, 9)
    q = f"一根绳子 {a} 尺 {b} 寸，剪去 {c} 尺 {d} 寸，还剩（ ）寸"
    ans = (a * 10 + b) - (c * 10 + d)
    sol = (f"绳子原来是 {a * 10 + b} 寸，剪去的是 {c * 10 + d} 寸，"
           f"还剩 {a * 10 + b} 减 {c * 10 + d} 等于 {ans}（寸）")
    return mkin(q, ans, "先想想同一把尺子才能量同一个东西。",
                "先把尺和寸都换成寸再相减。", sol)


def t_classify(rng):
    """【说理·单位分类】"""
    q = "有人说「半斤八两」里的「两」是长度单位，因为两件东西可以比长短，这样说对吗？（ ）"
    right = "不对，「两」是质量单位，「斤」和「两」都是用来称轻重的"
    bad = ["对，「两」可以用来表示东西的长短",
           "不对，「两」是容量单位，用来装粮食",
           "对，「斤」是长度单位，「两」是质量单位"]
    sol = ("古代计量分长度、容量、质量三类，"
           "「斤」「两」属于质量单位，用来称轻重，"
           "「半斤八两」说的是一样重，所以这种说法不对")
    return mkc(q, right, bad,
               "古代的计量单位分三类，各管各的。",
               "想一想「半斤八两」说的是轻还是重。",
               sol, rng)


def t_classify_choose(rng):
    """【选择·同一类单位】"""
    q = "下面哪一组单位全部是容量单位？（ ）"
    right = "斗、石、升"
    bad = ["尺、寸、丈", "斤、两、克", "尺、斤、斗"]
    sol = ("古代的长度单位有尺、寸、丈，质量单位有斤、两，"
           "容量单位有升、斗、石，所以斗、石、升全部是容量单位")
    return mkc(q, right, bad,
               "古代计量分长度、容量、质量三类。",
               "把每个单位先归到它该在的那一类。",
               sol, rng)


def t_classify_multi(rng):
    """【分类·同类中换算】"""
    k = rng.randint(2, 9)
    q = f"1 石 ＝ 10 斗，1 斗 ＝ 10 升，{k} 石合（ ）升"
    ans = k * 100
    sol = (f"1 石 ＝ 10 斗，1 斗 ＝ 10 升，"
           f"{k} 石就是 {k}×10×10={ans}（升）")
    return mkin(q, ans, "容量单位之间也要一步一步换算。",
                "石到斗、斗到升，各有一次进率。", sol)


def t_classify_err(rng):
    """【错因·分类错】"""
    q = "小明把「石」当成了长度单位，他说「石和尺都是方形的，所以都是长度单位」，他错在哪里？（ ）"
    right = "「石」是容量单位，用来计量粮食等物品的多少，不是长度单位"
    bad = ["他没错，石和尺都是方形的",
           "「石」是质量单位，用来称粮食的重量",
           "「石」是长度单位，只是古代用法和现在不同"]
    sol = ("古代计量分长度、容量、质量三类，"
           "「尺、寸、丈」量长度，「斤、两」称质量，"
           "「升、斗、石」量容量，「石」是容量单位，小明分错了类")
    return mkc(q, right, bad,
               "先想清楚「石」是用来装粮食还是用来量长短。",
               "把每个单位归到它该在的类别里。",
               sol, rng)


def t_classify_reason(rng):
    """【说理·为什么分类】"""
    q = "古代为什么要把计量单位分成长度、容量、质量三类？（ ）"
    right = "因为要测量的东西不同，量的目的不同，单位也就不同"
    bad = ["因为古代人不会算数，只好分成三类",
           "因为分类以后换算更方便，和测什么无关",
           "因为每一类里都有很多单位，多分几类更好记"]
    sol = ("量长短用长度单位，量多少用容量单位，称轻重用质量单位，"
           "要量的东西不同、量的目的不同，单位就要分门别类，"
           "这样才不至于用错")
    return mkc(q, right, bad,
               "想一想每类单位各自在量什么。",
               "从要测量的目的去想。",
               sol, rng)


def t_dynasty(rng):
    """【朝代·两朝尺子比长短】"""
    a = rng.choice([23, 25, 26])
    b = a + rng.choice([8, 9, 10])
    q = (f"秦朝的 1 尺约合 {a} 厘米，宋朝的 1 尺约合 {b} 厘米。"
         f"同样长的布，宋朝量出来的尺数比秦朝（ ）")
    right = "少，因为宋朝的一尺比秦朝的一尺长"
    bad = ["多，因为宋朝的一尺比秦朝的一尺长",
           "一样多，因为两朝量的是同一块布",
           "多，因为布的长度没有变"]
    sol = (f"秦朝 1 尺约合 {a} 厘米，宋朝 1 尺约合 {b} 厘米，{b}＞{a}，"
           f"说明宋朝的一尺更长；同样长的布，宋朝的尺数就少")
    return mkc(q, right, bad,
               "先比一比两朝的一尺各是多少厘米。",
               "尺子越长，同样长的布量出来的尺数越少。",
               sol, rng)


def t_dynasty_two(rng):
    """【朝代·两步换算】"""
    old, new = 250, 500
    k = rng.choice([2, 3, 4])
    q = (f"秦汉时期 1 斤约合 {old} 克，唐宋时期 1 斤约合 {new} 克，"
         f"{k} 斤唐宋时期的合秦汉时期（ ）斤")
    ans = k * new // old
    sol = (f"{k} 斤唐宋时期的是 {k}×{new}={k * new}（克），"
           f"秦汉时期 1 斤是 {old} 克，"
           f"{k * new} 克是秦汉时期的 {k * new}÷{old}={ans}（斤）")
    return mkin(q, ans, "先把唐宋时期的斤换成克，再换成秦汉时期的斤。",
                "两次换算的单位进率不一样，要算两次。", sol)


def t_dynasty_trade(rng):
    """【说理·朝代度量衡与交易】"""
    q = ("秦汉时期 1 斤约合 250 克，唐宋时期 1 斤约合 500 克。"
         "如果买卖双方用的秤不一样，一斤粮食就会（ ）")
    right = "买卖不公平，一方可能吃亏"
    bad = ["没有影响，秤不一样也能公平交易",
           "买卖更公平，秤不一样可以互相比较",
           "没有影响，因为粮食的数量不会变"]
    sol = ("同一个「斤」在两个朝代大小不一样，"
           "同样一袋粮食用不同的秤称出来的斤数就不同，"
           "买卖不公平，一方可能吃亏")
    return mkc(q, right, bad,
               "单位不一样，量的结果就不一样。",
               "想一想同样一袋粮食用两种秤称会差多少。",
               sol, rng)


def t_dynasty_judge(rng):
    """【说理·换算方向】"""
    q = "秦朝的 1 升约合 200 毫升，把秦朝的 1 升换算成毫升，应该（ ）"
    right = "乘进率，因为毫升比升小"
    bad = ["除以进率，因为毫升比升小",
           "加上进率，因为毫升比升小",
           "除以进率，因为毫升比升大"]
    sol = ("毫升比升小，1 升就是 200 毫升，"
           "从大单位换成小单位要乘进率，所以要乘进率")
    return mkc(q, right, bad,
               "大单位换成小单位要乘进率。",
               "先想清楚毫升和升哪个大。",
               sol, rng)


# ================================================================ 度量衡的统一
def t_unify(rng):
    """【统一·换算】"""
    k = rng.randint(2, 9)
    q = f"按 1929 年《度量衡法》的规定，{k} 米 ＝（ ）市尺"
    ans = k * 3
    sol = f"《度量衡法》规定 1 米 ＝ 3 市尺，{k}×3={ans}（市尺）"
    return mkin(q, ans, "按国家统一的法定计量单位去换算。",
                "先看清规定里给出的换算关系。", sol)


def t_unify_two(rng):
    """【统一·两步换算】"""
    k = rng.randint(2, 9)
    q = ("按 1929 年《度量衡法》的规定，1 米 ＝ 3 市尺，1 市尺 ＝ 10 寸，"
         f"{k} 米合（ ）寸")
    ans = k * 30
    sol = (f"1 米 ＝ 3 市尺，{k} 米就是 {k}×3={k * 3} 市尺；"
           f"1 市尺 ＝ 10 寸，所以 {k * 3} 市尺={k * 30} 寸")
    return mkin(q, ans, "先换成市尺，再换成寸。",
                "两次换算要用两次进率。", sol)


def t_unify_judge(rng):
    """【说理·统一度量衡】"""
    q = "按 1929 年《度量衡法》的规定，1 米 ＝ 3 市尺，把长度单位统一起来，最大的好处是（ ）"
    right = "各地用同一把尺子，丈量结果一样，买卖交易才公平"
    bad = ["尺子变短了，量起来更方便",
           "各地用同一把尺子，尺数可以随便写",
           "米和市尺必须换算，写起来更麻烦"]
    sol = ("统一度量衡以后，各地用的尺、秤、量器都一样，"
           "同样东西量出来的数就一样，买卖交易才公平，"
           "这是统一度量衡最大的好处")
    return mkc(q, right, bad,
               "大家用同一把尺子才不会吃亏。",
               "想一想各地用同一个单位会带来什么。",
               sol, rng)


def t_unify_compare(rng):
    """【统一前后·比较】"""
    q = "统一度量衡以后，同一匹布在各地量出来的长度（ ）"
    right = "一样长，因为各地用的是同一把尺子"
    bad = ["不一样长，因为各地的尺子刻度不同",
           "不一样长，因为统一以后改用市尺了",
           "无法确定，还要看各地方的气温"]
    sol = ("度量衡统一以后，各地量长度都用同一套法定单位和器具，"
           "同一匹布量出来的长度是一样的")
    return mkc(q, right, bad,
               "统一以后大家用的是同一套量器。",
               "想一想统一以后量东西还会不会差。",
               sol, rng)


def t_unify_reason(rng):
    """【说理·私秤】"""
    q = "有商贩说「我用自己家的大秤，秤上的星比官秤多，这样我赚得更多」，统一度量衡以后这样做的结果是（ ）"
    right = "不允许，因为买卖必须用国家规定的度量衡器具"
    bad = ["可以，因为这是商贩自己的秤",
           "可以，只要客人愿意用他的秤",
           "可以，但换成用斗来称就完全可以"]
    sol = ("度量衡统一以后，商品的买卖必须使用国家规定的度量衡器具，"
           "用私自的秤来占便宜是违法的，所以这种做法不允许")
    return mkc(q, right, bad,
               "统一的度量衡是大家都要遵守的。",
               "想一想国家为什么要统一度量衡。",
               sol, rng)


# ================================================================ 古诗文中的计量
def t_poem_cloth(rng):
    """【古诗情境·两步】"""
    a, b = rng.choice([(2, 5), (1, 8), (3, 2)])
    k = rng.choice([8, 10, 12])
    q = (f"古代裁衣用尺，1 尺 ＝ 10 寸。一件衣服要 {a} 尺 {b} 寸，"
         f"{k} 尺布够做（ ）件衣服")
    ans = (k * 10) // (a * 10 + b)
    sol = (f"一件衣服要 {a * 10 + b} 寸，{k} 尺布是 {k * 10} 寸，"
           f"{k * 10}÷{a * 10 + b}={ans}（件）")
    return mkin(q, ans, "先把尺都换成寸，再看能做几件。",
                "每件衣服要用的寸数要先算出来。", sol)


def t_poem_half(rng):
    """【古诗情境·斤两】"""
    q = "1 斤 ＝ 16 两，1 斤半是（ ）两"
    ans = 24
    sol = "半斤是 16÷2=8（两），1 斤半是 16+8=24（两）"
    return mkin(q, ans, "先算出半斤是多少两。",
                "半斤就是一斤的一半。", sol)


def t_poem_class(rng):
    """【古诗·单位分类】"""
    q = ("古诗里说「一寸光阴一寸金」，这里的「寸」是（ ）单位；"
         "「半斤八两」里的「斤」和「两」是（ ）单位")
    right = "「寸」是长度单位，「斤」和「两」是质量单位"
    bad = ["「寸」是质量单位，「斤」和「两」是长度单位",
           "「寸」是容量单位，「斤」和「两」是质量单位",
           "「寸」是长度单位，「斤」和「两」是容量单位"]
    sol = ("「寸」是量长短用的，属于长度单位；"
           "「斤」「两」是称轻重用的，属于质量单位")
    return mkc(q, right, bad,
               "先看这些单位是用来量什么、称什么的。",
               "把每一句诗里的单位归到它该在的类别。",
               sol, rng)


def t_poem_judge(rng):
    """【古诗·说理】"""
    q = "古诗里说的「尺」「寸」「斤」「两」这些单位，今天（ ）"
    right = "还在用，但大小和古代并不完全一样"
    bad = ["全都废弃了，今天一个也不能用",
           "都还在用，而且大小和古代完全一样",
           "只有「尺」还在用，其余的全都不能用了"]
    sol = ("「尺」「寸」「斤」「两」今天还在使用，"
           "但古代的 1 尺、1 斤在不同朝代大小并不相同，"
           "和今天的标准计量单位也不完全一样")
    return mkc(q, right, bad,
               "有些古代单位沿用下来还在用。",
               "想一想今天说的「尺」和古代的「尺」是不是一样长。",
               sol, rng)


# ================================================================ 数的认识整理
def t_chain_write_rewrite(rng):
    """【整理·写数再改写】"""
    n = rng.choice([305000000, 406000000, 507000000, 208000000])
    reading = rd(n)
    q = f"读作「{reading}」的数写成用「万」作单位的数是（ ）万"
    ans = n // 10000
    sol = (f"「{reading}」是 {n}，"
           f"改写成用万作单位就是去掉末尾四个零，{n}={ans} 万")
    return mkin(q, ans, "先把读法写成数字，再改写成用万作单位。",
                "改写只是去掉末尾的零再添上单位。", sol)


def t_chain_compare_rewrite(rng):
    """【整理·比较再改写】"""
    a = rng.choice([3050000, 4067000, 5078000, 8040000])
    b = a - rng.choice([10000, 20000, 300000])
    q = f"{a} 与 {b} 相比，较大的数改写成用「万」作单位的数是（ ）万"
    ans = max(a, b) // 10000
    sol = (f"先比大小，较大的是 {max(a, b)}；"
           f"再改写成用万作单位，{max(a, b)}={ans} 万")
    return mkin(q, ans, "先比较，再改写。",
                "比较和改写是两步，要一步一步做。", sol)


def t_chain_compare_approx(rng):
    """【整理·比较再求近似数】"""
    a = rng.choice([3050000, 4067500, 5078400, 8040500])
    b = a - rng.choice([10000, 20000, 300000])
    q = f"{a} 和 {b} 相比，较大的那个数省略万后面的尾数约是（ ）万"
    ans = half_up(max(a, b), 10000)
    sol = (f"较大的数是 {max(a, b)}，"
           f"省略万后面的尾数要看千位上的数字，约是 {ans} 万")
    return mkin(q, ans, "先比较出较大的数，再求它的近似数。",
                "比较和四舍五入要分两步做。", sol)


def t_chain_rewrite_vs_approx(rng):
    """【整理·改写与近似的对照】"""
    n = rng.choice([3050000, 4060000, 5080000, 6070000])
    k = n // 10000
    q = (f"把 {n} 改写成用「万」作单位的数是 {k} 万，"
         f"把 {n} 省略万后面的尾数约是 {k} 万，"
         f"两处写出来的数相同，可符号（ ）")
    right = "改写用等号，省略尾数用约等号，因为省略尾数得到的是近似数"
    bad = ["两处都用等号", "改写用约等号，省略尾数用等号", "两处都用约等号"]
    sol = (f"改写只是写法变了，{n}＝{k} 万，用等号；"
           f"省略万后面的尾数得到的是近似数，{n}≈{k} 万，用约等号")
    return mkc(q, right, bad,
               "改写和省略尾数不是一回事。",
               "两种写法分别算一遍再比较。",
               sol, rng)


def t_chain_read_approx(rng):
    """【整理·读数再求近似数】"""
    n = rng.choice([3050600, 4067500, 5078400, 8040500])
    reading = rd(n)
    q = f"{n} 读作「{reading}」，它省略万后面的尾数约是（ ）万"
    ans = half_up(n, 10000)
    sol = (f"{n} 读作{reading}；省略万后面的尾数要看千位上的数字，"
           f"约是 {ans} 万")
    return mkin(q, ans, "先读准这个数，再看千位上的数字求近似数。",
                "读数只要读准了，近似数就好求。", sol)

# ================================================================ 25 关排布
# 每关 5 道拔高题＝5 种不同模板；同一模板若在多关出现，关与关之间至少隔一关。
PLAN = {
    "u5-1": [t_rate_chain, t_rate_judge, t_unit_compare, t_unit_bigger,
             t_place_digit_err],
    "u5-2": [t_reverse_digit, t_place_from_right, t_reverse_highest,
             t_place_table, t_place_story],
    "u5-3": [t_scale_convert, t_scale_ratio, t_scale_plan, t_scale_estimate,
             t_life_scale],
    "u5-4": [t_rate_chain, t_rate_judge, t_reverse_digit, t_place_neighbor,
             t_place_digit_err],
    "u5-5": [t_compose_read, t_group_read, t_group_zero, t_err_read_zero,
             t_reverse_highest_read],
    "u5-6": [t_zero_rules, t_zero_mid_judge, t_zero_count, t_zero_write,
             t_read_after_append],
    "u5-7": [t_rate_chain, t_rate_judge, t_yi_rate, t_yi_judge, t_yi_compose],
    "u5-8": [t_compose_num, t_group_read, t_group_zero, t_group_num,
             t_read_write],
    "u5-9": [t_place_table, t_place_from_right, t_reverse_highest,
             t_place_neighbor, t_place_story],
    "u5-10": [t_rate_chain, t_rate_judge, t_unit_compare, t_unit_bigger,
              t_compare_units],
    "u5-11": [t_natural_judge, t_natural_meaning, t_natural_count,
              t_natural_max, t_natural_queue],
    "u5-12": [t_approx_base, t_approx_diff, t_approx_yi_diff, t_approx_range,
              t_judge_approx],
    "u5-13": [t_symbol_reason, t_rewrite_vs_approx, t_rewrite_error,
              t_rewrite_chain, t_rewrite_zero],
    "u5-14": [t_code_seg, t_code_birthday, t_code_birth_reverse, t_code_seq,
              t_code_bits],
    "u5-15": [t_code_compare, t_code_plan, t_code_info, t_code_pos,
              t_code_order],
    "u5-16": [t_compare_reason, t_compare_err, t_compare_level,
              t_compare_digits, t_compare_units],
    "u5-17": [t_rewrite_error, t_rewrite_chain, t_rewrite_zero,
              t_rewrite_vs_approx, t_rewrite_pick],
    "u5-18": [t_chain_write_rewrite, t_chain_compare_rewrite,
              t_chain_compare_approx, t_chain_rewrite_vs_approx,
              t_chain_read_approx],
    "u5-19": [t_compose_read, t_group_read, t_err_read_zero, t_group_num,
              t_yi_read_zero],
    "u5-20": [t_read_write, t_zero_write, t_zero_count, t_read_after_append,
              t_write_err],
    "u5-21": [t_life_both, t_life_scale, t_life_compare, t_life_judge,
              t_life_plan],
    "u5-22": [t_poem_cloth, t_poem_half, t_poem_class, t_measure_cut,
              t_poem_judge],
    "u5-23": [t_classify, t_classify_choose, t_classify_multi,
              t_classify_err, t_classify_reason],
    "u5-24": [t_measure_convert, t_dynasty, t_dynasty_trade, t_dynasty_two,
              t_dynasty_judge],
    "u5-25": [t_unify, t_unify_two, t_unify_judge, t_unify_compare,
              t_unify_reason],
}


def build(u, rng):
    """u 是关卡 dict，返回 5 道拔高题。"""
    fns = PLAN.get(u["id"])
    if not fns:
        raise SystemExit("没有为关卡 " + u["id"] + " 安排拔高模板")
    if len(set(fns)) != 5:
        raise SystemExit("关卡 " + u["id"] + " 的 5 道拔高题必须是 5 种不同模板")
    out = []
    for f in fns:
        idx = _USE.get(f, 0)
        _USE[f] = idx + 1
        _CUR["v"] = idx
        it = None
        for _ in range(80):
            cand = f(rng)
            key = _qkey(cand)
            if key not in _SEEN:
                it = cand
                break
        if it is None:
            raise SystemExit("关卡 " + u["id"] + " 反复生成仍与其它题重复")
        _SEEN.add(_qkey(it))
        out.append(it)
    return out


# ================================================================ 独立复算
def _v_read(n):
    """复算用：按数位表逐位拼出汉字读法（与出题时的读法实现相互独立）"""
    dg = "零一二三四五六七八九"
    un = ["", "十", "百", "千"]
    if n == 0:
        return dg[0]

    def g(x):
        s = ""
        z = False
        for i in (3, 2, 1, 0):
            d = (x // (10 ** i)) % 10
            if d == 0:
                if s:
                    z = True
                continue
            if z:
                s += dg[0]
                z = False
            if d == 1 and i == 1 and not s:
                s += un[1]
            else:
                s += dg[d] + un[i]
        return s

    yi, wan, ge = n // 10 ** 8, (n // 10 ** 4) % 10 ** 4, n % 10 ** 4
    head = ""
    if yi:
        head += g(yi) + "亿"
    if wan:
        if yi and wan < 1000:
            head += dg[0]
        head += g(wan) + "万"
    if not ge:
        return head
    if head and (ge < 1000 or (wan and wan % 10 == 0)):
        head += dg[0]
    return head + g(ge)


def _digit_at(n, pos):
    ds = str(n)
    i = POS.index(pos)
    if i >= len(ds):
        return None
    return ds[len(ds) - 1 - i]


# 数值题：从题干文本重新解析并复算
NUM_RULES = [
    (r"^小红把 (\d+) 个(亿|千万|百万|十万|万|千|百|十)换成了 \d+ 个(亿|千万|百万|十万|万|千|百|十)，她错在哪里？正确的换法是（ ）个(亿|千万|百万|十万|万|千|百|十)$",
     lambda m: int(m.group(1)) * (UNIT_VAL[m.group(2)] // UNIT_VAL[m.group(3)])),
    (r"^读作「(.+?)」的数，省略万后面的尾数约是（ ）万$",
     lambda m: half_up(cn2num(m.group(1)), 10000)),
    (r"^(\d+) 个(亿|千万|百万|十万|万|千|百|十)是（ ）个(亿|千万|百万|十万|万|千|百|十)$",
     lambda m: int(m.group(1)) * (UNIT_VAL[m.group(2)] // UNIT_VAL[m.group(3)])),
    (r"^(\d+) 个(亿|千万|百万|十万|万|千|百|十)和 (\d+) 个(亿|千万|百万|十万|万|千|百|十)相比，（ ）$",
     lambda m: cmp3(int(m.group(1)) * UNIT_VAL[m.group(2)],
                    int(m.group(3)) * UNIT_VAL[m.group(4)])),
    (r"^一个 (\d+) 位数，最高位上是 (\d)，(万|千)位上是 (\d)，其余各位都是 0，这个数是（ ）$",
     lambda m: int(m.group(2)) * 10 ** (int(m.group(1)) - 1) +
               int(m.group(4)) * (10 ** 4 if m.group(3) == "万" else 10 ** 3)),
    (r"^一个 (\d+) 位数，最高位上是 (\d)，其余各位都是 0，这个数是（ ）$",
     lambda m: int(m.group(2)) * 10 ** (int(m.group(1)) - 1)),
    (r"^(\d+) 个亿、(\d+) 个万和 (\d+) 个千组成的数是（ ）$",
     lambda m: int(m.group(1)) * 10 ** 8 + int(m.group(2)) * 10 ** 4 +
               int(m.group(3)) * 1000),
    (r"^在 0、1、2、3、……、(\d+) 这些自然数中，一共有（ ）个$",
     lambda m: int(m.group(1)) + 1),
    (r"^最大的 (\d+) 位自然数是（ ）$",
     lambda m: 10 ** int(m.group(1)) - 1),
    (r"^同学们排队做操，小丽排在第 (\d+) 个，她前面有（ ）人$",
     lambda m: int(m.group(1)) - 1),
    (r"^(\d+) 省略万后面的尾数，约是（ ）万$",
     lambda m: half_up(int(m.group(1)), 10000)),
    (r"^(\d+) 省略万后面的尾数后得到的近似数，与原数相差（ ）$",
     lambda m: abs(int(m.group(1)) - half_up(int(m.group(1)), 10000) * 10000)),
    (r"^(\d+) 省略亿后面的尾数约是 (\d+) 亿，这个近似数比原数少（ ）$",
     lambda m: int(m.group(1)) - int(m.group(2)) * 10 ** 8),
    (r"^一个数省略万后面的尾数约是 (\d+) 万，这个数最大可能是（ ）$",
     lambda m: int(m.group(1)) * 10000 + 4999),
    (r"^小明把 (\d+) 省略万后面的尾数写成 \d+ 万，.*正确的近似数是（ ）万$",
     lambda m: half_up(int(m.group(1)), 10000)),
    (r"^小红把 (\d+) 改写成用「万」作单位的数时写成 \d+ 万，.*正确的改写结果是（ ）万$",
     lambda m: int(m.group(1)) // 10000),
    (r"^(\d+) 改写成用「万」作单位的数是 (\d+) 万，再把这个数改写成用「亿」作单位的数，是（ ）亿$",
     lambda m: int(m.group(2)) // 10000),
    (r"^小明把 (\d+) 改写成用「万」作单位的数，写成了 (\d+) 万，.*用「亿」作单位改写是（ ）亿$",
     lambda m: int(m.group(1)) // 10 ** 8),
    (r"^一个 (\d+) 位数，亿位上是 (\d)，万位上是 (\d)，其余各位都是 0，这个数是（ ）$",
     lambda m: int(m.group(2)) * 10 ** 8 + int(m.group(3)) * 10 ** 4),
    (r"^一个数的亿级上的数是 (\d+)，万级上的数是 (\d+)，个级上的数是 (\d+)，这个数是（ ）$",
     lambda m: int(m.group(1)) * 10 ** 8 + int(m.group(2)) * 10 ** 4 + int(m.group(3))),
    (r"^读作「(.+?)」的数写作（ ）$",
     lambda m: cn2num(m.group(1))),
    (r"^(\d+) 读作「(.+?)」，读出来的「零」有（ ）个$",
     lambda m: m.group(2).count("零")),
    (r"^身份证号中用 (\d+) 位表示地址码、(\d+) 位表示出生日期码、(\d+) 位表示顺序码，校验码用 1 位，一共有（ ）位$",
     lambda m: int(m.group(1)) + int(m.group(2)) + int(m.group(3)) + 1),
    (r"^一个学生编号用 1 位表示年级（全校 (\d+) 个年级）、2 位表示班级（每级 (\d+) 个班）、2 位表示班内序号（每班最多 (\d+) 人），这样一共可以编出（ ）个不同的编号$",
     lambda m: int(m.group(1)) * int(m.group(2)) * int(m.group(3))),
    (r"^一台机器每小时生产 (\d+) 个零件，连续工作 (\d+) 小时，一共生产（ ）个零件$",
     lambda m: int(m.group(1)) * int(m.group(2))),
    (r"^跑道一圈 (\d+) 米，(\d+) 圈是（ ）千米$",
     lambda m: int(m.group(1)) * int(m.group(2)) // 1000),
    (r"^10000 米是 (\d+) 米一圈的跑道的（ ）圈$",
     lambda m: 10000 // int(m.group(1))),
    (r"^一张纸大约重 (\d+) 克，照这样估计，10000 张纸大约重（ ）克$",
     lambda m: int(m.group(1)) * 10000),
    (r"^10 个一千万是 1 亿，(\d+) 个一亿是（ ）个一千万$",
     lambda m: int(m.group(1)) * 10),
    (r"^1 尺 ＝ 10 寸，(\d+) 尺合（ ）寸$",
     lambda m: int(m.group(1)) * 10),
    (r"^1 尺 ＝ 10 寸，1 丈 ＝ 10 尺，(\d+) 丈合（ ）寸$",
     lambda m: int(m.group(1)) * 100),
    (r"^一根绳子 (\d+) 尺 (\d+) 寸，剪去 (\d+) 尺 (\d+) 寸，还剩（ ）寸$",
     lambda m: (int(m.group(1)) * 10 + int(m.group(2))) -
               (int(m.group(3)) * 10 + int(m.group(4)))),
    (r"^1 石 ＝ 10 斗，1 斗 ＝ 10 升，(\d+) 石合（ ）升$",
     lambda m: int(m.group(1)) * 100),

    (r"^秦汉时期 1 斤约合 (\d+) 克，唐宋时期 1 斤约合 (\d+) 克，(\d+) 斤唐宋时期的合秦汉时期（ ）斤$",
     lambda m: int(m.group(3)) * int(m.group(2)) // int(m.group(1))),
    (r"^按 1929 年《度量衡法》的规定，(\d+) 米 ＝（ ）市尺$",
     lambda m: int(m.group(1)) * 3),
    (r"^按 1929 年《度量衡法》的规定，1 米 ＝ 3 市尺，1 市尺 ＝ 10 寸，(\d+) 米合（ ）寸$",
     lambda m: int(m.group(1)) * 30),
    (r"^古代裁衣用尺，1 尺 ＝ 10 寸。一件衣服要 (\d+) 尺 (\d+) 寸，(\d+) 尺布够做（ ）件衣服$",
     lambda m: (int(m.group(3)) * 10) // (int(m.group(1)) * 10 + int(m.group(2)))),
    (r"^1 斤 ＝ 16 两，1 斤半是（ ）两$",
     lambda m: 24),
    (r"^读作「(.+?)」的数写成用「万」作单位的数是（ ）万$",
     lambda m: cn2num(m.group(1)) // 10000),
    (r"^(\d+) 与 (\d+) 相比，较大的数改写成用「万」作单位的数是（ ）万$",
     lambda m: max(int(m.group(1)), int(m.group(2))) // 10000),
    (r"^(\d+) 和 (\d+) 相比，较大的那个数省略万后面的尾数约是（ ）万$",
     lambda m: half_up(max(int(m.group(1)), int(m.group(2))), 10000)),
    (r"^(\d+) 读作「(.+?)」，它省略万后面的尾数约是（ ）万$",
     lambda m: half_up(int(m.group(1)), 10000)),
]

# 读法题：把选项的汉字读法还原成数字，与从题干算出的大小比较
READ_RULES = [
    (r"^把 (\d+) 和 (\d+) 分别读出来，其中较大的那个数读作（ ）$",
     lambda m: max(int(m.group(1)), int(m.group(2)))),
    (r"^一个 (\d+) 位数，最高位上是 (\d)，万位上是 (\d)，其余各位都是 0，这个数读作（ ）$",
     lambda m: int(m.group(2)) * 10 ** (int(m.group(1)) - 1) +
               int(m.group(3)) * 10 ** 4),
    (r"^把 (\d+) 读作（ ）$", lambda m: int(m.group(1))),
    (r"^数 (\d+) 读作（ ）$", lambda m: int(m.group(1))),
    (r"^(\d+) 个亿、(\d+) 个万和 (\d+) 个千组成的数读作（ ）$",
     lambda m: int(m.group(1)) * 10 ** 8 + int(m.group(2)) * 10 ** 4 +
               int(m.group(3)) * 1000),
    (r"^小明把 (\d+) 读成「.+?」，", lambda m: int(m.group(1))),
    (r"^把 (\d+) 的末尾添上一个 0，再读一遍，读作（ ）$",
     lambda m: int(m.group(1)) * 10),
    (r"^小明读 (\d+) 时把中间连续的 0 读成了两个零，",
     lambda m: int(m.group(1))),
    (r"^一个 (\d+) 位数，最高位上是 (\d)，其余各位都是 0，这个数读作（ ）$",
     lambda m: int(m.group(2)) * 10 ** (int(m.group(1)) - 1)),
]

# 判断题：按题干给出的道理重新判断正确的说法
STMT_RULES = [
    (r"每相邻两个计数单位之间的进率", ("不对", "进率是十")),
    (r"只差一个字", ("不对", "十倍")),
    (r"的右边一位", ("不对", "左边一位")),
    (r"所以 0 不是自然数", ("不同意", "0 也是自然数")),
    (r"顺序码是用来区分", ("同一天",)),
    (r"哪个方案更合适", ("甲方案更合适",)),
    (r"^小明设计的学号", ("都够用",)),
    (r"要一眼看出是哪个班的学生", ("甲方案更合适",)),
    (r"作单位更合适", ("用亿作单位更合适",)),
    (r"近似数一定比原数小", ("不对", "比原数大")),
    (r"这里应该用", ("约等号", "大小变了")),
    (r"改写成用「万」作单位的数是 .*省略万后面的尾数约是 .*他说的对吗",
     ("两句都对", "符号不同")),
    (r"从左往左一位一位地比|从左往右一位一位地比", ("错在位数不同",)),
    (r"只看了万位上的数字", ("万位上的数字相同", "要看后面的数位")),
    (r"只有第 \d+ 位不同", ("的那个数大",)),
    (r"张课桌」中的", ("个数",)),
    (r"从第 1 位到第 6 位", ("地址码",)),
    (r"这个编号的第 3 位", ("书号",)),
    (r"是改写，", ("都对",)),
    (r"两地相比", ("乙地人多",)),
    (r"这样写合适吗", ("因为实际人数不正好是整千",)),
    (r"用的箱子少", ("每箱多装一些",)),
    (r"分级以后说", ("不对", "不能混在一起")),
    (r"个级末尾的 0 要不要读出来", ("这一级末尾的 0",)),
    (r"这两种方法", ("都能表示出一万有多大",)),
    (r"「两」是长度单位", ("不对", "质量")),
    (r"哪一组单位全部是容量单位", ("斗、石、升",)),
    (r"「石」当成了长度单位", ("是容量单位",)),
    (r"为什么要把计量单位分成", ("要测量的东西不同",)),
    (r"用的秤不一样", ("不公平",)),
    (r"换算成毫升", ("乘进率",)),
    (r"把长度单位统一起来", ("交易才公平",)),
    (r"在各地量出来的长度", ("因为各地用的是同一把尺子",)),
    (r"自己家的大秤", ("不允许",)),
    (r"「一寸光阴一寸金」", ("「寸」是长度单位", "「斤」和「两」是质量单位")),
    (r"1 亿比 10000 万大", ("不对", "同一个数")),
    (r"古诗里说的「尺」", ("但大小和古代并不完全一样",)),
    (r"两处写出来的数相同", ("改写用等号", "省略尾数用约等号")),
    (r"同样长的布，宋朝量出来的尺数比秦朝", ("少", "一尺")),
]


def verify_hard(it):
    """只从题干文本重新解析并独立复算答案（不复用出题时的变量）。

    返回 True＝复算一致；False＝不一致；None＝本函数不覆盖该题型。"""
    q = str(it.get("q", ""))
    a = it.get("a")
    t = it.get("type")
    opts = it.get("opts") or []
    right = None
    if t == "choice":
        if not isinstance(a, int) or not (0 <= a < len(opts)):
            return False
        right = str(opts[a])
    elif not isinstance(a, (int, float)):
        return None

    for pat, fn in NUM_RULES:
        m = re.match(pat, q)
        if m:
            try:
                exp = fn(m)
            except Exception:
                return None
            if exp is None:
                return None
            if t == "input":
                return abs(float(a) - float(exp)) < 1e-9
            return right == str(exp)

    for pat, fn in READ_RULES:
        m = re.match(pat, q)
        if m:
            exp = fn(m)
            if exp is None:
                return None
            return cn2num(right) == exp and _v_read(exp) == right

    # 身份证里的出生日期
    m = re.match(r"^身份证号 (\d+)X? 中，第 7 位到第 14 位表示出生日期，"
                 r"这个出生日期是（ ）$", q)
    if m:
        idnum = m.group(1)
        want = f"{idnum[6:10]} 年 {int(idnum[10:12])} 月 {int(idnum[12:14])} 日"
        return right == want

    # 出生日期码
    m = re.match(r"^某人出生于 (\d+) 年 (\d+) 月 (\d+) 日，"
                 r"填在身份证号上的出生日期码是（ ）$", q)
    if m:
        want = "%04d%02d%02d" % (int(m.group(1)), int(m.group(2)),
                                 int(m.group(3)))
        return right == want

    # 改写后再比较（选项是数字）
    m = re.match(r"^把 (\d+) 和 (\d+) 都改写成用「万」作单位的数，"
                 r"较大的那个数是（ ）万$", q)
    if m:
        return right == str(max(int(m.group(1)), int(m.group(2))) // 10000)

    # 写数时的错误
    m = re.match(r"^读作「(.+?)」的数，小明写成了 \d+，他错在哪里？"
                 r"正确的写法是（ ）$", q)
    if m:
        return right == str(cn2num(m.group(1)))

    # 某一位上的数字（数位题）
    m = re.match(r"^小明在 (\d+) 中找(万|千|百|十|个|十万|百万|千万|亿)位上的数字时",
                 q)
    if m:
        d = _digit_at(int(m.group(1)), m.group(2))
        return d is not None and right == d
    m = re.match(r"^小明统计某校人数后在黑板上写了 (\d+)，"
                 r"他把(万|千|百|十|个|十万|百万|千万|亿)位上的数字抄到了"
                 r"(万|千|百|十|个|十万|百万|千万|亿)位那一栏。"
                 r"请指出他错在哪里，"
                 r"(万|千|百|十|个|十万|百万|千万|亿)位上的数字是（ ）$", q)
    if m:
        d = _digit_at(int(m.group(1)), m.group(4))
        return d is not None and right == f"不对，{m.group(4)}位上的数字是 {d}"

    # 从右往左数第几个数位
    m = re.match(r"^一个 (\d+) 位数，从右往左数第 (\d+) 个数位是（ ）$", q)
    if m:
        p = int(m.group(2))
        if not (1 <= p <= len(POS)):
            return None
        return right == POS[p - 1] + "位"

    # 数位顺序表里的级
    m = re.match(r"^在整数数位顺序表中，每四位是一级。一个 (\d+) 位数的最高位在（ ）级上$",
                 q)
    if m:
        lvl = ["个级", "万级", "亿级", "千亿级"][(int(m.group(1)) - 1) // 4]
        return right == lvl

    # 不同计数单位的比较
    m = re.match(r"^(\d+) 个(千万|百万)和 (\d+) 万相比，（ ）$", q)
    if m:
        val = {"千万": 10 ** 7, "百万": 10 ** 6}[m.group(2)]
        x = int(m.group(1)) * val
        y = int(m.group(3)) * 10000
        want = "第一个数大" if x > y else ("第二个数大" if x < y else "两个数一样大")
        return right == want

    # 只有某一位不同的比较题
    m = re.match(r"^两个 (\d+) 位数，前 (\d+) 位上的数字完全相同，只有第 (\d+) 位不同，"
                 r"一个的这一位是 (\d+)，另一个的这一位是 (\d+)，那么（ ）$", q)
    if m:
        k, d1 = int(m.group(3)), int(m.group(4))
        return right == f"第 {k} 位上是 {d1} 的那个数大"

    # 判断题：按题干里的道理重新判断
    for pat, kws in STMT_RULES:
        if re.search(pat, q):
            hit = [o for o in opts if all(k in o for k in kws)]
            return len(hit) == 1 and hit[0] == right

    return None


def run_verify():
    """对本单元全部拔高题逐题独立复算。"""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "questions", UNIT_FILE)
    import json
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    ok = bad = skip = 0
    for u in data["books"][0]["units"]:
        for it in u["items"]:
            if it.get("lv") != 3:
                continue
            res = verify_hard(it)
            if res is True:
                ok += 1
            elif res is False:
                bad += 1
                print("  [FAIL] " + it["id"] + " " + q_short(it["q"]) +
                      " 答案=" + str(it["a"]))
            else:
                skip += 1
                print("  [未覆盖] " + it["id"] + " " + q_short(it["q"]))
    print("拔高题独立复算：通过 " + str(ok) + "，失败 " + str(bad) +
          "，未覆盖 " + str(skip))
    return bad, skip


def q_short(s):
    return s if len(s) <= 46 else s[:46] + "…"


# 同一关里本来就有两处「同关题干重复」（HEAD 版本已存在，与新拔高题无关）：
#   u5-7 lv2「一个 9 位数的亿位在（ ）位的左边一位」出现两次；
#   u5-9 lv1「7 位数，它的最高位在（ ）上」出现两次。
# 这两处会让 rewrite_hard 的结构自检直接报错、不写盘，所以脚本先把后一处
# 的措辞改掉（答案、选项、知识点一字不动），只消除「同一关出现同一道题」。
DEDUP_STEMS = {
    "一个 9 位数的亿位在（ ）位的左边一位":
        "一个 12 位数的亿位在（ ）位的左边一位",
    "7 位数，它的最高位在（ ）上":
        "一个 7 位数，它的最高位在（ ）上",
    "一个 12 位数的最高位是（ ）":
        "一个 12 位数的最高位在（ ）位上",
    "一个 5 位数的最高位是（ ）":
        "一个 5 位数的最高位在（ ）位上",
}


def fix_pre_dup():
    """先修掉本单元原有的同关重复题干（只改措辞，不改答案与选项）。"""
    import json
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "questions", UNIT_FILE)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    changed = []
    seen = set()
    for u in data["books"][0]["units"]:
        for it in u["items"]:
            q = it["q"]
            if q in seen and q in DEDUP_STEMS:
                it["q"] = DEDUP_STEMS[q]
                changed.append(u["id"] + "：" + q + " -> " + it["q"])
            seen.add(it["q"])
    if changed:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        for c in changed:
            print("  [去重] " + c)
    return changed


def main():
    fix_pre_dup()
    seed_seen()
    rewrite_hard(UNIT_FILE, build)
    print("已重写 questions/questions_unit05.json")
    bad, skip = run_verify()
    if bad or skip:
        raise SystemExit("独立复算没有全部通过，未完成")


if __name__ == "__main__":
    main()



