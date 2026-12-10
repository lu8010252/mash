# -*- coding: utf-8 -*-
"""上册第 4 单元《混合运算与数量关系（二）》题库生成器

每关 13 题 ＝ 基础 4 题（lv=1）＋ 中等 4 题（lv=2）＋ 拔高 5 题（lv=3）。
纪律：
- 每题答案一律由 Python 计算后写入 JSON 数值，不手写答案、不写表达式。
- 每题必须带 hint / hint2 / sol；提示语里不出现任何阿拉伯数字（防泄题）。
- 混合运算题的 sol 写清运算顺序；verify_item 只从题干重新解析并复算。
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gen_common import (mk, mk_choice, build, rng, TARGET_LV,
                         g_mixed_order, g_bracket_small, g_bracket_mid,
                         g_composite_expr, g_two_step)


# ---------------------------------------------------------------- 小工具
def _val(sym, x, y):
    """按符号计算两个数的运算结果"""
    if sym == "×":
        return x * y
    if sym == "÷":
        return x // y
    if sym == "＋":
        return x + y
    return x - y


def _div_pair(lo=2, hi=9):
    """返回（被除数, 除数），保证能整除"""
    b = rng.randint(lo, hi)
    return b * rng.randint(2, 12), b


def _mul_div_pair():
    """返回一段「数 × 数」或「数 ÷ 数」的算式文字，以及它的值"""
    if rng.random() < 0.5:
        a = rng.randint(3, 12)
        b = rng.randint(3, 9)
        return f"{a} × {b}", a * b
    d, dv = _div_pair()
    return f"{d} ÷ {dv}", d // dv


def _round10(x):
    """把 x 估算成整十数（四舍五入）"""
    return int(math.floor(x / 10.0 + 0.5)) * 10


def _hm(total):
    """把分钟数写成「X 时 Y 分」"""
    return f"{total // 60} 时 {total % 60} 分"


# ==================================================================== 拔高题型
def g_mix_left():
    """同级运算从左往右"""
    b = rng.randint(2, 9)
    m = rng.randint(2, 9)
    c = rng.randint(2, 9)
    a = b * m
    ans = (a // b) * c
    return mk("input",
              f"{a} ÷ {b} × {c} ＝（ ）", ans,
              "乘除是同一级，要从左往右算。",
              "先算最左边的那一步，再算右边那一步。",
              f"先算 {a} ÷ {b} ＝ {a // b}，再算 {a // b} × {c} ＝ {ans}",
              lv=3)


def g_mix_left2():
    """同级从左往右，再加减"""
    b = rng.randint(2, 9)
    m = rng.randint(2, 9)
    c = rng.randint(2, 9)
    a = b * m
    d = rng.randint(3, 20)
    ans = (a // b) * c + d
    return mk("input",
              f"{a} ÷ {b} × {c} ＋ {d} ＝（ ）", ans,
              "乘除先算，加减后算。",
              "乘除同级从左往右，算完再算加法。",
              f"先算 {a} ÷ {b} ＝ {a // b}，再算 {a // b} × {c} ＝ {a // b * c}，"
              f"最后 {a // b * c} ＋ {d} ＝ {ans}",
              lv=3)


def g_mix_div_add():
    """乘除与加减混合"""
    d, dv = _div_pair()
    c = rng.randint(3, 9)
    e = rng.randint(3, 9)
    ans = d // dv + c * e
    return mk("input",
              f"{d} ÷ {dv} ＋ {c} × {e} ＝（ ）", ans,
              "先算乘除，再算加减。",
              "两个乘除先算出来，最后再相加。",
              f"先算 {d} ÷ {dv} ＝ {d // dv}，再算 {c} × {e} ＝ {c * e}，"
              f"最后 {d // dv} ＋ {c * e} ＝ {ans}",
              lv=3)


def g_mix_word():
    """混合运算的实际问题"""
    r = rng.randint(4, 9)
    t = rng.randint(8, 15)
    m = rng.randint(6, 24)
    ans = r * t + m
    return mk("input",
              f"果园里有 {r} 排苹果树，每排 {t} 棵，又新栽了 {m} 棵，"
              f"果园里一共有（ ）棵苹果树", ans,
              "先算原来有多少棵，再把新栽的加上。",
              "把「每排多少棵」和「有几排」配成一组先算。",
              f"先算 {r} × {t} ＝ {r * t}（棵），再算 {r * t} ＋ {m} ＝ {ans}（棵）",
              lv=3)


def g_order_seq():
    """正确的计算顺序（判断）"""
    d, dv = _div_pair()
    c = rng.randint(3, 9)
    e = rng.randint(3, 9)
    return mk_choice(
        f"算式 {d} ÷ {dv} ＋ {c} × {e} ＝（ ），正确的计算顺序是（ ）",
        f"先算 {d} ÷ {dv} 和 {c} × {e}，再把两个结果相加",
        [f"先算 {dv} ＋ {c}，再乘 {e}",
         f"先算 {d} ÷ {dv} ＋ {c}，最后再乘 {e}",
         f"先算 {c} × {e} ＋ {d}，再除以 {dv}"],
        "有乘除又有加减，先把乘除的部分做完。",
        "同一级的运算从左往右，加减留到最后。",
        f"先算 {d} ÷ {dv} ＝ {d // dv}，再算 {c} × {e} ＝ {c * e}，"
        f"最后 {d // dv} ＋ {c * e} ＝ {d // dv + c * e}",
        lv=3)


def g_order_wrong():
    """判断运算顺序用错会怎样"""
    a = rng.randint(3, 9)
    b = rng.randint(3, 9)
    c = rng.randint(3, 9)
    wrong = (a + b) * c
    right = a + b * c
    return mk_choice(
        f"小丽算 {a} ＋ {b} × {c}，先算加法，再算乘法，得到 {wrong}。她的算法（ ）",
        "不对，应该先算乘法再算加法",
        [f"对，先算加法再算乘法也没问题",
         f"对，两种算法算出的结果一样",
         f"不对，但结果正好等于 {right}"],
        "算式里有乘法和加法时，要先做乘法。",
        "想一想哪一个步骤应该排在最前面。",
        f"正确的算法是先算 {b} × {c} ＝ {b * c}，再算 {a} ＋ {b * c} ＝ {right}",
        lv=3)


def g_order_bracket():
    """有括号时先算哪一步"""
    a = rng.randint(3, 9)
    b = rng.randint(3, 9)
    c = rng.randint(3, 9)
    d = rng.randint(3, 9)
    return mk_choice(
        f"算式 （ {a} ＋ {b} ）× {c} － {d} ＝（ ），应该先算（ ）",
        f"先算 {a} ＋ {b}",
        [f"先算 {b} × {c}",
         f"先算 {c} － {d}",
         f"先算 {a} ＋ {b} 再乘 {c} 后减 {d}"],
        "有括号时，括号里的先算。",
        "括号改变的是原来运算的顺序。",
        f"先算括号里的 {a} ＋ {b} ＝ {a + b}，再算 {a + b} × {c} ＝ {(a + b) * c}，"
        f"最后减 {d}",
        lv=3)


def g_order_calc():
    """找出第一步后再算到底"""
    a = rng.randint(4, 12)
    b = rng.randint(3, 9)
    c = rng.randint(2, 9)
    d = rng.randint(3, 20)
    ans = (a + b) * c + d
    return mk("input",
              f"（ {a} ＋ {b} ）× {c} ＋ {d} ＝（ ）", ans,
              "括号里的先算，再算乘法，最后算加法。",
              "由里往外一层层地算。",
              f"先算 {a} ＋ {b} ＝ {a + b}，再算 {a + b} × {c} ＝ {(a + b) * c}，"
              f"最后 {(a + b) * c} ＋ {d} ＝ {ans}",
              lv=3)


def g_bracket_div():
    """含小括号的除法"""
    c = rng.randint(2, 9)
    per = rng.randint(3, 12)
    b = per * c
    a = c * rng.randint(1, 4)
    total = a + b
    return mk("input",
              f"（ {a} ＋ {b} ）÷ {c} ＝（ ）", total // c,
              "括号里的先算。",
              "先把括号里的和求出来，再除以括号后面的数。",
              f"先算 {a} ＋ {b} ＝ {total}，再算 {total} ÷ {c} ＝ {total // c}",
              lv=3)


def g_bracket_same():
    """两个算式的结果是否相同"""
    a = rng.randint(3, 9)
    b = rng.randint(3, 9)
    c = rng.randint(3, 9)
    return mk_choice(
        f"下面哪一组算式的结果相等（ ）",
        f"{a} × {b} ＋ {c} 与 （ {a} × {b} ）＋ {c}",
        [f"{a} × {b} ＋ {c} 与 {a} × （ {b} ＋ {c} ）",
         f"（ {a} ＋ {b} ）× {c} 与 {a} ＋ {b} × {c}",
         f"{a} × （ {b} ＋ {c} ）与 （ {a} × {b} ）＋ {c}"],
        "比较时先算每一个算式，再看结果。",
        "括号的位置不同，计算的先后就不同。",
        f"{a} × {b} ＋ {c} ＝ {a * b + c}，而 {a} × （ {b} ＋ {c} ）＝ {a * (b + c)}，"
        f"两者的结果并不相同",
        lv=3)


def g_bracket_change():
    """加上括号以后结果变大还是变小"""
    a = rng.randint(3, 9)
    b = rng.randint(3, 9)
    c = rng.randint(3, 9)
    base = a * b + c
    new = a * (b + c)
    return mk_choice(
        f"把 {a} × {b} ＋ {c} 写成 {a} × （ {b} ＋ {c} ），结果（ ）",
        "变大了",
        ["变小了", "没有变化"],
        "把一个数分别去乘，比只乘其中一个结果大。",
        "先算出两个结果，再比一比。",
        f"原来 {a} × {b} ＋ {c} ＝ {base}，加括号后 {a} × （ {b} ＋ {c} ）＝ {new}，"
        f"所以结果变大了",
        lv=3)


def g_bracket_word():
    """需要用到小括号的实际问题"""
    a = rng.randint(5, 9)
    b = rng.randint(3, 8)
    c = rng.randint(3, 8)
    ans = (b + c) * a
    return mk("input",
              f"每排坐 {a} 人，男生有 {b} 排、女生有 {c} 排，每排都坐满人，"
              f"一共坐（ ）人", ans,
              "先算一共有多少排，再算每排坐多少人。",
              "先把两种排数合起来，再去乘每排的人数。",
              f"先算 {b} ＋ {c} ＝ {b + c}（排），再算 {b + c} × {a} ＝ {ans}（人）",
              lv=3)


def g_mid_nested():
    """含中括号的连续运算"""
    c = rng.randint(2, 9)
    per = rng.randint(3, 9)
    a = rng.randint(2, 8)
    b = per * c
    d = rng.randint(2, 9)
    ans = (a + b - d) * c
    return mk("input",
              f"（（ {a} ＋ {b} ）－ {d} ）× {c} ＝（ ）", ans,
              "先算小括号，再算中括号。",
              "由里往外一层一层地算。",
              f"先算 {a} ＋ {b} ＝ {a + b}，再算 {a + b} － {d} ＝ {a + b - d}，"
              f"最后 {a + b - d} × {c} ＝ {(a + b - d) * c}",
              lv=3)


def g_mid_seq():
    """中括号里先算哪一步"""
    a = rng.randint(3, 9)
    b = rng.randint(3, 9)
    c = rng.randint(3, 9)
    d = rng.randint(3, 9)
    return mk_choice(
        f"算式 （（ {a} ＋ {b} ）× {c} ）－ {d} ＝（ ），应该先算（ ）",
        f"先算 {a} ＋ {b}",
        [f"先算 {b} × {c}",
         f"先算 {c} － {d}",
         f"先算 {a} ＋ {b} 再乘 {c} 后减 {d}"],
        "里面一层先算，外面一层后算。",
        "小括号的外面还有中括号时，先算小括号。",
        f"先算 {a} ＋ {b} ＝ {a + b}，再算 {a + b} × {c} ＝ {(a + b) * c}，"
        f"最后减 {d}",
        lv=3)


def g_mid_eq():
    """去掉最外层括号结果不变"""
    a = rng.randint(3, 9)
    b = rng.randint(3, 9)
    c = rng.randint(2, 8)
    d = rng.randint(3, 20)
    right = (a + b) * c - d
    others = [a + b * c - d, a * b + c - d, a + b * (c - d)]
    for o in others:
        if o == right:
            c += 1
            right = (a + b) * c - d
            break
    return mk_choice(
        f"算式 （（ {a} ＋ {b} ）× {c} ）－ {d} 的结果，与下面哪个算式的结果相同（ ）",
        f"（ {a} ＋ {b} ）× {c} － {d}",
        [f"{a} ＋ {b} × {c} － {d}",
         f"{a} × {b} ＋ {c} － {d}",
         f"{a} ＋ {b} × （ {c} － {d} ）"],
        "去掉最外面一层括号，结果不会改变。",
        "先算出括号里的结果，再看外面的运算。",
        f"（（ {a} ＋ {b} ）× {c} ）－ {d} ＝ {right}，"
        f"而 （ {a} ＋ {b} ）× {c} － {d} 也是 {right}",
        lv=3)


def g_mid_word():
    """实际问题时中括号怎么用"""
    a = rng.randint(4, 9)
    b = rng.randint(5, 12)
    c = rng.randint(2, 5)
    ans = (b + c) * a
    return mk("input",
              f"有 {a} 排座位，每排 {b} 个座位，另外又加了 {c} 排座位，"
              f"一共（ ）个座位", ans,
              "先把两种排数合起来，再乘每排的座位数。",
              "列综合算式时要把合起来的部分括起来。",
              f"综合算式是 （ {b} ＋ {c} ）× {a} ＝ {b + c} × {a} ＝ {ans}（个）",
              lv=3)


def g_composite_sub():
    """吃掉一部分后还剩多少：分步算式合成一道综合算式。
    （框架自带的 g_composite_expr 题干写「吃掉了」却用加法，这里另写一个减法版本。）
    """
    a = rng.randint(3, 12)          # 买了多少盒
    b = rng.randint(2, 9)           # 每盒多少块
    mid = a * b
    c = rng.randint(2, min(9, mid - 1))   # 吃掉多少块
    return mk("input",
              f"每盒有 {b} 块饼干，买了 {a} 盒，又吃掉了 {c} 块，"
              f"现在还剩（ ）块饼干", mid - c,
              "先算买来多少块，再减去吃掉的。",
              "用乘法和减法合成一道算式。",
              f"（{a}×{b}）－{c}＝{mid}－{c}＝{mid - c}（块）",
              lv=3)


def g_composite_choice():
    """把两步合成一道算式"""
    n = rng.randint(3, 9)
    per = rng.randint(4, 12)
    m = rng.randint(3, 8)
    total = n * per
    return mk_choice(
        f"先算 {total} ÷ {n} ＝ {per}，再算 {per} × {m} ＝ {per * m}。"
        f"列成一道综合算式是（ ）",
        f"（ {total} ÷ {n} ）× {m}",
        [f"{total} ÷ {n} × {m}",
         f"{total} ÷ （ {n} × {m} ）",
         f"{total} ÷ {n * m}"],
        "先求一份是多少，再求一共有多少份。",
        "两步计算合成一步时，要把第一步括起来。",
        f"第一步是 {total} ÷ {n} ＝ {per}，第二步是 {per} × {m} ＝ {per * m}，"
        f"所以综合算式是 （ {total} ÷ {n} ）× {m}",
        lv=3)


def g_composite_bracket():
    "综合算式中用到小括号"
    n = rng.randint(2, 6)
    k = rng.randint(3, 8)
    m = n * rng.randint(1, 4)
    total = k * m
    return mk("input",
              f"有 {k} 盒糖果，每盒 {m} 颗，全部分给 {n} 个小朋友，"
              f"每人（ ）颗", total // n,
              "先算一共有多少颗，再平均分。",
              "把除法写成综合算式时，要把前面的乘法括起来。",
              f"综合算式是 （ {k} × {m} ）÷ {n} ＝ {total} ÷ {n} ＝ {total // n}（颗）",
              lv=3)


def g_composite_check():
    "分步算式合成综合算式"
    a = rng.randint(3, 12)
    b = rng.randint(3, 9)
    c = rng.randint(2, 9)
    s = a + b
    return mk_choice(
        f"先算 {a} ＋ {b} ＝ {s}，再算 {s} × {c} ＝ {s * c}。"
        f"列成一道综合算式是（ ）",
        f"（ {a} ＋ {b} ）× {c}",
        [f"{a} ＋ {b} × {c}",
         f"{a} × {b} ＋ {c}",
         f"{a} ＋ （ {b} × {c} ）"],
        "第一步是加法，要保证它先算。",
        "两步合成一步时，用括号保住原来的顺序。",
        f"先算 {a} ＋ {b} ＝ {s}，再算 {s} × {c} ＝ {s * c}，"
        f"所以综合算式是 （ {a} ＋ {b} ）× {c}",
        lv=3)


def g_composite_two():
    "两步合成一道综合算式并算出结果"
    a = rng.randint(4, 12)
    b = rng.randint(3, 9)
    c = rng.randint(2, 9)
    d = rng.randint(2, 15)
    ans = (a + b) * c - d
    return mk("input",
              f"（ {a} ＋ {b} ）× {c} － {d} ＝（ ）", ans,
              "先算括号里的加法，再乘，最后减。",
              "由里往外，一步一步往下算。",
              f"先算 {a} ＋ {b} ＝ {a + b}，再算 {a + b} × {c} ＝ {(a + b) * c}，"
              f"最后 {(a + b) * c} － {d} ＝ {ans}",
              lv=3)


def g_two_step_price():
    "两步实际问题：总价与找回"
    p = rng.randint(8, 25)
    k = rng.randint(2, 6)
    m = p * k + rng.randint(5, 40)
    return mk("input",
              f"买 {k} 套校服，每套 {p} 元，付了 {m} 元，应找回（ ）元",
              m - p * k,
              "先算一共花了多少，再和付出的钱比。",
              "把「每套多少元」和「买了几套」配成一组先算。",
              f"先算 {k} × {p} ＝ {p * k}（元），再算 {m} － {p * k} ＝ {m - p * k}（元）",
              lv=3)


def g_uniform_two():
    "先求一份是多少，再求几份"
    n = rng.randint(3, 9)
    per = rng.randint(4, 12)
    v = n * per
    k = rng.randint(2, 6)
    return mk("input",
              f"每包 {n} 支糖要 {v} 元，{k} 包这样的糖一共有（ ）支",
              per * k,
              "先算一包有多少支，再算这些包一共有多少支。",
              "同样多的包，糖的支数就按包的倍数多。",
              f"一包有 {v} ÷ {n} ＝ {per}（支），{k} 包有 {per} × {k} ＝ {per * k}（支）",
              lv=3)


def g_two_step_choice():
    "选出正确的综合算式"
    p = rng.randint(6, 20)
    k = rng.randint(3, 7)
    m = p * k + rng.randint(5, 30)
    return mk_choice(
        f"买 {k} 本练习本，每本 {p} 元，付了 {m} 元。正确的综合算式是（ ）",
        f"{m} － {p} × {k}",
        [f"{m} ＋ {p} × {k}",
         f"{m} ÷ {p} × {k}",
         f"{m} － {p} ÷ {k}"],
        "先算买本子一共花了多少，再算找回多少。",
        "两步计算合成一步时，先算的那一步要写在前面。",
        f"一共花了 {p} × {k} ＝ {p * k}（元），找回 {m} － {p * k} ＝ {m - p * k}（元），"
        f"所以综合算式是 {m} － {p} × {k}",
        lv=3)


def g_two_step_cond():
    "从问题出发找条件"
    p = rng.randint(6, 18)
    k = rng.randint(3, 8)
    return mk_choice(
        f"要解决「每本 {p} 元，买 {k} 本一共要多少元」这个问题，需要用到的条件是（ ）",
        "每本的单价和买的本数",
        ["每本的单价和一共要花的钱",
         "买的本数和一共要花的钱",
         "每本的单价和一共要花的零钱"],
        "先问自己：要求的是什么，需要哪两个条件。",
        "单价乘数量就是总价。",
        f"总价＝单价×数量＝{p}×{k}，所以要用「每本 {p} 元」和「买 {k} 本」这两个条件",
        lv=3)


def g_trip_time():
    "旅游路上共用多少时间"
    m1 = rng.randint(10, 50)
    h2 = rng.randint(1, 4)
    m2 = rng.randint(5, 55)
    ans = m1 + h2 * 60 + m2
    return mk("input",
              f"从家到车站坐车 {m1} 分钟，坐火车 {h2} 小时 {m2} 分，"
              f"路上共用（ ）分钟", ans,
              "小时要换成分钟再相加。",
              "把每段路所用的时间都化成分钟再加起来。",
              f"火车用了 {h2} 小时 {m2} 分 ＝ {h2 * 60} ＋ {m2} ＝ {h2 * 60 + m2}（分钟），"
              f"再加上坐车的 {m1} 分钟，一共 {m1} ＋ {h2 * 60 + m2} ＝ {ans}（分钟）",
              lv=3)


def g_trip_arrive():
    "出发时间加上路上时间"
    h = rng.randint(7, 10)
    m = rng.choice([0, 10, 20, 30, 40, 50])
    t = rng.randint(90, 260)
    arr = h * 60 + m + t
    correct = _hm(arr)
    return mk_choice(
        f"早上 {h} 时 {m} 分出发，路上用了 {t} 分钟，大约（ ）到达目的地",
        correct,
        [_hm(arr + 15), _hm(arr + 45), _hm(arr - 30)],
        "用出发时间加上路上用的时间。",
        "把出发时间化成分钟，再加上路上的时间。",
        f"出发时间是 {h} 时 {m} 分 ＝ {h * 60 + m} 分，加上路上的 {t} 分，"
        f"共 {h * 60 + m + t} 分 ＝ {correct}",
        lv=3)


def g_trip_schedule():
    "一天活动的总时间"
    a = rng.randint(40, 90)
    b = rng.randint(30, 60)
    c = rng.randint(40, 90)
    ans = a + b + c
    return mk("input",
              f"上午参观博物馆 {a} 分钟，中午吃饭 {b} 分钟，下午参观科技馆 {c} 分钟，"
              f"一共安排了（ ）分钟", ans,
              "把每一段时间都加起来。",
              "一段时间接一段时间，中间不要漏掉。",
              f"{a} ＋ {b} ＋ {c} ＝ {ans}（分钟）",
              lv=3)


def g_trip_element():
    "旅游计划里有哪些要素"
    return mk_choice(
        "下面哪一项属于旅游计划中的「费用」要素（ ）",
        "住宿费、门票费和交通费",
        ["当天的气温和天气情况",
         "旅途中遇到的趣事",
         "随行人员的兴趣爱好"],
        "先想清楚计划里要写清楚的是哪些内容。",
        "费用就是这次出去要花的钱。",
        "旅游计划一般要写清地点、时间、路线交通和费用，费用包括住宿费、门票费和交通费",
        lv=3)


def g_trip_route():
    "两条路线比时间"
    t1 = rng.randint(40, 90)
    t2 = t1 + rng.randint(10, 60)
    return mk_choice(
        f"去公园有两条路线：第一条路上要用 {t1} 分钟，第二条路上要用 {t2} 分钟，"
        f"应该选（ ）",
        "第一条路线",
        ["第二条路线", "两条路线一样快", "要看票价才能决定"],
        "用时少的那条路线更快。",
        "路上花的时间越少越省时。",
        f"第一条路线用 {t1} 分钟，第二条路线用 {t2} 分钟，"
        f"{t1} 比 {t2} 少，所以第一条路线更快",
        lv=3)


def g_cost_total():
    "交通费、住宿费、门票费分项相加"
    a = rng.randint(60, 180)
    b = rng.randint(120, 320)
    c = rng.randint(20, 90)
    ans = a + b + c
    return mk("input",
              f"这次旅游的交通费 {a} 元、住宿费 {b} 元、门票费 {c} 元，"
              f"一共需要（ ）元", ans,
              "把交通、住宿、门票各项费用加起来。",
              "先分别算出每一项，再把三项相加。",
              f"{a} ＋ {b} ＋ {c} ＝ {ans}（元）",
              lv=3)


def g_cost_enough():
    "带的钱够不够"
    a = rng.randint(20, 90)
    b = rng.randint(20, 90)
    m = a + b + rng.randint(5, 80)
    return mk_choice(
        f"小丽带 {m} 元去春游，买票要 {a} 元，午餐要 {b} 元，这些钱（ ）",
        "够用",
        ["不够用", "不能确定"],
        "把要花的钱加起来，再和带的钱比一比。",
        "先算一共要花多少，再看带的钱多不多。",
        f"一共要 {a} ＋ {b} ＝ {a + b}（元），带的钱是 {m} 元，"
        f"{m} 比 {a + b} 多，所以这些钱够用",
        lv=3)


def g_cost_estimate():
    "把费用估算成整十数"
    p = rng.choice([96, 97, 98, 103, 106, 108])
    n = rng.randint(2, 5)
    ans = _round10(p) * n
    return mk("input",
              f"一张车票 {p} 元，买 {n} 张，估算大约要（ ）元", ans,
              "把单价比成最接近的整十数，再乘张数。",
              "先估一张大约多少，再估一共有多少。",
              f"一张车票约是 {_round10(p)} 元，{n} 张约是 {_round10(p)} × {n} ＝ {ans}（元）",
              lv=3)


def g_cost_plan():
    "列费用计划表的好处"
    return mk_choice(
        "列费用计划表的主要好处是（ ）",
        "把各项费用分别算清楚，再看出总花费是否合适",
        ["可以不用算出一共要花多少钱",
         "可以只算其中最贵的一项",
         "可以把所有费用合成一个数字，不必分类"],
        "计划表把费用分成一项一项，才好核对。",
        "先分项，再合计，才能看出合不合适。",
        "费用计划表要分别列出交通费、住宿费、门票费，再把它们加起来，"
        "这样才能看出总花费是否符合预算",
        lv=3)


def g_cost_compare():
    """两种出游方案比总价"""
    p1 = rng.randint(40, 90)
    n1 = rng.randint(2, 4)
    t1 = p1 * n1
    p2 = rng.randint(50, 120)
    n2 = rng.randint(1, 3)
    t2 = p2 * n2
    while t2 == t1:
        n2 = rng.randint(1, 3)
        t2 = p2 * n2
    correct = "甲方案更省钱" if t1 < t2 else "乙方案更省钱"
    other = "乙方案更省钱" if t1 < t2 else "甲方案更省钱"
    return mk_choice(
        f"甲方案：往返车票每张 {p1} 元，买 {n1} 张；"
        f"乙方案：往返车票每张 {p2} 元，买 {n2} 张。"
        f"哪个方案更省钱（ ）",
        correct,
        [other, "两个方案一样贵"],
        "分别算出两个方案的总花费再比较。",
        "票的单价乘张数就是总花费。",
        f"甲方案 {p1} × {n1} ＝ {t1}（元），乙方案 {p2} × {n2} ＝ {t2}（元），"
        f"{min(t1, t2)} 比 {max(t1, t2)} 少，所以{correct}",
        lv=3)


# ==================================================================== 各关出题
def gen_a4_1():
    """混合运算的顺序：先算乘除后算加减，同级从左往右"""
    out = []

    # ---- lv=1：乘除与加减的两步混合
    for _ in range(2):
        t1, v1 = _mul_div_pair()
        c = rng.randint(2, 9)
        out.append(mk("input", f"{t1} ＋ {c} ＝（ ）", v1 + c,
                      "先算乘除，再算加减。",
                      "有乘除又有加减时，乘除那一步先算。",
                      f"先算 {t1} ＝ {v1}，再算 {v1} ＋ {c} ＝ {v1 + c}",
                      lv=1))

    # ---- lv=1：加减写在前面，仍然先算乘除
    for _ in range(2):
        a = rng.randint(20, 60)
        t1, v1 = _mul_div_pair()
        out.append(mk("input", f"{a} ＋ {t1} ＝（ ）", a + v1,
                      "先算乘除，再算加减。",
                      "加减写在前面，也不能先算加减。",
                      f"先算 {t1} ＝ {v1}，再算 {a} ＋ {v1} ＝ {a + v1}",
                      lv=1))

    # ---- lv=2：两个乘除步，再加加减
    for _ in range(2):
        t1, v1 = _mul_div_pair()
        t2, v2 = _mul_div_pair()
        out.append(mk("input", f"{t1} ＋ {t2} ＝（ ）", v1 + v2,
                      "两个乘除都先算，最后再相加。",
                      "同级运算从左往右，加减留到最后。",
                      f"先算 {t1} ＝ {v1}，再算 {t2} ＝ {v2}，"
                      f"最后 {v1} ＋ {v2} ＝ {v1 + v2}",
                      lv=2))

    # ---- lv=2：三个运算步骤
    for _ in range(2):
        t1, v1 = _mul_div_pair()
        t2, v2 = _mul_div_pair()
        c = rng.randint(2, 9)
        out.append(mk("input", f"{t1} ＋ {t2} － {c} ＝（ ）", v1 + v2 - c,
                      "先算乘除，再算加减。",
                      "两个乘除先算完，再从左往右算加减。",
                      f"先算 {t1} ＝ {v1}，再算 {t2} ＝ {v2}，"
                      f"然后 {v1} ＋ {v2} ＝ {v1 + v2}，"
                      f"最后 {v1 + v2} － {c} ＝ {v1 + v2 - c}",
                      lv=2))

    # ---- lv=3：拔高
    out.append(g_mixed_order())
    out.append(g_mix_left())
    out.append(g_mix_left2())
    out.append(g_mix_div_add())
    out.append(g_mix_word())
    return out


def gen_a4_2():
    """运算顺序的判断：先找出该先算的那一步，再看括号有没有改变顺序"""
    out = []

    # ---- lv=1：没有括号，先找乘除那一步
    for _ in range(2):
        a = rng.randint(3, 9)
        b = rng.randint(3, 9)
        c = rng.randint(2, 9)
        out.append(mk_choice(
            f"算式 {a} × {b} ＋ {c} ＝（ ），应该先算（ ）",
            f"先算 {a} × {b}",
            [f"先算 {b} ＋ {c}",
             f"从左往右算 {a} × {b} ＋ {c}",
             f"先算 {c} ＋ {a}"],
            "先找出算式里应该最先做的那一步。",
            "有乘除又有加减时，乘除那一步先算。",
            f"乘除先算，所以先算 {a} × {b} ＝ {a * b}",
            lv=1))

    # ---- lv=1：同级运算从左往右
    for _ in range(2):
        d, dv = _div_pair()
        c = rng.randint(2, 9)
        out.append(mk_choice(
            f"算式 {d} ÷ {dv} × {c} ＝（ ），应该先算（ ）",
            f"先算 {d} ÷ {dv}",
            [f"先算 {dv} × {c}",
             f"从左往右算 {d} ÷ {dv} × {c}",
             f"先算 {c} × {d}"],
            "同一级的运算，要从左往右依次算。",
            "从最左边的那一步算起。",
            f"同级运算从左往右，所以先算 {d} ÷ {dv} ＝ {d // dv}",
            lv=1))

    # ---- lv=2：有括号，括号里的先算
    for _ in range(2):
        a = rng.randint(3, 9)
        b = rng.randint(3, 9)
        c = rng.randint(3, 9)
        out.append(mk_choice(
            f"算式 （ {a} ＋ {b} ）× {c} ＝（ ），应该先算（ ）",
            f"先算 {a} ＋ {b}",
            [f"先算 {b} × {c}",
             f"从左往右算 （ {a} ＋ {b} ）× {c}",
             f"先算 {c} － {a}"],
            "有括号时，括号里的先算。",
            "括号改变的是原来运算的先后顺序。",
            f"括号里的加法先算，即 {a} ＋ {b} ＝ {a + b}",
            lv=2))

    # ---- lv=2：找出先算的一步，再算出结果
    for _ in range(2):
        a = rng.randint(4, 12)
        b = rng.randint(3, 9)
        c = rng.randint(3, 9)
        d = rng.randint(3, 9)
        out.append(mk("input",
                      f"{a} ＋ {b} × {c} － {d} ＝（ ）", a + b * c - d,
                      "先算乘除，再算加减。",
                      "同级运算从左往右，加减最后算。",
                      f"先算 {b} × {c} ＝ {b * c}，再算 {a} ＋ {b * c} ＝ {a + b * c}，"
                      f"最后 {a + b * c} － {d} ＝ {a + b * c - d}",
                      lv=2))

    # ---- lv=3：拔高
    out.append(g_order_seq())
    out.append(g_order_wrong())
    out.append(g_order_bracket())
    out.append(g_order_calc())
    out.append(g_mixed_order())
    return out


def gen_a4_3():
    """含小括号的运算：括号里的先算，括号能改变原来的顺序"""
    out = []

    # ---- lv=1：先加后乘
    for _ in range(2):
        a = rng.randint(3, 12)
        b = rng.randint(3, 9)
        c = rng.randint(2, 9)
        out.append(mk("input",
                      f"（ {a} ＋ {b} ）× {c} ＝（ ）", (a + b) * c,
                      "括号里的先算。",
                      "先算出括号里的和，再去乘后面的数。",
                      f"先算 {a} ＋ {b} ＝ {a + b}，再算 {a + b} × {c} ＝ {(a + b) * c}",
                      lv=1))

    # ---- lv=1：先加后乘，括号在后面
    for _ in range(2):
        a = rng.randint(2, 9)
        b = rng.randint(3, 12)
        c = rng.randint(3, 9)
        out.append(mk("input",
                      f"{a} × （ {b} ＋ {c} ）＝（ ）", a * (b + c),
                      "括号里的先算。",
                      "先算出括号里的和，再乘前面的数。",
                      f"先算 {b} ＋ {c} ＝ {b + c}，再算 {a} × {b + c} ＝ {a * (b + c)}",
                      lv=1))

    # ---- lv=2：先加后除
    for _ in range(2):
        c = rng.randint(2, 9)
        per = rng.randint(3, 12)
        b = per * c
        a = c * rng.randint(1, 4)
        out.append(mk("input",
                      f"（ {a} ＋ {b} ）÷ {c} ＝（ ）", (a + b) // c,
                      "括号里的先算。",
                      "先把括号里的和求出来，再除以括号后面的数。",
                      f"先算 {a} ＋ {b} ＝ {a + b}，再算 {a + b} ÷ {c} ＝ {(a + b) // c}",
                      lv=2))

    # ---- lv=2：小括号与加减混合
    for _ in range(2):
        a = rng.randint(6, 15)
        b = rng.randint(2, 5)
        c = rng.randint(2, 9)
        d = rng.randint(3, 20)
        out.append(mk("input",
                      f"（ {a} － {b} ）× {c} ＋ {d} ＝（ ）", (a - b) * c + d,
                      "括号里的先算，再算乘法，最后算加法。",
                      "由里往外，一步一步算下去。",
                      f"先算 {a} － {b} ＝ {a - b}，再算 {a - b} × {c} ＝ {(a - b) * c}，"
                      f"最后 {(a - b) * c} ＋ {d} ＝ {(a - b) * c + d}",
                      lv=2))

    # ---- lv=3：拔高
    out.append(g_bracket_small())
    out.append(g_bracket_div())
    out.append(g_bracket_same())
    out.append(g_bracket_change())
    out.append(g_bracket_word())
    return out


def gen_a4_4():
    """含中括号的运算：先小括号再中括号，由里往外一层层算"""
    out = []

    # ---- lv=1：小括号在中括号里面
    for _ in range(2):
        a = rng.randint(3, 9)
        b = rng.randint(3, 9)
        c = rng.randint(2, 9)
        d = rng.randint(2, 9)
        out.append(mk("input",
                      f"（（ {a} ＋ {b} ）× {c} ）－ {d} ＝（ ）", (a + b) * c - d,
                      "先算小括号，再算中括号。",
                      "由里往外一层层地算。",
                      f"先算 {a} ＋ {b} ＝ {a + b}，再算 {a + b} × {c} ＝ {(a + b) * c}，"
                      f"最后 {(a + b) * c} － {d} ＝ {(a + b) * c - d}",
                      lv=1))

    # ---- lv=1：先乘后加，再减去一个数
    for _ in range(2):
        a = rng.randint(3, 9)
        b = rng.randint(3, 9)
        c = rng.randint(2, 6)
        d = rng.randint(2, 9)
        out.append(mk("input",
                      f"（（ {a} × {b} ）＋ {c} ）－ {d} ＝（ ）", (a * b + c) - d,
                      "先算小括号，再算中括号。",
                      "由里往外一层层地算。",
                      f"先算 {a} × {b} ＝ {a * b}，再算 {a * b} ＋ {c} ＝ {a * b + c}，"
                      f"最后 {a * b + c} － {d} ＝ {(a * b + c) - d}",
                      lv=1))

    # ---- lv=2：先加后乘再除
    for _ in range(2):
        d = rng.randint(2, 9)
        c = d * rng.randint(2, 3)
        per = rng.randint(3, 9)
        a = rng.randint(2, 8)
        b = per * c
        out.append(mk("input",
                      f"（（ {a} ＋ {b} ）× {c} ）÷ {d} ＝（ ）", (a + b) * c // d,
                      "先算小括号，再算中括号。",
                      "由里往外一层层地算。",
                      f"先算 {a} ＋ {b} ＝ {a + b}，再算 {a + b} × {c} ＝ {(a + b) * c}，"
                      f"最后 {(a + b) * c} ÷ {d} ＝ {(a + b) * c // d}",
                      lv=2))

    # ---- lv=2：括号里是减法，外面还有乘法
    for _ in range(2):
        a = rng.randint(3, 9)
        b = rng.randint(3, 9)
        c = rng.randint(3, 9)
        d = rng.randint(2, 9)
        out.append(mk("input",
                      f"{a} × （（ {b} － {c} ）＋ {d} ）＝（ ）", a * (b - c + d),
                      "括号里的先算，再算外面的乘法。",
                      "由里往外一层层地算。",
                      f"先算 {b} － {c} ＝ {b - c}，再算 {b - c} ＋ {d} ＝ {b - c + d}，"
                      f"最后 {a} × {b - c + d} ＝ {a * (b - c + d)}",
                      lv=2))

    # ---- lv=3：拔高
    out.append(g_bracket_mid())
    out.append(g_mid_nested())
    out.append(g_mid_seq())
    out.append(g_mid_eq())
    out.append(g_mid_word())
    return out




def gen_a4_5():
    """列综合算式解答：把分步算式合成一道，必要时加括号保住顺序"""
    out = []

    # ---- lv=1：两步实际问题，合成一道算式
    for _ in range(2):
        a = rng.randint(3, 9)
        b = rng.randint(4, 12)
        c = rng.randint(2, 12)
        out.append(mk("input",
                      f"买 {a} 盒彩笔，每盒 {b} 支，售货员又送来 {c} 支，"
                      f"一共拿到（ ）支", a * b + c,
                      "先算买来多少支，再把送来的加上。",
                      "把「每盒多少支」和「买了几盒」配成一组先算。",
                      f"综合算式是 {a} × {b} ＋ {c} ＝ {a * b} ＋ {c} ＝ {a * b + c}（支）",
                      lv=1))

    # ---- lv=1：把分步算式合成一道
    for _ in range(2):
        if rng.random() < 0.5:
            x, y = _div_pair()
            z = rng.randint(2, 9)
            mid, res = x // y, x // y + z
            correct = f"{x} ÷ {y} ＋ {z}"
            d1 = f"（ {x} ＋ {y} ）÷ {z}"
            d2 = f"{x} ÷ （ {y} ＋ {z} ）"
        else:
            x = rng.randint(3, 12)
            y = rng.randint(3, 9)
            z = rng.randint(2, 15)
            mid, res = x * y, x * y - z
            correct = f"{x} × {y} － {z}"
            d1 = f"（ {x} － {y} ）× {z}"
            d2 = f"{x} × （ {y} － {z} ）"
        out.append(mk_choice(
            f"先算 {x} {'÷' if '÷' in correct else '×'} {y} ＝ {mid}，"
            f"再算 {mid} {'＋' if '＋' in correct else '－'} {z} ＝ {res}。"
            f"列成一道综合算式是（ ）",
            correct, [d1, d2],
            "把两步计算合成一步，要保住原来的先后顺序。",
            "第一步的结果，要留给第二步去算。",
            f"综合算式是 {correct} ＝ {res}",
            lv=1))

    # ---- lv=2：需要加括号的两步实际问题
    for _ in range(2):
        m = rng.randint(2, 6)
        per = m * rng.randint(1, 4)
        k = rng.randint(3, 8)
        out.append(mk("input",
                      f"每盒有 {per} 支笔，买 {k} 盒后平均分给 {m} 个同学，"
                      f"每人（ ）支", per * k // m,
                      "先算一共有多少支，再平均分。",
                      "列综合算式时，要把前面的乘法括起来。",
                      f"综合算式是 （ {per} × {k} ）÷ {m} ＝ {per * k} ÷ {m} ＝ {per * k // m}（支）",
                      lv=2))

    # ---- lv=2：先求总数，再平均分
    for _ in range(2):
        m = rng.randint(2, 6)
        per = rng.randint(3, 12)
        n = per * m
        k = m * rng.randint(1, per - 1)
        out.append(mk("input",
                      f"食堂运来 {n} 个包子，吃了 {k} 个，剩下的平均分给 {m} 个人，"
                      f"每人（ ）个", (n - k) // m,
                      "先算剩下多少个，再平均分。",
                      "减法在前、 除法在后，中间要用括号括起来。",
                      f"综合算式是 （ {n} － {k} ）÷ {m} ＝ {n - k} ÷ {m} ＝ {(n - k) // m}（个）",
                      lv=2))

    # ---- lv=3：拔高
    out.append(g_composite_sub())
    out.append(g_composite_choice())
    out.append(g_composite_bracket())
    out.append(g_composite_check())
    out.append(g_composite_two())
    return out


def gen_a4_6():
    """两步实际问题的分析：从问题出发找条件，再列综合算式"""
    out = []

    # ---- lv=1：先求中间量，再求所求量
    for _ in range(2):
        n = rng.randint(6, 15)
        k = rng.randint(3, 9)
        c = rng.randint(2, 15)
        out.append(mk("input",
                      f"每箱有 {n} 瓶牛奶，买了 {k} 箱，喝掉 {c} 瓶，"
                      f"还剩（ ）瓶", n * k - c,
                      "先算买来多少瓶，再减去喝掉的。",
                      "把「每箱多少瓶」和「买了几箱」配成一组先算。",
                      f"先算 {k} × {n} ＝ {n * k}（瓶），再算 {n * k} － {c} ＝ {n * k - c}（瓶）",
                      lv=1))

    # ---- lv=1：先乘后加、先乘后减
    for _ in range(2):
        n = rng.randint(5, 12)
        k = rng.randint(3, 9)
        c = rng.randint(4, 25)
        out.append(mk("input",
                      f"每排坐 {n} 人，坐了 {k} 排，还站着 {c} 人，"
                      f"一共（ ）人", n * k + c,
                      "先算坐了多少人，再把站着的人加上。",
                      "把「每排坐几人」和「坐了几排」配成一组先算。",
                      f"先算 {k} × {n} ＝ {n * k}（人），再算 {n * k} ＋ {c} ＝ {n * k + c}（人）",
                      lv=1))

    # ---- lv=2：找出中间量再求答问
    for _ in range(2):
        p = rng.randint(8, 25)
        k = rng.randint(2, 6)
        m = p * k + rng.randint(5, 40)
        out.append(mk("input",
                      f"买 {k} 套校服，每套 {p} 元，付了 {m} 元，"
                      f"应找回（ ）元", m - p * k,
                      "先算一共花了多少元，再和付出的钱比。",
                      "把「每套多少元」和「买了几套」配成一组先算。",
                      f"先算 {k} × {p} ＝ {p * k}（元），再算 {m} － {p * k} ＝ {m - p * k}（元）",
                      lv=2))

    # ---- lv=2：从问题出发想条件
    for i in range(2):
        p = rng.randint(6, 20)
        k = rng.randint(3, 8)
        if i == 0:
            q = f"要解决「每本 {p} 元，买 {k} 本一共要多少元」这个问题，需要用到的条件是（ ）"
        else:
            q = f"已知每本 {p} 元，要买 {k} 本，一共要多少元，需要用到的条件是（ ）"
        out.append(mk_choice(
            q,
            "每本的单价和买的本数",
            ["每本的单价和一共要花的钱",
             "买的本数和一共要花的钱",
             "每本的单价和一共要花的零钱"],
            "先问自己：要求的是什么，需要哪两个条件。",
            "单价乘数量就是总价。",
            f"总价＝单价×数量＝{p}×{k}，所以要用「每本 {p} 元」和「买 {k} 本」这两个条件",
            lv=2))

    # ---- lv=3：拔高
    out.append(g_two_step())
    out.append(g_two_step_price())
    out.append(g_uniform_two())
    out.append(g_two_step_choice())
    out.append(g_two_step_cond())
    return out


def gen_a4_7():
    """旅游计划的要素：定地点时间、路线交通、费用"""
    out = []

    # ---- lv=1：旅游计划里先要想清楚的事
    for i in range(2):
        if i == 0:
            q = "制订旅游计划，首先要确定的是（ ）"
            correct = "旅游的地点和时间"
            wrong = ["带多少件衣服", "晚上几点睡觉"]
            sol = "旅游计划要先写清旅游的地点和时间，再写路线交通和费用"
        else:
            q = "小丽一家打算周末出去玩，下面哪一项必须写进旅游计划（ ）"
            correct = "去哪里、怎么去、大约花多少钱"
            wrong = ["穿什么颜色的衣服", "路上想唱哪首歌"]
            sol = "旅游计划要写清地点、路线交通和费用，才算是一份完整的计划"
        out.append(mk_choice(
            q, correct, wrong,
            "先想清楚去哪里、什么时候去。",
            "计划的开头一般写地点和时间。",
            sol,
            lv=1))

    # ---- lv=1：交通费用和路上时间
    for i in range(2):
        p = rng.randint(15, 60)
        n = rng.randint(3, 6)
        if i == 0:
            q = f"往返车票每张 {p} 元，小明一家 {n} 人，交通费一共（ ）元"
        else:
            q = (f"去南京的火车票每张 {p} 元，小明和爸爸、妈妈一共 {n} 人，"
                 f"车票一共要（ ）元")
        out.append(mk("input",
                      q, p * n,
                      "用每张票的价钱乘人数。",
                      "总花费等于单价乘数量。",
                      f"{p} × {n} ＝ {p * n}（元）",
                      lv=1))

    # ---- lv=2：交通费与住宿费分项相加
    for _ in range(2):
        p = rng.randint(40, 90)
        n = rng.randint(3, 5)
        s = rng.randint(120, 320)
        out.append(mk("input",
                      f"去南京的往返车票每人 {p} 元，一家 {n} 人；住宿一晚 {s} 元。"
                      f"交通费和住宿费一共（ ）元", p * n + s,
                      "先分别算出交通费和住宿费，再相加。",
                      "费用要一项一项分开算。",
                      f"交通费 {p} × {n} ＝ {p * n}（元），住宿费 {s} 元，"
                      f"一共 {p * n} ＋ {s} ＝ {p * n + s}（元）",
                      lv=2))

    # ---- lv=2：路上用时与到达时间
    for _ in range(2):
        h = rng.randint(7, 10)
        m = rng.choice([0, 10, 20, 30, 40])
        t = rng.randint(90, 250)
        arr = h * 60 + m + t
        out.append(mk_choice(
            f"早上 {h} 时 {m} 分出发，坐车 {t} 分钟，大约（ ）到达目的地",
            _hm(arr),
            [_hm(arr + 15), _hm(arr + 45), _hm(arr - 30)],
            "用出发时间加上路上用的时间。",
            "把出发时间化成分钟，再加上路上的时间。",
            f"出发时间是 {h} 时 {m} 分 ＝ {h * 60 + m} 分，加上路上的 {t} 分，"
            f"共 {h * 60 + m + t} 分 ＝ {_hm(arr)}",
            lv=2))

    # ---- lv=3：拔高
    out.append(g_trip_time())
    out.append(g_trip_arrive())
    out.append(g_trip_schedule())
    out.append(g_trip_element())
    out.append(g_trip_route())
    return out


def gen_a4_8():
    """费用估算与计划表：交通住宿门票分项估，加起来看是否合适"""
    out = []

    # ---- lv=1：交通费、住宿费、门票费分项相加
    for i in range(2):
        a = rng.randint(60, 180)
        b = rng.randint(120, 320)
        c = rng.randint(20, 90)
        if i == 0:
            ans = a + b + c
            q = (f"这次出行的交通费是 {a} 元，住宿费是 {b} 元，门票费是 {c} 元，"
                 f"一共要（ ）元")
            sol = f"{a} ＋ {b} ＋ {c} ＝ {ans}（元）"
        else:
            n = rng.randint(3, 6)
            ans = a + b + c * n
            q = (f"小队出游：车费 {a} 元，住宿 {b} 元，门票每人 {c} 元共 {n} 人，"
                 f"一共（ ）元")
            sol = (f"门票 {c} × {n} ＝ {c * n}（元），车费 {a} 元，住宿 {b} 元，"
                   f"一共 {a} ＋ {b} ＋ {c * n} ＝ {ans}（元）")
        out.append(mk("input", q, ans,
                      "把交通、住宿、门票各项费用加起来。",
                      "先分别算出每一项，再把各项相加。",
                      sol,
                      lv=1))

    # ---- lv=1：带的钱够不够
    for _ in range(2):
        a = rng.randint(20, 90)
        b = rng.randint(20, 90)
        m = a + b + rng.randint(5, 80)
        out.append(mk_choice(
            f"小丽带 {m} 元去春游，买票要 {a} 元，午餐要 {b} 元，这些钱（ ）",
            "够用",
            ["不够用", "不能确定"],
            "把要花的钱加起来，再和带的钱比一比。",
            "先算一共要花多少，再看带的钱多不多。",
            f"一共要 {a} ＋ {b} ＝ {a + b}（元），带的钱是 {m} 元，"
            f"{m} 比 {a + b} 多，所以这些钱够用",
            lv=1))

    # ---- lv=2：把费用估算成整十数
    for _ in range(2):
        p = rng.choice([96, 97, 98, 103, 106, 108])
        n = rng.randint(2, 5)
        out.append(mk("input",
                      f"去南京的往返车票每张 {p} 元，买 {n} 张，"
                      f"估算大约要（ ）元", _round10(p) * n,
                      "把单价比成最接近的整十数，再乘张数。",
                      "先估一张大约多少，再估一共有多少。",
                      f"一张车票约是 {_round10(p)} 元，{n} 张约是 "
                      f"{_round10(p)} × {n} ＝ {_round10(p) * n}（元）",
                      lv=2))

    # ---- lv=2：预算与实际花费比一比
    for _ in range(2):
        a = rng.randint(60, 160)
        b = rng.randint(120, 320)
        c = rng.randint(30, 120)
        d = rng.randint(40, 120)
        m = a + b + c + d + rng.randint(20, 200)
        out.append(mk("input",
                      f"预算 {m} 元，实际交通 {a} 元、住宿 {b} 元、门票 {c} 元、"
                      f"餐费 {d} 元，实际比预算少（ ）元", m - (a + b + c + d),
                      "先算实际一共花了多少，再和预算比。",
                      "把四项费用加起来，再和预算相减。",
                      f"实际共 {a} ＋ {b} ＋ {c} ＋ {d} ＝ {a + b + c + d}（元），"
                      f"比预算少 {m} － {a + b + c + d} ＝ {m - (a + b + c + d)}（元）",
                      lv=2))

    # ---- lv=3：拔高
    out.append(g_cost_total())
    out.append(g_cost_enough())
    out.append(g_cost_estimate())
    out.append(g_cost_plan())
    out.append(g_cost_compare())
    return out


GENS = {
    "A4-1": gen_a4_1,
    "A4-2": gen_a4_2,
    "A4-3": gen_a4_3,
    "A4-4": gen_a4_4,
    "A4-5": gen_a4_5,
    "A4-6": gen_a4_6,
    "A4-7": gen_a4_7,
    "A4-8": gen_a4_8,
}


# ---------------------------------------------------------------- 补题
def fill_lv1():
    t1, v1 = _mul_div_pair()
    c = rng.randint(2, 9)
    return mk("input", f"{t1} ＋ {c} ＝（ ）", v1 + c,
              "先算乘除，再算加减。",
              "有乘除又有加减时，乘除那一步先算。",
              f"先算 {t1} ＝ {v1}，再算 {v1} ＋ {c} ＝ {v1 + c}",
              lv=1)


def fill_lv2():
    a = rng.randint(4, 12)
    b = rng.randint(3, 9)
    c = rng.randint(2, 9)
    d = rng.randint(3, 20)
    return mk("input", f"（ {a} ＋ {b} ）× {c} ＋ {d} ＝（ ）", (a + b) * c + d,
              "括号里的先算，再算乘法，最后算加法。",
              "由里往外，一步一步算下去。",
              f"先算 {a} ＋ {b} ＝ {a + b}，再算 {a + b} × {c} ＝ {(a + b) * c}，"
              f"最后 {(a + b) * c} ＋ {d} ＝ {(a + b) * c + d}",
              lv=2)


def fill_lv3():
    return g_mixed_order()


# ---------------------------------------------------------------- 独立复算
def _eval_detail(s):
    """独立按运算顺序求值，返回（结果, 每一步的中间值, 第一步的运算符）。
    只用算式本身重新计算，不引用出题时的变量；无法解析时返回 None。"""
    s = s.replace("（", "(").replace("）", ")")
    s = s.replace("＋", "+").replace("－", "-").replace("×", "*").replace("÷", "/")
    toks = re.findall(r"\d+|[()+\-*/]", s)
    if "".join(toks) != re.sub(r"\s+", "", s):
        return None
    pos = [0]
    steps = []
    ops = []

    def peek():
        return toks[pos[0]] if pos[0] < len(toks) else None

    def expr():
        v = term()
        while peek() in ("+", "-"):
            op = toks[pos[0]]
            pos[0] += 1
            r = term()
            v = v + r if op == "+" else v - r
            steps.append(v)
            ops.append(op)
        return v

    def term():
        v = factor()
        while peek() in ("*", "/"):
            op = toks[pos[0]]
            pos[0] += 1
            r = factor()
            if op == "*":
                v = v * r
            else:
                if r == 0:
                    raise ZeroDivisionError
                v = v / r
            steps.append(v)
            ops.append(op)
        return v

    def factor():
        if peek() == "(":
            pos[0] += 1
            v = expr()
            if peek() != ")":
                raise ValueError
            pos[0] += 1
            return v
        t = peek()
        if t is not None and t.isdigit():
            pos[0] += 1
            return int(t)
        raise ValueError

    try:
        val = expr()
    except Exception:
        return None
    if pos[0] != len(toks):
        return None
    if isinstance(val, float):
        if abs(val - round(val)) > 1e-9:
            return None
        val = round(val)
    steps = [round(x, 9) if isinstance(x, float) else x for x in steps]
    return val, steps, (ops[0] if ops else None)


def _eval_expr(s):
    """独立计算只含 ＋ － × ÷ 和括号的算式；无法解析时返回 None"""
    d = _eval_detail(s)
    return None if d is None else d[0]


def _word_rules():
    """文字应用题模板：只从题干重新解析数字并复算"""
    return [
        (re.compile(r"果园里有 (\d+) 排苹果树，每排 (\d+) 棵，又新栽了 (\d+) 棵"),
         lambda g: int(g[1]) * int(g[2]) + int(g[3])),
        (re.compile(r"每排坐 (\d+) 人，男生有 (\d+) 排、女生有 (\d+) 排"),
         lambda g: (int(g[2]) + int(g[3])) * int(g[1])),
        (re.compile(r"有 (\d+) 排座位，每排 (\d+) 个座位，另外又加了 (\d+) 排座位"),
         lambda g: (int(g[2]) + int(g[3])) * int(g[1])),
        (re.compile(r"每盒有 (\d+) 块饼干，买了 (\d+) 盒，又吃掉了 (\d+) 块"),
         lambda g: int(g[2]) * int(g[1]) - int(g[3])),
        (re.compile(r"每箱有 (\d+) 瓶牛奶，买了 (\d+) 箱，又买来 (\d+) 瓶"),
         lambda g: int(g[2]) * int(g[1]) + int(g[3])),
        (re.compile(r"买 (\d+) 盒彩笔，每盒 (\d+) 支，售货员又送来 (\d+) 支"),
         lambda g: int(g[1]) * int(g[2]) + int(g[3])),
        (re.compile(r"有 (\d+) 盒钉子，每盒 (\d+) 根，用去 (\d+) 根"),
         lambda g: int(g[1]) * int(g[2]) - int(g[3])),
        (re.compile(r"每盒有 (\d+) 支笔，买 (\d+) 盒后平均分给 (\d+) 个同学"),
         lambda g: int(g[1]) * int(g[2]) // int(g[3])),
        (re.compile(r"食堂运来 (\d+) 个包子，吃了 (\d+) 个，剩下的平均分给 (\d+) 个人"),
         lambda g: (int(g[1]) - int(g[2])) // int(g[3])),
        (re.compile(r"有 (\d+) 盒糖果，每盒 (\d+) 颗，全部分给 (\d+) 个小朋友"),
         lambda g: int(g[1]) * int(g[2]) // int(g[3])),
        (re.compile(r"每箱有 (\d+) 瓶牛奶，买了 (\d+) 箱，喝掉 (\d+) 瓶"),
         lambda g: int(g[1]) * int(g[2]) - int(g[3])),
        (re.compile(r"每袋装 (\d+) 个橘子，装了 (\d+) 袋，吃了 (\d+) 个"),
         lambda g: int(g[1]) * int(g[2]) - int(g[3])),
        (re.compile(r"每排坐 (\d+) 人，坐了 (\d+) 排，还站着 (\d+) 人"),
         lambda g: int(g[1]) * int(g[2]) + int(g[3])),
        (re.compile(r"有 (\d+) 个气球，每 (\d+) 个扎成一束，剩下 (\d+) 个"),
         lambda g: (int(g[1]) - int(g[3])) // int(g[2])),
        (re.compile(r"买 (\d+) 套校服，每套 (\d+) 元，付了 (\d+) 元"),
         lambda g: int(g[3]) - int(g[1]) * int(g[2])),
        (re.compile(r"一堆钢管 (\d+) 根，每 (\d+) 根捆一捆，多出 (\d+) 根"),
         lambda g: (int(g[1]) - int(g[3])) // int(g[2])),
        (re.compile(r"每包 (\d+) 支糖要 (\d+) 元，(\d+) 包这样的糖"),
         lambda g: int(g[2]) // int(g[1]) * int(g[3])),
        (re.compile(r"往返车票每张 (\d+) 元，小明一家 (\d+) 人"),
         lambda g: int(g[1]) * int(g[2])),
        (re.compile(r"火车票每张 (\d+) 元，小明和爸爸、妈妈一共 (\d+) 人"),
         lambda g: int(g[1]) * int(g[2])),
        (re.compile(r"从家到车站坐车 (\d+) 分钟，坐火车 (\d+) 小时，路上共"),
         lambda g: int(g[1]) + int(g[2]) * 60),
        (re.compile(r"从家到车站坐车 (\d+) 分钟，坐火车 (\d+) 小时 (\d+) 分，路上共用"),
         lambda g: int(g[1]) + int(g[2]) * 60 + int(g[3])),
        (re.compile(r"去南京的往返车票每人 (\d+) 元，一家 (\d+) 人；住宿一晚 (\d+) 元"),
         lambda g: int(g[1]) * int(g[2]) + int(g[3])),
        (re.compile(r"研学小队 (\d+) 人去博物馆，大巴每人每程 (\d+) 元，往返共 (\d+) 趟"),
         lambda g: int(g[1]) * int(g[2]) * int(g[3])),
        (re.compile(r"计划 (\d+) 时出发，先坐车 (\d+) 分钟，再坐火车 (\d+) 小时"),
         lambda g: int(g[2]) + int(g[3]) * 60),
        (re.compile(r"上午参观博物馆 (\d+) 分钟，中午吃饭 (\d+) 分钟，下午参观科技馆 (\d+) 分钟"),
         lambda g: int(g[1]) + int(g[2]) + int(g[3])),
        (re.compile(r"这次出行的交通费是 (\d+) 元，住宿费是 (\d+) 元，门票费是 (\d+) 元"),
         lambda g: int(g[1]) + int(g[2]) + int(g[3])),
        (re.compile(r"这次旅游的交通费 (\d+) 元、住宿费 (\d+) 元、门票费 (\d+) 元"),
         lambda g: int(g[1]) + int(g[2]) + int(g[3])),
        (re.compile(r"小队出游：车费 (\d+) 元，住宿 (\d+) 元，门票每人 (\d+) 元共 (\d+) 人"),
         lambda g: int(g[1]) + int(g[2]) + int(g[3]) * int(g[4])),
        (re.compile(r"去南京的往返车票每张 (\d+) 元，买 (\d+) 张，估算大约"),
         lambda g: _round10(int(g[1])) * int(g[2])),
        (re.compile(r"门票每人 (\d+) 元，(\d+) 人，估算大约"),
         lambda g: _round10(int(g[1])) * int(g[2])),
        (re.compile(r"一张车票 (\d+) 元，买 (\d+) 张，估算大约"),
         lambda g: _round10(int(g[1])) * int(g[2])),
        (re.compile(r"预算 (\d+) 元，实际交通 (\d+) 元、住宿 (\d+) 元、门票 (\d+) 元、餐费 (\d+) 元"),
         lambda g: int(g[1]) - (int(g[2]) + int(g[3]) + int(g[4]) + int(g[5]))),
    ]


def _verify_choice(it):
    """选择题：从题干重新解析，独立复算正确选项的意思"""
    q = it.get("q", "")
    opts = [str(o) for o in (it.get("opts") or [])]
    a = it.get("a")
    if not isinstance(a, int) or not (0 <= a < len(opts)):
        return None
    right = opts[a]

    # ① 分步算式合成综合算式：正确选项算出的结果应等于题中最后一步的结果
    m = re.search(r"先算 (\d+) [×÷＋－] (\d+) ＝ (\d+)，再算 .*? ＝ (\d+)。", q)
    if m:
        val = _eval_expr(right)
        return None if val is None else val == int(m.group(4))

    # ②「应该先算（ ）」：正确选项的那一步必须正是运算顺序里的第一步
    m = re.search(r"算式 (.+?) ＝（ ），应该先算（ ）", q)
    if m:
        d = _eval_detail(m.group(1))
        if d is None:
            return None
        mm = re.match(r"^先算 (.+)$", right)
        if not mm:
            return None
        val = _eval_expr(mm.group(1))
        if val is None:
            return None
        return bool(d[1]) and val == d[1][0]

    # ③「正确的计算顺序是（ ）」：选项给的两步相加应等于算式的结果
    m = re.search(r"算式 (.+?) ＝（ ），正确的计算顺序是（ ）", q)
    if m:
        d = _eval_detail(m.group(1))
        if d is None:
            return None
        mm = re.match(r"^先算 (.+?) 和 (.+?)，再把两个结果相加$", right)
        if not mm:
            return None
        v1 = _eval_expr(mm.group(1))
        v2 = _eval_expr(mm.group(2))
        if v1 is None or v2 is None:
            return None
        return v1 + v2 == d[0]

    # ④ 先加后乘的算法判断：正确顺序的第一步应是乘法，且算错的结果确实不同
    m = re.search(r"小丽算 (.+?)，先算加法，再算乘法，得到 (\d+)。", q)
    if m:
        d = _eval_detail(m.group(1))
        if d is None:
            return None
        if d[0] == int(m.group(2)):
            return False
        return d[2] == "*" and "先算乘法" in right

    # ⑤ 哪一组算式的结果相等：只有正确选项里的两个算式真的相等
    if q.startswith("下面哪一组算式的结果相等"):
        eq = []
        for o in opts:
            mm = re.match(r"^(.+?)\s*与\s*(.+)$", o)
            if not mm:
                return None
            v1 = _eval_expr(mm.group(1))
            v2 = _eval_expr(mm.group(2))
            if v1 is None or v2 is None:
                return None
            eq.append(v1 == v2)
        return eq[a] and sum(1 for i, x in enumerate(eq) if x and i != a) == 0

    # ⑥ 加括号以后结果变大、变小还是不变
    m = re.search(r"^把 (.+?) 写成 (.+?)，结果（ ）$", q)
    if m:
        v1 = _eval_expr(m.group(1))
        v2 = _eval_expr(m.group(2))
        if v1 is None or v2 is None:
            return None
        expect = "变大了" if v2 > v1 else ("变小了" if v2 < v1 else "没有变化")
        return right == expect

    # ⑦ 去掉最外层括号，结果不变
    m = re.search(r"^算式 (.+?) 的结果，与下面哪个算式的结果相同（ ）$", q)
    if m:
        v = _eval_expr(m.group(1))
        if v is None:
            return None
        same = []
        for o in opts:
            ov = _eval_expr(o)
            if ov is None:
                return None
            same.append(ov == v)
        return same[a] and sum(1 for i, x in enumerate(same) if x and i != a) == 0

    # ⑧ 买练习本的综合算式：结果应等于找回的钱
    m = re.search(r"买 (\d+) 本练习本，每本 (\d+) 元，付了 (\d+) 元。正确的综合算式是（ ）", q)
    if m:
        val = _eval_expr(right)
        if val is None:
            return None
        return val == int(m.group(3)) - int(m.group(1)) * int(m.group(2))

    # ⑨ 从问题出发找条件：要同时用到单价和数量
    if "需要用到的条件是（ ）" in q and "每本" in q and "一共要多少元" in q:
        return "单价" in right and "本数" in right and "一共要花的钱" not in right

    # ⑩ 旅游计划先要定地点和时间
    if "首先要确定的是（ ）" in q:
        return "地点" in right and "时间" in right
    if "必须写进旅游计划（ ）" in q:
        return "去哪里" in right and "多少钱" in right

    # ⑪ 到达时间 = 出发时间 + 路上时间
    m = re.search(r"早上 (\d+) 时 (\d+) 分出发，(?:路上用了|坐车) (\d+) 分钟，大约（ ）到达目的地", q)
    if m:
        return right == _hm(int(m.group(1)) * 60 + int(m.group(2)) + int(m.group(3)))

    # ⑫ 费用要素
    if "属于旅游计划中的「费用」要素" in q:
        return all(k in right for k in ("住宿费", "门票费", "交通费"))

    # ⑬ 两条路线比时间
    m = re.search(r"第一条路上要用 (\d+) 分钟，第二条路上要用 (\d+) 分钟", q)
    if m:
        t1, t2 = int(m.group(1)), int(m.group(2))
        return right == ("第一条路线" if t1 < t2 else "第二条路线")

    # ⑭ 带的钱够不够
    m = re.search(r"小丽带 (\d+) 元去春游，买票要 (\d+) 元，午餐要 (\d+) 元，这些钱（ ）", q)
    if m:
        money, ticket, food = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return right == ("够用" if money >= ticket + food else "不够用")

    # ⑮ 费用计划表的作用
    if q.startswith("列费用计划表的主要好处是（ ）"):
        return "分别算清楚" in right and "总花费" in right

    # ⑯ 两个出游方案比总价
    m = re.search(r"甲方案：往返车票每张 (\d+) 元，买 (\d+) 张；"
                  r"乙方案：往返车票每张 (\d+) 元，买 (\d+) 张", q)
    if m:
        t1 = int(m.group(1)) * int(m.group(2))
        t2 = int(m.group(3)) * int(m.group(4))
        return right == ("甲方案更省钱" if t1 < t2 else "乙方案更省钱")

    return None


def verify_item(it):
    """独立复算：只从题干重新解析，不复用出题时的变量。
    返回 True=一致 / False=不一致 / None=不覆盖该题型。"""
    q = it.get("q", "")
    a = it.get("a")
    if it.get("type") != "input":
        return _verify_choice(it)

    # 纯算式题：抠出算式按运算顺序重算
    m = re.match(r"^([0-9\s＋－×÷（）]+)＝（ ）$", q)
    if m:
        val = _eval_expr(m.group(1))
        if val is None:
            return None
        return val == a

    # 文字应用题：按模板重新解析数字并复算
    for pat, fn in _word_rules():
        mm = pat.search(q)
        if mm:
            try:
                val = fn(mm)
            except Exception:
                return None
            return val == a
    return None


if __name__ == "__main__":
    build("A4", 8, "四 混合运算与数量关系（二）", "P57–P66", "questions_unit04.json",
          GENS, seed=20260401, title="苏教版四年级数学 · 上册第 4 单元",
          fillers={1: [fill_lv1], 2: [fill_lv2], 3: [fill_lv3]},
          verifier=verify_item)
