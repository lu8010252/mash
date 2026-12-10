# -*- coding: utf-8 -*-
"""
下册第 5 单元《五 运算律》题库生成器
输入：知识点地图.md（B5-1 … B5-18）
输出：questions/questions_dn_unit05.json

结构：每关 13 题 ＝ 基础 4 题（lv=1）＋中等 4 题（lv=2）＋拔高 5 题（lv=3）。
纪律：
  * 答案一律由 Python 计算后写入 JSON，不手写答案、不写表达式。
  * 每题带 hint / hint2 / sol；提示语里不出现任何阿拉伯数字（防泄题）。
  * 选择题一律用 mk_choice，选项固定四个。
  * 独立复算 verify_item 只从题干重新解析，不复用出题变量。
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from _gen_common import build, mk, mk_choice, rng  # noqa: E402

CHAPTER = "五 运算律"
CHAPTER_PAGES = "P47–P66"
OUT_FILE = "questions_dn_unit05.json"


# ================================================================ 小工具
def _distractors(correct, cands, need=3):
    """挑出互不相同、又不等于正确答案的干扰项，不足时自动补足。"""
    out = []
    for c in cands:
        if c != correct and c not in out:
            out.append(c)
    extra = 1
    while len(out) < need:
        c = correct + extra
        if c != correct and c not in out:
            out.append(c)
        extra += 1
    return out[:need]


def _num_choice(q, correct, distractors, hint, hint2, sol, lv):
    """数值型选择题：选项统一写成字符串，固定四个选项。"""
    return mk_choice(q, str(correct), [str(d) for d in _distractors(correct, distractors)],
                     hint, hint2, sol, lv=lv)


def _text_choice(q, correct, distractors, hint, hint2, sol, lv):
    """文字型选择题：干扰项最多三个，选项固定四个。"""
    bad = []
    for d in distractors:
        if d != correct and d not in bad:
            bad.append(d)
    while len(bad) < 3:
        bad.append("以上说法都不对")
    return mk_choice(q, correct, bad[:3], hint, hint2, sol, lv=lv)


def _hundred_pair(lo=11, hi=89):
    """两个数相加正好得一百。"""
    a = rng.randint(lo, hi)
    return a, 100 - a


def _plain_third(a, b, lo=11, hi=89):
    """第三个数：与前面两个数都不能凑成整百数（保证「先算哪两个」唯一）。"""
    while True:
        c = rng.randint(lo, hi)
        if (a + c) % 100 != 0 and (b + c) % 100 != 0:
            return c


def _round_factor_pair():
    """两个数相乘正好得整百整千（乘法凑整用）。"""
    return rng.choice(_ROUND_PAIRS)


# ================================================================ 加法交换律
def f_add_exchange(lv=1):
    """交换律简算：两个加数交换后凑整"""
    a, b = _hundred_pair()
    c = _plain_third(a, b)
    ans = a + b + c
    return mk("input",
              f"用加法交换律简算：{a} ＋ {b} ＋ {c} ＝（ ）",
              ans,
              "交换两个加数的位置，和不会改变。",
              "先找出相加正好得整百数的两个加数。",
              f"交换两个加数的位置：{b} ＋ {a} ＋ {c}＝{a + b} ＋ {c}＝{ans}",
              lv=lv)


def f_add_exchange_swap(lv=1):
    """交换两个加数后求和"""
    a = rng.randint(23, 89)
    b = rng.randint(23, 89)
    return mk("input",
              f"在加法算式 {a} ＋ {b} 中，交换两个加数的位置后，"
              f"得到的算式是 {b} ＋ {a}，和是（ ）",
              a + b,
              "交换加数的位置，和不会改变。",
              "交换前后是同一个和，只是加数换了位置。",
              f"{b} ＋ {a}＝{a + b}，交换两个加数的位置，和不变",
              lv=lv)


def f_add_exchange_inv(lv=1):
    """交换律的逆用：和不变"""
    a = rng.randint(23, 89)
    b = rng.randint(23, 89)
    s = a + b
    return mk("input",
              f"已知 {a} ＋ {b} ＝ {s}，那么 {b} ＋ {a} ＝（ ）",
              s,
              "交换两个加数的位置，和不会改变。",
              "同一个和，只是两个加数换了位置。",
              f"{b} ＋ {a}＝{s}，用加法交换律，和不变",
              lv=lv)


def f_add_exchange_which(lv=1):
    """判断哪一式是加法交换律"""
    return _text_choice(
        "下面各式中，表示加法交换律的是（ ）",
        "a＋b＝b＋a",
        ["a×b＝b×a", "（a＋b）＋c＝a＋（b＋c）", "（a＋b）×c＝a×c＋b×c"],
        "想一想：两个数相加，交换加数的位置，和会不会变。",
        "抓住「两个数相加」和「交换位置」这两个关键。",
        "两个数相加，交换加数的位置，和不变，所以是加法交换律",
        lv=lv)


def f_add_exchange_name(lv=2):
    """加法交换律的名称"""
    return _text_choice(
        "a＋b＝b＋a 表示的运算律是（ ）",
        "加法交换律",
        ["加法结合律", "乘法交换律", "乘法分配律"],
        "两个数相加，交换位置和不变，说的是哪一条运算律。",
        "注意区分加法与乘法的交换律。",
        "交换两个加数的位置，和不变，这是加法交换律",
        lv=lv)


def f_add_fill_hundred(lv=1):
    """凑成整百数：填括号"""
    while True:
        a = rng.randint(31, 79)
        b = rng.randint(31, 79)
        x = 100 - a - b
        if 1 <= x <= 40:
            break
    return mk("input",
              f"要使 {a} ＋（ ）＋ {b} 的和正好是整百数，括号里应填（ ）",
              x,
              "先想好和是整百数，再倒着想还差多少。",
              "把两个已知加数先加起来，看看和整百数还差多少。",
              f"{a} ＋ {x}＝{a + x}，{a + x} ＋ {b}＝{a + b + x}",
              lv=lv)


def f_add_first_pair(lv=2):
    """先算哪两个加数最简便"""
    a, b = _hundred_pair()
    c = _plain_third(a, b)
    return _text_choice(
        f"简便计算 {a} ＋ {b} ＋ {c} 时，先算（ ）比较简便",
        f"{a} ＋ {b}",
        [f"{a} ＋ {c}", f"{b} ＋ {c}", "三个数一起算"],
        "先看哪两个数相加能凑成整百数。",
        "凑成整百数再加，后面的计算就方便多了。",
        f"{a} ＋ {b}＝{a + b}，正好是整百数，先算这两个最简便",
        lv=lv)


# ================================================================ 加法结合律
def f_add_assoc(lv=1):
    """结合律简算"""
    a, b = _hundred_pair()
    c = _plain_third(a, b)
    return mk("input",
              f"用加法结合律简算：{a} ＋ {b} ＋ {c} ＝（ ）",
              a + b + c,
              "三个数相加，先算前两个还是后两个，结果一样。",
              "先把能凑成整百数的两个数加起来。",
              f"（{a} ＋ {b}）＋ {c}＝{a + b} ＋ {c}＝{a + b + c}",
              lv=lv)


def f_add_bracket(lv=1):
    """（a＋b）＋c 的计算"""
    a, b = _hundred_pair()
    c = rng.randint(15, 85)
    return mk("input",
              f"（ {a} ＋ {b} ）＋ {c} ＝（ ）",
              a + b + c,
              "括号里的先算。",
              "先算出括号里的和，再和后面的数相加。",
              f"（{a} ＋ {b}）＝{a + b}，{a + b} ＋ {c}＝{a + b + c}",
              lv=lv)


def f_add_three_sum(lv=2):
    """三个数相加，先加前两个"""
    a = rng.randint(25, 79)
    b = rng.randint(25, 79)
    c = rng.randint(25, 79)
    return mk("input",
              f"三个数 {a}、{b}、{c} 相加，先把前两个数相加，再和第三个数相加，和是（ ）",
              a + b + c,
              "先把前两个数相加，再和第三个数相加。",
              "三个数相加，先算哪两个都行，结果相同。",
              f"{a} ＋ {b}＝{a + b}，{a + b} ＋ {c}＝{a + b + c}",
              lv=lv)


def f_add_assoc_change(lv=3):
    """结合律的变形：和不变"""
    a = rng.randint(20, 60)
    b = rng.randint(20, 60)
    c = rng.randint(20, 60)
    s = a + b + c
    return mk("input",
              f"已知（ a ＋ b ）＋ c ＝ {s}，a ＝ {a}，b ＝ {b}，"
              f"那么 a ＋（ b ＋ c ）＝（ ）",
              s,
              "三个数相加，怎么加顺序和都不变，说的是哪一条运算律。",
              "只改变运算顺序，和不会改变。",
              f"（ a ＋ b ）＋ c ＝ {s}，用加法结合律，a ＋（ b ＋ c ）＝{s}",
              lv=lv)


def f_add_two_groups(lv=3):
    """四个数分成两组凑整"""
    a, b = _hundred_pair()
    c, d = _hundred_pair()
    return _text_choice(
        f"把 {a} ＋ {b} ＋ {c} ＋ {d} 用加法交换律和结合律简算，正确的算法是（ ）",
        f"（{a} ＋ {b}）＋（{c} ＋ {d}）",
        [f"（{a} ＋ {c}）＋（{b} ＋ {d}）", f"（{a} ＋ {d}）＋（{b} ＋ {c}）",
         f"（{a} ＋ {b} ＋ {c}）＋ {d}"],
        "把能凑成整百数的两个数放在一起。",
        "交换和结合一起用，让每一组都凑成整百数。",
        f"（{a} ＋ {b}）＝{a + b}，（{c} ＋ {d}）＝{c + d}，"
        f"再把两个整百数相加得 {a + b + c + d}",
        lv=lv)


# ================================================================ 加法运算律的简便应用
def f_add_nice_1(lv=1):
    """凑整简便计算"""
    a, b = _hundred_pair()
    c = rng.randint(13, 87)
    return mk("input",
              f"简便计算：{a} ＋ {b} ＋ {c} ＝（ ）",
              a + b + c,
              "先看能不能凑成整百数，再决定先算哪两个。",
              "能凑整的那两个数先相加。",
              f"{a} ＋ {b}＝{a + b}，{a + b} ＋ {c}＝{a + b + c}",
              lv=lv)


def f_add_nice_2(lv=1):
    """凑整简便计算（另一组数）"""
    a, b = _hundred_pair(lo=21, hi=79)
    c = rng.randint(23, 77)
    return mk("input",
              f"用运算律简便计算：{a} ＋ {b} ＋ {c} ＝（ ）",
              a + b + c,
              "先算相加得整百数的两个数。",
              "凑成整百数再加，计算又快又不容易错。",
              f"{a} ＋ {b}＝{a + b}，{a + b} ＋ {c}＝{a + b + c}",
              lv=lv)


def f_add_nice_two_groups(lv=3):
    """四个数凑成两个整百数"""
    a, b = _hundred_pair()
    c, d = _hundred_pair(lo=21, hi=79)
    return mk("input",
              f"简便计算：{a} ＋ {b} ＋ {c} ＋ {d} ＝（ ）",
              a + b + c + d,
              "把能凑成整百数的两个数先加起来。",
              "两组都凑成整百数，最后把两个整百数相加。",
              f"（{a} ＋ {b}）＋（{c} ＋ {d}）＝{a + b} ＋ {c + d}＝{a + b + c + d}",
              lv=lv)


def f_add_nice_999(lv=3):
    """接近整千数的简便计算"""
    a = rng.randint(11, 89)
    b = rng.randint(11, 89)
    c = rng.randint(101, 199)
    return mk("input",
              f"用加法运算律简便计算：{a} ＋ {b} ＋ {c} ＝（ ）",
              a + b + c,
              "先看哪两个数相加能凑成整百数。",
              "把接近整百数的两个数先加起来，再加剩下的。",
              f"{a} ＋ {b}＝{a + b}，{a + b} ＋ {c}＝{a + b + c}",
              lv=lv)


def f_add_nice_pair_choice(lv=2):
    """四个数分组的算法选择"""
    a, b = _hundred_pair()
    c, d = _hundred_pair(lo=21, hi=79)
    return _text_choice(
        f"简便计算 {a} ＋ {b} ＋ {c} ＋ {d} 时，最简便的算法是（ ）",
        f"（{a} ＋ {b}）＋（{c} ＋ {d}）",
        [f"（{a} ＋ {c}）＋（{b} ＋ {d}）", f"（{a} ＋ {d}）＋（{b} ＋ {c}）",
         f"从左往右依次算 {a} ＋ {b} ＋ {c} ＋ {d}"],
        "让每一组都凑成整百数。",
        "交换律和结合律配合使用，分组才是关键。",
        f"（{a} ＋ {b}）＝{a + b}，（{c} ＋ {d}）＝{c + d}，"
        f"所以最简便的算法是（{a} ＋ {b}）＋（{c} ＋ {d}）",
        lv=lv)


# ================================================================ 用加法交换律验算
def f_add_check(lv=1):
    """交换加数再算一遍"""
    a = rng.randint(120, 480)
    b = rng.randint(120, 480)
    return mk("input",
              f"计算 {a} ＋ {b} 时，用加法交换律验算，"
              f"交换两个加数后是 {b} ＋ {a}，和是（ ）",
              a + b,
              "交换两个加数的位置再算一遍，结果相同就说明算对了。",
              "验算就是换一种算法再算一次。",
              f"{b} ＋ {a}＝{a + b}，与原来的和相同",
              lv=lv)


def f_add_check_given(lv=2):
    """已知得数，交换加数验算"""
    a = rng.randint(150, 490)
    b = rng.randint(150, 490)
    s = a + b
    return mk("input",
              f"小明计算 {a} ＋ {b} ＝ {s}，他用加法交换律验算，"
              f"交换加数后算得 {b} ＋ {a} ＝（ ）",
              s,
              "交换加数再算一遍，两次的和应该相同。",
              "验算时把两个加数交换位置，结果应与原式相同。",
              f"{b} ＋ {a}＝{s}，与小明算的得数相同，说明他算对了",
              lv=lv)


def f_add_check_method(lv=1):
    """加法交换律验算的方法"""
    return _text_choice(
        "用加法交换律验算的方法是（ ）",
        "交换两个加数的位置，看两次计算的结果是否相同",
        ["把两个加数相减后再验算", "把两个加数同时乘一个数后再验算",
         "只把两个加数的顺序写一遍就够了"],
        "验算就是换一种算法再算一次。",
        "交换加数后再算一遍，比较两次的结果。",
        "加法交换律验算：交换两个加数的位置再算一遍，"
        "两次结果相同，说明原来的计算正确",
        lv=lv)


def f_add_check_which(lv=2):
    """能用加法交换律验算的是哪一类"""
    return _text_choice(
        "下面各式中，能用加法交换律验算的是（ ）",
        "358 ＋ 246",
        ["358 － 246", "358 × 246", "358 ÷ 246"],
        "只有加法算式才能这样验算。",
        "先看运算符号，再看能不能交换。",
        "加法交换律只适用于加法，所以是 358 ＋ 246",
        lv=lv)


def f_add_check_wrong(lv=3):
    """验算时发现原式算错"""
    a = rng.randint(200, 500)
    b = rng.randint(200, 500)
    c = rng.randint(2, 9)
    wrong = a + b + c
    right = a + b
    return mk("input",
              f"小红算 {a} ＋ {b} 时，把 {b} 写成了 {b + c}，"
              f"她用加法交换律验算，算得 {b + c} ＋ {a} ＝（ ）",
              wrong,
              "验算要按写出来的算式算，再和原来的得数比。",
              "把错写的加数换到前面再算一遍。",
              f"{b + c} ＋ {a}＝{wrong}，比正确的和 {right} 多了 {c}，所以原式算错了",
              lv=lv)


# ================================================================ 乘法交换律
def f_mul_exchange_swap(lv=1):
    """交换两个乘数后求积"""
    a, b = _round_factor_pair()
    return mk("input",
              f"把 {a} × {b} 交换成 {b} × {a} 计算，积是（ ）",
              a * b,
              "交换两个乘数的位置，积不会改变。",
              "交换前后是同一个积，只是乘数换了位置。",
              f"{b} × {a}＝{a * b}，交换两个乘数的位置，积不变",
              lv=lv)


def f_mul_exchange_inv(lv=1):
    """交换律的逆用：积不变"""
    a = rng.randint(12, 45)
    b = rng.randint(12, 45)
    p = a * b
    return mk("input",
              f"已知 {a} × m ＝ {p}，那么 m × {a} ＝（ ）",
              p,
              "交换两个乘数的位置，积不会改变。",
              "同一个积，只是两个乘数换了位置。",
              f"m × {a}＝{p}，用乘法交换律，积不变",
              lv=lv)


def f_mul_exchange_pos(lv=1):
    """在算式中交换两个乘数"""
    a = rng.randint(23, 68)
    b = rng.randint(23, 68)
    p = a * b
    return mk("input",
              f"在 {a} × {b} ＝ {p} 中，交换两个乘数的位置后应算得 {b} × {a} ＝（ ）",
              p,
              "交换两个乘数的位置，积不会改变。",
              "乘数换了位置，积还是一样的。",
              f"{b} × {a}＝{p}，交换两个乘数的位置，积不变",
              lv=lv)


def f_mul_exchange_which(lv=1):
    """哪一式是乘法交换律"""
    return _text_choice(
        "下面各式中，表示乘法交换律的是（ ）",
        "a×b＝b×a",
        ["a＋b＝b＋a", "（a×b）×c＝a×（b×c）", "（a＋b）×c＝a×c＋b×c"],
        "想一想：两个数相乘，交换乘数的位置，积会不会变。",
        "抓住「两个数相乘」和「交换位置」这两个关键。",
        "两个数相乘，交换乘数的位置，积不变，所以是乘法交换律",
        lv=lv)


def f_mul_exchange_name(lv=2):
    """乘法交换律的名称"""
    return _text_choice(
        "a×b＝b×a 表示的运算律是（ ）",
        "乘法交换律",
        ["乘法结合律", "乘法分配律", "加法交换律"],
        "两个数相乘，交换位置积不变，说的是哪一条运算律。",
        "想一想这里是两个数相乘，还是先乘后加。",
        "交换两个乘数的位置，积不变，这是乘法交换律",
        lv=lv)


def f_mul_exchange_prod(lv=2):
    """交换乘数后积不变"""
    a = rng.randint(12, 45)
    b = rng.randint(12, 45)
    p = a * b
    return mk("input",
              f"两个数相乘的积是 {p}，如果交换两个乘数的位置，积是（ ）",
              p,
              "交换两个乘数的位置，积不会改变。",
              "同一个积，只是乘数换了位置。",
              f"交换两个乘数后积仍是 {p}",
              lv=lv)


def f_mul_exchange_nice(lv=2):
    """交换乘数凑整"""
    a = rng.choice([125, 25, 4, 8])
    b = 1000 // a if a in (125, 25) else (100 // a)
    while a * b != (1000 if a in (125, 25) else 100):
        b += 1
    return mk("input",
              f"用乘法交换律简便计算：{a} × {b} ＝（ ）",
              a * b,
              "把能凑成整百整千的两个数放在一起。",
              "交换两个乘数的位置，先算凑整的那两个。",
              f"交换两个乘数的位置：{b} × {a}＝{a * b}",
              lv=lv)


def f_mul_exchange_best(lv=3):
    """交换律与结合律合用的简便计算"""
    a, b = _round_factor_pair()
    c = rng.randint(6, 39)
    return mk("input",
              f"简便计算：{a} × {b} × {c} ＝（ ）",
              a * b * c,
              "先交换两个乘数的位置凑成整百数，再乘第三个数。",
              "把能凑成整百数的两个数先相乘。",
              f"交换两个乘数的位置：（{b} × {a}）× {c}＝{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_mul_first_pair(lv=3):
    """先算哪两个乘数最简便"""
    a, b = _round_factor_pair()
    c = _mul_third(a, b)
    return _text_choice(
        f"简便计算 {a} × {b} × {c} 时，先算（ ）比较简便",
        f"{a} × {b}",
        [f"{a} × {c}", f"{b} × {c}", "三个数一起算"],
        "先看哪两个数相乘能凑成整百数。",
        "凑成整百数再乘剩下的数。",
        f"{a} × {b}＝{a * b}，正好是整百数，先算这两个最简便",
        lv=lv)


# ================================================================ 乘法结合律
def f_mul_assoc(lv=1):
    """结合律简算"""
    a, b = _round_factor_pair()
    c = rng.randint(6, 39)
    return mk("input",
              f"用乘法结合律简算：{a} × {b} × {c} ＝（ ）",
              a * b * c,
              "三个数相乘，先算前两个还是后两个，积一样。",
              "先把能凑成整百数的两个数相乘。",
              f"（{a} × {b}）× {c}＝{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_mul_bracket(lv=1):
    """（a×b）×c 的计算"""
    a, b = _round_factor_pair()
    c = rng.randint(6, 39)
    return mk("input",
              f"（ {a} × {b} ）× {c} ＝（ ）",
              a * b * c,
              "括号里的先算。",
              "先算出括号里的积，再乘后面的数。",
              f"（{a} × {b}）＝{a * b}，{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_mul_three_prod(lv=2):
    """三个数相乘，先乘前两个"""
    a = rng.randint(6, 19)
    b = rng.randint(6, 19)
    c = rng.randint(6, 19)
    return mk("input",
              f"三个数 {a}、{b}、{c} 相乘，先把前两个数相乘，再乘第三个数，积是（ ）",
              a * b * c,
              "先把前两个数相乘，再乘第三个数。",
              "三个数相乘，先算哪两个都行，积相同。",
              f"{a} × {b}＝{a * b}，{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_mul_assoc_which(lv=1):
    """哪一式是乘法结合律"""
    return _text_choice(
        "下面各式中，表示乘法结合律的是（ ）",
        "（a×b）×c＝a×（b×c）",
        ["a＋b＝b＋a", "a×b＝b×a", "（a＋b）×c＝a×c＋b×c"],
        "三个数相乘，改变运算顺序，积会不会变。",
        "结合律说的是三个数相乘时的运算顺序。",
        "三个数相乘，先算前两个还是后两个，积不变，所以是乘法结合律",
        lv=lv)


def f_mul_assoc_name(lv=2):
    """乘法结合律的名称"""
    return _text_choice(
        "（a×b）×c＝a×（b×c） 表示的运算律是（ ）",
        "乘法结合律",
        ["乘法交换律", "乘法分配律", "加法结合律"],
        "三个数相乘改变运算顺序，说的是哪一条运算律。",
        "注意「三个数相乘」这个关键。",
        "三个数相乘改变运算顺序积不变，这是乘法结合律",
        lv=lv)


def f_mul_assoc_best(lv=3):
    """结合律的算法选择"""
    a, b = _round_factor_pair()
    c = rng.randint(6, 39)
    return _text_choice(
        f"简便计算 {a} × {b} × {c} 时，最简便的算法是（ ）",
        f"（{a} × {b}）× {c}",
        [f"{a} ×（{b} × {c}）", f"（{a} × {c}）× {b}", f"从左往右依次算 {a} × {b} × {c}"],
        "先看哪两个数相乘能凑成整百数。",
        "结合律让三个数相乘时可以自由分组。",
        f"（{a} × {b}）＝{a * b}，正好是整百数，先算这两个最简便",
        lv=lv)


def f_mul_assoc_four(lv=3):
    """四个数结合律"""
    a, b = _round_factor_pair()
    c, d = _round_factor_pair()
    return mk("input",
              f"用乘法结合律简算：{a} × {b} × {c} × {d} ＝（ ）",
              a * b * c * d,
              "把能凑成整百数的两个数先相乘。",
              "两组都凑成整百数，最后再把两个整百数相乘。",
              f"（{a} × {b}）×（{c} × {d}）＝{a * b} × {c * d}＝{a * b * c * d}",
              lv=lv)


# ================================================================ 乘法分配律
def f_mul_distrib(lv=1):
    """分配律正向运用"""
    a = rng.randint(12, 45)
    b = rng.randint(3, 19)
    c = rng.randint(3, 19)
    return mk("input",
              f"用乘法分配律计算：{a} × {b} ＋ {a} × {c} ＝（ ）",
              a * (b + c),
              "两个乘法算式里有相同的因数。",
              "先找出相同的因数，再把另一个因数加起来。",
              f"{a} × {b} ＋ {a} × {c}＝{a} ×（{b} ＋ {c}）＝{a} × {b + c}＝{a * (b + c)}",
              lv=lv)


def f_mul_distrib_bracket(lv=1):
    """（a＋b）×c"""
    a = rng.randint(12, 45)
    b = rng.randint(3, 19)
    c = rng.randint(3, 19)
    return mk("input",
              f"（ {a} ＋ {b} ）× {c} ＝（ ）",
              (a + b) * c,
              "两个数的和乘一个数，可以分别乘再相加。",
              "把括号里的和拆开，分别乘后面的数。",
              f"（{a} ＋ {b}）× {c}＝{a} × {c} ＋ {b} × {c}＝{a * c} ＋ {b * c}＝{(a + b) * c}",
              lv=lv)


def f_mul_distrib_which(lv=1):
    """哪一式是乘法分配律"""
    return _text_choice(
        "下面各式中，表示乘法分配律的是（ ）",
        "（a＋b）×c＝a×c＋b×c",
        ["a＋b＝b＋a", "a×b＝b×a", "（a×b）×c＝a×（b×c）"],
        "想一想：两个数的和乘一个数，会不会有两种算法。",
        "抓住「和乘一个数」和「分别乘再相加」。",
        "两个数的和乘一个数，等于分别乘再相加，所以是乘法分配律",
        lv=lv)


def f_mul_distrib_name(lv=2):
    """乘法分配律的名称"""
    return _text_choice(
        "（a＋b）×c＝a×c＋b×c 表示的运算律是（ ）",
        "乘法分配律",
        ["乘法结合律", "乘法交换律", "加法结合律"],
        "两个数的和乘一个数，说的是哪一条运算律。",
        "想一想是哪一条运算律说的是「和乘一个数」。",
        "两个数的和乘一个数，等于分别乘再相加，这是乘法分配律",
        lv=lv)


def f_mul_distrib_best(lv=3):
    """分配律的算法选择"""
    a = rng.randint(12, 45)
    b = rng.randint(3, 19)
    c = rng.randint(3, 19)
    return _text_choice(
        f"用简便方法计算 {a} × {b} ＋ {a} × {c} 时，最简便的算法是（ ）",
        f"{a} ×（{b} ＋ {c}）",
        [f"{b} ×（{a} ＋ {c}）", f"（{a} ＋ {b}）× {c}", f"{a} × {b} × {c}"],
        "两个乘法里都有相同的因数。",
        "把相同的因数提出来，另一个因数相加。",
        f"{a} × {b} ＋ {a} × {c}＝{a} ×（{b} ＋ {c}）＝{a} × {b + c}＝{a * (b + c)}",
        lv=lv)


# ================================================================ 分配律的变形应用
def f_mul_rev(lv=1):
    """把相同因数提出来"""
    a = rng.randint(12, 45)
    b = rng.randint(12, 45)
    c = rng.randint(3, 19)
    return mk("input",
              f"用乘法分配律的变形计算：{a} × {c} ＋ {b} × {c} ＝（ ）",
              (a + b) * c,
              "两个乘法算式里有相同的因数。",
              "把相同的因数提出来，先把另外两个数相加。",
              f"{a} × {c} ＋ {b} × {c}＝（{a} ＋ {b}）× {c}＝{a + b} × {c}＝{(a + b) * c}",
              lv=lv)


def f_mul_rev_2(lv=1):
    """把相同因数提出来（另一组数）"""
    a = rng.randint(12, 45)
    b = rng.randint(12, 45)
    c = rng.randint(3, 19)
    return mk("input",
              f"用简便方法计算：{a} × {c} ＋ {b} × {c} ＝（ ）",
              (a + b) * c,
              "两个乘法算式里有相同的因数。",
              "把相同的因数提出来，算起来就简便了。",
              f"{a} × {c} ＋ {b} × {c}＝（{a} ＋ {b}）× {c}＝{a + b} × {c}＝{(a + b) * c}",
              lv=lv)


def f_mul_rev_which(lv=1):
    """哪一式表示把相同因数提出来"""
    return _text_choice(
        "下面各式中，表示把相同因数提出来的是（ ）",
        "a×c＋b×c＝（a＋b）×c",
        ["（a＋b）×c＝a×c＋b×c", "a＋b＝b＋a", "a×b＝b×a"],
        "反过来用分配律：两个乘法里相同的因数提出来。",
        "分配律也可以反过来用。",
        "两个乘法算式中有相同的因数，把相同因数提出来就是分配律的变形",
        lv=lv)


def f_mul_rev_name(lv=2):
    """分配律变形的名称"""
    return _text_choice(
        "a×c＋b×c＝（a＋b）×c 表示的运算律是（ ）",
        "乘法分配律",
        ["乘法结合律", "乘法交换律", "加法结合律"],
        "这是分配律反过来用，说的是哪一条运算律。",
        "正着写和反着写都是分配律。",
        "把相同因数提出来是乘法分配律的变形，仍然是乘法分配律",
        lv=lv)


def f_mul_rev_best(lv=3):
    """分配律变形的算法选择"""
    a = rng.randint(12, 45)
    b = rng.randint(12, 45)
    c = rng.randint(3, 19)
    return _text_choice(
        f"简便计算 {a} × {c} ＋ {b} × {c} 时，最简便的算法是（ ）",
        f"（{a} ＋ {b}）× {c}",
        [f"{a} × {c} ＋ {b} × {c}", f"（{a} ＋ {c}）× {b}", f"{a} × {c} × {b}"],
        "两个乘法里都有相同的因数。",
        "把相同的因数提出来，再把另外两个数相加。",
        f"{a} × {c} ＋ {b} × {c}＝（{a} ＋ {b}）× {c}＝{a + b} × {c}＝{(a + b) * c}",
        lv=lv)


def f_mul_rev_100(lv=3):
    """变形后凑整"""
    a = rng.randint(12, 45)
    b = 100 - a
    c = rng.randint(3, 19)
    return mk("input",
              f"简便计算：{a} × {c} ＋ {b} × {c} ＝（ ）",
              (a + b) * c,
              "把相同因数提出来，两个数正好凑成整百数。",
              "先找相同因数，再看另外两个数的和。",
              f"{a} × {c} ＋ {b} × {c}＝（{a} ＋ {b}）× {c}＝{a + b} × {c}＝{(a + b) * c}",
              lv=lv)


# ================================================================ 用运算律简便计算
def f_mul_nice_102(lv=1):
    """32×102 一类的简便计算"""
    a = rng.randint(12, 45)
    return mk("input",
              f"简便计算：{a} × 102 ＝（ ）",
              a * 102,
              "把一百零二拆成一百和二。",
              "先用分配律拆开，再分别计算。",
              f"{a} × 102＝{a} × 100 ＋ {a} × 2＝{a * 100} ＋ {a * 2}＝{a * 102}",
              lv=lv)


def f_mul_nice_101(lv=1):
    """a×101 一类的简便计算"""
    a = rng.randint(12, 45)
    return mk("input",
              f"简便计算：{a} × 101 ＝（ ）",
              a * 101,
              "把一百零一拆成一百零一…看成一百加一。",
              "先把整百的部分算出来，再加上多出来的部分。",
              f"{a} × 101＝{a} × 100 ＋ {a}＝{a * 100} ＋ {a}＝{a * 101}",
              lv=lv)


def f_mul_nice_99(lv=2):
    """a×99 一类的简便计算"""
    a = rng.randint(12, 45)
    return mk("input",
              f"简便计算：{a} × 99 ＝（ ）",
              a * 99,
              "把九十九看成一百减一。",
              "先乘一百，再减去多出来的那一份。",
              f"{a} × 99＝{a} × 100 － {a}＝{a * 100} － {a}＝{a * 99}",
              lv=lv)


def f_mul_nice_102_which(lv=1):
    """a×102 最简便的方法"""
    a = rng.randint(12, 45)
    return _text_choice(
        f"简便计算 {a} × 102 时，最简便的方法是（ ）",
        f"{a}×100＋{a}×2",
        [f"{a}×100＋2", f"{a}×100－{a}×2", f"{a}×10＋{a}×2"],
        "把一百零二拆成两个整十整百的数。",
        "拆开以后用分配律，分别算再相加。",
        f"{a} × 102＝{a} × 100 ＋ {a} × 2＝{a * 100} ＋ {a * 2}＝{a * 102}",
        lv=lv)


def f_mul_nice_101_which(lv=2):
    """a×101 最简便的方法"""
    a = rng.randint(12, 45)
    return _text_choice(
        f"简便计算 {a} × 101 时，最简便的方法是（ ）",
        f"{a}×100＋{a}",
        [f"{a}×100＋1", f"{a}×100－{a}", f"{a}×10＋{a}"],
        "把一百零一拆成一百加一。",
        "拆开以后用分配律，分别算再相加。",
        f"{a} × 101＝{a} × 100 ＋ {a}＝{a * 100} ＋ {a}＝{a * 101}",
        lv=lv)


def f_mul_nice_99_which(lv=3):
    """a×99 最简便的方法"""
    a = rng.randint(12, 45)
    return _text_choice(
        f"简便计算 {a} × 99 时，最简便的方法是（ ）",
        f"{a}×100－{a}",
        [f"{a}×100＋{a}", f"{a}×100－1", f"{a}×10－{a}"],
        "把九十九看成一百减一。",
        "先乘一百，再减掉多出来的那一份。",
        f"{a} × 99＝{a} × 100 － {a}＝{a * 100} － {a}＝{a * 99}",
        lv=lv)


def f_mul_nice_group(lv=2):
    """25×4×17 一类的简便计算"""
    a, b = _round_factor_pair()
    c = rng.randint(6, 39)
    return mk("input",
              f"简便计算：{a} × {b} × {c} ＝（ ）",
              a * b * c,
              "先算能凑成整百数的两个数。",
              "把能凑整的那两个乘数放在一起先算。",
              f"（{a} × {b}）× {c}＝{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_mul_nice_add(lv=2):
    """a×99＋a 一类的简便计算"""
    a = rng.randint(12, 45)
    return mk("input",
              f"简便计算：{a} × 99 ＋ {a} ＝（ ）",
              a * 100,
              "后面那个数可以看成乘一。",
              "用分配律把相同的因数提出来。",
              f"{a} × 99 ＋ {a}× 1＝{a} ×（99 ＋ 1）＝{a} × 100＝{a * 100}",
              lv=lv)


def f_mul_nice_add1(lv=3):
    """a×99＋a×1 一类的简便计算"""
    a = rng.randint(12, 45)
    return mk("input",
              f"简便计算：{a} × 99 ＋ {a} × 1 ＝（ ）",
              a * 100,
              "两个乘法里有相同的因数。",
              "把相同因数提出来，再看两个因数的和。",
              f"{a} × 99 ＋ {a} × 1＝{a} ×（99 ＋ 1）＝{a} × 100＝{a * 100}",
              lv=lv)


def f_mul_nice_sum(lv=3):
    """a×b＋a×c 一类的简便计算"""
    a = rng.randint(12, 45)
    b = rng.randint(3, 19)
    c = rng.randint(3, 19)
    return mk("input",
              f"简便计算：{a} × {b} ＋ {a} × {c} ＝（ ）",
              a * (b + c),
              "两个乘法里有相同的因数。",
              "把相同因数提出来，两个因数相加。",
              f"{a} × {b} ＋ {a} × {c}＝{a} ×（{b} ＋ {c}）＝{a} × {b + c}＝{a * (b + c)}",
              lv=lv)


# ================================================================ 乘法运算律综合运用
def f_mul_mix_1(lv=1):
    """交换律与结合律合用"""
    a, b = _round_factor_pair()
    c = rng.randint(6, 39)
    return mk("input",
              f"用运算律简便计算：{a} × {b} × {c} ＝（ ）",
              a * b * c,
              "先看能不能凑成整百数，再决定运算顺序。",
              "先算凑整的那两个数。",
              f"（{a} × {b}）× {c}＝{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_mul_mix_2(lv=1):
    """125×8 一类的简便计算"""
    a = rng.choice([125, 25, 4, 8])
    b = {125: 8, 25: 4, 4: 25, 8: 125}[a]
    return mk("input",
              f"简便计算：{a} × {b} ＝（ ）",
              a * b,
              "把能凑成整百整千的两个数放在一起。",
              "交换两个乘数的位置，先算凑整的那两个。",
              f"交换两个乘数的位置：{b} × {a}＝{a * b}",
              lv=lv)


def f_mul_mix_best(lv=1):
    """最简便的算法选择"""
    a, b = _round_factor_pair()
    c = rng.randint(6, 39)
    return _text_choice(
        f"用简便方法计算 {a} × {b} × {c} 时，最简便的算法是（ ）",
        f"（{a} × {b}）× {c}",
        [f"{a} ×（{b} × {c}）", f"（{a} × {c}）× {b}", f"从左往右依次算 {a} × {b} × {c}"],
        "先看哪两个数相乘能凑成整百数。",
        "运算顺序可以灵活安排。",
        f"（{a} × {b}）＝{a * b}，正好是整百数，先算这两个最简便",
        lv=lv)


def f_mul_mix_sum(lv=1):
    """分配律简算"""
    a = rng.randint(12, 45)
    b = rng.randint(3, 19)
    c = rng.randint(3, 19)
    return mk("input",
              f"用乘法分配律简便计算：{a} × {b} ＋ {a} × {c} ＝（ ）",
              a * (b + c),
              "两个乘法里有相同的因数。",
              "把相同因数提出来。",
              f"{a} × {b} ＋ {a} × {c}＝{a} ×（{b} ＋ {c}）＝{a * (b + c)}",
              lv=lv)


def f_mul_mix_99(lv=2):
    """a×99＋a"""
    a = rng.randint(12, 45)
    return mk("input",
              f"用运算律简便计算：{a} × 99 ＋ {a} ＝（ ）",
              a * 100,
              "把后面那个数看成乘一。",
              "用分配律把相同的因数提出来。",
              f"{a} × 99 ＋ {a}× 1＝{a} ×（99 ＋ 1）＝{a} × 100＝{a * 100}",
              lv=lv)


def f_mul_mix_rev(lv=2):
    """a×b＋a×c 变形"""
    a = rng.randint(12, 45)
    b = rng.randint(3, 19)
    c = rng.randint(3, 19)
    return mk("input",
              f"简便计算：{a} × {b} ＋ {a} × {c} ＝（ ）",
              a * (b + c),
              "两个乘法里有相同的因数。",
              "把相同因数提出来，两个因数相加。",
              f"{a} × {b} ＋ {a} × {c}＝{a} ×（{b} ＋ {c}）＝{a} × {b + c}＝{a * (b + c)}",
              lv=lv)


def f_mul_mix_102_which(lv=2):
    """a×102 最简便的算法"""
    a = rng.randint(12, 45)
    return _text_choice(
        f"简便计算 {a} × 102 时，最简便的算法是（ ）",
        f"{a}×100＋{a}×2",
        [f"{a}×100＋2", f"{a}×100－{a}×2", f"{a}×10＋{a}×2"],
        "把一百零二拆成一百和二。",
        "拆开以后分别算，再相加。",
        f"{a} × 102＝{a} × 100 ＋ {a} × 2＝{a * 100} ＋ {a * 2}＝{a * 102}",
        lv=lv)


def f_mul_mix_102(lv=2):
    """a×102 的简便计算"""
    a = rng.randint(12, 45)
    return mk("input",
              f"用运算律简便计算：{a} × 102 ＝（ ）",
              a * 102,
              "把一百零二拆成一百和二。",
              "用分配律拆开再计算。",
              f"{a} × 102＝{a} × 100 ＋ {a} × 2＝{a * 100} ＋ {a * 2}＝{a * 102}",
              lv=lv)


def f_mul_mix_four(lv=3):
    """四个数综合"""
    a, b = _round_factor_pair()
    c, d = _round_factor_pair()
    return mk("input",
              f"简便计算：{a} × {b} × {c} × {d} ＝（ ）",
              a * b * c * d,
              "把能凑成整百数的两个数先相乘。",
              "两组都凑成整百数，最后再相乘。",
              f"（{a} × {b}）×（{c} × {d}）＝{a * b} × {c * d}＝{a * b * c * d}",
              lv=lv)


def f_mul_mix_99_add(lv=3):
    """a×99＋a"""
    a = rng.randint(12, 45)
    return mk("input",
              f"用乘法分配律简便计算：{a} × 99 ＋ {a} ＝（ ）",
              a * 100,
              "后面那个数看成乘一。",
              "用分配律把相同因数提出来。",
              f"{a} × 99 ＋ {a}× 1＝{a} ×（99 ＋ 1）＝{a} × 100＝{a * 100}",
              lv=lv)


def f_mul_mix_best2(lv=3):
    """a×b＋a×c 的算法选择"""
    a = rng.randint(12, 45)
    b = rng.randint(3, 19)
    c = rng.randint(3, 19)
    return _text_choice(
        f"简便计算 {a} × {b} ＋ {a} × {c} 时，最简便的算法是（ ）",
        f"{a} ×（{b} ＋ {c}）",
        [f"{b}×（{a} ＋ {c}）", f"（{a} ＋ {b}）×{c}", f"{a}×{b}×{c}"],
        "两个乘法里有相同的因数。",
        "把相同因数提出来再相乘。",
        f"{a} × {b} ＋ {a} × {c}＝{a} ×（{b} ＋ {c}）＝{a} × {b + c}＝{a * (b + c)}",
        lv=lv)


def f_mul_mix_add_new(lv=3):
    """a×101＋a"""
    a = rng.randint(12, 45)
    return mk("input",
              f"简便计算：{a} × 101 ＋ {a} ＝（ ）",
              a * 102,
              "后面那个数看成乘一。",
              "用分配律把相同因数提出来。",
              f"{a} × 101 ＋ {a}× 1＝{a} ×（101 ＋ 1）＝{a} × 102＝{a * 102}",
              lv=lv)


# ================================================================ 一题多解（周长）
def f_peri_basic(lv=1):
    """长方形周长"""
    a = rng.randint(12, 45)
    b = rng.randint(8, 40)
    return mk("input",
              f"一个长方形的长是 {a} 厘米，宽是 {b} 厘米，周长是（ ）厘米",
              2 * (a + b),
              "长方形的周长是长与宽的和的倍数。",
              "先把长和宽加起来，再乘二。",
              f"（{a} ＋ {b}）× 2＝{a + b} × 2＝{2 * (a + b)}（厘米）",
              lv=lv)


def f_peri_basic2(lv=1):
    """长方形周长（另一种问法）"""
    a = rng.randint(15, 48)
    b = rng.randint(9, 36)
    return mk("input",
              f"用长方形周长的两种方法计算，长是 {a} 厘米、宽是 {b} 厘米的长方形，"
              f"周长是（ ）厘米",
              2 * (a + b),
              "两种方法算出来的周长应该一样。",
              "一种是长加宽再乘二，一种是长乘二加宽乘二。",
              f"（{a} ＋ {b}）× 2＝{2 * (a + b)}（厘米），"
              f"{a} × 2 ＋ {b} × 2＝{2 * a} ＋ {2 * b}＝{2 * (a + b)}（厘米），"
              f"两种算法结果相同",
              lv=lv)


def f_peri_choice(lv=1):
    """周长选择题"""
    a = rng.randint(14, 42)
    b = rng.randint(9, 34)
    correct = 2 * (a + b)
    return _num_choice(
        f"长是 {a} 厘米、宽是 {b} 厘米的长方形，周长是（ ）厘米",
        correct,
        [2 * a, 2 * b, a + b],
        "周长是围成图形一周的长度。",
        "长方形要算两条长和两条宽。",
        f"（{a} ＋ {b}）× 2＝{correct}（厘米）",
        lv=lv)


def f_peri_basic3(lv=1):
    """长方形周长（第三种问法）"""
    a = rng.randint(16, 46)
    b = rng.randint(11, 38)
    return mk("input",
              f"一块长方形的地，长 {a} 米，宽 {b} 米，沿着一周走一圈是（ ）米",
              2 * (a + b),
              "沿着一周走的长度就是周长。",
              "长方形有两条长和两条宽。",
              f"（{a} ＋ {b}）× 2＝{2 * (a + b)}（米）",
              lv=lv)


def f_peri_inv(lv=2):
    """已知周长求宽"""
    a = rng.randint(12, 30)
    b = rng.randint(8, 28)
    p = 2 * (a + b)
    return mk("input",
              f"已知一个长方形的周长是 {p} 厘米，长是 {a} 厘米，宽是（ ）厘米",
              b,
              "周长是长与宽的和的倍数。",
              "先用周长除以二，求出长与宽的和。",
              f"{p} ÷ 2＝{a + b}（厘米），{a + b} － {a}＝{b}（厘米）",
              lv=lv)


def f_peri_sum(lv=2):
    """已知周长求长宽的和"""
    a = rng.randint(12, 30)
    b = rng.randint(8, 28)
    p = 2 * (a + b)
    return mk("input",
              f"一个长方形的周长是 {p} 厘米，长和宽的和是（ ）厘米",
              a + b,
              "周长里包含两条长和两条宽。",
              "把周长平均分成两份。",
              f"{p} ÷ 2＝{a + b}（厘米），所以长和宽的和是 {a + b} 厘米",
              lv=lv)


def f_peri_inv2(lv=2):
    """已知周长求宽（另一种问法）"""
    a = rng.randint(13, 33)
    b = rng.randint(9, 27)
    p = 2 * (a + b)
    return mk("input",
              f"一块长方形菜地，周长是 {p} 米，长是 {a} 米，宽是（ ）米",
              b,
              "先用周长求出长与宽的和。",
              "周长除以二就是长与宽的和。",
              f"{p} ÷ 2＝{a + b}（米），{a + b} － {a}＝{b}（米）",
              lv=lv)


def f_peri_choice2(lv=3):
    """周长选择题（拔高）"""
    a = rng.randint(16, 44)
    b = rng.randint(12, 36)
    correct = 2 * (a + b)
    return _num_choice(
        f"一块长方形的地，长 {a} 米，宽 {b} 米，它的周长是（ ）米",
        correct,
        [2 * a, 2 * b, a + b + 2],
        "周长要算两条长和两条宽。",
        "也可以用长乘二加宽乘二。",
        f"（{a} ＋ {b}）× 2＝{correct}（米）",
        lv=lv)


def f_peri_two_ways(lv=3):
    """两种方法算周长"""
    a = rng.randint(15, 38)
    b = rng.randint(10, 33)
    return mk("input",
              f"一个长方形的长是 {a} 米，宽是 {b} 米，"
              f"用（长 ＋ 宽）× 2 和 长× 2 ＋ 宽× 2 两种方法算，周长都是（ ）米",
              2 * (a + b),
              "两种方法算出来的周长应该相同。",
              "分别用两种方法算一算，比一比结果。",
              f"（{a} ＋ {b}）× 2＝{2 * (a + b)}（米），"
              f"{a} × 2 ＋ {b} × 2＝{2 * a} ＋ {2 * b}＝{2 * (a + b)}（米）",
              lv=lv)


def f_peri_veg(lv=3):
    """长方形周长（应用）"""
    a = rng.randint(20, 46)
    b = rng.randint(15, 38)
    return mk("input",
              f"一块长方形菜地，长 {a} 米，宽 {b} 米，在四周围上篱笆，"
              f"篱笆长（ ）米",
              2 * (a + b),
              "围一圈的长度就是周长。",
              "长方形要算两条长和两条宽。",
              f"（{a} ＋ {b}）× 2＝{2 * (a + b)}（米）",
              lv=lv)


# ================================================================ 简便计算的策略
def f_strat_best(lv=1):
    """策略：最简便的算法"""
    a = rng.choice([125, 25, 4, 8])
    b = {125: 8, 25: 4, 4: 25, 8: 125}[a]
    c = rng.randint(5, 39)
    return _text_choice(
        f"计算 {a} × {b} × {c} 时，最简便的算法是（ ）",
        f"（{a} × {b}）× {c}",
        [f"{a} ×（{b} × {c}）", f"（{a} × {c}）× {b}", f"从左往右依次算 {a} × {b} × {c}"],
        "先看能不能凑成整百整千，再决定运算顺序。",
        "运算顺序可以灵活安排。",
        f"（{a} × {b}）＝{a * b}，正好是整百整千数，先算这两个最简便",
        lv=lv)


def f_strat_nice(lv=1):
    """策略：125×8×17"""
    a = rng.choice([125, 25])
    b = {125: 8, 25: 4}[a]
    c = rng.randint(6, 39)
    return mk("input",
              f"用简便方法计算：{a} × {b} × {c} ＝（ ）",
              a * b * c,
              "先看能不能凑成整百整千。",
              "把能凑整的两个乘数先相乘。",
              f"（{a} × {b}）× {c}＝{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_strat_32(lv=1):
    """策略：32×25×3"""
    a, b = _round_factor_pair()
    c = rng.randint(3, 39)
    return mk("input",
              f"简便计算：{a} × {b} × {c} ＝（ ）",
              a * b * c,
              "先看能不能凑成整百数。",
              "把能凑整的两个乘数先相乘。",
              f"（{a} × {b}）× {c}＝{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_strat_best2(lv=3):
    """策略：a×99＋a 的最简便算法"""
    a = rng.randint(12, 45)
    return _text_choice(
        f"简便计算 {a} × 99 ＋ {a} 时，最简便的算法是（ ）",
        f"{a}×（99 ＋ 1）",
        [f"{a}×（99 － 1）", f"99×（{a} ＋ {a}）", f"{a}×99＋{a}×1"],
        "后面那个数可以看成乘一。",
        "用分配律把相同的因数提出来。",
        f"{a} × 99 ＋ {a}× 1＝{a} ×（99 ＋ 1）＝{a} × 100＝{a * 100}",
        lv=lv)


def f_strat_law(lv=1):
    """策略：用哪条运算律"""
    a = rng.randint(12, 45)
    return _text_choice(
        f"用简便方法计算 {a} × 99 ＋ {a} 时，用到的主要运算律是（ ）",
        "乘法分配律",
        ["乘法结合律", "乘法交换律", "加法结合律"],
        "两个乘法算式里有相同的因数。",
        "找出相同的因数，用哪条运算律？",
        f"{a} × 99 ＋ {a}× 1＝{a} ×（99 ＋ 1），用的是乘法分配律",
        lv=lv)


def f_strat_101(lv=2):
    """策略：a×101"""
    a = rng.randint(12, 45)
    return mk("input",
              f"用简便方法计算：{a} × 101 ＝（ ）",
              a * 101,
              "把一百零一拆成一百加一。",
              "拆开以后用分配律，分别算再相加。",
              f"{a} × 101＝{a} × 100 ＋ {a}＝{a * 100} ＋ {a}＝{a * 101}",
              lv=lv)


def f_strat_law2(lv=2):
    """策略：a×b＋a×c 用哪条运算律"""
    a = rng.randint(12, 45)
    b = rng.randint(3, 19)
    c = rng.randint(3, 19)
    return _text_choice(
        f"用简便方法计算 {a} × {b} ＋ {a} × {c} 时，用到的主要运算律是（ ）",
        "乘法分配律",
        ["加法结合律", "乘法交换律", "加法交换律"],
        "两个乘法算式里有相同的因数。",
        "找出相同的因数，用哪条运算律？",
        f"{a} × {b} ＋ {a} × {c}＝{a} ×（{b} ＋ {c}），用的是乘法分配律",
        lv=lv)


def f_strat_48(lv=2):
    """策略：48×25×2"""
    a, b = _round_factor_pair()
    c = rng.randint(2, 9)
    return mk("input",
              f"简便计算：{a} × {b} × {c} ＝（ ）",
              a * b * c,
              "先看能不能凑成整百数。",
              "把能凑整的两个乘数先相乘。",
              f"（{a} × {b}）× {c}＝{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_strat_102(lv=3):
    """策略：a×102"""
    a = rng.randint(12, 45)
    return mk("input",
              f"用简便方法计算：{a} × 102 ＝（ ）",
              a * 102,
              "把一百零二拆成一百和二。",
              "拆开以后用分配律，分别算再相加。",
              f"{a} × 102＝{a} × 100 ＋ {a} × 2＝{a * 100} ＋ {a * 2}＝{a * 102}",
              lv=lv)


def f_strat_sum(lv=3):
    """策略：a×b＋a×c"""
    a = rng.randint(12, 45)
    b = rng.randint(3, 19)
    c = rng.randint(3, 19)
    return mk("input",
              f"简便计算：{a} × {b} ＋ {a} × {c} ＝（ ）",
              a * (b + c),
              "两个乘法里有相同的因数。",
              "把相同因数提出来，两个因数相加。",
              f"{a} × {b} ＋ {a} × {c}＝{a} ×（{b} ＋ {c}）＝{a} × {b + c}＝{a * (b + c)}",
              lv=lv)


def f_strat_best(lv=3):
    """策略：a×99＋a 的算法选择"""
    a = rng.randint(12, 45)
    return _text_choice(
        f"简便计算 {a} × 99 ＋ {a} 时，最简便的算法是（ ）",
        f"{a}×（99 ＋ 1）",
        [f"{a}×（99 － 1）", f"99×（{a} ＋ {a}）", f"{a}×99＋{a}×1"],
        "后面那个数可以看成乘一。",
        "用分配律把相同因数提出来。",
        f"{a} × 99 ＋ {a}× 1＝{a} ×（99 ＋ 1）＝{a} × 100＝{a * 100}",
        lv=lv)


def f_strat_four(lv=3):
    """策略：四个数"""
    a, b = _round_factor_pair()
    c, d = _round_factor_pair()
    return mk("input",
              f"简便计算：{a} × {b} × {c} × {d} ＝（ ）",
              a * b * c * d,
              "先看能不能凑成整百数。",
              "两组都凑成整百数，最后再相乘。",
              f"（{a} × {b}）×（{c} × {d}）＝{a * b} × {c * d}＝{a * b * c * d}",
              lv=lv)


def f_strat_99_add1(lv=3):
    """策略：a×99＋a×1"""
    a = rng.randint(12, 45)
    return mk("input",
              f"简便计算：{a} × 99 ＋ {a} × 1 ＝（ ）",
              a * 100,
              "两个乘法里有相同的因数。",
              "把相同因数提出来，再看两个因数的和。",
              f"{a} × 99 ＋ {a} × 1＝{a} ×（99 ＋ 1）＝{a} × 100＝{a * 100}",
              lv=lv)


# ================================================================ 相遇问题（相向）
def _meet_case():
    """两车相向而行：返回 (v1, v2, t, d)，d=(v1+v2)*t"""
    while True:
        v1 = rng.randint(40, 80)
        v2 = rng.randint(40, 80)
        t = rng.randint(4, 9)
        d = (v1 + v2) * t
        if d % 100 == 0 and 400 <= d <= 1400 and v1 != v2:
            return v1, v2, t, d


def f_meet_speed_sum(lv=1):
    """相遇：求速度和"""
    v1, v2, t, d = _meet_case()
    return mk("input",
              f"甲、乙两地相距 {d} 千米，两车同时从两地相向而行，"
              f"{t} 小时后相遇，两车的速度和是每小时（ ）千米",
              d // t,
              "相遇时两车一共走过的路程就是两地间的距离。",
              "路程和除以时间就是速度和。",
              f"速度和＝路程和 ÷ 时间＝{d} ÷ {t}＝{d // t}（千米）",
              lv=lv)


def f_meet_dist(lv=1):
    """相遇：求路程和"""
    v1, v2, t, d = _meet_case()
    return mk("input",
              f"甲车每小时行 {v1} 千米，乙车每小时行 {v2} 千米，"
              f"两车同时从两地相向而行，{t} 小时后相遇，两地相距（ ）千米",
              d,
              "相遇时两车走过的路程合起来就是两地的距离。",
              "先求速度和，再用速度和乘时间。",
              f"速度和＝{v1} ＋ {v2}＝{v1 + v2}（千米），"
              f"路程和＝{v1 + v2} × {t}＝{d}（千米）",
              lv=lv)


def f_meet_time(lv=1):
    """相遇：求相遇时间"""
    v1, v2, t, d = _meet_case()
    return mk("input",
              f"甲、乙两人同时从相距 {d} 米的两地相向而行，"
              f"甲每分走 {v1} 米，乙每分走 {v2} 米，（ ）分钟后相遇",
              t,
              "两人每分一共走近多少，是速度和。",
              "先求每分靠近的距离，再用总路程去除。",
              f"速度和＝{v1} ＋ {v2}＝{v1 + v2}（米），"
              f"相遇时间＝{d} ÷ {v1 + v2}＝{t}（分钟）",
              lv=lv)


def f_meet_time_choice(lv=1):
    """相遇：求相遇时间（选择）"""
    v1, v2, t, d = _meet_case()
    return _num_choice(
        f"甲、乙两地相距 {d} 千米，两车相向而行，每小时共行 {v1 + v2} 千米，"
        f"（ ）小时后相遇",
        t,
        [t + 1, t - 1, t + 2],
        "路程和除以速度和就是相遇时间。",
        "每小时一共行多少是关键。",
        f"相遇时间＝{d} ÷ {v1 + v2}＝{t}（小时）",
        lv=lv)


def f_meet_remain(lv=2):
    """相遇：相遇后还相距多少"""
    v1, v2, t, d = _meet_case()
    return mk("input",
              f"两列火车从相距 {d + 200} 千米的两个车站同时相向而行，"
              f"甲每小时行 {v1} 千米，乙每小时行 {v2} 千米，{t} 小时后两车还相距（ ）千米",
              200,
              "先算两车一共走了多少，再用总路程减去。",
              "路程和减去已经走过的路程，就是还相距多少。",
              f"路程和＝{d + 200}（千米），已走路程＝（{v1} ＋ {v2}）× {t}＝{d}（千米），"
              f"还相距 {d + 200} － {d}＝200（千米）",
              lv=lv)


def f_meet_speed_b(lv=2):
    """相遇：求另一车的速度"""
    v1, v2, t, d = _meet_case()
    return mk("input",
              f"甲、乙两地相距 {d} 千米，两车同时相向而行，{t} 小时后相遇，"
              f"其中甲车每小时行 {v1} 千米，乙车每小时行（ ）千米",
              v2,
              "路程和除以时间就是两车的速度和。",
              "先求速度和，再减去甲车的速度。",
              f"速度和＝{d} ÷ {t}＝{v1 + v2}（千米），"
              f"乙车速度＝{v1 + v2} － {v1}＝{v2}（千米）",
              lv=lv)


def f_meet_speed_a(lv=2):
    """相遇：求甲车的速度"""
    v1, v2, t, d = _meet_case()
    return mk("input",
              f"两车从相距 {d} 千米的两地同时出发相向而行，{t} 小时后相遇，"
              f"乙车每小时行 {v2} 千米，甲车每小时行（ ）千米",
              v1,
              "路程和除以时间就是两车的速度和。",
              "先求速度和，再减去乙车的速度。",
              f"速度和＝{d} ÷ {t}＝{v1 + v2}（千米），"
              f"甲车速度＝{v1 + v2} － {v2}＝{v1}（千米）",
              lv=lv)


def f_meet_time2(lv=2):
    """相遇：求相遇时间（另一个说法）"""
    v1, v2, t, d = _meet_case()
    return mk("input",
              f"甲、乙两地相距 {d} 千米，两车同时从两地相向而行，"
              f"甲车每小时行 {v1} 千米，乙车每小时行 {v2} 千米，"
              f"（ ）小时后两车相遇",
              t,
              "两车每小时的共同路程就是速度和。",
              "路程和除以速度和就是相遇时间。",
              f"速度和＝{v1} ＋ {v2}＝{v1 + v2}（千米），"
              f"相遇时间＝{d} ÷ {v1 + v2}＝{t}（小时）",
              lv=lv)


def f_meet_remain2(lv=3):
    """相遇：相遇前还剩多少（多步）"""
    v1, v2, t, d = _meet_case()
    return mk("input",
              f"两车从相距 {d + 300} 千米的两地同时出发相向而行，"
              f"甲车每小时行 {v1} 千米，乙车每小时行 {v2} 千米，"
              f"{t} 小时后两车相距（ ）千米",
              300,
              "先算两车一共走了多少，再和总路程比。",
              "路程和减去已经走过的路程。",
              f"已走路程＝（{v1} ＋ {v2}）× {t}＝{d}（千米），"
              f"还相距 {d + 300} － {d}＝300（千米）",
              lv=lv)


def f_meet_time_choice2(lv=3):
    """相遇：求相遇时间（选择）"""
    v1, v2, t, d = _meet_case()
    return _num_choice(
        f"甲、乙两人分别从相距 {d} 米的两地同时出发相向而行，"
        f"甲每分走 {v1} 米，乙每分走 {v2} 米，（ ）分钟后两人相遇",
        t,
        [t + 1, t - 2, t + 2],
        "两人每分一共走近多少，是速度和。",
        "先求每分靠近的距离，再用总路程去除。",
        f"速度和＝{v1} ＋ {v2}＝{v1 + v2}（米），"
        f"相遇时间＝{d} ÷ {v1 + v2}＝{t}（分钟）",
        lv=lv)


def f_meet_long(lv=3):
    """相遇：路程和与速度（多步）"""
    v1, v2, t, d = _meet_case()
    return mk("input",
              f"甲、乙两地相距 {d} 千米，两车同时从两地相向而行，"
              f"甲车每小时行 {v1} 千米，乙车每小时行 {v2} 千米，"
              f"{t} 小时后相遇，甲车比乙车多行（ ）千米",
              abs(v1 - v2) * t,
              "两车行驶的时间相同，速度差乘时间就是路程差。",
              "先算每小时多行多少，再乘行驶的时间。",
              f"甲车每小时多行 {v1} － {v2}＝{abs(v1 - v2)}（千米），"
              f"{abs(v1 - v2)} × {t}＝{abs(v1 - v2) * t}（千米）",
              lv=lv)


# ================================================================ 相背而行的问题
def f_back_same(lv=1):
    """同地背向而行"""
    v1 = rng.randint(40, 80)
    v2 = rng.randint(40, 80)
    t = rng.randint(5, 15)
    return mk("input",
              f"两人从同一个地点同时背向而行，甲每分走 {v1} 米，乙每分走 {v2} 米，"
              f"{t} 分钟后两人相距（ ）米",
              (v1 + v2) * t,
              "背向而行时，两人之间的距离越来越大。",
              "每分两人一共分开多少，再乘时间。",
              f"速度和＝{v1} ＋ {v2}＝{v1 + v2}（米），"
              f"两人相距 {v1 + v2} × {t}＝{(v1 + v2) * t}（米）",
              lv=lv)


def f_back_speed_sum(lv=1):
    """背向而行：求速度和"""
    v1 = rng.randint(40, 80)
    v2 = rng.randint(40, 80)
    t = rng.randint(5, 12)
    d = (v1 + v2) * t
    return mk("input",
              f"两人从同一个地点同时背向而行，{t} 小时后相距 {d} 千米，"
              f"两人的速度和是每小时（ ）千米",
              v1 + v2,
              "背向而行时，路程和就是两人分开的距离。",
              "路程和除以时间就是速度和。",
              f"速度和＝路程和 ÷ 时间＝{d} ÷ {t}＝{v1 + v2}（千米）",
              lv=lv)


def f_back_speed_b(lv=2):
    """背向而行：求另一人的速度"""
    v1 = rng.randint(40, 80)
    v2 = rng.randint(40, 80)
    t = rng.randint(5, 12)
    d = (v1 + v2) * t
    return mk("input",
              f"两人从同一个地点同时背向而行，{t} 小时后相距 {d} 千米，"
              f"甲每小时走 {v1} 千米，乙每小时行（ ）千米",
              v2,
              "路程和除以时间就是速度和。",
              "先求速度和，再减去甲的速度。",
              f"速度和＝{d} ÷ {t}＝{v1 + v2}（千米），"
              f"乙每小时行 {v1 + v2} － {v1}＝{v2}（千米）",
              lv=lv)


def f_back_choice(lv=1):
    """背向而行：速度和（选择）"""
    v1 = rng.randint(40, 80)
    v2 = rng.randint(40, 80)
    t = rng.randint(5, 12)
    d = (v1 + v2) * t
    return _num_choice(
        f"两人同时背向而行，{t} 分钟后相距 {d} 米，两人的速度和是每分（ ）米",
        v1 + v2,
        [v1 + v2 + 5, v1 + v2 - 5, v1 + v2 + 10],
        "两人每分一共分开多少，是速度和。",
        "路程和除以时间就是速度和。",
        f"速度和＝{d} ÷ {t}＝{v1 + v2}（米）",
        lv=lv)


def f_back_car(lv=2):
    """背向而行：两车"""
    v1 = rng.randint(60, 90)
    v2 = rng.randint(60, 90)
    t = rng.randint(3, 9)
    return mk("input",
              f"两车从同一个车站同时背向而行，一辆每小时行 {v1} 千米，"
              f"另一辆每小时行 {v2} 千米，{t} 小时后两车相距（ ）千米",
              (v1 + v2) * t,
              "背向而行，两车之间的距离越来越远。",
              "先求两车每小时一共行多少，再乘时间。",
              f"速度和＝{v1} ＋ {v2}＝{v1 + v2}（千米），"
              f"两车相距 {v1 + v2} × {t}＝{(v1 + v2) * t}（千米）",
              lv=lv)


def f_back_two_place(lv=3):
    """两地背向而行：距离变化"""
    v1 = rng.randint(40, 80)
    v2 = rng.randint(40, 80)
    t = rng.randint(4, 10)
    d0 = rng.randint(200, 600)
    return mk("input",
              f"两人同时从相距 {d0} 米的两地背向而行，"
              f"甲每分走 {v1} 米，乙每分走 {v2} 米，{t} 分钟后两人相距（ ）米",
              d0 + (v1 + v2) * t,
              "背向而行，两人的距离会越拉越大。",
              "先算两人一共分开了多少，再加上原来的距离。",
              f"速度和＝{v1} ＋ {v2}＝{v1 + v2}（米），"
              f"两人相距 {d0} ＋ {v1 + v2} × {t}＝{d0 + (v1 + v2) * t}（米）",
              lv=lv)


def f_back_min(lv=3):
    """背向而行：长距离"""
    v1 = rng.randint(50, 85)
    v2 = rng.randint(50, 85)
    t = rng.randint(10, 20)
    return mk("input",
              f"小明和小红从同一个地点同时背向而行，小明每分走 {v1} 米，"
              f"小红每分走 {v2} 米，{t} 分钟后两人相距（ ）米",
              (v1 + v2) * t,
              "背向而行，两人分开的距离是速度和乘时间。",
              "先求每分一共分开多少。",
              f"速度和＝{v1} ＋ {v2}＝{v1 + v2}（米），"
              f"两人相距 {v1 + v2} × {t}＝{(v1 + v2) * t}（米）",
              lv=lv)


def f_back_speed_sum2(lv=3):
    """背向而行：求速度和（多步）"""
    v1 = rng.randint(40, 80)
    v2 = rng.randint(40, 80)
    t = rng.randint(5, 12)
    d = (v1 + v2) * t
    return mk("input",
              f"两人背向而行，{t} 小时后相距 {d} 千米，"
              f"两人的速度和是每小时（ ）千米",
              v1 + v2,
              "路程和除以时间就是速度和。",
              "背向而行时路程和就是两人分开的距离。",
              f"速度和＝{d} ÷ {t}＝{v1 + v2}（千米）",
              lv=lv)


def f_back_car2(lv=3):
    """背向而行：两车（多步）"""
    v1 = rng.randint(60, 90)
    v2 = rng.randint(60, 90)
    t = rng.randint(3, 9)
    return mk("input",
              f"两车从同一个车站背向而行，一辆每小时行 {v1} 千米，"
              f"另一辆每小时行 {v2} 千米，{t} 小时后两车相距（ ）千米",
              (v1 + v2) * t,
              "两车背向而行，距离越拉越远。",
              "先求两车每小时一共行多少。",
              f"速度和＝{v1} ＋ {v2}＝{v1 + v2}（千米），"
              f"两车相距 {v1 + v2} × {t}＝{(v1 + v2) * t}（千米）",
              lv=lv)


# ================================================================ 环形跑道问题
def _circle_case():
    """环形跑道：返回 (c, v1, v2, t)，c=(v1+v2)*t"""
    while True:
        c = rng.choice([200, 300, 400, 600, 800, 1000, 1200])
        v1 = rng.randint(40, 120)
        v2 = rng.randint(40, 120)
        if c % (v1 + v2) == 0:
            return c, v1, v2, c // (v1 + v2)


def f_circle_time(lv=1):
    """环形跑道：相遇时间"""
    c, v1, v2, t = _circle_case()
    return mk("input",
              f"环形跑道一圈 {c} 米，两人从同一地点反向跑，"
              f"甲每分跑 {v1} 米，乙每分跑 {v2} 米，两人相遇一次要用（ ）分钟",
              t,
              "同地反向跑，相遇一次两人合跑一圈。",
              "每分两人一共跑多少，再和跑道一圈比。",
              f"速度和＝{v1} ＋ {v2}＝{v1 + v2}（米），"
              f"相遇时间＝{c} ÷ {v1 + v2}＝{t}（分钟）",
              lv=lv)


def f_circle_time2(lv=1):
    """环形跑道：相遇时间（另一个说法）"""
    c = rng.choice([200, 400, 600, 800, 1200])
    v = rng.choice([50, 100, 150])
    if c % v:
        c, v = 400, 50
    return mk("input",
              f"环形跑道一圈 {c} 米，两人同地反向跑，每分共跑 {v} 米，"
              f"相遇一次要（ ）分钟",
              c // v,
              "同地反向跑，相遇一次两人合跑一圈。",
              "用跑道一圈的长度除以每分共跑的距离。",
              f"相遇时间＝{c} ÷ {v}＝{c // v}（分钟）",
              lv=lv)


def f_circle_choice(lv=1):
    """环形跑道：相遇时间（选择）"""
    c, v1, v2, t = _circle_case()
    return _num_choice(
        f"环形跑道一圈 {c} 米，两人同地反向跑，甲每分跑 {v1} 米，"
        f"乙每分跑 {v2} 米，相遇一次要（ ）分钟",
        t,
        [t + 1, t - 1, t + 2],
        "同地反向跑，相遇一次两人合跑一圈。",
        "用一圈的长度除以每分共跑的距离。",
        f"相遇时间＝{c} ÷（{v1} ＋ {v2}）＝{t}（分钟）",
        lv=lv)


def f_circle_run_a(lv=2):
    """环形跑道：相遇时甲跑了多少"""
    c, v1, v2, t = _circle_case()
    return mk("input",
              f"环形跑道一圈 {c} 米，甲每分跑 {v1} 米，乙每分跑 {v2} 米，"
              f"两人同地反向跑，相遇时甲跑了（ ）米",
              v1 * t,
              "相遇一次两人合跑一圈，用时相同。",
              "先求相遇用了几分钟，再乘甲每分跑的距离。",
              f"相遇时间＝{c} ÷ {v1 + v2}＝{t}（分钟），"
              f"甲跑了 {v1} × {t}＝{v1 * t}（米）",
              lv=lv)


def f_circle_run_b(lv=2):
    """环形跑道：相遇时乙跑了多少"""
    c, v1, v2, t = _circle_case()
    return mk("input",
              f"环形跑道一圈 {c} 米，两人同地反向跑，甲每分跑 {v1} 米，"
              f"乙每分跑 {v2} 米，相遇时乙跑了（ ）米",
              v2 * t,
              "相遇一次两人合跑一圈，用时相同。",
              "先求相遇用了几分钟，再乘乙每分跑的距离。",
              f"相遇时间＝{c} ÷ {v1 + v2}＝{t}（分钟），"
              f"乙跑了 {v2} × {t}＝{v2 * t}（米）",
              lv=lv)


def f_circle_sum(lv=2):
    """环形跑道：相遇时合跑"""
    c, v1, v2, t = _circle_case()
    return mk("input",
              f"环形跑道一圈 {c} 米，两车同地反向行驶，每分共行 {v1 + v2} 米，"
              f"相遇时两车合跑了（ ）米",
              c,
              "同地反向跑，相遇一次两人合跑一圈。",
              "相遇一次合跑的长度就是跑道一圈的长度。",
              f"相遇时间＝{c} ÷ {v1 + v2}＝{t}（分钟），"
              f"合跑 {c} 米正好是一圈",
              lv=lv)


def f_circle_speed_b(lv=3):
    """环形跑道：求另一人的速度"""
    c, v1, v2, t = _circle_case()
    return mk("input",
              f"环形跑道一圈 {c} 米，两人同地反向跑，相遇一次要 {t} 分钟，"
              f"甲每分跑 {v1} 米，乙每分跑（ ）米",
              v2,
              "相遇一次两人合跑一圈。",
              "先用一圈的长度求出每分共跑多少。",
              f"每分共跑 {c} ÷ {t}＝{v1 + v2}（米），"
              f"乙每分跑 {v1 + v2} － {v1}＝{v2}（米）",
              lv=lv)


def f_circle_lap(lv=3):
    """环形跑道：合跑几圈"""
    c = rng.choice([400, 600, 800, 1200])
    v = rng.choice([50, 100, 150])
    t = c // v
    return mk("input",
              f"环形跑道一圈 {c} 米，两人同地反向跑，每分共跑 {v} 米，"
              f"相遇一次两人合跑（ ）圈",
              1,
              "同地反向跑，相遇一次正好合跑一圈。",
              "用每分共跑的路程乘相遇时间，和一圈比一比。",
              f"相遇时间＝{c} ÷ {v}＝{t}（分钟），"
              f"合跑 {v} × {t}＝{c}（米），正好是一圈",
              lv=lv)


def f_circle_time3(lv=3):
    """环形跑道：相遇时间（多步）"""
    c, v1, v2, t = _circle_case()
    return mk("input",
              f"环形跑道一圈 {c} 米，甲每分跑 {v1} 米，乙每分跑 {v2} 米，"
              f"两人同地反向跑，相遇一次要用（ ）分钟",
              t,
              "同地反向跑，相遇一次两人合跑一圈。",
              "每分两人一共跑多少，用一圈去除。",
              f"速度和＝{v1} ＋ {v2}＝{v1 + v2}（米），"
              f"相遇时间＝{c} ÷ {v1 + v2}＝{t}（分钟）",
              lv=lv)


def f_circle_run_a2(lv=3):
    """环形跑道：相遇时甲跑了多少（多步）"""
    c, v1, v2, t = _circle_case()
    return mk("input",
              f"环形跑道一圈 {c} 米，两人同地反向跑，甲每分跑 {v1} 米，"
              f"乙每分跑 {v2} 米，相遇时甲跑了（ ）米",
              v1 * t,
              "相遇一次两人合跑一圈，两人用的时间相同。",
              "先求相遇时间，再求甲跑的路程。",
              f"相遇时间＝{c} ÷ {v1 + v2}＝{t}（分钟），"
              f"甲跑了 {v1} × {t}＝{v1 * t}（米）",
              lv=lv)


# ================================================================ 相遇问题的应用
def f_coop_days(lv=1):
    """合作完成工程"""
    t1 = rng.choice([6, 8, 9, 12, 15])
    t2 = rng.choice([3, 4, 5, 6, 10])
    while t1 * t2 % (t1 + t2) != 0:
        t2 += 1
    ans = t1 * t2 // (t1 + t2)
    return mk("input",
              f"一项工程，甲队单独做 {t1} 天完成，乙队单独做 {t2} 天完成，"
              f"两队合做（ ）天完成",
              ans,
              "两队合做，每天完成的工作合起来比哪一队单独做都快。",
              "先算出两队合做一天完成整个工程的几分之几。",
              f"甲队每天完成 1÷{t1}，乙队每天完成 1÷{t2}，"
              f"两队合做每天完成 1÷{t1} ＋ 1÷{t2}＝{t1 + t2}÷{t1 * t2}，"
              f"所以合做 {t1 * t2} ÷ {t1 + t2}＝{ans}（天）",
              lv=lv)


def f_coop_tons(lv=1):
    """合作运货"""
    v1 = rng.randint(4, 12)
    v2 = rng.randint(4, 12)
    t = rng.randint(4, 9)
    return mk("input",
              f"一批货物，甲车每小时运 {v1} 吨，乙车每小时运 {v2} 吨，"
              f"两车同时运，{t} 小时共运（ ）吨",
              (v1 + v2) * t,
              "两车同时运，每小时运的吨数合起来。",
              "先求每小时一共运多少，再乘时间。",
              f"每小时共运 {v1} ＋ {v2}＝{v1 + v2}（吨），"
              f"{v1 + v2} × {t}＝{(v1 + v2) * t}（吨）",
              lv=lv)


def f_coop_choice(lv=1):
    """合作：求效率"""
    v = rng.randint(8, 30)
    t = rng.randint(3, 9)
    p = v * t
    return _num_choice(
        f"两台机器同时生产，{t} 小时共生产 {p} 个零件，"
        f"两台机器每小时一共生产（ ）个",
        v,
        [v + 2, v - 2, v + 5],
        "共生产的个数除以时间，就是每小时一共生产多少。",
        "效率和乘时间等于工作总量。",
        f"每小时一共生产 {p} ÷ {t}＝{v}（个）",
        lv=lv)


def f_coop_road(lv=1):
    """合作修路"""
    v1 = rng.randint(20, 40)
    v2 = rng.randint(20, 40)
    t = rng.randint(4, 9)
    return mk("input",
              f"修一条路，甲队每天修 {v1} 米，乙队每天修 {v2} 米，"
              f"两队合修 {t} 天共修（ ）米",
              (v1 + v2) * t,
              "两队合修，每天修的长度和起来。",
              "先求每天一共修多少，再乘天数。",
              f"每天共修 {v1} ＋ {v2}＝{v1 + v2}（米），"
              f"{v1 + v2} × {t}＝{(v1 + v2) * t}（米）",
              lv=lv)


def f_coop_days2(lv=2):
    """合作完成工程（另一组数）"""
    t1 = rng.choice([6, 8, 9, 12, 15])
    t2 = rng.choice([3, 4, 5, 6, 10])
    while t1 * t2 % (t1 + t2) != 0:
        t2 += 1
    ans = t1 * t2 // (t1 + t2)
    return mk("input",
              f"工程由甲、乙两队合作完成，甲队单独做 {t1} 天完成，"
              f"乙队单独做 {t2} 天完成，两队合做（ ）天完成",
              ans,
              "合做一天完成的工作比哪一队单独做都多。",
              "把一天的效率先加起来，再看几天完成。",
              f"两队合做一天完成 1÷{t1} ＋ 1÷{t2}＝{t1 + t2}÷{t1 * t2}，"
              f"所以合做 {t1 * t2} ÷ {t1 + t2}＝{ans}（天）",
              lv=lv)


def f_coop_roll(lv=2):
    """合作压路"""
    v1 = rng.randint(6, 20)
    v2 = rng.randint(6, 20)
    t = rng.randint(3, 9)
    return mk("input",
              f"两台压路机同时压路，一台每小时压 {v1} 千米，"
              f"另一台每小时压 {v2} 千米，{t} 小时共压（ ）千米",
              (v1 + v2) * t,
              "两台一起压，每小时压的千米数合起来。",
              "先求每小时一共压多少，再乘时间。",
              f"每小时共压 {v1} ＋ {v2}＝{v1 + v2}（千米），"
              f"{v1 + v2} × {t}＝{(v1 + v2) * t}（千米）",
              lv=lv)


def f_coop_group(lv=2):
    """两个小组合作"""
    v = rng.randint(8, 30)
    t = rng.randint(4, 9)
    return mk("input",
              f"两个小组同时完成一批零件，每小时共做 {v} 个，"
              f"{t} 小时共完成（ ）个",
              v * t,
              "每小时做的个数乘时间就是总数。",
              "效率和乘时间等于工作总量。",
              f"{v} × {t}＝{v * t}（个）",
              lv=lv)


def f_coop_print(lv=2):
    """合作打印"""
    v1 = rng.randint(5, 15)
    v2 = rng.randint(5, 15)
    t = rng.randint(3, 8)
    return mk("input",
              f"打印一批文件，甲每小时打 {v1} 页，乙每小时打 {v2} 页，"
              f"两人合打 {t} 小时共打（ ）页",
              (v1 + v2) * t,
              "两人合打，每小时打的页数合起来。",
              "先求每小时一共打多少页。",
              f"每小时共打 {v1} ＋ {v2}＝{v1 + v2}（页），"
              f"{v1 + v2} × {t}＝{(v1 + v2) * t}（页）",
              lv=lv)


def f_coop_days3(lv=3):
    """合作完成工程（多步）"""
    t1 = rng.choice([6, 8, 9, 12, 15])
    t2 = rng.choice([3, 4, 5, 6, 10])
    while t1 * t2 % (t1 + t2) != 0:
        t2 += 1
    ans = t1 * t2 // (t1 + t2)
    return mk("input",
              f"一项工程，甲队单独做 {t1} 天完成，乙队单独做 {t2} 天完成，"
              f"两队合做（ ）天能完成",
              ans,
              "合做一天完成的工作，比哪一队单独做一天都多。",
              "把两队一天的效率加在一起，再看几天能完成。",
              f"两队合做一天完成 1÷{t1} ＋ 1÷{t2}＝{t1 + t2}÷{t1 * t2}，"
              f"所以合做 {t1 * t2} ÷ {t1 + t2}＝{ans}（天）",
              lv=lv)


def f_coop_tons2(lv=3):
    """合作运货（多步）"""
    v1 = rng.randint(6, 18)
    v2 = rng.randint(6, 18)
    t = rng.randint(5, 9)
    return mk("input",
              f"两车同时运货，甲车每小时运 {v1} 吨，乙车每小时运 {v2} 吨，"
              f"运了 {t} 小时共运（ ）吨",
              (v1 + v2) * t,
              "两车同时运，每小时的运量合起来。",
              "先求每小时一共运多少吨。",
              f"每小时共运 {v1} ＋ {v2}＝{v1 + v2}（吨），"
              f"{v1 + v2} × {t}＝{(v1 + v2) * t}（吨）",
              lv=lv)


def f_coop_choice2(lv=3):
    """合作修路（选择）"""
    v1 = rng.randint(20, 40)
    v2 = rng.randint(20, 40)
    t = rng.randint(3, 8)
    total = (v1 + v2) * t
    return _num_choice(
        f"两个队合修一条路，甲队每天修 {v1} 米，乙队每天修 {v2} 米，"
        f"合修 {t} 天共修（ ）米",
        total,
        [v1 * t, v2 * t, total - v1],
        "两队合修，每天修的长度和起来。",
        "先求每天一共修多少，再乘天数。",
        f"每天共修 {v1} ＋ {v2}＝{v1 + v2}（米），"
        f"{v1 + v2} × {t}＝{total}（米）",
        lv=lv)


def f_coop_parts(lv=3):
    """两个车间合作"""
    v1 = rng.randint(10, 30)
    v2 = rng.randint(10, 30)
    t = rng.randint(4, 9)
    return mk("input",
              f"两个车间同时生产一种零件，甲车间每小时生产 {v1} 个，"
              f"乙车间每小时生产 {v2} 个，{t} 小时共生产（ ）个零件",
              (v1 + v2) * t,
              "两个车间同时生产，每小时生产的个数合起来。",
              "先求每小时一共生产多少个。",
              f"每小时共生产 {v1} ＋ {v2}＝{v1 + v2}（个），"
              f"{v1 + v2} × {t}＝{(v1 + v2) * t}（个）",
              lv=lv)


def f_coop_eff(lv=3):
    """合作：求效率（多步）"""
    v1 = rng.randint(4, 12)
    v2 = rng.randint(4, 12)
    t = rng.randint(4, 8)
    total = (v1 + v2) * t
    return mk("input",
              f"甲、乙两人同时加工一批零件，甲每小时加工 {v1} 个，"
              f"乙每小时加工 {v2} 个，{t} 小时共加工（ ）个零件",
              total,
              "两人同时加工，每小时的个数合起来。",
              "先求每小时一共加工多少个。",
              f"每小时共加工 {v1} ＋ {v2}＝{v1 + v2}（个），"
              f"{v1 + v2} × {t}＝{total}（个）",
              lv=lv)


# ================================================================ 运算律的整理
def f_law_add_comm(lv=1):
    return _text_choice(
        "下面各式中，正确的加法交换律是（ ）",
        "a＋b＝b＋a",
        ["a×b＝b×a", "（a＋b）＋c＝a＋（b＋c）", "（a＋b）×c＝a×c＋b×c"],
        "两个数相加，交换加数的位置，和会不会变。",
        "抓住「交换加数位置」这个特点。",
        "两个数相加交换加数的位置和不变，是加法交换律",
        lv=lv)


def f_law_add_assoc(lv=1):
    return _text_choice(
        "下面各式中，能表示加法结合律的是（ ）",
        "（a＋b）＋c＝a＋（b＋c）",
        ["a＋b＝b＋a", "a×b＝b×a", "（a×b）×c＝a×（b×c）"],
        "三个数相加，改变运算顺序，和会不会变。",
        "抓住「三个数相加」和「改变顺序」这两个特点。",
        "三个数相加先加前两个或后两个和不变，是加法结合律",
        lv=lv)


def f_law_mul_comm(lv=1):
    return _text_choice(
        "下面各式中，正确的乘法交换律是（ ）",
        "a×b＝b×a",
        ["a＋b＝b＋a", "（a×b）×c＝a×（b×c）", "（a＋b）×c＝a×c＋b×c"],
        "两个数相乘，交换乘数的位置，积会不会变。",
        "抓住「交换乘数位置」这个特点。",
        "两个数相乘交换乘数的位置积不变，是乘法交换律",
        lv=lv)


def f_law_mul_assoc(lv=1):
    return _text_choice(
        "下面各式中，正确的乘法结合律是（ ）",
        "（a×b）×c＝a×（b×c）",
        ["a×b＝b×a", "（a＋b）＋c＝a＋（b＋c）", "（a＋b）×c＝a×c＋b×c"],
        "三个数相乘，改变运算顺序，积会不会变。",
        "抓住「三个数相乘」这个特点。",
        "三个数相乘改变运算顺序积不变，是乘法结合律",
        lv=lv)


def f_law_mul_distrib(lv=2):
    return _text_choice(
        "下面各式中，正确的乘法分配律是（ ）",
        "（a＋b）×c＝a×c＋b×c",
        ["（a×b）×c＝a×（b×c）", "a＋b＝b＋a", "a×b＝b×a"],
        "两个数的和乘一个数，能不能换一种算法。",
        "抓住「和乘一个数」这个特点。",
        "两个数的和乘一个数等于分别乘再相加，是乘法分配律",
        lv=lv)


def f_law_same_add(lv=2):
    return _text_choice(
        "下面各式中，与 a＋b＝b＋a 意思相同的是（ ）",
        "a＋b＝b＋a",
        ["（a＋b）＋c＝a＋（b＋c）", "a×b＝b×a", "（a＋b）×c＝a×c＋b×c"],
        "想一想交换两个加数位置说的是哪条运算律。",
        "五条运算律各有各的样子，别弄混。",
        "a＋b＝b＋a 是加法交换律，和题目说的意思相同",
        lv=lv)


def f_law_same_mul_assoc(lv=2):
    return _text_choice(
        "下面各式中，与（a×b）×c＝a×（b×c）意思相同的是（ ）",
        "（a×b）×c＝a×（b×c）",
        ["a×b＝b×a", "（a＋b）×c＝a×c＋b×c", "a＋b＝b＋a"],
        "想一想三个数相乘改变运算顺序说的是哪条运算律。",
        "结合律说的是三个数相乘时的运算顺序。",
        "（a×b）×c＝a×（b×c）是乘法结合律，与题目意思相同",
        lv=lv)


def f_law_rev(lv=2):
    return _text_choice(
        "下面各式中，正确的分配律变形是（ ）",
        "a×c＋b×c＝（a＋b）×c",
        ["（a＋b）×c＝a×c＋b×c", "a＋b＝b＋a", "a×b＝b×a"],
        "反过来用分配律：两个乘法里相同的因数提出来。",
        "分配律可以正着用，也可以反着用。",
        "把两个乘法算式中的相同因数提出来，是乘法分配律的变形",
        lv=lv)


def f_law_same_mul_comm(lv=3):
    return _text_choice(
        "下面各式中，与 a×b＝b×a 意思相同的是（ ）",
        "a×b＝b×a",
        ["（a＋b）×c＝a×c＋b×c", "（a＋b）＋c＝a＋（b＋c）",
         "（a×b）×c＝a×（b×c）"],
        "想一想交换两个乘数位置说的是哪条运算律。",
        "五条运算律各有各的样子，别弄混。",
        "a×b＝b×a 是乘法交换律，与题目说的意思相同",
        lv=lv)


def f_law_same_add_assoc(lv=3):
    return _text_choice(
        "下面各式中，与（a＋b）＋c＝a＋（b＋c）意思相同的是（ ）",
        "（a＋b）＋c＝a＋（b＋c）",
        ["a＋b＝b＋a", "a×b＝b×a", "（a×b）×c＝a×（b×c）"],
        "想一想三个数相加改变运算顺序说的是哪条运算律。",
        "结合律说的是三个数相加时的运算顺序。",
        "（a＋b）＋c＝a＋（b＋c）是加法结合律，与题目意思相同",
        lv=lv)


def f_law_rev2(lv=3):
    return _text_choice(
        "下面各式中，表示乘法分配律的变形的是（ ）",
        "a×c＋b×c＝（a＋b）×c",
        ["（a＋b）×c＝a×c＋b×c", "（a＋b）＋c＝a＋（b＋c）", "a＋b＝b＋a"],
        "分配律反过来用，就是把相同因数提出来。",
        "想一想哪一个式子是把相同因数提到括号外面。",
        "a×c＋b×c＝（a＋b）×c 是乘法分配律的变形",
        lv=lv)


def f_law_wrong(lv=3):
    return _text_choice(
        "下面各式中，错误的是（ ）",
        "（a×b）×c＝a×（b＋c）",
        ["a＋b＝b＋a", "（a＋b）＋c＝a＋（b＋c）", "a×b＝b×a"],
        "结合律说的是三个数相乘改变运算顺序。",
        "逐个检查一下每个等式是不是成立。",
        "（a×b）×c＝a×（b＋c）是错的，"
        "正确的是（a×b）×c＝a×（b×c）",
        lv=lv)


def f_law_sum_mul(lv=3):
    return _text_choice(
        "下面各式中，把两个数的和与一个数相乘的那一条运算律用字母表示是（ ）",
        "（a＋b）×c＝a×c＋b×c",
        ["a＋b＝b＋a", "（a＋b）＋c＝a＋（b＋c）", "（a×b）×c＝a×（b×c）"],
        "想一想哪一条运算律说的是「和乘一个数」。",
        "分配律说的是两个数的和乘一个数。",
        "乘法分配律用字母表示是（a＋b）×c＝a×c＋b×c",
        lv=lv)


# ================================================================ 简便计算的易错点
def f_err_99_add(lv=1):
    """45×99＋45 要看成 45×100"""
    a = rng.choice([45, 36, 24, 18, 27])
    return mk("input",
              f"简便计算：{a} × 99 ＋ {a} ＝（ ）",
              a * 100,
              "后面那个数可以看成乘一。",
              "用分配律把相同的因数提出来。",
              f"{a} × 99 ＋ {a}× 1＝{a} ×（99 ＋ 1）＝{a} × 100＝{a * 100}",
              lv=lv)


def f_err_25_4_17(lv=1):
    """25×4×17 一类的简便计算"""
    a = rng.choice([25, 125])
    b = 4 if a == 25 else 8
    c = rng.randint(6, 39)
    return mk("input",
              f"简便计算：{a} × {b} × {c} ＝（ ）",
              a * b * c,
              "先看能不能凑成整百整千。",
              "把能凑整的两个乘数先相乘。",
              f"（{a} × {b}）× {c}＝{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_err_125_8_7(lv=1):
    """125×8×7 一类的简便计算"""
    a = rng.choice([125, 25])
    b = 8 if a == 125 else 4
    c = rng.randint(6, 39)
    return mk("input",
              f"用简便方法计算：{a} × {b} × {c} ＝（ ）",
              a * b * c,
              "先看能不能凑成整百整千。",
              "把能凑整的两个乘数先相乘。",
              f"（{a} × {b}）× {c}＝{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_err_best(lv=1):
    """45×99＋45 的简便方法"""
    a = rng.choice([45, 36, 24, 18, 27])
    return _text_choice(
        f"简便计算 {a} × 99 ＋ {a} 时，最简便的方法是（ ）",
        f"{a}×（99 ＋ 1）",
        [f"{a}×（99 － 1）", f"99×（{a} ＋ {a}）", f"{a}×99＋{a}×1"],
        "后面那个数可以看成乘一。",
        "用分配律把相同的因数提出来。",
        f"{a} × 99 ＋ {a}× 1＝{a} ×（99 ＋ 1）＝{a} × 100＝{a * 100}",
        lv=lv)


def f_err_99_45_1(lv=2):
    """99×45＋45×1"""
    a = rng.choice([45, 36, 24, 18, 27])
    return mk("input",
              f"简便计算：99 × {a} ＋ {a} × 1 ＝（ ）",
              a * 100,
              "两个乘法里有相同的因数。",
              "把相同因数提出来，再看两个因数的和。",
              f"99 × {a} ＋ {a} × 1＝{a} ×（99 ＋ 1）＝{a} × 100＝{a * 100}",
              lv=lv)


def f_err_25_4_8(lv=2):
    """25×4×8"""
    a = rng.choice([25, 125])
    b = 4 if a == 25 else 8
    c = rng.choice([8, 6, 12])
    return mk("input",
              f"用运算律简便计算：{a} × {b} × {c} ＝（ ）",
              a * b * c,
              "先看能不能凑成整百整千。",
              "把能凑整的两个乘数先相乘。",
              f"（{a} × {b}）× {c}＝{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_err_best2(lv=2):
    """25×4×17 的最简便算法"""
    a = rng.choice([25, 125])
    b = 4 if a == 25 else 8
    c = rng.randint(6, 39)
    return _text_choice(
        f"简便计算 {a} × {b} × {c} 时，最简便的算法是（ ）",
        f"（{a} × {b}）× {c}",
        [f"{a} ×（{b} × {c}）", f"（{a} × {c}）× {b}", f"从左往右依次算 {a} × {b} × {c}"],
        "先看哪两个数相乘能凑成整百整千。",
        "运算顺序可以灵活安排。",
        f"（{a} × {b}）＝{a * b}，正好是整百整千数，先算这两个最简便",
        lv=lv)


def f_err_125_8_12(lv=2):
    """125×8×12"""
    a = rng.choice([125, 25])
    b = 8 if a == 125 else 4
    c = rng.randint(10, 19)
    return mk("input",
              f"简便计算下面各题：{a} × {b} × {c} ＝（ ）",
              a * b * c,
              "先看能不能凑成整百整千。",
              "把能凑整的两个乘数先相乘。",
              f"（{a} × {b}）× {c}＝{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_err_36_99(lv=3):
    """36×99＋36"""
    a = rng.choice([36, 24, 18, 27, 45])
    return mk("input",
              f"用简便方法计算：{a} × 99 ＋ {a} ＝（ ）",
              a * 100,
              "后面那个数可以看成乘一。",
              "用分配律把相同的因数提出来。",
              f"{a} × 99 ＋ {a}× 1＝{a} ×（99 ＋ 1）＝{a} × 100＝{a * 100}",
              lv=lv)


def f_err_125_8_13(lv=3):
    """125×8×13"""
    a = rng.choice([125, 25])
    b = 8 if a == 125 else 4
    c = rng.randint(11, 19)
    return mk("input",
              f"用乘法结合律简算：{a} × {b} × {c} ＝（ ）",
              a * b * c,
              "先看能不能凑成整百整千。",
              "把能凑整的两个乘数先相乘。",
              f"（{a} × {b}）× {c}＝{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_err_right(lv=3):
    """辨析：哪一步算对了"""
    return _text_choice(
        "下面各式中，计算结果正确的是（ ）",
        "45×99＋45＝4500",
        ["45×99＋45＝4410", "99×45＋45＝4950", "45×99＋45＝4455"],
        "用分配律把相同因数提出来，再看两个因数的和。",
        "算的时候要把每个等式都算对。",
        "45 × 99 ＋ 45× 1＝45 ×（99 ＋ 1）＝45 × 100＝4500",
        lv=lv)


def f_err_48_99(lv=3):
    """48×99＋48"""
    a = rng.choice([48, 36, 24, 18, 27])
    return mk("input",
              f"用运算律简便计算：{a} × 99 ＋ {a} ＝（ ）",
              a * 100,
              "后面那个数可以看成乘一。",
              "用分配律把相同的因数提出来。",
              f"{a} × 99 ＋ {a}× 1＝{a} ×（99 ＋ 1）＝{a} × 100＝{a * 100}",
              lv=lv)


def f_err_25_4_18(lv=3):
    """25×4×18"""
    a = rng.choice([25, 125])
    b = 4 if a == 25 else 8
    c = rng.randint(16, 19)
    return mk("input",
              f"用乘法交换律简算：{a} × {b} × {c} ＝（ ）",
              a * b * c,
              "先看能不能凑成整百整千。",
              "把能凑整的两个乘数先相乘。",
              f"（{a} × {b}）× {c}＝{a * b} × {c}＝{a * b * c}",
              lv=lv)


# ================================================================ 补充题型
_ROUND_PAIRS = [(4, 25), (5, 20), (8, 125), (20, 5),
                (25, 4), (125, 8), (25, 40), (40, 25)]


def _mul_third(a, b, lo=3, hi=39):
    """第三个数：保证三数中只有一对相乘是整百数的倍数（"先算哪两个"唯一）。"""
    while True:
        c = rng.randint(lo, hi)
        pairs = [(a, b), (a, c), (b, c)]
        hit = [p for p in pairs if p[0] * p[1] % 100 == 0]
        if len(hit) == 1 and hit[0] == (a, b):
            return c


def f_add_exchange_rev(lv=2):
    """把加法算式改写成交换后的形式"""
    a = rng.randint(23, 89)
    b = rng.randint(23, 89)
    return _text_choice(
        f"把 {a} ＋ {b} 改写成 {b} ＋ {a}，用到的运算律是（ ）",
        "加法交换律",
        ["加法结合律", "乘法交换律", "乘法分配律"],
        "两个数相加，交换加数的位置，和不会变。",
        "改写以后和的大小没有变。",
        "交换两个加数的位置，和不变，用的是加法交换律",
        lv=lv)


def f_add_exchange_thousand(lv=3):
    """凑成整千数的简算"""
    a = rng.randint(301, 699)
    b = 1000 - a
    c = rng.randint(23, 177)
    return mk("input",
              f"用加法交换律简便计算：{a} ＋ {b} ＋ {c} ＝（ ）",
              a + b + c,
              "先看哪两个数相加能凑成整千数。",
              "交换两个加数的位置，把能凑整的两个数放在一起。",
              f"交换两个加数的位置：{b} ＋ {a} ＋ {c}＝{a + b} ＋ {c}＝{a + b + c}",
              lv=lv)


def f_add_exchange_rev2(lv=3):
    """辨析：算式用到哪条运算律"""
    a = rng.randint(23, 89)
    b = rng.randint(23, 89)
    return _text_choice(
        f"下面的算式 {a} ＋ {b} ＝ {b} ＋ {a} 用到的是（ ）",
        "加法交换律",
        ["加法结合律", "乘法交换律", "乘法分配律"],
        "两个数相加，交换加数的位置，和不会变。",
        "抓住「交换加数位置」这个特点。",
        "两个数相加交换加数的位置和不变，用的是加法交换律",
        lv=lv)


def f_add_exchange_inv2(lv=3):
    """交换两个加数后写出得数"""
    a = rng.randint(120, 480)
    b = rng.randint(120, 480)
    s = a + b
    return mk("input",
              f"把加法算式 {a} ＋ {b} ＝ {s} 交换两个加数后写成 "
              f"{b} ＋ {a} ＝（ ）",
              s,
              "交换两个加数的位置，和不会改变。",
              "只换位置，不改变得数。",
              f"{b} ＋ {a}＝{s}，用加法交换律，和不变",
              lv=lv)


def f_add_assoc_which(lv=1):
    """哪一式是加法结合律"""
    return _text_choice(
        "下面各式中，表示加法结合律的是（ ）",
        "（a＋b）＋c＝a＋（b＋c）",
        ["a＋b＝b＋a", "a×b＝b×a", "（a×b）×c＝a×（b×c）"],
        "三个数相加，改变运算顺序，和会不会变。",
        "抓住「三个数相加」和「改变顺序」这两个关键。",
        "三个数相加先加前两个或后两个和不变，是加法结合律",
        lv=lv)


def f_add_assoc_name(lv=2):
    """加法结合律的名称"""
    return _text_choice(
        "（a＋b）＋c＝a＋（b＋c） 表示的运算律是（ ）",
        "加法结合律",
        ["加法交换律", "乘法交换律", "乘法分配律"],
        "三个数相加改变运算顺序，说的是哪一条运算律。",
        "注意区分加法与乘法的结合律。",
        "三个数相加改变运算顺序和不变，这是加法结合律",
        lv=lv)


def f_add_assoc_inv(lv=2):
    """结合律的逆用"""
    a = rng.randint(20, 60)
    b = rng.randint(20, 60)
    c = rng.randint(20, 60)
    s = a + b + c
    return mk("input",
              f"已知（ a ＋ b ）＋ c ＝ {s}，那么（ b ＋ c ）＋ a ＝（ ）",
              s,
              "三个数相加改变运算顺序，和不会变。",
              "只改变加数的位置，和不会改变。",
              f"（ b ＋ c ）＋ a ＝ {s}，用加法结合律，和不变",
              lv=lv)


def f_add_assoc_four(lv=3):
    """四个数用结合律简算"""
    a, b = _hundred_pair()
    c, d = _hundred_pair()
    return mk("input",
              f"用加法结合律简算：{a} ＋ {b} ＋ {c} ＋ {d} ＝（ ）",
              a + b + c + d,
              "先把能凑成整百数的两个数加起来。",
              "两组都凑成整百数，最后把两个整百数相加。",
              f"（{a} ＋ {b}）＋（{c} ＋ {d}）＝{a + b} ＋ {c + d}＝{a + b + c + d}",
              lv=lv)


def f_add_assoc_best(lv=2):
    """结合律的算法选择"""
    a, b = _hundred_pair()
    c = _plain_third(a, b)
    return _text_choice(
        f"简便计算 {a} ＋ {b} ＋ {c} 时，最简便的算法是（ ）",
        f"（{a} ＋ {b}）＋ {c}",
        [f"{a} ＋（{b} ＋ {c}）", f"（{a} ＋ {c}）＋ {b}", f"从左往右依次算 {a} ＋ {b} ＋ {c}"],
        "先看哪两个数相加能凑成整百数。",
        "结合律让三个数相加时可以自由分组。",
        f"（{a} ＋ {b}）＝{a + b}，正好是整百数，先算这两个最简便",
        lv=lv)


def f_add_assoc_best2(lv=3):
    """结合律的算法选择（另一种说法）"""
    a, b = _hundred_pair()
    c = _plain_third(a, b)
    return _text_choice(
        f"用加法结合律简算 {a} ＋ {b} ＋ {c} 时，最简便的算法是（ ）",
        f"（{a} ＋ {b}）＋ {c}",
        [f"{a} ＋（{b} ＋ {c}）", f"（{a} ＋ {c}）＋ {b}", f"从左往右依次算 {a} ＋ {b} ＋ {c}"],
        "先看哪两个数相加能凑成整百数。",
        "结合律让三个数相加时可以自由分组。",
        f"（{a} ＋ {b}）＝{a + b}，正好是整百数，先算这两个最简便",
        lv=lv)


def f_add_assoc_change2(lv=3):
    """两种加法顺序结果相同"""
    a = rng.randint(25, 79)
    b = rng.randint(25, 79)
    c = rng.randint(25, 79)
    return mk("input",
              f"三个数 {a}、{b}、{c} 相加，{a} ＋ {b} ＋ {c} 与 "
              f"{a} ＋（ {b} ＋ {c} ）的结果都是（ ）",
              a + b + c,
              "三个数相加改变运算顺序，和不会变。",
              "两种写法只是加的顺序不同。",
              f"{a} ＋ {b} ＋ {c}＝{a + b + c}，{a} ＋（ {b} ＋ {c} ）＝{a + b + c}，"
              f"两种算法的结果相同",
              lv=lv)


def f_add_nice_thousand(lv=1):
    """凑成整千数"""
    a = rng.randint(301, 699)
    b = 1000 - a
    c = rng.randint(23, 177)
    return mk("input",
              f"用简便方法计算：{a} ＋ {b} ＋ {c} ＝（ ）",
              a + b + c,
              "先看能不能凑成整千数。",
              "把相加得整千数的两个数先加起来。",
              f"{a} ＋ {b}＝{a + b}，{a + b} ＋ {c}＝{a + b + c}",
              lv=lv)


def f_add_nice_pair2(lv=1):
    """算法选择（另一种说法）"""
    a, b = _hundred_pair()
    c = _plain_third(a, b)
    return _text_choice(
        f"用简便方法计算 {a} ＋ {b} ＋ {c} 时，最简便的算法是（ ）",
        f"（{a} ＋ {b}）＋ {c}",
        [f"{a} ＋（{b} ＋ {c}）", f"（{a} ＋ {c}）＋ {b}", f"从左往右依次算 {a} ＋ {b} ＋ {c}"],
        "先看哪两个数相加能凑成整百数。",
        "运算顺序可以灵活安排。",
        f"（{a} ＋ {b}）＝{a + b}，正好是整百数，先算这两个最简便",
        lv=lv)


def f_add_nice_two_thousand(lv=3):
    """两个整千数相加"""
    a = rng.randint(301, 699)
    b = 1000 - a
    c = rng.randint(301, 699)
    d = 1000 - c
    return mk("input",
              f"用简便方法计算：{a} ＋ {b} ＋ {c} ＋ {d} ＝（ ）",
              a + b + c + d,
              "把能凑成整千数的两个数放在一起。",
              "两组都凑成整千数，最后把两个整千数相加。",
              f"（{a} ＋ {b}）＋（{c} ＋ {d}）＝{a + b} ＋ {c + d}＝{a + b + c + d}",
              lv=lv)


# ---------------- 验算类补充
def f_add_check_swapped(lv=1):
    a = rng.randint(150, 490)
    b = rng.randint(150, 490)
    s = a + b
    return mk("input",
              f"用加法交换律验算 {a} ＋ {b} ＝ {s}：交换加数后算得 "
              f"{b} ＋ {a} ＝（ ）",
              s,
              "交换两个加数的位置再算一遍。",
              "两次算出的和应该相同。",
              f"{b} ＋ {a}＝{s}，与原来的得数相同",
              lv=lv)


def f_add_check_which2(lv=2):
    return _text_choice(
        "下面各式中，可以用加法交换律验算的是（ ）",
        "246 ＋ 358",
        ["246 － 358", "246 × 358", "246 ÷ 358"],
        "只有加法算式才能这样验算。",
        "先看运算符号。",
        "加法交换律只适用于加法，所以是 246 ＋ 358",
        lv=lv)


def f_add_check_method2(lv=3):
    return _text_choice(
        "下面哪种做法属于用加法交换律验算（ ）",
        "把两个加数交换位置再算一遍，比较两次的结果",
        ["把两个加数相减后再算一遍", "只把两个加数的顺序写一遍就够了",
         "把两个加数都乘上一个数再算一遍"],
        "验算就是换一种算法再算一次。",
        "交换加数后再算一遍才叫验算。",
        "交换两个加数的位置再算一遍，比较两次计算的结果是否相同，这就是验算",
        lv=lv)


def f_add_check_given2(lv=2):
    a = rng.randint(150, 490)
    b = rng.randint(150, 490)
    s = a + b
    return mk("input",
              f"小红算 {a} ＋ {b} ＝ {s}，她用加法交换律验算，"
              f"算得 {b} ＋ {a} ＝（ ）",
              s,
              "交换加数再算一遍，两次的和应该相同。",
              "验算时把两个加数交换位置。",
              f"{b} ＋ {a}＝{s}，与小红的得数相同，说明她算对了",
              lv=lv)


def f_add_check_wrong2(lv=3):
    a = rng.randint(120, 480)
    b = rng.randint(120, 480)
    c = rng.randint(3, 19)
    return mk("input",
              f"小丽把 {a} ＋ {b} 算成了 {a} ＋（ {b} ＋ {c} ），"
              f"用加法交换律验算得（ {b} ＋ {c} ）＋ {a} ＝（ ）",
              a + b + c,
              "验算要按写出来的算式算，再和正确的和比较。",
              "把括号里的数先算出来。",
              f"（ {b} ＋ {c} ）＝{b + c}，{b + c} ＋ {a}＝{a + b + c}，"
              f"比正确的和 {a + b} 多了 {c}",
              lv=lv)


def f_add_check_big(lv=3):
    a = rng.randint(320, 680)
    b = rng.randint(320, 680)
    s = a + b
    return mk("input",
              f"小明计算 {a} ＋ {b} ＝ {s}，他用加法交换律验算，"
              f"把两个加数交换位置后算得 {b} ＋ {a} ＝（ ）",
              s,
              "交换两个加数的位置再算一遍。",
              "验算时和原来的得数比一比。",
              f"{b} ＋ {a}＝{s}，与原来的得数相同，说明小明算对了",
              lv=lv)


def f_add_check_swapped2(lv=3):
    a = rng.randint(250, 490)
    b = rng.randint(250, 490)
    s = a + b
    return mk("input",
              f"小明用加法交换律验算 {a} ＋ {b} ＝ {s}，"
              f"交换加数后应算得 {b} ＋ {a} ＝（ ）",
              s,
              "交换加数后和不会改变。",
              "验算只要把两个加数交换位置。",
              f"{b} ＋ {a}＝{s}，与原来的得数相同",
              lv=lv)


def f_add_check_given3(lv=3):
    a = rng.randint(180, 520)
    b = rng.randint(180, 520)
    s = a + b
    return mk("input",
              f"一道加法算式 {a} ＋ {b}，小丽算得 {s}，她用加法交换律验算，"
              f"交换加数后算得 {b} ＋ {a} ＝（ ）",
              s,
              "交换加数再算一遍，结果应与原式相同。",
              "验算就是换一种算法再算一次。",
              f"{b} ＋ {a}＝{s}，与小丽算的得数相同，说明她算对了",
              lv=lv)


# ---------------- 乘法补充
def f_mul_two_num(lv=1, kind="A"):
    """两个数相乘的简便计算（题干说法可换）"""
    a, b = _round_factor_pair()
    pre = {"A": "简便计算：", "B": "用乘法交换律简便计算：",
           "C": "用简便方法计算：", "D": "用运算律简便计算："}[kind]
    return mk("input",
              f"{pre}{a} × {b} ＝（ ）",
              a * b,
              "把能凑成整百整千的两个数放在一起。",
              "交换两个乘数的位置，先算凑整的那两个。",
              f"交换两个乘数的位置：{b} × {a}＝{a * b}",
              lv=lv)


def f_mul_distrib_which2(lv=3):
    return _text_choice(
        "下面各式中，用字母表示乘法分配律的是（ ）",
        "（a＋b）×c＝a×c＋b×c",
        ["（a×b）×c＝a×（b×c）", "a＋b＝b＋a", "a×b＝b×a"],
        "两个数的和乘一个数，等于分别乘再相加。",
        "抓住「和乘一个数」这个关键。",
        "乘法分配律用字母表示是（a＋b）×c＝a×c＋b×c",
        lv=lv)


def f_mul_rev_which2(lv=2):
    return _text_choice(
        "下面各式中，是把相同因数提出括号外面的是（ ）",
        "a×c＋b×c＝（a＋b）×c",
        ["（a＋b）×c＝a×c＋b×c", "a＋b＝b＋a", "a×b＝b×a"],
        "两个乘法算式里有相同的因数。",
        "分配律也可以反过来用。",
        "把两个乘法算式中的相同因数提出来，就是分配律的变形",
        lv=lv)


def f_mul_rev_which3(lv=3):
    return _text_choice(
        "下面各式中，把相同因数提出来的式子是（ ）",
        "a×c＋b×c＝（a＋b）×c",
        ["（a＋b）×c＝a×c＋b×c", "（a＋b）＋c＝a＋（b＋c）", "a＋b＝b＋a"],
        "反着用分配律：把相同因数提出来。",
        "想一想哪一个式子把相同因数提到了括号外面。",
        "a×c＋b×c＝（a＋b）×c 是把相同因数提出来的变形",
        lv=lv)


def f_mul_nice_group2(lv=2):
    a, b = _round_factor_pair()
    c = rng.randint(6, 39)
    return mk("input",
              f"用乘法交换律简算：{a} × {b} × {c} ＝（ ）",
              a * b * c,
              "先交换两个乘数的位置，凑成整百整千。",
              "把能凑整的两个乘数放在一起先算。",
              f"（{b} × {a}）× {c}＝{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_mul_distrib2(lv=3):
    a = rng.randint(12, 45)
    b = rng.randint(3, 19)
    c = rng.randint(3, 19)
    return mk("input",
              f"用分配律简便计算：{a} × {b} ＋ {a} × {c} ＝（ ）",
              a * (b + c),
              "两个乘法里有相同的因数。",
              "把相同因数提出来，再把两个因数相加。",
              f"{a} × {b} ＋ {a} × {c}＝{a} ×（{b} ＋ {c}）＝{a} × {b + c}＝{a * (b + c)}",
              lv=lv)


def f_mul_distrib_best2(lv=2):
    a = rng.randint(12, 45)
    b = rng.randint(3, 19)
    c = rng.randint(3, 19)
    return _text_choice(
        f"用乘法分配律计算 {a} × {b} ＋ {a} × {c} 时，最简便的算法是（ ）",
        f"{a} ×（{b} ＋ {c}）",
        [f"{b} ×（{a} ＋ {c}）", f"（{a} ＋ {b}）× {c}", f"{a} × {b} × {c}"],
        "两个乘法里有相同的因数。",
        "把相同因数提出来。",
        f"{a} × {b} ＋ {a} × {c}＝{a} ×（{b} ＋ {c}）＝{a} × {b + c}＝{a * (b + c)}",
        lv=lv)


def f_mul_distrib_best3(lv=3):
    a = rng.randint(12, 45)
    b = rng.randint(3, 19)
    c = rng.randint(3, 19)
    return _text_choice(
        f"计算 {a} × {b} ＋ {a} × {c} 时，最简便的算法是（ ）",
        f"{a} ×（{b} ＋ {c}）",
        [f"{b} ×（{a} ＋ {c}）", f"（{a} ＋ {b}）× {c}", f"{a} × {b} × {c}"],
        "两个乘法里有相同的因数。",
        "把相同因数提出来，两个因数再相加。",
        f"{a} × {b} ＋ {a} × {c}＝{a} ×（{b} ＋ {c}）＝{a} × {b + c}＝{a * (b + c)}",
        lv=lv)


def f_mul_rev_calc(lv=2):
    a = rng.randint(12, 45)
    b = rng.randint(12, 45)
    c = rng.randint(3, 19)
    return mk("input",
              f"用分配律的变形计算：{a} × {c} ＋ {b} × {c} ＝（ ）",
              (a + b) * c,
              "两个乘法里有相同的因数。",
              "把相同因数提出来。",
              f"{a} × {c} ＋ {b} × {c}＝（{a} ＋ {b}）× {c}＝{a + b} × {c}＝{(a + b) * c}",
              lv=lv)


def f_mul_rev_big(lv=3):
    a = rng.randint(12, 45)
    b = rng.randint(12, 45)
    c = rng.randint(3, 19)
    return mk("input",
              f"简便计算：{a} × {c} ＋ {b} × {c} ＝（ ）",
              (a + b) * c,
              "两个乘法里有相同的因数。",
              "把相同因数提出来，再把两个数相加。",
              f"{a} × {c} ＋ {b} × {c}＝（{a} ＋ {b}）× {c}＝{a + b} × {c}＝{(a + b) * c}",
              lv=lv)


def f_mul_rev_100b(lv=3):
    a = rng.randint(12, 45)
    b = 100 - a
    c = rng.randint(3, 19)
    return mk("input",
              f"简便计算下面各题：{a} × {c} ＋ {b} × {c} ＝（ ）",
              (a + b) * c,
              "两个乘法里有相同的因数。",
              "把相同因数提出来，两个数正好凑成整百数。",
              f"{a} × {c} ＋ {b} × {c}＝（{a} ＋ {b}）× {c}＝{a + b} × {c}＝{(a + b) * c}",
              lv=lv)


def f_mul_rev_best2(lv=3):
    a = rng.randint(12, 45)
    b = rng.randint(12, 45)
    c = rng.randint(3, 19)
    return _text_choice(
        f"计算 {a} × {c} ＋ {b} × {c} 时，最简便的算法是（ ）",
        f"（{a} ＋ {b}）× {c}",
        [f"{a} × {c} ＋ {b} × {c}", f"（{a} ＋ {c}）× {b}", f"{a} × {c} × {b}"],
        "两个乘法里有相同的因数。",
        "把相同因数提出来，再把两个数相加。",
        f"{a} × {c} ＋ {b} × {c}＝（{a} ＋ {b}）× {c}＝{a + b} × {c}＝{(a + b) * c}",
        lv=lv)


def f_mul_assoc_inv(lv=2):
    a = rng.randint(12, 45)
    b = rng.randint(12, 45)
    c = rng.randint(3, 19)
    p = a * b * c
    return mk("input",
              f"已知（ a × b ）× c ＝ {p}，那么 a ×（ b × c ）＝（ ）",
              p,
              "三个数相乘改变运算顺序，积不会变。",
              "只改变运算顺序，积不会改变。",
              f"a ×（ b × c ）＝{p}，用乘法结合律，积不变",
              lv=lv)


def f_mul_assoc_best2(lv=3):
    a, b = _round_factor_pair()
    c = _mul_third(a, b)
    return _text_choice(
        f"三个数 {a}、{b}、{c} 相乘，最简便的算法是（ ）",
        f"（{a} × {b}）× {c}",
        [f"{a} ×（{b} × {c}）", f"（{a} × {c}）× {b}", f"从左往右依次算 {a} × {b} × {c}"],
        "先看哪两个数相乘能凑成整百数。",
        "结合律让三个数相乘时可以自由分组。",
        f"（{a} × {b}）＝{a * b}，正好是整百数，先算这两个最简便",
        lv=lv)


def f_mul_assoc_inv2(lv=3):
    a = rng.randint(6, 19)
    b = rng.randint(6, 19)
    c = rng.randint(6, 19)
    return mk("input",
              f"三个数 {a}、{b}、{c} 相乘，（ {a} × {b} ）× {c} 与 "
              f"{a} ×（ {b} × {c} ）的积都是（ ）",
              a * b * c,
              "三个数相乘改变运算顺序，积不会变。",
              "两种写法只是运算顺序不同。",
              f"（ {a} × {b} ）× {c}＝{a * b * c}，{a} ×（ {b} × {c} ）＝{a * b * c}，"
              f"两种算法的积相同",
              lv=lv)


def f_mul_exchange_best2(lv=3):
    a, b = _round_factor_pair()
    c = rng.randint(6, 39)
    return mk("input",
              f"把 {a} × {b} 交换成 {b} × {a}，再和 {c} 相乘，积是（ ）",
              a * b * c,
              "交换两个乘数的位置，积不会改变。",
              "先交换凑整，再乘第三个数。",
              f"（{b} × {a}）× {c}＝{a * b} × {c}＝{a * b * c}",
              lv=lv)


def f_mul_exchange_inv2(lv=2):
    a = rng.randint(12, 45)
    b = rng.randint(12, 45)
    p = a * b
    return mk("input",
              f"已知 a × {b} ＝ {p}，那么 {b} × a ＝（ ）",
              p,
              "交换两个乘数的位置，积不会改变。",
              "同一个积，只是乘数换了位置。",
              f"{b} × a＝{p}，用乘法交换律，积不变",
              lv=lv)


def f_mul_nice_102b(lv=3):
    a = rng.randint(12, 45)
    return mk("input",
              f"用简便方法计算：{a} × 102 ＝（ ）",
              a * 102,
              "把一百零二拆成一百和二。",
              "拆开以后用分配律，分别算再相加。",
              f"{a} × 102＝{a} × 100 ＋ {a} × 2＝{a * 100} ＋ {a * 2}＝{a * 102}",
              lv=lv)


def f_mul_nice_99b(lv=3):
    a = rng.randint(12, 45)
    return mk("input",
              f"用简便方法计算：{a} × 99 ＝（ ）",
              a * 99,
              "把九十九看成一百减一。",
              "先乘一百，再减去多出来的那一份。",
              f"{a} × 99＝{a} × 100 － {a}＝{a * 100} － {a}＝{a * 99}",
              lv=lv)


# ---------------- 周长补充
def f_peri_basic4(lv=2):
    a = rng.randint(17, 47)
    b = rng.randint(10, 39)
    return mk("input",
              f"一个长方形的长是 {a} 厘米，宽是 {b} 厘米，它的周长是（ ）厘米",
              2 * (a + b),
              "长方形的周长是长与宽的和的倍数。",
              "也可以用长乘二加宽乘二。",
              f"（{a} ＋ {b}）× 2＝{2 * (a + b)}（厘米），"
              f"{a} × 2 ＋ {b} × 2＝{2 * a} ＋ {2 * b}＝{2 * (a + b)}（厘米）",
              lv=lv)


def f_peri_inv3(lv=3):
    a = rng.randint(12, 30)
    b = rng.randint(8, 28)
    p = 2 * (a + b)
    return mk("input",
              f"已知一个长方形的周长是 {p} 厘米，宽是 {b} 厘米，长是（ ）厘米",
              a,
              "周长是长与宽的和的倍数。",
              "先用周长除以二，求出长与宽的和。",
              f"{p} ÷ 2＝{a + b}（厘米），{a + b} － {b}＝{a}（厘米）",
              lv=lv)


def f_peri_sum2(lv=3):
    s = rng.randint(21, 45)
    return mk("input",
              f"一个长方形的长和宽的和是 {s} 厘米，周长是（ ）厘米",
              2 * s,
              "周长里包含两条长和两条宽。",
              "把长与宽的和乘二就是周长。",
              f"{s} × 2＝{2 * s}（厘米）",
              lv=lv)


# ---------------- 相遇／相背／环形／合作 补充
def f_meet_dist2(lv=3):
    v1 = rng.randint(50, 90)
    v2 = rng.randint(50, 90)
    t = rng.randint(4, 9)
    return mk("input",
              f"甲、乙两人相向而行，甲每分走 {v1} 米，乙每分走 {v2} 米，"
              f"{t} 分钟后相遇，两人出发地相距（ ）米",
              (v1 + v2) * t,
              "相遇时两人走过的路程合起来就是出发地的距离。",
              "先求两人每分一共走近多少，再乘时间。",
              f"速度和＝{v1} ＋ {v2}＝{v1 + v2}（米），"
              f"路程和＝{v1 + v2} × {t}＝{(v1 + v2) * t}（米）",
              lv=lv)


def f_meet_speed_sum2(lv=3):
    v1, v2, t, d = _meet_case()
    return mk("input",
              f"两地相距 {d} 千米，两车同时从两地相向而行，{t} 小时后相遇，"
              f"两车的速度和是每小时（ ）千米",
              d // t,
              "相遇时两车走过的路程合起来就是两地的距离。",
              "路程和除以时间就是速度和。",
              f"速度和＝路程和 ÷ 时间＝{d} ÷ {t}＝{d // t}（千米）",
              lv=lv)


def f_back_same2(lv=1):
    v1 = rng.randint(45, 85)
    v2 = rng.randint(45, 85)
    t = rng.randint(5, 15)
    return mk("input",
              f"甲、乙两人从同一个地点同时背向而行，甲每分走 {v1} 米，"
              f"乙每分走 {v2} 米，{t} 分钟后两人相距（ ）米",
              (v1 + v2) * t,
              "背向而行时，两人之间的距离越来越大。",
              "两人每分一共分开多少，再乘时间。",
              f"速度和＝{v1} ＋ {v2}＝{v1 + v2}（米），"
              f"两人相距 {v1 + v2} × {t}＝{(v1 + v2) * t}（米）",
              lv=lv)


def f_back_speed_sum3(lv=2):
    v1 = rng.randint(40, 80)
    v2 = rng.randint(40, 80)
    t = rng.randint(5, 12)
    d = (v1 + v2) * t
    return mk("input",
              f"两人从同一地点同时背向而行，{t} 小时后相距 {d} 千米，"
              f"两人的速度和是每小时（ ）千米",
              v1 + v2,
              "背向而行时，路程和就是两人分开的距离。",
              "路程和除以时间就是速度和。",
              f"速度和＝{d} ÷ {t}＝{v1 + v2}（千米）",
              lv=lv)


def f_back_speed_b2(lv=3):
    v1 = rng.randint(40, 80)
    v2 = rng.randint(40, 80)
    t = rng.randint(5, 12)
    d = (v1 + v2) * t
    return mk("input",
              f"两人从同一个地点同时背向而行，{t} 小时后相距 {d} 千米，"
              f"乙每小时行 {v2} 千米，甲每小时行（ ）千米",
              v1,
              "路程和除以时间就是速度和。",
              "先求速度和，再减去乙的速度。",
              f"速度和＝{d} ÷ {t}＝{v1 + v2}（千米），"
              f"甲每小时行 {v1 + v2} － {v2}＝{v1}（千米）",
              lv=lv)


def f_back_choose2(lv=3):
    v1 = rng.randint(40, 80)
    v2 = rng.randint(40, 80)
    t = rng.randint(5, 12)
    d = (v1 + v2) * t
    return _num_choice(
        f"两人同时背向而行，{t} 小时后相距 {d} 千米，"
        f"两人的速度和是每小时（ ）千米",
        v1 + v2,
        [v1 + v2 + 5, v1 + v2 - 5, v1 + v2 + 10],
        "路程和除以时间就是速度和。",
        "背向而行时路程和就是两人分开的距离。",
        f"速度和＝{d} ÷ {t}＝{v1 + v2}（千米）",
        lv=lv)


def f_circle_run_b2(lv=3):
    c, v1, v2, t = _circle_case()
    return mk("input",
              f"环形跑道一圈 {c} 米，甲每分跑 {v1} 米，乙每分跑 {v2} 米，"
              f"两人同地反向跑，相遇时乙跑了（ ）米",
              v2 * t,
              "同地反向跑，相遇一次两人合跑一圈，用时相同。",
              "先求相遇用了几分钟，再乘乙每分跑的距离。",
              f"相遇时间＝{c} ÷ {v1 + v2}＝{t}（分钟），"
              f"乙跑了 {v2} × {t}＝{v2 * t}（米）",
              lv=lv)


def f_circle_sum2(lv=3):
    c = rng.choice([400, 600, 800, 1200])
    v = rng.choice([50, 100, 150])
    return mk("input",
              f"环形跑道一圈 {c} 米，两人同地反向跑，每分共跑 {v} 米，"
              f"相遇一次两人合跑（ ）米",
              c,
              "同地反向跑，相遇一次两人合跑一圈。",
              "相遇一次合跑的长度就是跑道一圈的长度。",
              f"相遇时间＝{c} ÷ {v}＝{c // v}（分钟），"
              f"合跑 {v} × {c // v}＝{c}（米），正好是一圈",
              lv=lv)


def f_circle_lap2(lv=3):
    c = rng.choice([400, 600, 800,  1200])
    return mk("input",
              f"环形跑道一圈 {c} 米，两人同地反向跑，相遇一次两人合跑（ ）圈",
              1,
              "同地反向跑，相遇一次正好合跑一圈。",
              "想一想相遇一次，两人一共跑了几圈。",
              f"两人同地反向跑，相遇一次合跑一圈，所以是 1 圈",
              lv=lv)


def f_coop_days4(lv=3):
    t1 = rng.choice([6, 8, 9, 12, 15])
    t2 = rng.choice([3, 4, 5, 6, 10])
    while t1 * t2 % (t1 + t2) != 0:
        t2 += 1
    ans = t1 * t2 // (t1 + t2)
    return mk("input",
              f"甲队单独做一项工程要 {t1} 天，乙队单独做要 {t2} 天，"
              f"两队合做（ ）天完成",
              ans,
              "合做一天完成的工作，比哪一队单独做一天都多。",
              "把两队一天的效率加起来。",
              f"两队合做一天完成 1÷{t1} ＋ 1÷{t2}＝{t1 + t2}÷{t1 * t2}，"
              f"所以合做 {t1 * t2} ÷ {t1 + t2}＝{ans}（天）",
              lv=lv)


def f_coop_tons3(lv=3):
    v1 = rng.randint(5, 16)
    v2 = rng.randint(5, 16)
    t = rng.randint(4, 9)
    return mk("input",
              f"甲、乙两车同时运一批货物，甲车每小时运 {v1} 吨，"
              f"乙车每小时运 {v2} 吨，{t} 小时共运（ ）吨",
              (v1 + v2) * t,
              "两车同时运，每小时的运量合起来。",
              "先求每小时一共运多少吨。",
              f"每小时共运 {v1} ＋ {v2}＝{v1 + v2}（吨），"
              f"{v1 + v2} × {t}＝{(v1 + v2) * t}（吨）",
              lv=lv)


# ================================================================ 各关出题
def gen_b5_1():
    """B5-1 加法交换律"""
    return [
        f_add_exchange(lv=1), f_add_exchange_swap(lv=1),
        f_add_exchange_inv(lv=1), f_add_exchange_which(lv=1),
        f_add_exchange_name(lv=2), f_add_fill_hundred(lv=2),
        f_add_first_pair(lv=2), f_add_exchange_rev(lv=2),
        f_add_exchange_thousand(lv=3), f_add_two_groups(lv=3),
        f_add_exchange_rev2(lv=3), f_add_exchange_inv2(lv=3),
        f_add_nice_999(lv=3),
    ]


def gen_b5_2():
    """B5-2 加法结合律"""
    return [
        f_add_assoc(lv=1), f_add_bracket(lv=1),
        f_add_assoc_which(lv=1), f_add_assoc_name(lv=1),
        f_add_three_sum(lv=2), f_add_assoc_change(lv=2),
        f_add_assoc_inv(lv=2), f_add_assoc_best(lv=2),
        f_add_assoc_four(lv=3), f_add_assoc_change2(lv=3),
        f_add_nice_1(lv=3), f_add_nice_two_groups(lv=3),
        f_add_assoc_best2(lv=3),
    ]


def gen_b5_3():
    """B5-3 加法运算律的简便应用"""
    return [
        f_add_nice_2(lv=1), f_add_nice_thousand(lv=1),
        f_add_nice_pair2(lv=1), f_add_nice_1(lv=1),
        f_add_nice_pair_choice(lv=2), f_add_three_sum(lv=2),
        f_add_assoc_best2(lv=2), f_add_assoc_four(lv=2),
        f_add_nice_two_groups(lv=3), f_add_nice_999(lv=3),
        f_add_exchange_thousand(lv=3), f_add_nice_two_thousand(lv=3),
        f_add_assoc_best(lv=3),
    ]


def gen_b5_4():
    """B5-4 用加法交换律验算"""
    return [
        f_add_check(lv=1), f_add_check_swapped(lv=1),
        f_add_check_method(lv=1), f_add_check_given(lv=1),
        f_add_check_which(lv=2), f_add_check_which2(lv=2),
        f_add_check_given2(lv=2), f_add_check_wrong(lv=2),
        f_add_check_wrong2(lv=3), f_add_check_method2(lv=3),
        f_add_check_swapped2(lv=3), f_add_check_given3(lv=3),
        f_add_check_big(lv=3),
    ]


def gen_b5_5():
    """B5-5 乘法交换律"""
    return [
        f_mul_exchange_swap(lv=1), f_mul_exchange_inv(lv=1),
        f_mul_exchange_pos(lv=1), f_mul_exchange_which(lv=1),
        f_mul_exchange_name(lv=2), f_mul_two_num(lv=2, kind="B"),
        f_mul_exchange_best(lv=2), f_mul_exchange_inv2(lv=2),
        f_mul_first_pair(lv=3), f_mul_mix_best(lv=3),
        f_mul_mix_2(lv=3), f_mul_exchange_prod(lv=3),
        f_mul_exchange_best2(lv=3),
    ]


def gen_b5_6():
    """B5-6 乘法结合律"""
    return [
        f_mul_assoc(lv=1), f_mul_bracket(lv=1),
        f_mul_assoc_which(lv=1), f_mul_assoc_name(lv=1),
        f_mul_three_prod(lv=2), f_mul_assoc_inv(lv=2),
        f_mul_assoc_best(lv=2), f_mul_two_num(lv=2, kind="D"),
        f_mul_assoc_four(lv=3), f_mul_assoc_best2(lv=3),
        f_mul_assoc_inv2(lv=3), f_mul_mix_four(lv=3),
        f_mul_mix_1(lv=3),
    ]


def gen_b5_7():
    """B5-7 乘法分配律"""
    return [
        f_mul_distrib(lv=1), f_mul_distrib_bracket(lv=1),
        f_mul_distrib_which(lv=1), f_mul_distrib_name(lv=1),
        f_mul_distrib_best(lv=2), f_mul_nice_sum(lv=2),
        f_mul_distrib_best2(lv=2), f_mul_mix_rev(lv=2),
        f_mul_distrib2(lv=3), f_mul_distrib_best3(lv=3),
        f_mul_distrib_which2(lv=3), f_mul_nice_102(lv=3),
        f_mul_mix_best2(lv=3),
    ]


def gen_b5_8():
    """B5-8 分配律的变形应用"""
    return [
        f_mul_rev(lv=1), f_mul_rev_2(lv=1),
        f_mul_rev_which(lv=1), f_mul_rev_name(lv=1),
        f_mul_rev_best(lv=2), f_mul_rev_100(lv=2),
        f_mul_rev_calc(lv=2), f_mul_rev_which2(lv=2),
        f_mul_rev_big(lv=3), f_mul_rev_best2(lv=3),
        f_mul_rev_100b(lv=3), f_mul_rev_which3(lv=3),
        f_mul_nice_sum(lv=3),
    ]


def gen_b5_9():
    """B5-9 用运算律简便计算"""
    return [
        f_mul_nice_102(lv=1), f_mul_nice_101(lv=1),
        f_mul_nice_102_which(lv=1), f_mul_nice_group(lv=1),
        f_mul_nice_99(lv=2), f_mul_nice_group2(lv=2),
        f_mul_nice_101_which(lv=2), f_mul_nice_99_which(lv=2),
        f_mul_nice_add(lv=3), f_mul_nice_add1(lv=3),
        f_mul_nice_sum(lv=3), f_mul_nice_102b(lv=3),
        f_mul_nice_99b(lv=3),
    ]


def gen_b5_10():
    """B5-10 乘法运算律综合运用"""
    return [
        f_mul_mix_1(lv=1), f_mul_two_num(lv=1, kind="A"),
        f_mul_mix_best(lv=1), f_mul_mix_sum(lv=1),
        f_mul_mix_99(lv=2), f_mul_mix_rev(lv=2),
        f_mul_mix_102_which(lv=2), f_mul_mix_102(lv=2),
        f_mul_mix_four(lv=3), f_mul_mix_99_add(lv=3),
        f_mul_mix_best2(lv=3), f_mul_mix_add_new(lv=3),
        f_mul_assoc_best(lv=3),
    ]


def gen_b5_11():
    """B5-11 一题多解（周长）"""
    return [
        f_peri_basic(lv=1), f_peri_basic2(lv=1),
        f_peri_choice(lv=1), f_peri_basic3(lv=1),
        f_peri_inv(lv=2), f_peri_sum(lv=2),
        f_peri_inv2(lv=2), f_peri_basic4(lv=2),
        f_peri_choice2(lv=3), f_peri_two_ways(lv=3),
        f_peri_veg(lv=3), f_peri_inv3(lv=3),
        f_peri_sum2(lv=3),
    ]


def gen_b5_12():
    """B5-12 简便计算的策略"""
    return [
        f_strat_best(lv=1), f_strat_nice(lv=1),
        f_strat_law(lv=1), f_mul_two_num(lv=1, kind="C"),
        f_strat_101(lv=2), f_strat_law2(lv=2),
        f_strat_sum(lv=2), f_mul_nice_101_which(lv=2),
        f_strat_102(lv=3), f_strat_best2(lv=3),
        f_strat_four(lv=3), f_strat_99_add1(lv=3),
        f_mul_nice_99_which(lv=3),
    ]


def gen_b5_13():
    """B5-13 相遇问题（相向）"""
    return [
        f_meet_speed_sum(lv=1), f_meet_dist(lv=1),
        f_meet_time(lv=1), f_meet_time_choice(lv=1),
        f_meet_remain(lv=2), f_meet_speed_b(lv=2),
        f_meet_speed_a(lv=2), f_meet_time2(lv=2),
        f_meet_remain2(lv=3), f_meet_time_choice2(lv=3),
        f_meet_long(lv=3), f_meet_dist2(lv=3),
        f_meet_speed_sum2(lv=3),
    ]


def gen_b5_14():
    """B5-14 相背而行的问题"""
    return [
        f_back_same(lv=1), f_back_speed_sum(lv=1),
        f_back_choice(lv=1), f_back_same2(lv=1),
        f_back_speed_b(lv=2), f_back_car(lv=2),
        f_back_speed_sum2(lv=2), f_back_speed_sum3(lv=2),
        f_back_two_place(lv=3), f_back_min(lv=3),
        f_back_car2(lv=3), f_back_speed_b2(lv=3),
        f_back_choose2(lv=3),
    ]


def gen_b5_15():
    """B5-15 环形跑道问题"""
    return [
        f_circle_time(lv=1), f_circle_time2(lv=1),
        f_circle_choice(lv=1), f_circle_sum(lv=1),
        f_circle_run_a(lv=2), f_circle_run_b(lv=2),
        f_circle_speed_b(lv=2), f_circle_lap(lv=2),
        f_circle_time3(lv=3), f_circle_run_a2(lv=3),
        f_circle_run_b2(lv=3), f_circle_sum2(lv=3),
        f_circle_lap2(lv=3),
    ]


def gen_b5_16():
    """B5-16 相遇问题的应用"""
    return [
        f_coop_days(lv=1), f_coop_tons(lv=1),
        f_coop_choice(lv=1), f_coop_road(lv=1),
        f_coop_days2(lv=2), f_coop_roll(lv=2),
        f_coop_group(lv=2), f_coop_print(lv=2),
        f_coop_days3(lv=3), f_coop_days4(lv=3),
        f_coop_tons2(lv=3), f_coop_choice2(lv=3),
        f_coop_parts(lv=3),
    ]


def gen_b5_17():
    """B5-17 运算律的整理"""
    return [
        f_law_add_comm(lv=1), f_law_add_assoc(lv=1),
        f_law_mul_comm(lv=1), f_law_mul_assoc(lv=1),
        f_law_mul_distrib(lv=2), f_law_same_add(lv=2),
        f_law_same_mul_assoc(lv=2), f_law_rev(lv=2),
        f_law_same_mul_comm(lv=3), f_law_same_add_assoc(lv=3),
        f_law_rev2(lv=3), f_law_wrong(lv=3),
        f_law_sum_mul(lv=3),
    ]


def gen_b5_18():
    """B5-18 简便计算的易错点"""
    return [
        f_err_99_add(lv=1), f_err_25_4_17(lv=1),
        f_err_125_8_7(lv=1), f_err_best(lv=1),
        f_err_99_45_1(lv=2), f_err_25_4_8(lv=2),
        f_err_best2(lv=2), f_err_125_8_12(lv=2),
        f_err_36_99(lv=3), f_err_125_8_13(lv=3),
        f_err_right(lv=3), f_err_48_99(lv=3),
        f_err_25_4_18(lv=3),
    ]


GENS = {
    "B5-1": gen_b5_1, "B5-2": gen_b5_2, "B5-3": gen_b5_3, "B5-4": gen_b5_4,
    "B5-5": gen_b5_5, "B5-6": gen_b5_6, "B5-7": gen_b5_7, "B5-8": gen_b5_8,
    "B5-9": gen_b5_9, "B5-10": gen_b5_10, "B5-11": gen_b5_11, "B5-12": gen_b5_12,
    "B5-13": gen_b5_13, "B5-14": gen_b5_14, "B5-15": gen_b5_15, "B5-16": gen_b5_16,
    "B5-17": gen_b5_17, "B5-18": gen_b5_18,
}


# ---------------------------------------------------------------- 补位题
def fill_lv1():
    return f_add_exchange(lv=1)


def fill_lv2():
    return f_add_assoc_change(lv=2)


def fill_lv3():
    return f_mul_mix_four(lv=3)


# ================================================================ 独立复算
# 规则表：(题干正则, 计算函数)。计算函数只拿到题干里解析出的数字，
# 与出题时的变量无关；返回的类型要与题目答案一致（数值题返回 int，
# 选择题返回正确选项的字符串）。
def _sum_of(m):
    return sum(int(x) for x in m.groups())


def _prod_of(m):
    v = 1
    for x in m.groups():
        v *= int(x)
    return v


def _mixed(m):
    """形如「a×b ＋ c×d」：把两个乘法分别算出再相加。"""
    p, q, r, s = (int(x) for x in m.groups())
    return p * q + r * s


def _mixed_best(m):
    """形如「a×b ＋ c×d」的最简便算法。"""
    p, q, r, s = (int(x) for x in m.groups())
    if p == r:
        return f"{p} ×（{q} ＋ {s}）"
    return f"（{p} ＋ {r}）× {q}"


def _first_add(m):
    v = [int(x) for x in m.groups()]
    for i in range(3):
        for j in range(i + 1, 3):
            if (v[i] + v[j]) % 100 == 0:
                return f"{v[i]} ＋ {v[j]}"
    return None


def _first_mul(m):
    v = [int(x) for x in m.groups()]
    for i in range(3):
        for j in range(i + 1, 3):
            if (v[i] * v[j]) % 100 == 0:
                return f"{v[i]} × {v[j]}"
    return None


def _pair_group(m):
    p, q, r, s = (int(x) for x in m.groups())
    return f"（{p} ＋ {q}）＋（{r} ＋ {s}）"


def _pair_group_mul(m):
    p, q, r = (int(x) for x in m.groups())
    return f"（{p} × {q}）× {r}"


def _add_group3(m):
    p, q, r = (int(x) for x in m.groups())
    return f"（{p} ＋ {q}）＋ {r}"


_RULES = [
    # ---------------- 加法交换律 ----------------
    (r"在加法算式 (\d+) ＋ (\d+) 中，交换两个加数的位置后，得到的算式是 \d+ ＋ \d+，和是（ ）",
     lambda m: int(m.group(1)) + int(m.group(2))),
    (r"已知 (\d+) ＋ (\d+) ＝ (\d+)，那么 \d+ ＋ \d+ ＝（ ）",
     lambda m: int(m.group(3))),
    (r"把加法算式 (\d+) ＋ (\d+) ＝ (\d+) 交换两个加数后写成 \d+ ＋ \d+ ＝（ ）",
     lambda m: int(m.group(3))),
    (r"要使 (\d+) ＋（ ）＋ (\d+) 的和正好是整百数，括号里应填（ ）",
     lambda m: 100 - int(m.group(1)) - int(m.group(2))),
    (r"下面各式中，表示加法交换律的是（ ）", lambda m: "a＋b＝b＋a"),
    (r"a＋b＝b＋a 表示的运算律是（ ）", lambda m: "加法交换律"),
    (r"把 (\d+) ＋ (\d+) 改写成 \d+ ＋ \d+，用到的运算律是（ ）",
     lambda m: "加法交换律"),
    (r"下面的算式 (\d+) ＋ (\d+) ＝ \d+ ＋ \d+ 用到的是（ ）",
     lambda m: "加法交换律"),
    (r"简便计算 (\d+) ＋ (\d+) ＋ (\d+) 时，先算（ ）比较简便", _first_add),
    # ---------------- 加法结合律 ----------------
    (r"（ (\d+) ＋ (\d+) ）＋ (\d+) ＝（ ）", _sum_of),
    (r"三个数 (\d+)、(\d+)、(\d+) 相加，先把前两个数相加，再和第三个数相加，和是（ ）",
     _sum_of),
    (r"已知（ a ＋ b ）＋ c ＝ (\d+)，a ＝ \d+，b ＝ \d+，那么 a ＋（ b ＋ c ）＝（ ）",
     lambda m: int(m.group(1))),
    (r"已知（ a ＋ b ）＋ c ＝ (\d+)，那么（ b ＋ c ）＋ a ＝（ ）",
     lambda m: int(m.group(1))),
    (r"三个数 (\d+)、(\d+)、(\d+) 相加，\d+ ＋ \d+ ＋ \d+ 与 \d+ ＋（ \d+ ＋ \d+ ）的结果都是（ ）",
     _sum_of),
    (r"下面各式中，(能)?表示加法结合律的是（ ）", lambda m: "（a＋b）＋c＝a＋（b＋c）"),
    (r"（a＋b）＋c＝a＋（b＋c） 表示的运算律是（ ）", lambda m: "加法结合律"),
    (r"简便计算 (\d+) ＋ (\d+) ＋ (\d+) 时，最简便的算法是（ ）", _add_group3),
    (r"用加法结合律简算 (\d+) ＋ (\d+) ＋ (\d+) 时，最简便的算法是（ ）", _add_group3),
    (r"用简便方法计算 (\d+) ＋ (\d+) ＋ (\d+) 时，最简便的算法是（ ）", _add_group3),
    # ---------------- 加法简便应用 ----------------
    (r"(?:简便计算|用运算律简便计算|用简便方法计算|用加法运算律简便计算|"
     r"用加法交换律简算|用加法交换律简便计算|用加法结合律简算)："
     r"(\d+) ＋ (\d+) ＋ (\d+) ＝（ ）", _sum_of),
    (r"(?:简便计算|用简便方法计算|用加法结合律简算)："
     r"(\d+) ＋ (\d+) ＋ (\d+) ＋ (\d+) ＝（ ）", _sum_of),
    (r"简便计算 (\d+) ＋ (\d+) ＋ (\d+) ＋ (\d+) 时，最简便的算法是（ ）",
     _pair_group),
    (r"把 (\d+) ＋ (\d+) ＋ (\d+) ＋ (\d+) 用加法交换律和结合律简算，正确的算法是（ ）",
     _pair_group),
    # ---------------- 加法交换律验算 ----------------
    (r"计算 (\d+) ＋ (\d+) 时，用加法交换律验算，交换两个加数后是 \d+ ＋ \d+，和是（ ）",
     lambda m: int(m.group(1)) + int(m.group(2))),
    (r"小明计算 (\d+) ＋ (\d+) ＝ (\d+)，他用加法交换律验算，交换加数后算得 \d+ ＋ \d+ ＝（ ）",
     lambda m: int(m.group(3))),
    (r"小红算 (\d+) ＋ (\d+) ＝ (\d+)，她用加法交换律验算，算得 \d+ ＋ \d+ ＝（ ）",
     lambda m: int(m.group(3))),
    (r"用加法交换律验算 (\d+) ＋ (\d+) ＝ (\d+)：交换加数后算得 \d+ ＋ \d+ ＝（ ）",
     lambda m: int(m.group(3))),
    (r"小明用加法交换律验算 (\d+) ＋ (\d+) ＝ (\d+)，交换加数后应算得 \d+ ＋ \d+ ＝（ ）",
     lambda m: int(m.group(3))),
    (r"小明计算 (\d+) ＋ (\d+) ＝ (\d+)，他用加法交换律验算，把两个加数交换位置后算得 \d+ ＋ \d+ ＝（ ）",
     lambda m: int(m.group(3))),
    (r"一道加法算式 (\d+) ＋ (\d+)，小丽算得 (\d+)，她用加法交换律验算，交换加数后算得 \d+ ＋ \d+ ＝（ ）",
     lambda m: int(m.group(3))),
    (r"小红算 (\d+) ＋ (\d+) 时，把 (\d+) 写成了 (\d+)，她用加法交换律验算，算得 (\d+) ＋ (\d+) ＝（ ）",
     lambda m: int(m.group(4)) + int(m.group(1))),
    (r"小丽把 (\d+) ＋ (\d+) 算成了 \d+ ＋（ \d+ ＋ (\d+) ），"
     r"用加法交换律验算得（ \d+ ＋ \d+ ）＋ \d+ ＝（ ）",
     lambda m: int(m.group(1)) + int(m.group(2)) + int(m.group(3))),
    (r"用加法交换律验算的方法是（ ）",
     lambda m: "交换两个加数的位置，看两次计算的结果是否相同"),
    (r"下面各式中，能用加法交换律验算的是（ ）", lambda m: "358 ＋ 246"),
    (r"下面各式中，可以用加法交换律验算的是（ ）", lambda m: "246 ＋ 358"),
    (r"下面哪种做法属于用加法交换律验算（ ）",
     lambda m: "把两个加数交换位置再算一遍，比较两次的结果"),
    # ---------------- 乘法交换律 ----------------
    (r"把 (\d+) × (\d+) 交换成 \d+ × \d+ 计算，积是（ ）",
     lambda m: int(m.group(1)) * int(m.group(2))),
    (r"已知 (\d+) × m ＝ (\d+)，那么 m × (\d+) ＝（ ）",
     lambda m: int(m.group(2))),
    (r"在 (\d+) × (\d+) ＝ (\d+) 中，交换两个乘数的位置后应算得 \d+ × \d+ ＝（ ）",
     lambda m: int(m.group(3))),
    (r"两个数相乘的积是 (\d+)，如果交换两个乘数的位置，积是（ ）",
     lambda m: int(m.group(1))),
    (r"已知 a × (\d+) ＝ (\d+)，那么 \d+ × a ＝（ ）",
     lambda m: int(m.group(2))),
    (r"把 (\d+) × (\d+) 交换成 \d+ × \d+，再和 (\d+) 相乘，积是（ ）", _prod_of),
    (r"下面各式中，表示乘法交换律的是（ ）", lambda m: "a×b＝b×a"),
    (r"a×b＝b×a 表示的运算律是（ ）", lambda m: "乘法交换律"),
    (r"简便计算 (\d+) × (\d+) × (\d+) 时，先算（ ）比较简便", _first_mul),
    # ---------------- 乘法结合律 ----------------
    (r"（ (\d+) × (\d+) ）× (\d+) ＝（ ）", _prod_of),
    (r"三个数 (\d+)、(\d+)、(\d+) 相乘，先把前两个数相乘，再乘第三个数，积是（ ）",
     _prod_of),
    (r"三个数 (\d+)、(\d+)、(\d+) 相乘，（ \d+ × \d+ ）× \d+ 与 \d+ ×（ \d+ × \d+ ）的积都是（ ）",
     _prod_of),
    (r"已知（ a × b ）× c ＝ (\d+)，那么 a ×（ b × c ）＝（ ）",
     lambda m: int(m.group(1))),
    (r"下面各式中，表示乘法结合律的是（ ）", lambda m: "（a×b）×c＝a×（b×c）"),
    (r"（a×b）×c＝a×（b×c） 表示的运算律是（ ）", lambda m: "乘法结合律"),
    (r"三个数 (\d+)、(\d+)、(\d+) 相乘，最简便的算法是（ ）", _pair_group_mul),
    # ---------------- 乘法分配律 ----------------
    (r"（ (\d+) ＋ (\d+) ）× (\d+) ＝（ ）",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    (r"(?:简便计算|用简便方法计算|用分配律简便计算|用乘法分配律简便计算|"
     r"用分配律的变形计算|用乘法分配律的变形计算|简便计算下面各题|"
     r"用乘法分配律计算)：(\d+) × (\d+) ＋ (\d+) × (\d+) ＝（ ）", _mixed),
    (r"下面各式中，表示乘法分配律的是（ ）", lambda m: "（a＋b）×c＝a×c＋b×c"),
    (r"（a＋b）×c＝a×c＋b×c 表示的运算律是（ ）", lambda m: "乘法分配律"),
    (r"下面各式中，用字母表示乘法分配律的是（ ）", lambda m: "（a＋b）×c＝a×c＋b×c"),
    (r"用简便方法计算 (\d+) × (\d+) ＋ (\d+) × (\d+) 时，最简便的算法是（ ）", _mixed_best),
    (r"用乘法分配律计算 (\d+) × (\d+) ＋ (\d+) × (\d+) 时，最简便的算法是（ ）", _mixed_best),
    (r"计算 (\d+) × (\d+) ＋ (\d+) × (\d+) 时，最简便的算法是（ ）", _mixed_best),
    (r"简便计算 (\d+) × (\d+) ＋ (\d+) × (\d+) 时，最简便的算法是（ ）", _mixed_best),
    # ---------------- 分配律的变形 ----------------
    (r"下面各式中，表示把相同因数提出来的是（ ）", lambda m: "a×c＋b×c＝（a＋b）×c"),
    (r"a×c＋b×c＝（a＋b）×c 表示的运算律是（ ）", lambda m: "乘法分配律"),
    (r"下面各式中，是把相同因数提出括号外面的是（ ）", lambda m: "a×c＋b×c＝（a＋b）×c"),
    (r"下面各式中，把相同因数提出来的式子是（ ）", lambda m: "a×c＋b×c＝（a＋b）×c"),
    # ---------------- 简便计算 ----------------
    (r"(?:简便计算|用乘法交换律简便计算|用简便方法计算|用运算律简便计算)："
     r"(\d+) × (\d+) ＝（ ）", _prod_of),
    (r"(?:简便计算|用运算律简便计算|用乘法结合律简算|用乘法交换律简算|用简便方法计算|"
     r"简便计算下面各题)：(\d+) × (\d+) × (\d+) ＝（ ）", _prod_of),
    (r"(?:简便计算|用乘法结合律简算)：(\d+) × (\d+) × (\d+) × (\d+) ＝（ ）", _prod_of),
    (r"简便计算 (\d+) × 102 时，最简便的(?:方法|算法)是（ ）",
     lambda m: f"{m.group(1)}×100＋{m.group(1)}×2"),
    (r"简便计算 (\d+) × 101 时，最简便的(?:方法|算法)是（ ）",
     lambda m: f"{m.group(1)}×100＋{m.group(1)}"),
    (r"简便计算 (\d+) × 99 时，最简便的(?:方法|算法)是（ ）",
     lambda m: f"{m.group(1)}×100－{m.group(1)}"),
    (r"简便计算 (\d+) × 99 ＋ (\d+) 时，最简便的(?:方法|算法)是（ ）",
     lambda m: f"{m.group(1)}×（99 ＋ 1）"),
    (r"简便计算 (\d+) × (\d+) × (\d+) 时，最简便的算法是（ ）", _pair_group_mul),
    (r"用简便方法计算 (\d+) × (\d+) × (\d+) 时，最简便的算法是（ ）", _pair_group_mul),
    (r"计算 (\d+) × (\d+) × (\d+) 时，最简便的算法是（ ）", _pair_group_mul),
    (r"用简便方法计算 (\d+) × 99 ＋ (\d+) 时，用到的主要运算律是（ ）",
     lambda m: "乘法分配律"),
    (r"用简便方法计算 (\d+) × (\d+) ＋ (\d+) × (\d+) 时，用到的主要运算律是（ ）",
     lambda m: "乘法分配律"),
    (r"简便计算：(\d+) × 99 ＋ (\d+) ＝（ ）", lambda m: int(m.group(1)) * 100),
    (r"用简便方法计算：(\d+) × 99 ＋ (\d+) ＝（ ）", lambda m: int(m.group(1)) * 100),
    (r"用运算律简便计算：(\d+) × 99 ＋ (\d+) ＝（ ）", lambda m: int(m.group(1)) * 100),
    (r"用乘法分配律简便计算：(\d+) × 99 ＋ (\d+) ＝（ ）",
     lambda m: int(m.group(1)) * 100),
    (r"简便计算：(\d+) × 99 ＋ (\d+) × 1 ＝（ ）", lambda m: int(m.group(1)) * 100),
    (r"简便计算：99 × (\d+) ＋ (\d+) × 1 ＝（ ）", lambda m: int(m.group(1)) * 100),
    (r"简便计算：(\d+) × 101 ＋ (\d+) ＝（ ）", lambda m: int(m.group(1)) * 102),
    # ---------------- 周长（一题多解）----------------
    (r"一个长方形的长是 (\d+) 厘米，宽是 (\d+) 厘米，周长是（ ）厘米",
     lambda m: 2 * (int(m.group(1)) + int(m.group(2)))),
    (r"一个长方形的长是 (\d+) 厘米，宽是 (\d+) 厘米，它的周长是（ ）厘米",
     lambda m: 2 * (int(m.group(1)) + int(m.group(2)))),
    (r"用长方形周长的两种方法计算，长是 (\d+) 厘米、宽是 (\d+) 厘米的长方形，周长是（ ）厘米",
     lambda m: 2 * (int(m.group(1)) + int(m.group(2)))),
    (r"长是 (\d+) 厘米、宽是 (\d+) 厘米的长方形，周长是（ ）厘米",
     lambda m: 2 * (int(m.group(1)) + int(m.group(2)))),
    (r"一块长方形的地，长 (\d+) 米，宽 (\d+) 米，沿着一周走一圈是（ ）米",
     lambda m: 2 * (int(m.group(1)) + int(m.group(2)))),
    (r"一块长方形的地，长 (\d+) 米，宽 (\d+) 米，它的周长是（ ）米",
     lambda m: 2 * (int(m.group(1)) + int(m.group(2)))),
    (r"一个长方形的长是 (\d+) 米，宽是 (\d+) 米，用（长 ＋ 宽）× 2 和 长× 2 ＋ 宽× 2 两种方法算，周长都是（ ）米",
     lambda m: 2 * (int(m.group(1)) + int(m.group(2)))),
    (r"一块长方形菜地，长 (\d+) 米，宽 (\d+) 米，在四周围上篱笆，篱笆长（ ）米",
     lambda m: 2 * (int(m.group(1)) + int(m.group(2)))),
    (r"已知一个长方形的周长是 (\d+) 厘米，长是 (\d+) 厘米，宽是（ ）厘米",
     lambda m: int(m.group(1)) // 2 - int(m.group(2))),
    (r"已知一个长方形的周长是 (\d+) 厘米，宽是 (\d+) 厘米，长是（ ）厘米",
     lambda m: int(m.group(1)) // 2 - int(m.group(2))),
    (r"一块长方形菜地，周长是 (\d+) 米，长是 (\d+) 米，宽是（ ）米",
     lambda m: int(m.group(1)) // 2 - int(m.group(2))),
    (r"一个长方形的周长是 (\d+) 厘米，长和宽的和是（ ）厘米",
     lambda m: int(m.group(1)) // 2),
    (r"一个长方形的长和宽的和是 (\d+) 厘米，周长是（ ）厘米",
     lambda m: 2 * int(m.group(1))),
    # ---------------- 相遇问题（相向）----------------
    (r"甲、乙两地相距 (\d+) 千米，两车同时从两地相向而行，(\d+) 小时后相遇，两车的速度和是每小时（ ）千米",
     lambda m: int(m.group(1)) // int(m.group(2))),
    (r"两地相距 (\d+) 千米，两车同时从两地相向而行，(\d+) 小时后相遇，两车的速度和是每小时（ ）千米",
     lambda m: int(m.group(1)) // int(m.group(2))),
    (r"甲车每小时行 (\d+) 千米，乙车每小时行 (\d+) 千米，两车同时从两地相向而行，(\d+) 小时后相遇，两地相距（ ）千米",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    (r"甲、乙两人同时从相距 (\d+) 米的两地相向而行，甲每分走 (\d+) 米，乙每分走 (\d+) 米，（ ）分钟后相遇",
     lambda m: int(m.group(1)) // (int(m.group(2)) + int(m.group(3)))),
    (r"甲、乙两人分别从相距 (\d+) 米的两地同时出发相向而行，甲每分走 (\d+) 米，乙每分走 (\d+) 米，（ ）分钟后两人相遇",
     lambda m: int(m.group(1)) // (int(m.group(2)) + int(m.group(3)))),
    (r"甲、乙两地相距 (\d+) 千米，两车相向而行，每小时共行 (\d+) 千米，（ ）小时后相遇",
     lambda m: int(m.group(1)) // int(m.group(2))),
    (r"两列火车从相距 (\d+) 千米的两个车站同时相向而行，甲每小时行 (\d+) 千米，乙每小时行 (\d+) 千米，(\d+) 小时后两车还相距（ ）千米",
     lambda m: int(m.group(1)) - (int(m.group(2)) + int(m.group(3))) * int(m.group(4))),
    (r"两车从相距 (\d+) 千米的两地同时出发相向而行，(\d+) 小时后两车相距（ ）千米",
     lambda m: int(m.group(1)) - (int(m.group(2)) + int(m.group(3))) * int(m.group(4))),
    (r"两车从相距 (\d+) 千米的两地同时出发相向而行，甲车每小时行 (\d+) 千米，"
     r"乙车每小时行 (\d+) 千米，(\d+) 小时后两车相距（ ）千米",
     lambda m: int(m.group(1)) - (int(m.group(2)) + int(m.group(3))) * int(m.group(4))),
    (r"甲、乙两地相距 (\d+) 千米，两车同时相向而行，(\d+) 小时后相遇，其中甲车每小时行 (\d+) 千米，乙车每小时行（ ）千米",
     lambda m: int(m.group(1)) // int(m.group(2)) - int(m.group(3))),
    (r"两车从相距 (\d+) 千米的两地同时出发相向而行，(\d+) 小时后相遇，乙车每小时行 (\d+) 千米，甲车每小时行（ ）千米",
     lambda m: int(m.group(1)) // int(m.group(2)) - int(m.group(3))),
    (r"甲、乙两地相距 (\d+) 千米，两车同时从两地相向而行，甲车每小时行 (\d+) 千米，乙车每小时行 (\d+) 千米，（ ）小时后两车相遇",
     lambda m: int(m.group(1)) // (int(m.group(2)) + int(m.group(3)))),
    (r"甲、乙两地相距 (\d+) 千米，两车同时从两地相向而行，"
     r"甲车每小时行 (\d+) 千米，乙车每小时行 (\d+) 千米，(\d+) 小时后相遇，甲车比乙车多行（ ）千米",
     lambda m: abs(int(m.group(2)) - int(m.group(3))) * int(m.group(4))),
    (r"甲、乙两人相向而行，甲每分走 (\d+) 米，乙每分走 (\d+) 米，(\d+) 分钟后相遇，两人出发地相距（ ）米",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    # ---------------- 相背而行 ----------------
    (r"两人从同一个地点同时背向而行，甲每分走 (\d+) 米，乙每分走 (\d+) 米，(\d+) 分钟后两人相距（ ）米",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    (r"甲、乙两人从同一个地点同时背向而行，甲每分走 (\d+) 米，乙每分走 (\d+) 米，(\d+) 分钟后两人相距（ ）米",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    (r"两人从同一个地点同时背向而行，(\d+) 小时后相距 (\d+) 千米，两人的速度和是每小时（ ）千米",
     lambda m: int(m.group(2)) // int(m.group(1))),
    (r"两人从同一地点同时背向而行，(\d+) 小时后相距 (\d+) 千米，两人的速度和是每小时（ ）千米",
     lambda m: int(m.group(2)) // int(m.group(1))),
    (r"两人从同一个地点同时背向而行，(\d+) 小时后相距 (\d+) 千米，甲每小时走 (\d+) 千米，乙每小时行（ ）千米",
     lambda m: int(m.group(2)) // int(m.group(1)) - int(m.group(3))),
    (r"两人从同一个地点同时背向而行，(\d+) 小时后相距 (\d+) 千米，乙每小时行 (\d+) 千米，甲每小时行（ ）千米",
     lambda m: int(m.group(2)) // int(group1safe := int(m.group(1))) - int(m.group(3))),
    (r"两人同时背向而行，(\d+) 分钟后相距 (\d+) 米，两人的速度和是每分（ ）米",
     lambda m: int(m.group(2)) // int(m.group(1))),
    (r"两人背向而行，(\d+) 小时后相距 (\d+) 千米，两人的速度和是每小时（ ）千米",
     lambda m: int(m.group(2)) // int(m.group(1))),
    (r"两人同时背向而行，(\d+) 小时后相距 (\d+) 千米，两人的速度和是每小时（ ）千米",
     lambda m: int(m.group(2)) // int(m.group(1))),
    (r"两车从同一个车站同时背向而行，一辆每小时行 (\d+) 千米，另一辆每小时行 (\d+) 千米，(\d+) 小时后两车相距（ ）千米",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    (r"两车从同一个车站背向而行，一辆每小时行 (\d+) 千米，另一辆每小时行 (\d+) 千米，(\d+) 小时后两车相距（ ）千米",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    (r"两人同时从相距 (\d+) 米的两地背向而行，甲每分走 (\d+) 米，乙每分走 (\d+) 米，(\d+) 分钟后两人相距（ ）米",
     lambda m: int(m.group(1)) + (int(m.group(2)) + int(m.group(3))) * int(m.group(4))),
    (r"小明和小红从同一个地点同时背向而行，小明每分走 (\d+) 米，小红每分走 (\d+) 米，(\d+) 分钟后两人相距（ ）米",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    # ---------------- 环形跑道 ----------------
    (r"环形跑道一圈 (\d+) 米，两人从同一地点反向跑，甲每分跑 (\d+) 米，乙每分跑 (\d+) 米，两人相遇一次要用（ ）分钟",
     lambda m: int(m.group(1)) // (int(m.group(2)) + int(m.group(3)))),
    (r"环形跑道一圈 (\d+) 米，两人同地反向跑，每分共跑 (\d+) 米，相遇一次要（ ）分钟",
     lambda m: int(m.group(1)) // int(m.group(2))),
    (r"环形跑道一圈 (\d+) 米，两人同地反向跑，甲每分跑 (\d+) 米，乙每分跑 (\d+) 米，相遇一次要（ ）分钟",
     lambda m: int(m.group(1)) // (int(m.group(2)) + int(m.group(3)))),
    (r"环形跑道一圈 (\d+) 米，甲每分跑 (\d+) 米，乙每分跑 (\d+) 米，两人同地反向跑，相遇一次要用（ ）分钟",
     lambda m: int(m.group(1)) // (int(m.group(2)) + int(m.group(3)))),
    (r"环形跑道一圈 (\d+) 米，甲每分跑 (\d+) 米，乙每分跑 (\d+) 米，"
     r"两人同地反向跑，相遇时甲跑了（ ）米",
     lambda m: int(m.group(1)) // (int(m.group(2)) + int(m.group(3))) * int(m.group(2))),
    (r"环形跑道一圈 (\d+) 米，两人同地反向跑，甲每分跑 (\d+) 米，乙每分跑 (\d+) 米，相遇时甲跑了（ ）米",
     lambda m: int(m.group(1)) // (int(m.group(2)) + int(m.group(3))) * int(m.group(2))),
    (r"环形跑道一圈 (\d+) 米，两人同地反向跑，甲每分跑 (\d+) 米，乙每分跑 (\d+) 米，相遇时乙跑了（ ）米",
     lambda m: int(m.group(1)) // (int(m.group(2)) + int(m.group(3))) * int(m.group(3))),
    (r"环形跑道一圈 (\d+) 米，甲每分跑 (\d+) 米，乙每分跑 (\d+) 米，"
     r"两人同地反向跑，相遇时乙跑了（ ）米",
     lambda m: int(m.group(1)) // (int(m.group(2)) + int(m.group(3))) * int(m.group(3))),
    (r"环形跑道一圈 (\d+) 米，两车同地反向行驶，每分共行 (\d+) 米，相遇时两车合跑了（ ）米",
     lambda m: int(m.group(1))),
    (r"环形跑道一圈 (\d+) 米，两人同地反向跑，相遇一次要 (\d+) 分钟，甲每分跑 (\d+) 米，乙每分跑（ ）米",
     lambda m: int(m.group(1)) // int(m.group(2)) - int(m.group(3))),
    (r"环形跑道一圈 (\d+) 米，两人同地反向跑，每分共跑 (\d+) 米，相遇一次两人合跑（ ）圈",
     lambda m: 1),
    (r"环形跑道一圈 (\d+) 米，两人同地反向跑，每分共跑 (\d+) 米，相遇一次两人合跑（ ）米",
     lambda m: int(m.group(1))),
    (r"环形跑道一圈 (\d+) 米，两人同地反向跑，相遇一次两人合跑（ ）圈",
     lambda m: 1),
    # ---------------- 相遇问题的应用（合作）----------------
    (r"一项工程，甲队单独做 (\d+) 天完成，乙队单独做 (\d+) 天完成，两队合做（ ）天完成",
     lambda m: int(m.group(1)) * int(m.group(2)) // (int(m.group(1)) + int(m.group(2)))),
    (r"工程由甲、乙两队合作完成，甲队单独做 (\d+) 天完成，乙队单独做 (\d+) 天完成，两队合做（ ）天完成",
     lambda m: int(m.group(1)) * int(m.group(2)) // (int(m.group(1)) + int(m.group(2)))),
    (r"一项工程，甲队单独做 (\d+) 天完成，乙队单独做 (\d+) 天完成，两队合做（ ）天能完成",
     lambda m: int(m.group(1)) * int(m.group(2)) // (int(m.group(1)) + int(m.group(2)))),
    (r"甲队单独做一项工程要 (\d+) 天，乙队单独做要 (\d+) 天，两队合做（ ）天完成",
     lambda m: int(m.group(1)) * int(m.group(2)) // (int(m.group(1)) + int(m.group(2)))),
    (r"一批货物，甲车每小时运 (\d+) 吨，乙车每小时运 (\d+) 吨，两车同时运，(\d+) 小时共运（ ）吨",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    (r"两台机器同时生产，(\d+) 小时共生产 (\d+) 个零件，两台机器每小时一共生产（ ）个",
     lambda m: int(m.group(2)) // int(m.group(1))),
    (r"修一条路，甲队每天修 (\d+) 米，乙队每天修 (\d+) 米，两队合修 (\d+) 天共修（ ）米",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    (r"两台压路机同时压路，一台每小时压 (\d+) 千米，另一台每小时压 (\d+) 千米，(\d+) 小时共压（ ）千米",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    (r"两个小组同时完成一批零件，每小时共做 (\d+) 个，(\d+) 小时共完成（ ）个",
     lambda m: int(m.group(1)) * int(m.group(2))),
    (r"打印一批文件，甲每小时打 (\d+) 页，乙每小时打 (\d+) 页，两人合打 (\d+) 小时共打（ ）页",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    (r"两车同时运货，甲车每小时运 (\d+) 吨，乙车每小时运 (\d+) 吨，运了 (\d+) 小时共运（ ）吨",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    (r"甲、乙两车同时运一批货物，甲车每小时运 (\d+) 吨，乙车每小时运 (\d+) 吨，(\d+) 小时共运（ ）吨",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    (r"两个队合修一条路，甲队每天修 (\d+) 米，乙队每天修 (\d+) 米，合修 (\d+) 天共修（ ）米",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    (r"两个车间同时生产一种零件，甲车间每小时生产 (\d+) 个，乙车间每小时生产 (\d+) 个，(\d+) 小时共生产（ ）个零件",
     lambda m: (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    (r"甲、乙两人同时加工一批零件，甲每小时加工 (\d+) 个，乙每小时加工 (\d+) 个，(\d+) 小时共加工（ ）个零件",
     lambda m: (int(m.group(1)) + int(group2safe := int(m.group(2)))) * int(m.group(3))),
    # ---------------- 运算律的整理 ----------------
    (r"下面各式中，正确的加法交换律是（ ）", lambda m: "a＋b＝b＋a"),
    (r"下面各式中，正确的加法结合律是（ ）", lambda m: "（a＋b）＋c＝a＋（b＋c）"),
    (r"下面各式中，正确的乘法交换律是（ ）", lambda m: "a×b＝b×a"),
    (r"下面各式中，正确的乘法结合律是（ ）", lambda m: "（a×b）×c＝a×（b×c）"),
    (r"下面各式中，正确的乘法分配律是（ ）", lambda m: "（a＋b）×c＝a×c＋b×c"),
    (r"下面各式中，正确的分配律变形是（ ）", lambda m: "a×c＋b×c＝（a＋b）×c"),
    (r"下面各式中，与 a＋b＝b＋a 意思相同的是（ ）", lambda m: "a＋b＝b＋a"),
    (r"下面各式中，与（a×b）×c＝a×（b×c）意思相同的是（ ）",
     lambda m: "（a×b）×c＝a×（b×c）"),
    (r"下面各式中，与 a×b＝b×a 意思相同的是（ ）", lambda m: "a×b＝b×a"),
    (r"下面各式中，与（a＋b）＋c＝a＋（b＋c）意思相同的是（ ）",
     lambda m: "（a＋b）＋c＝a＋（b＋c）"),
    (r"下面各式中，表示乘法分配律的变形的是（ ）", lambda m: "a×c＋b×c＝（a＋b）×c"),
    (r"下面各式中，错误的是（ ）", lambda m: "（a×b）×c＝a×（b＋c）"),
    (r"下面各式中，把两个数的和与一个数相乘的那一条运算律用字母表示是（ ）",
     lambda m: "（a＋b）×c＝a×c＋b×c"),
    # ---------------- 易错点 ----------------
    (r"下面各式中，计算结果正确的是（ ）", lambda m: "45×99＋45＝4500"),
]

_COMPILED = [(re.compile(p), f) for p, f in _RULES]


def verify_item(it):
    """独立复算：只从题干重新解析数字并复算，不复用出题时的变量。

    返回 True（复算一致）/ False（不一致）/ None（该题型还没覆盖）。
    """
    q = it.get("q", "")
    for pat, fn in _COMPILED:
        m = pat.fullmatch(q)
        if not m:
            continue
        exp = fn(m)
        a = it.get("a")
        if it.get("type") == "input":
            if not isinstance(exp, int):
                return False
            return a == exp
        opts = it.get("opts") or []
        if not isinstance(a, int) or not (0 <= a < len(opts)):
            return False
        return str(opts[a]) == str(exp)
    return None


def main():
    build("B5", 18, CHAPTER, CHAPTER_PAGES, OUT_FILE, GENS,
          seed=20260705,
          title="苏教版四年级数学 · 下册第 5 单元",
          fillers={1: [fill_lv1], 2: [fill_lv2], 3: [fill_lv3]},
          verifier=verify_item,
          book_id="dn", book_name="四年级下册", id_prefix="b5")


if __name__ == "__main__":
    main()


