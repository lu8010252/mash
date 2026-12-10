# -*- coding: utf-8 -*-
"""上册第 3 单元《乘法数量关系》题库生成器

知识点：A3-1 … A3-11（见 知识点地图.md）
输出：questions/questions_unit03.json

每关 13 题 ＝ 基础 4 题(lv=1) ＋ 中等 4 题(lv=2) ＋ 拔高 5 题(lv=3)。
纪律：
- 每题答案一律由 Python 算出后再写进 mk，不手写答案、不写表达式；
- 每题必须带 hint / hint2 / sol，提示语里不出现任何阿拉伯数字；
- 拔高题优先调用 _gen_common 里的通用 g_* 生成器，本文件另配少量专题 g_* 函数。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gen_common import (mk, mk_choice, build, rng, TARGET_LV,
                         g_mul_inverse, g_mul_pair, g_multiple_of,
                         g_price_inverse, g_speed_inverse, g_uniform_price,
                         g_two_step, g_price_compare)


# ================================================================ 本单元专题拔高题型
def g_mean_sum(v=0):
    """乘法的意义：求几个相同加数的和"""
    if v == 0:
        a = rng.randint(3, 12)
        b = rng.randint(2, 9)
        return mk("input",
                  f"每组有 {a} 个同样的图形，{b} 组一共有（ ）个图形", a * b,
                  "每一份都一样多，求总数用乘法。",
                  "先想每组有几个，再乘组数。",
                  f"{a}×{b}＝{a * b}（个）", lv=3)
    a = rng.randint(3, 9)
    b = rng.randint(3, 9)
    return mk("input",
              f"每排摆 {a} 个同样的三角形，一共摆 {b} 排，一共有（ ）个三角形", a * b,
              "每排的个数相同，行的总数用乘法求。",
              "每排的个数乘排数就是总数。",
              f"{a}×{b}＝{a * b}（个）", lv=3)


def g_mean_scene():
    """乘法的意义在生活中的应用"""
    a = rng.randint(3, 12)
    b = rng.randint(2, 9)
    return mk("input",
              f"食堂买来 {a} 箱同样的牛奶，每箱 {b} 瓶，一共买来（ ）瓶牛奶", a * b,
              "每箱装的瓶数一样多，用乘法求总数。",
              "先算一箱有多少瓶，再乘箱数。",
              f"{a}×{b}＝{a * b}（瓶）", lv=3)


def g_inv_factor(v=0):
    """除法是乘法的逆运算：已知积和一个乘数，求另一个乘数"""
    a = rng.randint(4, 25)
    b = rng.randint(3, 18)
    p = a * b
    if v == 0:
        return mk("input",
                  f"（ ）× {b} ＝ {p}", p // b,
                  "用积除以已经知道的那个乘数。",
                  "乘除法互为逆运算。",
                  f"{p}÷{b}＝{p // b}", lv=3)
    if v == 1:
        return mk("input",
                  f"一个数乘 {b} 等于 {p}，这个数是（ ）", p // b,
                  "把积平均分成已知的份数。",
                  "用除法把积分成同样多的几份。",
                  f"{p}÷{b}＝{p // b}", lv=3)
    return mk("input",
              f"{a} 乘以一个数等于 {p}，这个数是（ ）", p // a,
              "积除以已经知道的那个乘数。",
              "先认出积，再想已知的乘数是几。",
              f"{p}÷{a}＝{p // a}", lv=3)


def g_rel_pair(v=0):
    """乘除法各部分的关系：一个乘法算式能写出两个除法算式"""
    a = rng.randint(4, 30)
    b = rng.randint(3, 15)
    p = a * b
    if v == 0:
        return mk("input",
                  f"一个乘法算式 {a} × {b} ＝ {p}，"
                  f"把它改写成除法算式：{p} ÷ {b} ＝（ ）", a,
                  "用积除以其中一个乘数。",
                  "一个乘法算式可以写出两个除法算式。",
                  f"{p}÷{b}＝{a}", lv=3)
    if v == 1:
        return mk("input",
                  f"已知 {p} ÷ {b} ＝ {a}，那么 {a} × {b} ＝（ ）", p,
                  "除法算式可以还原成乘法算式。",
                  "被除数等于商乘除数。",
                  f"{a}×{b}＝{p}", lv=3)
    return mk("input",
              f"在算式 {a} × {b} ＝ {p} 中，{p} ÷ {a} ＝（ ）", b,
              "用积除以另一个乘数。",
              "一个乘法算式能写出两个除法算式。",
              f"{p}÷{a}＝{b}", lv=3)


def g_ratio_scene(v=0):
    """倍数关系的表达"""
    b = rng.randint(3, 20)
    k = rng.randint(2, 8)
    a = b * k
    if v == 0:
        return mk("input",
                  f"甲数是 {a}，乙数是 {b}，甲数里包含（ ）个乙数", k,
                  "看甲数里面有几个乙数。",
                  "用甲数除以乙数。",
                  f"{a}÷{b}＝{k}，所以甲数里有 {k} 个乙数", lv=3)
    if v == 1:
        return mk("input",
                  f"乙数是 {b}，甲数是 {a}，甲数是乙数的（ ）倍", k,
                  "甲数里有几个乙数就是几倍。",
                  "用甲数除以乙数。",
                  f"{a}÷{b}＝{k}，所以甲数是乙数的 {k} 倍", lv=3)
    if v == 2:
        return mk("input",
                  f"已知甲数是乙数的 {k} 倍，乙数是 {b}，甲数是（ ）", b * k,
                  "求几倍就是求几个几。",
                  "用乙数乘上这个倍数。",
                  f"{b}×{k}＝{b * k}", lv=3)
    return mk("input",
              f"果园里有梨树 {b} 棵，桃树的棵数是梨树的 {k} 倍，桃树有（ ）棵", b * k,
              "求几倍就是求几个几。",
              "用梨树的棵数乘上桃树是梨树的几倍。",
              f"{b}×{k}＝{b * k}（棵）", lv=3)


def g_price_scene(v=0):
    """总价＝单价×数量"""
    p = rng.randint(4, 40)
    n = rng.randint(3, 15)
    if v == 0:
        return mk("input",
                  f"每支彩笔 {p} 元，买 {n} 支一共要（ ）元", p * n,
                  "每支的价钱乘上支数就是一共的钱。",
                  "总价＝单价×数量。",
                  f"{p}×{n}＝{p * n}（元）", lv=3)
    if v == 1:
        return mk("input",
                  f"每千克草莓 {p} 元，买 {n} 千克一共要（ ）元", p * n,
                  "先想每千克多少钱，再乘买了几千克。",
                  "总价＝单价×数量。",
                  f"{p}×{n}＝{p * n}（元）", lv=3)
    return mk("input",
              f"一套校服 {p} 元，学校买了 {n} 套，一共要（ ）元", p * n,
              "每套的价钱乘套数就是一共的钱。",
              "总价＝单价×数量。",
              f"{p}×{n}＝{p * n}（元）", lv=3)


def g_price_three(v=0):
    """单价、数量、总价三个量，知道其中两个求第三个"""
    p = rng.randint(3, 45)
    n = rng.randint(4, 20)
    t = p * n
    if v == 0:
        return mk("input",
                  f"一盒 {n} 支同样的彩笔一共 {t} 元，一支（ ）元", t // n,
                  "总价除以数量就是单价。",
                  "用一共的钱除以支数。",
                  f"{t}÷{n}＝{t // n}（元）", lv=3)
    if v == 1:
        return mk("input",
                  f"一共买了 {n} 支同样的铅笔，用去 {t} 元，平均每支（ ）元", t // n,
                  "平均每支多少就是单价。",
                  "用总钱数除以总支数。",
                  f"{t}÷{n}＝{t // n}（元）", lv=3)
    return mk("input",
              f"买 {n} 本同样的练习本一共要 {t} 元，其中 2 本要（ ）元", 2 * (t // n),
              "先求出一本多少钱，再求两本多少钱。",
              "先用总价除以数量求出单价。",
              f"每本 {t}÷{n}＝{t // n}（元），2 本要 {t // n}×2＝{2 * (t // n)}（元）", lv=3)


def g_speed_scene(v=0):
    """速度×时间＝路程"""
    v0 = rng.randint(40, 120)
    t = rng.randint(2, 12)
    if v == 0:
        return mk("input",
                  f"每小时行 {v0} 千米，行 {t} 小时，一共行（ ）千米", v0 * t,
                  "速度乘时间就是路程。",
                  "每小时的千米数乘上小时数。",
                  f"{v0}×{t}＝{v0 * t}（千米）", lv=3)
    if v == 1:
        return mk("input",
                  f"每分钟走 {v0} 米，走 {t} 分钟，一共走了（ ）米", v0 * t,
                  "每分钟走的米数乘上分钟数。",
                  "速度乘时间等于走过的总路程。",
                  f"{v0}×{t}＝{v0 * t}（米）", lv=3)
    return mk("input",
              f"一列火车每小时行 {v0} 千米，行了 {t} 小时，一共行（ ）千米", v0 * t,
              "每小时行的千米数乘上行驶的小时数。",
              "路程＝速度×时间。",
              f"{v0}×{t}＝{v0 * t}（千米）", lv=3)


def g_speed_three(v=0):
    """速度、时间、路程三个量，知道其中两个求第三个"""
    s = rng.randint(40, 120)
    t = rng.randint(3, 12)
    d = s * t
    if v == 0:
        return mk("input",
                  f"小丽 {t} 小时走了 {d} 千米，她每小时走（ ）千米", d // t,
                  "路程除以时间就是速度。",
                  "用一共走的路除以走的时间。",
                  f"{d}÷{t}＝{d // t}（千米）", lv=3)
    if v == 1:
        return mk("input",
                  f"行了 {d} 千米，用了 {t} 小时，每小时行（ ）千米", d // t,
                  "用路程除以时间。",
                  "速度就是每个单位时间走的路程。",
                  f"{d}÷{t}＝{d // t}（千米）", lv=3)
    return mk("input",
              f"一辆汽车每小时行 {s} 千米，{t} 小时一共行（ ）千米", s * t,
              "速度乘时间就是一共走的路程。",
                  "路程＝速度×时间。",
              f"{s}×{t}＝{s * t}（千米）", lv=3)


def g_table_missing(v=0):
    """用表格整理条件，再求表格里缺的数"""
    unit = rng.randint(3, 12)
    n1 = rng.randint(2, 8)
    n2 = n1 + rng.randint(1, 6)
    t1 = unit * n1
    t2 = unit * n2
    if v == 0:
        return mk("input",
                  f"买 {n1} 本练习本用 {t1} 元，买 {n2} 本练习本用 {t2} 元。"
                  f"每本练习本（ ）元", unit,
                  "把数量和钱数一行一个摆开，就容易看出每本多少钱。",
                  "用一共的钱除以本数。",
                  f"{t1}÷{n1}＝{unit}（元），{t2}÷{n2}＝{unit}（元），每本 {unit} 元", lv=3)
    if v == 1:
        return mk("input",
                  f"买 {n1} 本练习本用 {t1} 元，买 {n2} 本练习本用 {t2} 元。"
                  f"照这样计算，买 {n2 + 3} 本要（ ）元", unit * (n2 + 3),
                  "先从表格里看出每本多少，再乘要买的本数。",
                  "先求一份是多少，再求几份是多少。",
                  f"每本 {t1}÷{n1}＝{unit}（元），{n2 + 3} 本要 {unit}×{n2 + 3}＝{unit * (n2 + 3)}（元）",
                  lv=3)
    if v == 2:
        return mk("input",
                  f"买 {n1} 支同样的笔一共 {t1} 元，买 {n2} 支一共 {t2} 元，每支（ ）元", unit,
                  "把两个条件分别摆成一行，比较数量和钱数。",
                  "用一共的钱除以支数。",
                  f"{t1}÷{n1}＝{unit}（元），{t2}÷{n2}＝{unit}（元），每支 {unit} 元", lv=3)
    if v == 3:
        return mk("input",
                  f"买 {n1} 支同样的笔一共 {t1} 元，买 {n2} 支一共 {t2} 元。"
                  f"照这样计算，买 {n1 + 4} 支要（ ）元", unit * (n1 + 4),
                  "先算出每支多少，再算买这些要多少。",
                  "先求一份是多少，再求几份是多少。",
                  f"每支 {t1}÷{n1}＝{unit}（元），{n1 + 4} 支要 {unit}×{n1 + 4}＝{unit * (n1 + 4)}（元）",
                  lv=3)
    k = rng.randint(3, 9)
    n3 = rng.randint(2, 6)
    return mk("input",
              f"商店运来 {n3} 千克苹果，共 {unit * n3} 元。"
              f"照这样计算，{unit * k} 元可以买（ ）千克苹果", k,
              "先算出每千克多少钱，再看这些钱能买多少千克。",
              "先求一份是多少，再求几份是多少。",
              f"每千克 {unit * n3}÷{n3}＝{unit}（元），{unit * k} 元可以买 {unit * k}÷{unit}＝{k}（千克）",
              lv=3)


def g_uniform_scene(v=0):
    """归一问题：先求一份是多少，再求几份是多少"""
    per = rng.randint(4, 30)
    n1 = rng.randint(3, 9)
    k = rng.randint(2, 6)
    v1 = per * n1
    if v == 0:
        return mk("input",
                  f"买 {n1} 块同样的饼干要 {v1} 元，买 {n1 * k} 块要（ ）元", per * n1 * k,
                  "先算出一块要多少钱，再算买这些要多少钱。",
                  "同样多的东西，要的钱就按份数成倍地多。",
                  f"每块 {v1}÷{n1}＝{per}（元），{n1 * k} 块要 {per}×{n1 * k}＝{per * n1 * k}（元）",
                  lv=3)
    if v == 1:
        return mk("input",
                  f"{n1} 支同样的铅笔要 {v1} 元，{n1 * k} 支要（ ）元", per * n1 * k,
                  "先求出一支多少钱，再乘要买的支数。",
                  "份数增加几倍，钱也跟着增加几倍。",
                  f"每支 {v1}÷{n1}＝{per}（元），{n1 * k} 支要 {per}×{n1 * k}＝{per * n1 * k}（元）",
                  lv=3)
    return mk("input",
              f"买 {n1} 个同样的面包要 {v1} 元，照这样计算，买 {n1 * k} 个要（ ）元", per * n1 * k,
              "先求出一个面包多少钱。",
              "再想买的个数是原来的几倍。",
              f"每个 {v1}÷{n1}＝{per}（元），{n1 * k} 个要 {per}×{n1 * k}＝{per * n1 * k}（元）",
              lv=3)


def g_twostep_scene(v=0):
    """两步计算的实际问题：先算中间量，再算要求的量"""
    a = rng.randint(3, 12)
    b = rng.randint(4, 15)
    c = rng.randint(2, 9)
    if v == 0:
        return mk("input",
                  f"每筐有 {b} 个苹果，买了 {a} 筐，又买来 {c} 个，一共有（ ）个苹果", a * b + c,
                  "先算买来多少，再把新买的加上。",
                  "把每筐的个数和筐数配成一组先算。",
                  f"{a}×{b}＝{a * b}（个），{a * b}＋{c}＝{a * b + c}（个）", lv=3)
    if v == 1:
        return mk("input",
                  f"每箱有 {b} 瓶牛奶，买了 {a} 箱，喝掉 {c} 瓶，还剩（ ）瓶牛奶", a * b - c,
                  "先算买来多少瓶，再减去喝掉的。",
                  "先求出中间的总数。",
                  f"{a}×{b}＝{a * b}（瓶），{a * b}－{c}＝{a * b - c}（瓶）", lv=3)
    d = rng.choice([2, 3, 4, 5])
    while (a * b) % d:
        b = rng.randint(4, 15)
    return mk("input",
              f"每盒有 {b} 支彩笔，买了 {a} 盒，平均分给 {d} 个小组，"
              f"每个小组分到（ ）支", a * b // d,
              "先算出一共有多少支，再平均分。",
              "第一步求总数，第二步求每份。",
              f"{a}×{b}＝{a * b}（支），{a * b}÷{d}＝{a * b // d}（支）", lv=3)


def g_speed_compare2():
    """两种走法比时间（选项说法与题干里的甲、乙保持一致）"""
    dist = rng.choice([360, 420, 480, 540, 600, 660, 720, 780, 840, 900,
                        960, 1020, 1080, 1140, 1200])
    ds = [d for d in range(30, 121) if dist % d == 0]
    v1 = rng.choice(ds)
    v2 = rng.choice([d for d in ds if d != v1])
    t1, t2 = dist // v1, dist // v2
    correct = "甲先到" if t1 < t2 else "乙先到"
    return mk_choice(
        f"甲每小时走 {v1} 米，乙每小时走 {v2} 米，两人走 {dist} 米，谁先到（ ）",
        correct,
        ["甲先到", "乙先到", "同时到"],
        "先算各自走完这些路要多少时间。",
        "路程÷速度＝时间，用的时间少的先到。",
        f"甲要 {dist}÷{v1}＝{t1}（小时），乙要 {dist}÷{v2}＝{t2}（小时），{correct}",
        lv=3)


# ================================================================ 各关题库
def gen_a3_1():
    """乘法的意义"""
    out = []
    # 基础 4 题（lv=1）
    for _ in range(2):
        a = rng.randint(3, 12)
        out.append(mk("input",
                      f"{a} ＋ {a} ＋ {a} ＝（ ）", 3 * a,
                      "相同的加数连加，可以写成乘法算式。",
                      "用加数的个数去乘这个加数。",
                      f"{a}＋{a}＝{2 * a}，{2 * a}＋{a}＝{3 * a}，也就是 {a}×3＝{3 * a}", lv=1))
    for _ in range(2):
        a = rng.randint(3, 12)
        b = rng.randint(2, 9)
        if b == a:
            b = b + 1 if b < 9 else b - 1
        out.append(mk_choice(f"求 {b} 个 {a} 相加的和，下面哪个乘法算式能算出这个和（ ）",
                             f"{a}×{b}",
                             [f"{a}×{a}", f"{b}＋{a}", f"{a}＋{b}"],
                             "几个相同的数相加，写成乘法更快。",
                             "先看清每一份是多少，再数一数一共有几份。",
                             f"{b} 个 {a} 相加，和是 {a}×{b}＝{a * b}", lv=1))
    # 中等 4 题（lv=2）
    for _ in range(2):
        a = rng.randint(3, 9)
        b = rng.randint(3, 9)
        out.append(mk("input",
                      f"{a} 个 {b} 相加的和是（ ）", a * b,
                      "求几个相同加数的和，用乘法更简便。",
                      "一共有几个相同加数，就用几乘几。",
                      f"{a} 个 {b} 相加，和是 {a}×{b}＝{a * b}", lv=2))
    for _ in range(2):
        a = rng.randint(3, 12)
        b = rng.randint(2, 8)
        if a == b:
            b = b + 1 if b < 8 else b - 1
        out.append(mk_choice(f"把 {a} 连加 {b} 次，和是下面哪个数（ ）",
                             str(a * b),
                             [str(a + b), str(a * (b + 1)), str(a * (b - 1))],
                             "相同的数连加几次，就用这个数乘几。",
                             "先想每一份是多少，再想一共有几份。",
                             f"{a}×{b}＝{a * b}", lv=2))
    # 拔高 5 题（lv=3）
    out.append(g_mean_sum(0))
    out.append(g_mean_sum(1))
    out.append(g_mean_scene())
    out.append(g_two_step())
    out.append(g_uniform_price())
    return out


def gen_a3_2():
    """除法是乘法的逆运算"""
    out = []
    # 基础 4 题（lv=1）
    for _ in range(2):
        b = rng.randint(3, 18)
        a = rng.randint(4, 25)
        p = a * b
        out.append(mk("input",
                      f"（ ）× {b} ＝ {p}", p // b,
                      "用积除以已经知道的那个乘数。",
                      "乘除法互为逆运算。",
                      f"{p}÷{b}＝{p // b}", lv=1))
    for _ in range(2):
        a = rng.randint(4, 25)
        b = rng.randint(3, 18)
        p = a * b
        out.append(mk_choice(f"已知 {a} × {b} ＝ {p}，用除法算 {p} ÷ {b} ＝（ ）",
                             str(a),
                             [str(b), str(p), str(a + b)],
                             "用除法可以检验一个乘法算式。",
                             "想清楚积是哪一个数，再想除的是哪一个乘数。",
                             f"{p}÷{b}＝{a}", lv=1))
    # 中等 4 题（lv=2）
    for _ in range(2):
        a = rng.randint(4, 25)
        b = rng.randint(3, 18)
        p = a * b
        out.append(mk("input",
                      f"一个乘数是 {a}，另一个乘数是（ ），才能使积是 {p}", p // a,
                      "用积除以已经知道的那个乘数。",
                      "一个乘数不变时，另一个乘数就是积除以它。",
                      f"{p}÷{a}＝{p // a}", lv=2))
    for _ in range(2):
        a = rng.randint(4, 25)
        b = rng.randint(3, 18)
        p = a * b
        out.append(mk("input",
                      f"已知 {p} ÷ {b} ＝ {a}，那么 {a} × {b} ＝（ ）", p,
                      "除法算式可以还原成乘法算式。",
                      "被除数等于商乘除数。",
                      f"{a}×{b}＝{p}", lv=2))
    # 拔高 5 题（lv=3）
    out.append(g_inv_factor(0))
    out.append(g_inv_factor(1))
    out.append(g_inv_factor(2))
    out.append(g_mul_inverse())
    out.append(g_mul_pair())
    return out


def gen_a3_3():
    """乘除法各部分的关系"""
    out = []
    # 基础 4 题（lv=1）
    for _ in range(2):
        a = rng.randint(4, 30)
        b = rng.randint(3, 15)
        p = a * b
        out.append(mk("input",
                      f"{a} × {b} ＝ {p}，把它改写成除法算式：{p} ÷ {b} ＝（ ）", a,
                      "用积除以其中一个乘数。",
                      "一个乘法算式能写出两个除法算式。",
                      f"{p}÷{b}＝{a}", lv=1))
    for _ in range(2):
        a = rng.randint(4, 30)
        b = rng.randint(3, 15)
        p = a * b
        out.append(mk_choice(f"在算式 {a} × {b} ＝ {p} 中，{p} 是（ ）",
                             "积",
                             ["商", "被除数", "余数"],
                             "想一想乘法算式里各个数各叫什么。",
                             "两个数相乘以后得到的结果，在算式里叫什么？",
                             f"{a}×{b}＝{p}，{p} 是这个乘法算式的积", lv=1))
    # 中等 4 题（lv=2）
    for _ in range(2):
        a = rng.randint(4, 30)
        b = rng.randint(3, 15)
        p = a * b
        out.append(mk("input",
                      f"{p} ÷ {b} ＝ {a}，把这个除法算式还原成乘法算式："
                      f"{a} × {b} ＝（ ）", p,
                      "被除数等于商乘除数。",
                      "除法和乘法互为逆运算。",
                      f"{a}×{b}＝{p}", lv=2))
    for _ in range(2):
        a = rng.randint(4, 30)
        b = rng.randint(3, 15)
        p = a * b
        out.append(mk("input",
                      f"一个乘法算式 {a} × {b} ＝ {p}，其中 {p} ÷ {a} ＝（ ）", b,
                      "用积除以另一个乘数。",
                      "一个乘法算式能写出两个除法算式。",
                      f"{p}÷{a}＝{b}", lv=2))
    # 拔高 5 题（lv=3）
    out.append(g_rel_pair(0))
    out.append(g_rel_pair(1))
    out.append(g_rel_pair(2))
    out.append(g_price_inverse())
    out.append(g_speed_inverse())
    return out


def gen_a3_4():
    """倍数关系的表达"""
    out = []
    # 基础 4 题（lv=1）
    for _ in range(2):
        b = rng.randint(3, 20)
        k = rng.randint(2, 8)
        a = b * k
        out.append(mk("input",
                      f"甲数是 {a}，乙数是 {b}，甲数里包含（ ）个乙数", k,
                      "看甲数里面有几个乙数。",
                      "用甲数除以乙数。",
                      f"{a}÷{b}＝{k}，所以甲数里有 {k} 个乙数", lv=1))
    for _ in range(2):
        b = rng.randint(3, 20)
        k = rng.randint(2, 8)
        a = b * k
        out.append(mk_choice(f"{a} 是 {b} 的几倍，下面算式正确的是（ ）",
                             f"{a}÷{b}＝{k}",
                             [f"{a}÷{b}＝{k + 1}", f"{a}÷{b}＝{k - 1}",
                              f"{a}＋{b}＝{a + b}"],
                             "求几倍就是求一个数里有几个另一个数。",
                             "用较大的数除以较小的数。",
                             f"{a}÷{b}＝{k}，所以 {a} 是 {b} 的 {k} 倍", lv=1))
    # 中等 4 题（lv=2）
    for _ in range(2):
        b = rng.randint(3, 20)
        k = rng.randint(2, 8)
        out.append(mk("input",
                      f"已知甲数是乙数的 {k} 倍，乙数是 {b}，甲数是（ ）", b * k,
                      "求几倍就是求几个几。",
                      "用乙数乘上这个倍数。",
                      f"{b}×{k}＝{b * k}", lv=2))
    for _ in range(2):
        b = rng.randint(3, 20)
        k = rng.randint(2, 8)
        a = b * k
        out.append(mk("input",
                      f"乙数是 {b}，甲数是 {a}，甲数比乙数多（ ）个乙数", k - 1,
                      "甲数去掉一个乙数后还剩几个乙数。",
                      "先求甲数是乙数的几倍，再减掉一份。",
                      f"{a}÷{b}＝{k}，甲数比乙数多 {k}－1＝{k - 1} 个乙数", lv=2))
    # 拔高 5 题（lv=3）
    out.append(g_ratio_scene(0))
    out.append(g_ratio_scene(1))
    out.append(g_ratio_scene(2))
    out.append(g_ratio_scene(3))
    out.append(g_multiple_of())
    return out


def gen_a3_5():
    """总价＝单价×数量"""
    out = []
    # 基础 4 题（lv=1）
    for _ in range(2):
        p = rng.randint(3, 40)
        n = rng.randint(3, 15)
        out.append(mk("input",
                      f"每本 {p} 元，买 {n} 本一共要（ ）元", p * n,
                      "每本的价钱乘上本数就是一共的钱。",
                      "总价＝单价×数量。",
                      f"{p}×{n}＝{p * n}（元）", lv=1))
    for _ in range(2):
        p = rng.randint(3, 40)
        n = rng.randint(3, 15)
        out.append(mk_choice(f"一支钢笔 {p} 元，买 {n} 支一共要（ ）元",
                             str(p * n),
                             [str(p + n), str(p * (n - 1)), str(p * n + p)],
                             "每支的价钱乘上支数就是一共的钱。",
                             "先算一支多少钱，再乘买的支数。",
                             f"{p}×{n}＝{p * n}（元）", lv=1))
    # 中等 4 题（lv=2）
    for _ in range(2):
        p = rng.randint(3, 40)
        n = rng.randint(3, 15)
        out.append(mk("input",
                      f"每千克苹果 {p} 元，买 {n} 千克一共要（ ）元", p * n,
                      "先想每千克多少钱，再乘买了几千克。",
                      "总价＝单价×数量。",
                      f"{p}×{n}＝{p * n}（元）", lv=2))
    for _ in range(2):
        p = rng.randint(3, 40)
        n = rng.randint(3, 15)
        out.append(mk_choice(f"买 {n} 本练习本和买 {n + 1} 本练习本，每本都是 {p} 元，"
                             f"两种买法相差（ ）元",
                             str(p),
                             [str(p * n), str(p * (n + 1)), str(p * 2)],
                             "两种买法只差一本的钱。",
                             "先算每种买法一共要多少钱，再比一比。",
                             f"买 {n} 本要 {p}×{n}＝{p * n}（元），买 {n + 1} 本要 {p}×{n + 1}＝{p * (n + 1)}（元），"
                             f"相差 {p * (n + 1)}－{p * n}＝{p}（元）", lv=2))
    # 拔高 5 题（lv=3）
    out.append(g_price_scene(0))
    out.append(g_price_scene(1))
    out.append(g_price_scene(2))
    out.append(g_price_compare())
    out.append(g_price_inverse())
    return out


def gen_a3_6():
    """单价数量总价的应用"""
    out = []
    # 基础 4 题（lv=1）
    for _ in range(2):
        p = rng.randint(3, 45)
        n = rng.randint(4, 20)
        t = p * n
        out.append(mk("input",
                      f"一盒 {n} 支同样的彩笔一共 {t} 元，一支（ ）元", t // n,
                      "总价除以数量就是单价。",
                      "用一共的钱除以支数。",
                      f"{t}÷{n}＝{t // n}（元）", lv=1))
    for _ in range(2):
        p = rng.randint(3, 45)
        n = rng.randint(4, 20)
        t = p * n
        out.append(mk_choice(f"买 {n} 本同样的书一共要 {t} 元，每本（ ）元",
                             str(t // n),
                             [str(t), str(n), str(t - n)],
                             "一共的钱除以本数就是每本的钱。",
                             "想清楚用哪一个数去除哪一个数。",
                             f"{t}÷{n}＝{t // n}（元）", lv=1))
    # 中等 4 题（lv=2）
    for _ in range(2):
        p = rng.randint(3, 45)
        n = rng.randint(4, 20)
        t = p * n
        out.append(mk("input",
                      f"一共买了 {n} 支同样的铅笔，用去 {t} 元，平均每支（ ）元", t // n,
                      "平均每支多少就是单价。",
                      "用总钱数除以总支数。",
                      f"{t}÷{n}＝{t // n}（元）", lv=2))
    for _ in range(2):
        p = rng.randint(3, 45)
        n = rng.randint(4, 20)
        t = p * n
        out.append(mk("input",
                      f"买 {n} 个同样的水杯一共要 {t} 元，买 2 个要（ ）元", 2 * (t // n),
                      "先求出一个多少钱，再求两个多少钱。",
                      "先用总价除以数量求出单价。",
                      f"每个 {t}÷{n}＝{t // n}（元），2 个要 {t // n}×2＝{2 * (t // n)}（元）", lv=2))
    # 拔高 5 题（lv=3）
    out.append(g_price_three(0))
    out.append(g_price_three(1))
    out.append(g_price_three(2))
    out.append(g_price_inverse())
    out.append(g_price_compare())
    return out


def gen_a3_7():
    """速度×时间＝路程"""
    out = []
    # 基础 4 题（lv=1）
    for _ in range(2):
        v = rng.randint(40, 120)
        t = rng.randint(2, 12)
        out.append(mk("input",
                      f"每小时行 {v} 千米，行 {t} 小时，一共行（ ）千米", v * t,
                      "速度乘时间就是路程。",
                      "每小时的千米数乘上小时数。",
                      f"{v}×{t}＝{v * t}（千米）", lv=1))
    for _ in range(2):
        v = rng.randint(40, 120)
        t = rng.randint(2, 12)
        out.append(mk_choice(f"一辆汽车每小时行 {v} 千米，{t} 小时行（ ）千米",
                             str(v * t),
                             [str(v + t), str(v * t - v), str(v * t + t)],
                             "每小时行的千米数乘上行驶的小时数。",
                             "先想每小时走多远，再乘上走了几小时。",
                             f"{v}×{t}＝{v * t}（千米）", lv=1))
    # 中等 4 题（lv=2）
    for _ in range(2):
        v = rng.randint(30, 90)
        t = rng.randint(2, 15)
        out.append(mk("input",
                      f"每分钟走 {v} 米，走 {t} 分钟，一共走了（ ）米", v * t,
                      "每分钟走的米数乘上分钟数。",
                      "速度乘时间等于走过的总路程。",
                      f"{v}×{t}＝{v * t}（米）", lv=2))
    for _ in range(2):
        out.append(mk_choice("速度×时间＝（ ）",
                             "路程",
                             ["速度", "时间", "总数"],
                             "想想速度表示的是什么。",
                             "速度是每个单位时间走的距离，乘上时间就知道一共走了多远。",
                             "速度×时间＝路程", lv=2))
    # 拔高 5 题（lv=3）
    out.append(g_speed_scene(0))
    out.append(g_speed_scene(1))
    out.append(g_speed_scene(2))
    out.append(g_speed_inverse())
    out.append(g_speed_compare2())
    return out


def gen_a3_8():
    """速度时间路程的应用"""
    out = []
    # 基础 4 题（lv=1）
    for _ in range(2):
        s = rng.randint(40, 120)
        t = rng.randint(3, 12)
        d = s * t
        out.append(mk("input",
                      f"小丽 {t} 小时走了 {d} 千米，她每小时走（ ）千米", d // t,
                      "路程除以时间就是速度。",
                      "用一共走的路除以走的时间。",
                      f"{d}÷{t}＝{d // t}（千米）", lv=1))
    for _ in range(2):
        v1 = rng.randint(40, 90)
        v2 = rng.randint(40, 90)
        if v1 == v2:
            v2 = v2 + 1
        out.append(mk_choice(f"甲每小时走 {v1} 米，乙每小时走 {v2} 米，谁走得快（ ）",
                             "甲" if v1 > v2 else "乙",
                             ["一样快", "无法比较", "两个人都很快"],
                             "比一比每分钟走的路程。",
                             "同样长的时间里，走得多的人速度快。",
                             f"甲每小时走 {v1} 米，乙每小时走 {v2} 米，"
                             f"{'甲' if v1 > v2 else '乙'}走得快", lv=1))
    # 中等 4 题（lv=2）
    for _ in range(2):
        s = rng.randint(40, 120)
        t = rng.randint(3, 12)
        d = s * t
        out.append(mk("input",
                      f"行了 {d} 千米，用了 {t} 小时，每小时行（ ）千米", d // t,
                      "用路程除以时间。",
                      "速度就是每个单位时间走的路程。",
                      f"{d}÷{t}＝{d // t}（千米）", lv=2))
    for _ in range(2):
        v = rng.randint(40, 120)
        t = rng.randint(2, 12)
        out.append(mk("input",
                      f"甲车每小时行 {v} 千米，乙车每小时行 {v} 千米，"
                      f"两车同行 {t} 小时，一共行（ ）千米", 2 * v * t,
                      "先算一辆车走了多远，再把两辆车的加起来。",
                      "每辆车的路程乘以小时数，再乘车辆数。",
                      f"每辆车 {v}×{t}＝{v * t}（千米），两辆车 {v * t}×2＝{2 * v * t}（千米）", lv=2))
    # 拔高 5 题（lv=3）
    out.append(g_speed_three(0))
    out.append(g_speed_three(1))
    out.append(g_speed_three(2))
    out.append(g_speed_inverse())
    out.append(g_speed_compare2())
    return out


def gen_a3_9():
    """用表格整理条件"""
    out = []
    unit = rng.randint(3, 12)
    n1 = rng.randint(2, 8)
    n2 = n1 + rng.randint(1, 6)
    t1 = unit * n1
    t2 = unit * n2
    # 基础 4 题（lv=1）
    for _ in range(2):
        u = rng.randint(3, 12)
        a = rng.randint(2, 8)
        b = a + rng.randint(1, 6)
        out.append(mk("input",
                      f"买 {a} 本本子用 {u * a} 元，买 {b} 本本子用 {u * b} 元。每本本子（ ）元", u,
                      "把数量和钱数一行一个摆开，关系就清楚了。",
                      "用一共的钱除以本数。",
                      f"{u * a}÷{a}＝{u}（元），{u * b}÷{b}＝{u}（元），每本 {u} 元", lv=1))
    for _ in range(2):
        out.append(mk_choice("整理买本子的条件，哪种表格一眼就能看出单价（ ）",
                             "把买到的本数和一共用的钱数分别排成两行",
                             ["把所有的数据都写进同一个格子里",
                              "只写买到的本数，不写花掉的钱",
                              "把本数和钱数交叉着写，没有固定顺序"],
                             "一行写数量，一行写钱数，比来比去才清楚。",
                             "把条件按行列摆开，关系一眼看清。",
                             "把买到的本数和一共用的钱数分别排成两行，就容易看出单价", lv=1))
    # 中等 4 题（lv=2）
    for _ in range(2):
        u = rng.randint(3, 12)
        a = rng.randint(2, 8)
        b = a + rng.randint(1, 6)
        c = b + rng.randint(1, 5)
        out.append(mk("input",
                      f"买 {a} 本本子用 {u * a} 元，买 {b} 本本子用 {u * b} 元。"
                      f"照这样计算，买 {c} 本本子要（ ）元", u * c,
                      "先从表格里看出每本多少，再乘要买的本数。",
                      "先求一份是多少，再求几份是多少。",
                      f"每本 {u * a}÷{a}＝{u}（元），{c} 本要 {u}×{c}＝{u * c}（元）", lv=2))
    for _ in range(2):
        u = rng.randint(3, 12)
        a = rng.randint(2, 8)
        b = a + rng.randint(1, 6)
        out.append(mk_choice(f"小红买 {a} 支笔用 {u * a} 元，小刚买 {b} 支笔用 {u * b} 元。"
                             f"每支笔（ ）元",
                             str(u),
                             [str(u * a), str(a), str(u * a + u * b)],
                             "两行条件摆在一起，用一共的钱除以支数。",
                             "先求一份是多少，再求几份是多少。",
                             f"{u * a}÷{a}＝{u}（元），{u * b}÷{b}＝{u}（元），每支 {u} 元", lv=2))
    # 拔高 5 题（lv=3）
    out.append(g_table_missing(0))
    out.append(g_table_missing(1))
    out.append(g_table_missing(2))
    out.append(g_table_missing(3))
    out.append(g_table_missing(4))
    return out


def gen_a3_10():
    """归一问题的解法"""
    out = []
    # 基础 4 题（lv=1）
    for _ in range(2):
        per = rng.randint(4, 30)
        n = rng.randint(3, 9)
        k = rng.randint(2, 6)
        out.append(mk("input",
                      f"买 {n} 块同样的饼干要 {per * n} 元，买 {n * k} 块要（ ）元", per * n * k,
                      "先算出一块要多少钱，再算买这些要多少钱。",
                      "同样多的东西，要的钱就按份数成倍地多。",
                      f"每块 {per * n}÷{n}＝{per}（元），{n * k} 块要 {per}×{n * k}＝{per * n * k}（元）", lv=1))
    for _ in range(2):
        per = rng.randint(4, 30)
        n = rng.randint(3, 9)
        k = rng.randint(2, 6)
        out.append(mk_choice(f"买 {n} 支同样的笔要 {per * n} 元，"
                             f"照这样计算买 {n * k} 支一共要（ ）元",
                             str(per * n * k),
                             [str(per * n * k * n), str(per), str(per * n + n * k)],
                             "先求出一支多少钱，再乘要买的支数。",
                             "份数增加几倍，钱也跟着增加几倍。",
                             f"每支 {per * n}÷{n}＝{per}（元），{n * k} 支要 {per}×{n * k}＝{per * n * k}（元）", lv=1))
    # 中等 4 题（lv=2）
    for _ in range(2):
        per = rng.randint(4, 30)
        n = rng.randint(3, 9)
        k = rng.randint(2, 6)
        out.append(mk("input",
                      f"{n} 支同样的铅笔要 {per * n} 元，{n * k} 支要（ ）元", per * n * k,
                      "先求出一支多少钱，再乘要买的支数。",
                      "支数多了几倍，钱也就要多几倍。",
                      f"每支 {per * n}÷{n}＝{per}（元），{n * k} 支要 {per}×{n * k}＝{per * n * k}（元）", lv=2))
    for _ in range(2):
        per = rng.randint(4, 30)
        n = rng.randint(3, 9)
        k = rng.randint(2, 6)
        out.append(mk("input",
                      f"果园里 {n} 筐苹果共重 {per * n} 千克，"
                      f"照这样计算，{n * k} 筐苹果重（ ）千克", per * n * k,
                      "先算出一筐重多少千克，再算这些筐重多少。",
                      "筐数增加几倍，重量也增加几倍。",
                      f"每筐 {per * n}÷{n}＝{per}（千克），{n * k} 筐重 {per}×{n * k}＝{per * n * k}（千克）", lv=2))
    # 拔高 5 题（lv=3）
    out.append(g_uniform_price())
    out.append(g_uniform_scene(0))
    out.append(g_uniform_scene(1))
    out.append(g_uniform_scene(2))
    out.append(g_table_missing(0))
    return out


def gen_a3_11():
    """两步计算的实际问题"""
    out = []
    # 基础 4 题（lv=1）
    for _ in range(2):
        a = rng.randint(3, 12)
        b = rng.randint(4, 15)
        c = rng.randint(2, 9)
        out.append(mk("input",
                      f"每袋装 {b} 个橘子，装了 {a} 袋，另外还有 {c} 个，一共有（ ）个橘子", a * b + c,
                      "先算装在袋里的有多少，再把另外的加上。",
                      "把每袋的个数和袋数配成一组先算。",
                      f"{a}×{b}＝{a * b}（个），{a * b}＋{c}＝{a * b + c}（个）", lv=1))
    for _ in range(2):
        a = rng.randint(3, 12)
        b = rng.randint(4, 15)
        c = rng.randint(2, 9)
        out.append(mk_choice(f"每盒有 {b} 块饼干，买了 {a} 盒，吃掉 {c} 块，"
                             f"还剩（ ）块饼干",
                             str(a * b - c),
                             [str(a * b), str(a * b + c), str(a + b - c)],
                             "先算买来多少块，再减去吃掉的。",
                             "把每盒的块数和盒数配成一组先算。",
                             f"{a}×{b}＝{a * b}（块），{a * b}－{c}＝{a * b - c}（块）", lv=1))
    # 中等 4 题（lv=2）
    for _ in range(2):
        a = rng.randint(3, 12)
        b = rng.randint(4, 15)
        c = rng.randint(2, 9)
        out.append(mk("input",
                      f"每盒 {b} 支彩笔，买了 {a} 盒，发出去 {c} 支，还剩（ ）支彩笔", a * b - c,
                      "先算买来多少支，再减去发出去的。",
                      "先求出中间的总支数。",
                      f"{a}×{b}＝{a * b}（支），{a * b}－{c}＝{a * b - c}（支）", lv=2))
    for _ in range(2):
        a = rng.randint(3, 12)
        b = rng.randint(4, 15)
        d = rng.choice([2, 3, 4, 5])
        while (a * b) % d:
            b = rng.randint(4, 15)
        out.append(mk_choice(f"每盒有 {b} 支彩笔，买了 {a} 盒，平均分给 {d} 个班，"
                             f"每班分到（ ）支",
                             str(a * b // d),
                             [str(a * b), str(a * b // d + b), str(a * b - d)],
                             "先算出一共有多少支，再看平均分成几份。",
                             "第一步求总数，第二步求每份是多少。",
                             f"{a}×{b}＝{a * b}（支），{a * b}÷{d}＝{a * b // d}（支）", lv=2))
    # 拔高 5 题（lv=3）
    out.append(g_two_step())
    out.append(g_twostep_scene(0))
    out.append(g_twostep_scene(1))
    out.append(g_twostep_scene(2))
    out.append(g_uniform_price())
    return out


GENS = {
    "A3-1": gen_a3_1, "A3-2": gen_a3_2, "A3-3": gen_a3_3, "A3-4": gen_a3_4,
    "A3-5": gen_a3_5, "A3-6": gen_a3_6, "A3-7": gen_a3_7, "A3-8": gen_a3_8,
    "A3-9": gen_a3_9, "A3-10": gen_a3_10, "A3-11": gen_a3_11,
}


# ================================================================ 补题（万一被去重后数量不够）
def g_fill_mean():
    """补题（基础）：求相同加数的和"""
    a = rng.randint(3, 12)
    return mk("input",
              f"照样子计算：{a} ＋ {a} ＋ {a} ＋ {a} ＝（ ）", 4 * a,
              "相同的数连加，可以写成乘法算式。",
              "用加数的个数去乘这个加数。",
              f"{a}×4＝{4 * a}", lv=1)


def g_fill_pair():
    """补题（中等）：每份多少"""
    a = rng.randint(3, 12)
    b = rng.randint(4, 15)
    return mk("input",
              f"每只小鸡重 {a} 千克，{b} 只一共重（ ）千克", a * b,
              "每只一样重，总重就是每只重多少乘只数。",
              "用每只的重量乘上只数。",
              f"{a}×{b}＝{a * b}（千克）", lv=2)


def g_fill_scene():
    """补题（拔高）：单价与数量"""
    n = rng.randint(3, 12)
    p = rng.randint(4, 30)
    return mk("input",
              f"买 {n} 个同样的乒乓球，每个 {p} 元，一共要（ ）元", n * p,
              "每个的价钱乘上个数就是一共的钱。",
              "总价＝单价×数量。",
              f"{p}×{n}＝{n * p}（元）", lv=3)


FILLERS = {1: (g_fill_mean,), 2: (g_fill_pair,), 3: (g_fill_scene,)}


# ================================================================ 独立复算
_V_INPUT = [
    (r"^(\d+) ＋ (\d+) ＋ (\d+) ＝（ ）$", lambda g: int(g[0]) + int(g[1]) + int(g[2])),
    (r"^照样子计算：(\d+) ＋ (\d+) ＋ (\d+) ＋ (\d+) ＝（ ）$",
     lambda g: sum(int(x) for x in g)),
    (r"^(\d+) 个 (\d+) 相加的和是（ ）$", lambda g: int(g[0]) * int(g[1])),
    (r"^每组有 (\d+) 个同样的图形，(\d+) 组一共有（ ）个图形$",
     lambda g: int(g[0]) * int(g[1])),
    (r"^每排摆 (\d+) 个同样的三角形，一共摆 (\d+) 排，一共有（ ）个三角形$",
     lambda g: int(g[0]) * int(g[1])),
    (r"^食堂买来 (\d+) 箱同样的牛奶，每箱 (\d+) 瓶，一共买来（ ）瓶牛奶$",
     lambda g: int(g[0]) * int(g[1])),
    (r"^每袋装 (\d+) 个橘子，装了 (\d+) 袋，另外还有 (\d+) 个，一共有（ ）个橘子$",
     lambda g: int(g[0]) * int(g[1]) + int(g[2])),
    (r"^每筐有 (\d+) 个苹果，买了 (\d+) 筐，又买来 (\d+) 个，一共有（ ）个苹果$",
     lambda g: int(g[0]) * int(g[1]) + int(g[2])),
    (r"^每箱有 (\d+) 瓶牛奶，买了 (\d+) 箱，又买来 (\d+) 瓶，一共有（ ）瓶牛奶$",
     lambda g: int(g[0]) * int(g[1]) + int(g[2])),
    (r"^每箱有 (\d+) 瓶牛奶，买了 (\d+) 箱，喝掉 (\d+) 瓶，还剩（ ）瓶牛奶$",
     lambda g: int(g[0]) * int(g[1]) - int(g[2])),
    (r"^每盒 (\d+) 支彩笔，买了 (\d+) 盒，发出去 (\d+) 支，还剩（ ）支彩笔$",
     lambda g: int(g[0]) * int(g[1]) - int(g[2])),
    (r"^每盒有 (\d+) 支彩笔，买了 (\d+) 盒，平均分给 (\d+) 个小组，"
     r"每个小组分到（ ）支$",
     lambda g: int(g[0]) * int(g[1]) // int(g[2])),
    # 逆运算
    (r"^（ ）× (\d+) ＝ (\d+)$", lambda g: int(g[1]) // int(g[0])),
    (r"^一个数乘 (\d+) 等于 (\d+)，这个数是（ ）$", lambda g: int(g[1]) // int(g[0])),
    (r"^(\d+) 乘以一个数等于 (\d+)，这个数是（ ）$", lambda g: int(g[1]) // int(g[0])),
    (r"^一个乘数是 (\d+)，另一个乘数是（ ），才能使积是 (\d+)$",
     lambda g: int(g[1]) // int(g[0])),
    (r"^(\d+) × （ ）＝(\d+)$", lambda g: int(g[1]) // int(g[0])),
    # 乘除法各部分关系
    (r"^已知 (\d+) ÷ (\d+) ＝ (\d+)，那么 (\d+) × (\d+) ＝（ ）$",
     lambda g: int(g[3]) * int(g[4])),
    (r"^已知 (\d+) × (\d+) ＝(\d+)，那么 (\d+) ÷ (\d+) ＝（ ）$",
     lambda g: int(g[3]) // int(g[4])),
    (r"^(\d+) × (\d+) ＝ (\d+)，把它改写成除法算式："
     r"(\d+) ÷ (\d+) ＝（ ）$",
     lambda g: int(g[3]) // int(g[4])),
    (r"^一个乘法算式 (\d+) × (\d+) ＝ (\d+)，把它改写成除法算式："
     r"(\d+) ÷ (\d+) ＝（ ）$",
     lambda g: int(g[3]) // int(g[4])),
    (r"^(\d+) ÷ (\d+) ＝ (\d+)，把这个除法算式还原成乘法算式："
     r"(\d+) × (\d+) ＝（ ）$",
     lambda g: int(g[3]) * int(g[4])),
    (r"^一个乘法算式 (\d+) × (\d+) ＝ (\d+)，其中 (\d+) ÷ (\d+) ＝（ ）$",
     lambda g: int(g[3]) // int(g[4])),
    (r"^在算式 (\d+) × (\d+) ＝ (\d+) 中，(\d+) ÷ (\d+) ＝（ ）$",
     lambda g: int(g[3]) // int(g[4])),
    # 倍数关系
    (r"^甲数是 (\d+)，乙数是 (\d+)，甲数里包含（ ）个乙数$",
     lambda g: int(g[0]) // int(g[1])),
    (r"^乙数是 (\d+)，甲数是 (\d+)，甲数是乙数的（ ）倍$",
     lambda g: int(g[1]) // int(g[0])),
    (r"^甲数是 (\d+)，乙数是 (\d+)，甲数是乙数的（ ）倍$",
     lambda g: int(g[0]) // int(g[1])),
    (r"^已知甲数是乙数的 (\d+) 倍，乙数是 (\d+)，甲数是（ ）$",
     lambda g: int(g[0]) * int(g[1])),
    (r"^乙数是 (\d+)，甲数是 (\d+)，甲数比乙数多（ ）个乙数$",
     lambda g: int(g[1]) // int(g[0]) - 1),
    (r"^果园里有梨树 (\d+) 棵，桃树的棵数是梨树的 (\d+) 倍，桃树有（ ）棵$",
     lambda g: int(g[0]) * int(g[1])),
    # 总价＝单价×数量
    (r"^每本 (\d+) 元，买 (\d+) 本一共要（ ）元$", lambda g: int(g[0]) * int(g[1])),
    (r"^每千克苹果 (\d+) 元，买 (\d+) 千克一共要（ ）元$",
     lambda g: int(g[0]) * int(g[1])),
    (r"^每套 (\d+) 元，(\d+) 套一共要（ ）元$", lambda g: int(g[0]) * int(g[1])),
    (r"^每支彩笔 (\d+) 元，买 (\d+) 支一共要（ ）元$", lambda g: int(g[0]) * int(g[1])),
    (r"^每千克草莓 (\d+) 元，买 (\d+) 千克一共要（ ）元$",
     lambda g: int(g[0]) * int(g[1])),
    (r"^一套校服 (\d+) 元，学校买了 (\d+) 套，一共要（ ）元$",
     lambda g: int(g[0]) * int(g[1])),
    (r"^每只小鸡重 (\d+) 千克，(\d+) 只一共重（ ）千克$",
     lambda g: int(g[0]) * int(g[1])),
    (r"^买 (\d+) 个同样的乒乓球，每个 (\d+) 元，一共要（ ）元$",
     lambda g: int(g[0]) * int(g[1])),
    # 单价、数量、总价
    (r"^一盒 (\d+) 支同样的彩笔一共 (\d+) 元，一支（ ）元$",
     lambda g: int(g[1]) // int(g[0])),
    (r"^一共买了 (\d+) 支同样的铅笔，用去 (\d+) 元，平均每支（ ）元$",
     lambda g: int(g[1]) // int(g[0])),
    (r"^买 (\d+) 本同样的练习本一共要 (\d+) 元，其中 2 本要（ ）元$",
     lambda g: 2 * (int(g[1]) // int(g[0]))),
    (r"^买 (\d+) 个同样的水杯一共要 (\d+) 元，买 2 个要（ ）元$",
     lambda g: 2 * (int(g[1]) // int(g[0]))),
    (r"^买 (\d+) 本同样的笔记本一共要 (\d+) 元，每本（ ）元$",
     lambda g: int(g[1]) // int(g[0])),
    # 速度、时间、路程
    (r"^每小时行 (\d+) 千米，行 (\d+) 小时，一共行（ ）千米$",
     lambda g: int(g[0]) * int(g[1])),
    (r"^每分钟走 (\d+) 米，走 (\d+) 分钟，一共走了（ ）米$",
     lambda g: int(g[0]) * int(g[1])),
    (r"^一列火车每小时行 (\d+) 千米，行了 (\d+) 小时，一共行（ ）千米$",
     lambda g: int(g[0]) * int(g[1])),
    (r"^一辆汽车每小时行 (\d+) 千米，(\d+) 小时一共行（ ）千米$",
     lambda g: int(g[0]) * int(g[1])),
    (r"^小丽 (\d+) 小时走了 (\d+) 千米，她每小时走（ ）千米$",
     lambda g: int(g[1]) // int(g[0])),
    (r"^行了 (\d+) 千米，用了 (\d+) 小时，每小时行（ ）千米$",
     lambda g: int(g[0]) // int(g[1])),
    (r"^一辆汽车 (\d+) 小时行了 (\d+) 千米，它每小时行（ ）千米$",
     lambda g: int(g[1]) // int(g[0])),
    (r"^甲车每小时行 (\d+) 千米，乙车每小时行 (\d+) 千米，"
     r"两车同行 (\d+) 小时，一共行（ ）千米$",
     lambda g: (int(g[0]) + int(g[1])) * int(g[2])),
    # 表格整理条件
    (r"^买 (\d+) 本本子用 (\d+) 元，买 (\d+) 本本子用 (\d+) 元。每本本子（ ）元$",
     lambda g: int(g[1]) // int(g[0])),
    (r"^买 (\d+) 本本子用 (\d+) 元，买 (\d+) 本本子用 (\d+) 元。"
     r"照这样计算，买 (\d+) 本本子要（ ）元$",
     lambda g: (int(g[1]) // int(g[0])) * int(g[4])),
    (r"^买 (\d+) 本练习本用 (\d+) 元，买 (\d+) 本练习本用 (\d+) 元。"
     r"每本练习本（ ）元$",
     lambda g: int(g[1]) // int(g[0])),
    (r"^买 (\d+) 本练习本用 (\d+) 元，买 (\d+) 本练习本用 (\d+) 元。"
     r"照这样计算，买 (\d+) 本要（ ）元$",
     lambda g: (int(g[1]) // int(g[0])) * int(g[4])),
    (r"^买 (\d+) 支同样的笔一共 (\d+) 元，买 (\d+) 支一共 (\d+) 元，每支（ ）元$",
     lambda g: int(g[1]) // int(g[0])),
    (r"^买 (\d+) 支同样的笔一共 (\d+) 元，买 (\d+) 支一共 (\d+) 元。"
     r"照这样计算，买 (\d+) 支要（ ）元$",
     lambda g: (int(g[1]) // int(g[0])) * int(g[4])),
    (r"^商店运来 (\d+) 千克苹果，共 (\d+) 元。照这样计算，"
     r"(\d+) 元可以买（ ）千克苹果$",
     lambda g: int(g[2]) * int(g[0]) // int(g[1])),
    # 归一问题
    (r"^买 (\d+) 块同样的饼干要 (\d+) 元，买 (\d+) 块要（ ）元$",
     lambda g: (int(g[1]) // int(g[0])) * int(g[2])),
    (r"^(\d+) 支同样的铅笔要 (\d+) 元，(\d+) 支要（ ）元$",
     lambda g: (int(g[1]) // int(g[0])) * int(g[2])),
    (r"^果园里 (\d+) 筐苹果共重 (\d+) 千克，照样计算，(\d+) 筐苹果重（ ）千克$",
     lambda g: (int(g[1]) // int(g[0])) * int(g[2])),
    (r"^果园里 (\d+) 筐苹果共重 (\d+) 千克，照这样计算，"
     r"(\d+) 筐苹果重（ ）千克$",
     lambda g: (int(g[1]) // int(g[0])) * int(g[2])),
    (r"^买 (\d+) 支同样的笔要 (\d+) 元，照这样计算，买 (\d+) 支要（ ）元$",
     lambda g: (int(g[1]) // int(g[0])) * int(g[2])),
    (r"^买 (\d+) 个同样的面包要 (\d+) 元，照这样计算，买 (\d+) 个要（ ）元$",
     lambda g: (int(g[1]) // int(g[0])) * int(g[2])),
]

_V_CHOICE = [
    (r"^求 (\d+) 个 (\d+) 相加的和，下面哪个乘法算式能算出这个和（ ）$",
     lambda g: f"{g[1]}×{g[0]}"),
    (r"^把 (\d+) 连加 (\d+) 次，和是下面哪个数（ ）$",
     lambda g: str(int(g[0]) * int(g[1]))),
    (r"^已知 (\d+) × (\d+) ＝ (\d+)，用除法算 (\d+) ÷ (\d+) ＝（ ）$",
     lambda g: str(int(g[0]))),
    (r"^(\d+) 是 (\d+) 的几倍，下面算式正确的是（ ）$",
     lambda g: f"{g[0]}÷{g[1]}＝{int(g[0]) // int(g[1])}"),
    (r"^一支钢笔 (\d+) 元，买 (\d+) 支一共要（ ）元$",
     lambda g: str(int(g[0]) * int(g[1]))),
    (r"^买 (\d+) 本同样的书一共要 (\d+) 元，每本（ ）元$",
     lambda g: str(int(g[1]) // int(g[0]))),
    (r"^买 (\d+) 本练习本和买 (\d+) 本练习本，每本都是 (\d+) 元，"
     r"两种买法相差（ ）元$",
     lambda g: str(int(g[2]))),
    (r"^一辆汽车每小时行 (\d+) 千米，(\d+) 小时行（ ）千米$",
     lambda g: str(int(g[0]) * int(g[1]))),
    (r"^甲每小时走 (\d+) 米，乙每小时走 (\d+) 米，谁走得快（ ）$",
     lambda g: "甲" if int(g[0]) > int(g[1]) else "乙"),
    (r"^买 (\d+) 支同样的笔要 (\d+) 元，照这样计算买 (\d+) 支一共要（ ）元$",
     lambda g: str((int(g[1]) // int(g[0])) * int(g[2]))),
    (r"^小红买 (\d+) 支笔用 (\d+) 元，小刚买 (\d+) 支笔用 (\d+) 元。每支笔（ ）元$",
     lambda g: str(int(g[1]) // int(g[0]))),
    (r"^每盒有 (\d+) 块饼干，买了 (\d+) 盒，吃掉 (\d+) 块，还剩（ ）块饼干$",
     lambda g: str(int(g[0]) * int(g[1]) - int(g[2]))),
    (r"^每盒有 (\d+) 支彩笔，买了 (\d+) 盒，平均分给 (\d+) 个班，"
     r"每班分到（ ）支$",
     lambda g: str(int(g[0]) * int(g[1]) // int(g[2]))),
    (r"^第一种买法：每件 (\d+) 元，买 (\d+) 件；第二种买法：每件 (\d+) 元，"
     r"买 (\d+) 件。哪种买法更省钱（ ）$",
     lambda g: ("第一种方案便宜" if int(g[0]) * int(g[1]) < int(g[2]) * int(g[3])
                else "第二种方案便宜")),
    (r"^在算式 (\d+) × (\d+) ＝ (\d+) 中，(?:\d+) 是（ ）$", lambda g: "积"),
    (r"^速度×时间＝（ ）$", lambda g: "路程"),
    (r"^整理买本子的条件，哪种表格一眼就能看出单价（ ）$",
     lambda g: "把买到的本数和一共用的钱数分别排成两行"),
    (r"^甲每小时走 (\d+) 米，乙每小时走 (\d+) 米，两人走 (\d+) 米，谁先到（ ）$",
     lambda g: ("甲先到" if int(g[2]) // int(g[0]) < int(g[2]) // int(g[1])
                else ("乙先到" if int(g[2]) // int(g[1]) < int(g[2]) // int(g[0])
                      else "同时到"))),
]


def verify_item(it):
    """独立复算：只从题干重新解析数字并重算，不复用出题时的变量。
    返回 True=与答案一致 / False=不一致 / None=本函数不覆盖该题型。"""
    q = it.get("q", "")
    a = it.get("a")
    if it.get("type") == "input":
        for pat, fn in _V_INPUT:
            m = re.fullmatch(pat, q)
            if m:
                try:
                    exp = fn(m.groups())
                except Exception:
                    return None
                return a == exp
        return None
    opts = it.get("opts") or []
    for pat, fn in _V_CHOICE:
        m = re.fullmatch(pat, q)
        if m:
            try:
                exp = fn(m.groups())
            except Exception:
                return None
            if not isinstance(a, int) or not (0 <= a < len(opts)):
                return False
            return str(opts[a]) == str(exp)
    return None


if __name__ == "__main__":
    build("A3", 11, "三 乘法数量关系", "P44–P56", "questions_unit03.json",
          GENS, seed=20260301, title="苏教版四年级数学 · 上册第 3 单元",
          fillers=FILLERS, verifier=verify_item)
