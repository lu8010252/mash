# -*- coding: utf-8 -*-
"""下册第 2 单元《三位数乘两位数》题库生成器

知识点：B2-1 … B2-11（见 知识点地图.md，对应课本 P20–P32）
输出：questions/questions_dn_unit02.json

每关 13 题 ＝ 基础 4 题(lv=1) ＋ 中等 4 题(lv=2) ＋ 拔高 5 题(lv=3)。
纪律：
- 每题答案一律由 Python 计算后写入 JSON，不手写答案、不写表达式；
- 每题必须带 hint / hint2 / sol，提示语里不出现任何阿拉伯数字（防泄题）；
- 竖式题写清「个位积、十位积、错位相加」；
- 乘数末尾有 0 的题写清「先算几乘几，再在积的末尾添几个 0」；
- 单价写成「元/件」，速度写成「千米/时」「米/分」，单位必须写进解析；
- verify_item 只从题干重新解析并复算，覆盖率必须 100%（未覆盖数为 0）。
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gen_common import (mk, mk_choice, build, rng, TARGET_LV)

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_FILE = os.path.join(ROOT, "questions", "questions_dn_unit02.json")


# ---------------------------------------------------------------- 常用提示语（不含任何数字）
H_STEP = "先用个位上的数去乘，再用十位上的数去乘，最后错位相加。"
H_SHIFT = "十位上的部分积末位要向左错一位再相加。"
H_ZERO_TAIL = "乘数末尾的零先不算，最后在积的末尾补上同样多的零。"
H_ZERO_MID = "中间的零要占着位置，零乘任何数都得零。"
H_PRICE = "总价等于单价乘数量，单价和数量都要写清单位。"
H_SPEED = "路程等于速度乘时间，单位要写清楚。"
H_EST = "把数看成最接近的整十数或整百数再相乘。"
H_SIMPLY = "先把整十整百的部分拆出来，再灵活计算。"
H_LAW = "一个因数不变，另一个因数乘几，积也乘几。"
H_COMPARE = "分别算出两边，再比较大小。"
H_TWO_STEP = "先求出一份是多少，再求几份是多少。"
H_CHECK = "算完想一想结果和实际情况对不对得上。"
H_UNIT = "先看题目问的是什么，单位要和题目保持一致。"
H_AREA = "先算出面积，再乘每平方米的量。"
H_COUNT = "求几个几，用乘法。"


# ---------------------------------------------------------------- 竖式解答
def sol_mul(a, b, unit=""):
    """三位数乘两位数的竖式过程：个位积、十位积、错位相加。

    乘数末尾有 0 的，先算前面部分，再写清在积的末尾添几个 0。
    """
    tail = f"（{unit}）" if unit else ""
    u, t = b % 10, b // 10
    if u == 0:
        return (f"乘数末尾的零先不算：先算 {a} × {t}＝{a * t}，\n"
                f"再在积的末尾添 1 个 0，{a * t} × 10＝{a * b}{tail}")
    p1, p2 = a * u, a * t
    return (f"先算个位：{a} × {u}＝{p1}；\n"
            f"再算十位：{a} × {t}＝{p2}，末位向左错一位写成 {p2 * 10}；\n"
            f"最后错位相加：{p1} ＋ {p2 * 10}＝{a * b}{tail}")


def est_hundred_ten(a, b):
    """估算：三位数看成最接近的整百数，两位数看成最接近的整十数。"""
    return ((a + 50) // 100) * 100 * ((b + 5) // 10) * 10


def est_ten_ten(a, b):
    """估算：两个数都看成最接近的整十数。"""
    return ((a + 5) // 10) * 10 * ((b + 5) // 10) * 10


def ticket_price(n, p1, p2, p3):
    """长阳动物园门票：分段计价。"""
    if n <= 50:
        return p1
    if n <= 100:
        return p2
    return p3


def max_product_of(digits):
    """用给定的数字组成一个两位数和一个三位数（每个数字只用一次），求最大的乘积。"""
    best = 0
    for two in range(10, 100):
        s2 = str(two)
        if len(set(s2)) != 2 or not set(s2) <= set(digits):
            continue
        for three in range(100, 1000):
            s3 = str(three)
            if len(set(s3)) != 3 or not set(s3) <= set(digits):
                continue
            if set(s2) & set(s3):
                continue
            best = max(best, two * three)
    return best


# ---------------------------------------------------------------- 本单元拔高题型
def g_vertical_add():
    """给出两个部分积，求错位相加的积"""
    a = rng.randint(124, 968)
    b = rng.randint(23, 86)
    p1, p2 = a * (b % 10), a * (b // 10)
    return mk("input",
              f"笔算 {a} × {b} 时，个位上的数乘 {a} 得 {p1}，十位上的数乘 {a} 得 {p2}，"
              f"两个部分积错位相加的积是（ ）", a * b,
              "两个部分积要错开一位再加上去。",
              "十位上的部分积末位向左挪一位，个位的部分积原地不动。",
              f"十位积 {p2} 末位左移写成 {p2 * 10}，个位积是 {p1}，"
              f"{p1} ＋ {p2 * 10}＝{a * b}", lv=3)


def g_zero_count_dn():
    """积的末尾有几个 0"""
    a = rng.choice([120, 150, 230, 240, 310, 320, 350, 420, 450, 610])
    b = rng.choice([20, 30, 40, 50])
    p = a * b
    z = len(str(p)) - len(str(p).rstrip("0"))
    return mk("input",
              f"笔算 {a} × {b} 的积，积的末尾有（ ）个 0", z,
              H_ZERO_TAIL,
              "先算出去掉末尾零的积，再数一数要补几个零。",
              f"{a} × {b}＝{p}，积的末尾有 {z} 个 0", lv=3)


def g_wrong_shift():
    """没有错位相加的易错辨析"""
    a = rng.randint(132, 967)
    b = rng.randint(23, 86)
    wrong = a * (b % 10) + a * (b // 10)
    return mk("input",
              f"小明笔算 {a} × {b} 时，把十位上的部分积直接写在了个位积的下面，没有向左错位，"
              f"算出的积是 {wrong}，正确的积是（ ）", a * b,
              "两个部分积相加前要先错开一位。",
              "想一想十位上的部分积末位应该写在哪一位上。",
              f"个位积是 {a * (b % 10)}，十位积是 {a * (b // 10)}，"
              f"末位向左错一位写成 {a * (b // 10) * 10}，"
              f"{a * (b % 10)} ＋ {a * (b // 10) * 10}＝{a * b}", lv=3)


def g_ticket_each():
    """每个班分别购票的总价"""
    p1, p2, p3 = 15, 13, 10
    n1, n2, n3 = rng.randint(36, 50), rng.randint(36, 50), rng.randint(36, 50)
    total = (ticket_price(n1, p1, p2, p3) * n1 + ticket_price(n2, p1, p2, p3) * n2
             + ticket_price(n3, p1, p2, p3) * n3)
    return mk("input",
              f"长阳动物园的门票价格规定如下：购票人数 1～50 人每人是 {p1} 元，"
              f"51～100 人每人是 {p2} 元，100 人以上每人是 {p3} 元。"
              f"一班有 {n1} 人，二班有 {n2} 人，三班有 {n3} 人。"
              f"每个班分别购票，一共需要（ ）元", total,
              "每个班的人数不多，要按各自的人数算钱。",
              "先看每个班的人数落在哪一段，再按那一段的单价算。",
              f"一班 {n1} 人：{n1} × {ticket_price(n1, p1, p2, p3)}＝"
              f"{n1 * ticket_price(n1, p1, p2, p3)}（元）；"
              f"二班 {n2} 人：{n2} × {ticket_price(n2, p1, p2, p3)}＝"
              f"{n2 * ticket_price(n2, p1, p2, p3)}（元）；"
              f"三班 {n3} 人：{n3} × {ticket_price(n3, p1, p2, p3)}＝"
              f"{n3 * ticket_price(n3, p1, p2, p3)}（元）；"
              f"一共 {total}（元）", lv=2)


def g_ticket_all():
    """三个班合起来购票的总价"""
    p1, p2, p3 = 15, 13, 10
    n1, n2, n3 = rng.randint(36, 50), rng.randint(36, 50), rng.randint(36, 50)
    n = n1 + n2 + n3
    total = ticket_price(n, p1, p2, p3) * n
    return mk("input",
              f"长阳动物园的门票价格规定如下：购票人数 1～50 人每人是 {p1} 元，"
              f"51～100 人每人是 {p2} 元，100 人以上每人是 {p3} 元。"
              f"一班有 {n1} 人，二班有 {n2} 人，三班有 {n3} 人。"
              f"三个班合起来购票，一共需要（ ）元", total,
              "合起来购票要按总人数算钱。",
              "先把三个班的人数加起来，再看总数落在哪一段。",
              f"总人数 {n1} ＋ {n2} ＋ {n3}＝{n}（人），"
              f"{n} 人每人是 {ticket_price(n, p1, p2, p3)} 元，"
              f"{n} × {ticket_price(n, p1, p2, p3)}＝{total}（元）", lv=3)


def g_ticket_save():
    """合起来购票比分别购票少付多少"""
    p1, p2, p3 = 15, 13, 10
    n1, n2, n3 = rng.randint(36, 50), rng.randint(36, 50), rng.randint(36, 50)
    n = n1 + n2 + n3
    each = (ticket_price(n1, p1, p2, p3) * n1 + ticket_price(n2, p1, p2, p3) * n2
            + ticket_price(n3, p1, p2, p3) * n3)
    allin = ticket_price(n, p1, p2, p3) * n
    return mk("input",
              f"长阳动物园的门票价格规定如下：购票人数 1～50 人每人是 {p1} 元，"
              f"51～100 人每人是 {p2} 元，100 人以上每人是 {p3} 元。"
              f"一班有 {n1} 人，二班有 {n2} 人，三班有 {n3} 人。"
              f"如果三个班合起来购票，比每个班分别购票一共要少付（ ）元", each - allin,
              "分别算一算两种买法一共要多少元，再相减。",
              "合起来购票的人多，单价可能更低，要两种情况都算出来。",
              f"分别购票一共 {each}（元）；合起来购票 {n1}＋{n2}＋{n3}＝{n} 人，"
              f"一共 {allin}（元）；{each}－{allin}＝{each - allin}（元）", lv=3)


def g_pipe_truck():
    """一车能不能运完"""
    w = rng.randint(4, 12)
    L = rng.randint(5, 9)
    n = rng.randint(20, 45)
    total = w * L * n
    T = total + rng.choice([-1, 0, 1, 1]) * rng.randint(100, 900)
    ok = total <= T
    return mk_choice(
        f"一种自来水管每米重 {w} 千克，每根长 {L} 米，运送这样的水管 {n} 根，"
        f"用一辆载重 {T} 千克的货车一次可以运完吗（ ）",
        "可以运完" if ok else "不能运完",
        ["不能运完" if ok else "可以运完", "不知道，要问司机", "要分成两次才运得完"],
        "先算出一共有多重，再和车的载重比一比。",
        "每根多重乘根数就是总重量。",
        f"每根重 {w} × {L}＝{w * L}（千克），{n} 根共 {w * L} × {n}＝{total}（千克），"
        f"{total} {'不超过' if ok else '超过'} {T} 千克，所以"
        f"{'可以运完' if ok else '不能运完'}",
        lv=3)


def g_digits_max():
    """用五个数字组成两位数和三位数，乘积最大"""
    digits = "01234"
    best = max_product_of(digits)
    return mk("input",
              f"用 0、1、2、3、4 这五个数字组成一个两位数和一个三位数（每个数字只用一次），"
              f"要使乘积最大，最大的乘积是（ ）", best,
              "把大的数字放在位值大的位置上，再把两种摆法比一比。",
              "两个因数越接近，乘积越大，可以先猜再验证。",
              f"把最大的两个数字与适当的数字搭配，逐个试算后，最大的乘积是 {best}", lv=3)


# ================================================================ 各关出题
def gen_b2_1():
    """三位数乘两位数的笔算"""
    out = []
    # ---- 基础（lv=1）：列竖式算
    for _ in range(2):
        a = rng.randint(102, 489)
        b = rng.randint(12, 48)
        out.append(mk("input", f"笔算 {a} × {b}，积是（ ）", a * b,
                      H_STEP, H_SHIFT, sol_mul(a, b), lv=1))
    # ---- 基础（lv=1）：错位相加的书写位置
    for _ in range(2):
        a = rng.randint(106, 487)
        b = rng.randint(13, 47)
        out.append(mk_choice(
            f"笔算 {a} × {b} 时，十位上的数乘 {a} 得到的积，末位应该（ ）",
            "与十位对齐",
            ["与个位对齐", "与百位对齐", "写在个位积的右边"],
            "错位相乘，第二个部分积要向左挪一位。",
            "十位上的数表示几个十，想一想它的积该写在哪一行。",
            f"{a} × {b} 的竖式中，十位上的数乘出的积末位与十位对齐，"
            f"再与个位积错位相加",
            lv=1))
    # ---- 中等（lv=2）：先乘后加
    for _ in range(2):
        a = rng.randint(124, 468)
        b = rng.randint(23, 47)
        c = rng.randint(120, 980)
        out.append(mk("input", f"计算 {a} × {b} ＋ {c}，结果是（ ）", a * b + c,
                      "先算乘法，再算加法。",
                      "同级运算先算乘法部分。",
                      f"先算 {a} × {b}＝{a * b}，再算 {a * b} ＋ {c}＝{a * b + c}", lv=2))
    # ---- 中等（lv=2）：十位上的部分积
    for _ in range(2):
        a = rng.randint(132, 948)
        b = rng.randint(13, 89)
        out.append(mk("input", f"笔算 {a} × {b} 时，十位上的数乘 {a} 得到的积是（ ）",
                      a * (b // 10),
                      "十位上的数表示几个十，要用它去乘另一个因数。",
                      "先找出乘数十位上的数，再去乘被乘数。",
                      f"{b} 的十位上是 {b // 10}，{a} × {b // 10}＝{a * (b // 10)}", lv=2))
    # ---- 拔高（lv=3）
    out.append(g_vertical_add())
    a = rng.randint(132, 986)
    b = rng.randint(24, 89)
    p = a * b
    out.append(mk("input", f"笔算 {a} × {b}，积的千位上的数字是（ ）", (p // 1000) % 10,
                  "先算出完整的积，再从右往左数出千位。",
                  "先算准积，再一位一位地去看。",
                  f"{a} × {b}＝{p}，从右往左数第四位是千位，数字是 {(p // 1000) % 10}",
                  lv=3))
    out.append(g_wrong_shift())
    out.append(g_zero_count_dn())
    out.append(mk_choice(
        f"笔算 {rng.randint(132, 986)} × {rng.randint(24, 89)} 时，下面哪种做法最容易出错（ ）",
        "十位上的部分积没有向左错一位就相加",
        ["个位上的数乘错了", "积的位数写少了", "把两个因数的位置写颠倒了"],
        "两个部分积相加前要错开一位。",
        "想一想十位上的部分积末位应该写在哪一位上。",
        "笔算三位数乘两位数最容易错在十位上的部分积没有向左错一位就相加",
        lv=3))
    return out


def gen_b2_2():
    """单价的数量关系"""
    out = []
    # ---- 基础（lv=1）：单价×数量＝总价
    p = rng.randint(6, 48)
    n = rng.randint(3, 16)
    out.append(mk("input", f"每支钢笔 {p} 元，买 {n} 支，一共要（ ）元", p * n,
                  H_PRICE, "总价＝单价×数量。",
                  f"{p} × {n}＝{p * n}（元）", lv=1))
    p = rng.randint(3, 12)
    n = rng.randint(4, 20)
    out.append(mk("input", f"每本练习本 {p} 元，买 {n} 本，一共要（ ）元", p * n,
                  H_PRICE, "总价＝单价×数量。",
                  f"{p} × {n}＝{p * n}（元）", lv=1))
    # ---- 基础（lv=1）：单价的写法
    p = rng.randint(6, 48)
    out.append(mk_choice(
        f"每支钢笔 {p} 元，单价可以写成（ ）",
        f"{p} 元/支",
        [f"{p} 支/元", f"{p} 元/本", f"{p} 本/支"],
        "单价要写清是每个什么多少钱。",
        "元和支之间用一个斜杠连起来读。",
        f"每支 {p} 元可以写成“{p} 元/支”，读作元每支", lv=1))
    # ---- 基础（lv=1）：两种商品一起买
    p1 = rng.randint(6, 30)
    n1 = rng.randint(3, 12)
    p2 = rng.randint(2, 9)
    n2 = rng.randint(2, 9)
    out.append(mk("input",
                  f"文具店里每支钢笔 {p1} 元，买 {n1} 支；每本练习本 {p2} 元，买 {n2} 本。"
                  f"一共要（ ）元", p1 * n1 + p2 * n2,
                  H_PRICE, "两种商品分别算出总价，再合起来。",
                  f"钢笔 {p1} × {n1}＝{p1 * n1}（元），练习本 {p2} × {n2}＝{p2 * n2}（元），"
                  f"{p1 * n1} ＋ {p2 * n2}＝{p1 * n1 + p2 * n2}（元）", lv=1))
    # ---- 中等（lv=2）
    p = rng.randint(80, 260)
    n = rng.randint(3, 16)
    out.append(mk("input", f"每套运动服 {p} 元，买了 {n} 套，一共要（ ）元", p * n,
                  H_PRICE, "总价＝单价×数量。",
                  f"{p} × {n}＝{p * n}（元）", lv=2))
    p = rng.randint(5, 38)
    n = rng.randint(4, 18)
    out.append(mk_choice(
        f"每千克草莓 {p} 元，买 {n} 千克，一共要（ ）元",
        f"{p}×{n}",
        [f"{p}＋{n}", f"{p}÷{n}", f"{n}－{p}"],
        "求一共要多少钱，用单价乘数量。",
        "总价＝单价×数量。",
        f"每千克 {p} 元，买 {n} 千克，列式为 {p}×{n}＝{p * n}（元）", lv=2))
    p = rng.randint(120, 380)
    n = rng.randint(12, 48)
    out.append(mk("input",
                  f"课桌椅的单价是 {p} 元/套，学校买了 {n} 套这样的课桌椅，一共要付（ ）元",
                  p * n, H_PRICE, "总价＝单价×数量。",
                  f"{p} × {n}＝{p * n}（元）", lv=2))
    n1 = rng.randint(12, 46)
    p1 = rng.randint(18, 96)
    n2 = rng.randint(12,  46)
    p2 = rng.randint(15, 88)
    out.append(mk("input",
                  f"水果店卖出苹果 {n1} 箱，每箱 {p1} 元；卖出橘子 {n2} 箱，每箱 {p2} 元。"
                  f"卖出这两种水果一共收入（ ）元", n1 * p1 + n2 * p2,
                  H_PRICE, "两种水果分别算出收入，再合起来。",
                  f"苹果 {p1} × {n1}＝{n1 * p1}（元），橘子 {p2} × {n2}＝{n2 * p2}（元），"
                  f"{n1 * p1} ＋ {n2 * p2}＝{n1 * p1 + n2 * p2}（元）", lv=2))
    # ---- 拔高（lv=3）
    p = rng.randint(12, 48)
    n = rng.randint(4, 16)
    t = p * n
    out.append(mk("input", f"一共要 {t} 元，单价 {p} 元/件，可以买（ ）件", t // p,
                  "总价除以单价就是件数。",
                  "单价×数量＝总价，用总价除以单价。",
                  f"{t} ÷ {p}＝{t // p}（件）", lv=3))
    p = rng.randint(8, 36)
    n = rng.randint(4, 16)
    t = p * n
    k = rng.randint(2, min(4, n))
    out.append(mk("input", f"买 {n} 件同样的商品一共要 {t} 元，其中 {k} 件要（ ）元",
                  k * p,
                  "先求出一件多少元，再求这几件要多少元。",
                  "先用总价除以数量求出单价。",
                  f"每件 {t} ÷ {n}＝{p}（元），{k} 件要 {p} × {k}＝{k * p}（元）", lv=3))
    p1 = rng.randint(6, 28)
    n1 = rng.randint(4, 14)
    p2 = p1 + rng.randint(1, 8)
    n2 = rng.randint(4, 14)
    if p1 * n1 == p2 * n2:
        return gen_b2_2()
    out.append(mk_choice(
        f"第一种买法：每件 {p1} 元，买 {n1} 件；第二种买法：每件 {p2} 元，买 {n2} 件。"
        f"哪种买法更省钱（ ）",
        "第一种方案便宜" if p1 * n1 < p2 * n2 else "第二种方案便宜",
        ["第一种方案便宜", "第二种方案便宜", "两种买法一样贵"],
        "分别算出两种买法一共要多少钱。",
        "总价＝单价×数量。",
        f"第一种 {p1}×{n1}＝{p1 * n1}（元），第二种 {p2}×{n2}＝{p2 * n2}（元），"
        f"{'第一种方案便宜' if p1 * n1 < p2 * n2 else '第二种方案便宜'}", lv=3))
    p0 = rng.randint(16, 40)
    p1 = p0 - rng.randint(1, 5)
    n = rng.randint(12, 48)
    out.append(mk("input",
                  f"一件商品原价 {p0} 元，现价 {p1} 元，商店卖出 {n} 件，共收入（ ）元",
                  p1 * n, H_PRICE, "现价×数量就是一共的收入。",
                  f"{p1} × {n}＝{p1 * n}（元）", lv=3))
    n = rng.randint(200, 860)
    p0 = rng.randint(12, 20)
    p1 = p0 - rng.randint(1, 4)
    m = rng.randint(60, n - 20)
    out.append(mk("input",
                  f"商店运进 {n} 个玩具熊，已经按原价 {p0} 元/个卖出 {m} 个，"
                  f"剩下的按现价 {p1} 元/个卖出，一共能收入（ ）元",
                  p0 * m + p1 * (n - m),
                  H_TWO_STEP, "先算原价卖出的收入，再算现价卖出的收入。",
                  f"还剩 {n} － {m}＝{n - m}（个）；"
                  f"按原价收入 {p0} × {m}＝{p0 * m}（元），"
                  f"按现价收入 {p1} × {n - m}＝{p1 * (n - m)}（元），"
                  f"一共 {p0 * m} ＋ {p1 * (n - m)}＝{p0 * m + p1 * (n - m)}（元）", lv=3))
    return out


def gen_b2_3():
    """速度的数量关系"""
    out = []
    # ---- 基础（lv=1）：速度×时间＝路程
    v = rng.randint(120, 340)
    t = rng.randint(3, 12)
    out.append(mk("input",
                  f"一列动车组列车每小时行 {v} 千米，行 {t} 小时，一共行（ ）千米", v * t,
                  H_SPEED, "路程＝速度×时间。",
                  f"{v} × {t}＝{v * t}（千米）", lv=1))
    v = rng.randint(150, 320)
    t = rng.randint(5, 15)
    out.append(mk("input",
                  f"李冬骑自行车每分行 {v} 米，行 {t} 分钟，一共行（ ）米", v * t,
                  H_SPEED, "速度×时间＝路程。",
                  f"{v} × {t}＝{v * t}（米）", lv=1))
    # ---- 基础（lv=1）：速度的写法
    v = rng.choice([85, 96, 105, 120, 245, 285, 340])
    out.append(mk_choice(
        f"每小时行 {v} 千米，速度可以写成（ ）",
        f"{v} 千米/时",
        [f"{v} 时/千米", f"{v} 千米/分", f"{v} 米/时"],
        "速度要写清是每个什么时间走多少路。",
        "千米和时之间用一个斜杠连起来读。",
        f"每小时 {v} 千米可以写成“{v} 千米/时”，读作千米每时", lv=1))
    v = rng.choice([16, 24, 35, 42])
    out.append(mk_choice(
        f"狮子奔跑的速度是每秒 {v} 米，速度可以写成（ ）",
        f"{v} 米/秒",
        [f"{v} 秒/米", f"{v} 米/分", f"{v} 千米/秒"],
        "速度要写清是每个什么时间走多少路。",
        "米和秒之间用一个斜杠连起来读。",
        f"每秒 {v} 米可以写成“{v} 米/秒”，读作米每秒", lv=1))
    # ---- 中等（lv=2）
    v = rng.choice([340, 350])
    t = rng.randint(3, 9)
    out.append(mk("input",
                  f"声音在空气中传播的速度约 {v} 米/秒，{t} 秒可传播（ ）米", v * t,
                  H_SPEED, "路程＝速度×时间。",
                  f"{v} × {t}＝{v * t}（米）", lv=2))
    v = rng.choice([245, 285, 300])
    t = rng.randint(8, 25)
    out.append(mk("input",
                  f"这架飞机的速度是 {v} 米/秒，{t} 秒可以飞行（ ）米", v * t,
                  H_SPEED, "路程＝速度×时间。",
                  f"{v} × {t}＝{v * t}（米）", lv=2))
    d = rng.randint(780, 1950)
    t = rng.choice([5, 6, 10, 13, 15])
    d = d // t * t
    out.append(mk("input",
                  f"小华家到学校的路程是 {d} 米，他用 {t} 分钟从家走到学校，"
                  f"平均速度是（ ）米/分", d // t,
                  "速度＝路程÷时间。",
                  "用一共走的路除以走的时间。",
                  f"{d} ÷ {t}＝{d // t}（米/分）", lv=2))
    v1 = rng.randint(45, 120)
    v2 = rng.randint(45, 120)
    t = rng.randint(2, 9)
    out.append(mk("input",
                  f"甲车每小时行 {v1} 千米，乙车每小时行 {v2} 千米，两车同行 {t} 小时，"
                  f"一共行（ ）千米", (v1 + v2) * t,
                  H_SPEED, "先算两车一小时一共行多少千米。",
                  f"每小时一共行 {v1} ＋ {v2}＝{v1 + v2}（千米），"
                  f"{v1 + v2} × {t}＝{(v1 + v2) * t}（千米）", lv=2))
    # ---- 拔高（lv=3）
    v = rng.choice([85, 90, 95, 100])
    t1 = rng.randint(5, 9)
    t2 = t1 + rng.randint(1, 3)
    while v * t1 % t2:
        t1 = rng.randint(5, 9)
        t2 = t1 + rng.randint(1, 3)
    out.append(mk("input",
                  f"一辆汽车以 {v} 千米/时的速度从甲地开往乙地，{t1} 小时到达。"
                  f"从乙地返回甲地时，因为下雨，用了 {t2} 小时。"
                  f"这辆汽车返回时的平均速度是（ ）千米/时", v * t1 // t2,
                  H_TWO_STEP, "先算甲乙两地之间的距离，再用路程除以时间。",
                  f"去时 {v} × {t1}＝{v * t1}（千米），"
                  f"返回速度 {v * t1} ÷ {t2}＝{v * t1 // t2}（千米/时）", lv=3))
    v = rng.choice([105, 120, 264, 300])
    t = rng.randint(4, 12)
    out.append(mk("input",
                  f"京沪高速列车的速度是 {v} 千米/时，大约 {t} 小时行完全程，"
                  f"全长大约（ ）千米", v * t,
                  H_SPEED, "路程＝速度×时间。",
                  f"{v} × {t}＝{v * t}（千米）", lv=3))
    v = rng.choice([340, 350, 400])
    t = rng.choice([10, 20, 25, 50])
    if v * t % 1000:
        t = 50 if v == 340 else 20
    out.append(mk("input",
                  f"声音在空气中传播的速度约 {v} 米/秒，{t} 秒能传播 {v * t} 米，"
                  f"合（ ）千米", v * t // 1000,
                  H_UNIT, "米换算成千米要把米数缩小一千倍。",
                  f"{v * t} ÷ 1000＝{v * t // 1000}（千米）", lv=3))
    v = rng.choice([85, 90, 95, 100])
    t1 = rng.randint(5, 9)
    t2 = t1 + rng.randint(1, 3)
    while v * t1 % t2:
        t1 = rng.randint(5, 9)
        t2 = t1 + rng.randint(1, 3)
    back = v * t1 // t2
    out.append(mk("input",
                  f"一辆汽车以 {v} 千米/时的速度从甲地开往乙地，{t1} 小时到达。"
                  f"这辆汽车返回甲地时用了 {t2} 小时，返回时的速度比去时每小时慢（ ）千米",
                  v - back,
                  H_TWO_STEP, "先分别算出去时和返回时的速度，再比较。",
                  f"路程 {v} × {t1}＝{v * t1}（千米），返回速度 {v * t1} ÷ {t2}＝{back}（千米/时），"
                  f"{v} － {back}＝{v - back}（千米/时）", lv=3))
    v = rng.randint(60, 120)
    t = rng.randint(3, 9)
    d = rng.randint(50, 260)
    out.append(mk("input",
                  f"汽车以 {v} 千米/时的速度行驶 {t} 小时，离出发地还有 {d} 千米没有到达，"
                  f"出发地到目的地的路程是（ ）千米", v * t + d,
                  H_TWO_STEP, "先算已经行走的路程，再加上剩下的路程。",
                  f"已经走 {v} × {t}＝{v * t}（千米），"
                  f"全程 {v * t} ＋ {d}＝{v * t + d}（千米）", lv=3))
    return out


def gen_b2_4():
    """口算与笔算综合"""
    out = []
    # ---- 基础（lv=1）：口算
    a = rng.choice([2, 3, 4, 5, 6, 7, 8, 9])
    b = rng.choice([100, 200, 300, 400, 500, 600, 700, 800])
    out.append(mk("input", f"口算 {a} × {b} ＝（ ）", a * b,
                  "先算一位数乘一位数，再在积的末尾添上几个零。",
                  "末尾的零先不算，最后补上。",
                  f"{a} × {b // 100}＝{a * (b // 100)}，末尾添 2 个 0，得 {a * b}", lv=1))
    a = rng.choice([20, 30, 40, 50, 60, 70, 80, 90])
    b = rng.choice([2, 3, 4, 5, 6, 7, 8, 9])
    out.append(mk("input", f"口算 {a} × {b} ＝（ ）", a * b,
                  "先算几十乘几，再在积的末尾添上一个零。",
                  "末尾的零先不算，最后补上。",
                  f"{a // 10} × {b}＝{a // 10 * b}，末尾添 1 个 0，得 {a * b}", lv=1))
    a = rng.randint(2, 9)
    b = rng.randint(2, 9)
    c = rng.randint(1, 9)
    out.append(mk("input", f"口算 {a} × {b} ＋ {c} ＝（ ）", a * b + c,
                  "先算乘法，再算加法。",
                  "同级运算先算乘法部分。",
                  f"{a} × {b}＝{a * b}，{a * b} ＋ {c}＝{a * b + c}", lv=1))
    a = rng.randint(2, 9)
    b = rng.randint(2, 9)
    c = rng.randint(1, 9)
    out.append(mk("input", f"口算 {a} × {b} ＋ {c} ＝（ ）", a * b + c,
                  "先算乘法，再算加法。",
                  "先乘后加，不要把加数一起乘进去。",
                  f"{a} × {b}＝{a * b}，{a * b} ＋ {c}＝{a * b + c}", lv=1))
    # ---- 中等（lv=2）：判断竖式对错
    for _ in range(2):
        a = rng.randint(124, 968)
        b = rng.randint(23, 86)
        wrong = a * (b % 10) + a * (b // 10)
        out.append(mk_choice(
            f"小丽说 {a} × {b} ＝ {wrong}，她的计算（ ）",
            "错了",
            ["对了", "对了一半", "无法确定"],
            "两个部分积相加前要先错开一位。",
            "想一想十位上的部分积末位应该写在哪一位上。",
            f"正确的积是 {a * b}，小丽没有向左错位，所以她的计算错了",
            lv=2))
    n = rng.randint(106, 243)
    w = rng.choice([15, 25, 40, 50])
    out.append(mk("input",
                  f"大众粮油批发部一天卖出大米 {n} 袋，每袋 {w} 千克，"
                  f"卖出大米的总质量是（ ）千克", n * w,
                  H_COUNT, "总数＝每份数×份数。",
                  f"{w} × {n}＝{n * w}（千克）", lv=2))
    a = rng.randint(124, 468)
    b = rng.randint(23, 47)
    c = rng.randint(120, 980)
    d = rng.randint(13, 46)
    out.append(mk("input", f"计算 {a} × {b} ＋ {c} × {d}，结果是（ ）", a * b + c * d,
                  "两个乘法分别算出来，再相加。",
                  "先把两个乘法算完，再做加法。",
                  f"{a} × {b}＝{a * b}，{c} × {d}＝{c * d}，"
                  f"{a * b} ＋ {c * d}＝{a * b + c * d}", lv=2))
    # ---- 拔高（lv=3）
    n = rng.choice([12, 15, 18, 24, 30])
    m = rng.choice([6, 8, 9, 10, 12])
    k = rng.choice([2, 3, 4, 6])
    while (n * m) % k:
        k = rng.choice([2, 3, 4, 6])
    out.append(mk("input",
                  f"每盒装 {n} 支笔，买了 {m} 盒，平均分给 {k} 个班，每班分到（ ）支",
                  n * m // k,
                  H_TWO_STEP, "先算一共有多少支，再平均分。",
                  f"一共 {n} × {m}＝{n * m}（支），{n * m} ÷ {k}＝{n * m // k}（支）", lv=3))
    a = rng.randint(124, 968)
    b = rng.randint(23, 86)
    c = rng.randint(124, 968)
    d = rng.randint(23, 86)
    if a * b == c * d:
        c += 7
    out.append(mk_choice(
        f"比较 {a} × {b} 和 {c} × {d} 的积，（ ）",
        "第一个积大" if a * b > c * d else ("第二个积大" if a * b < c * d else "两个积相等"),
        ["第一个积大", "第二个积大", "两个积相等"],
        H_COMPARE, "把两个积都算出来再比。",
        f"{a} × {b}＝{a * b}，{c} × {d}＝{c * d}，"
        f"{'第一个积大' if a * b > c * d else ('第二个积大' if a * b < c * d else '两个积相等')}",
        lv=3))
    k = rng.choice([3, 4, 5, 6, 7, 8, 9])
    p = k * rng.randint(12, 40)
    m = rng.randint(2, 9)
    out.append(mk("input", f"一个数乘 {k} 等于 {p}，这个数乘 {m} 等于（ ）", p // k * m,
                  "先用除法求出这个数，再乘。",
                  "乘除法互为逆运算。",
                  f"{p} ÷ {k}＝{p // k}，{p // k} × {m}＝{p // k * m}", lv=3))
    a = rng.randint(124, 468)
    b = rng.randint(23, 47)
    c = rng.randint(120, 980)
    d = rng.randint(23, 47)
    if a * b == c * d:          # 两个积相同就没法做减法，重新取一个乘数
        d = rng.randint(23, 47)
    if a * b < c * d:           # 保证大数减小数，结果恒为正
        a, b, c, d = c, d, a, b
    out.append(mk("input", f"计算 {a} × {b} － {c} × {d}，结果是（ ）", a * b - c * d,
                  "两个乘法分别算出来，再相减。",
                  "先把两个乘法算完，再做减法。",
                  f"{a} × {b}＝{a * b}，{c} × {d}＝{c * d}，"
                  f"{a * b} － {c * d}＝{a * b - c * d}", lv=3))
    t = rng.randint(8, 25)
    p = rng.choice([6, 8, 10, 12, 15, 20])
    m = p * rng.randint(2, 9)
    out.append(mk("input",
                  f"小明 {t} 分钟做 {p} 道题，照这样的速度，做 {m} 道题需要（ ）分钟",
                  t * m // p,
                  H_TWO_STEP, "先求每分钟做几道题，再算需要多少分钟。",
                  f"做 {p} 道题要 {t} 分钟，做 {m} 道题是 {p} 道的 {m // p} 倍，"
                  f"用的时间也是 {t} 分钟的 {m // p} 倍，"
                  f"{t} × {m // p}＝{t * m // p}（分钟）", lv=3))
    return out


def gen_b2_5():
    """求单价的问题"""
    out = []
    # ---- 基础（lv=1）：总价÷数量＝单价
    n = rng.randint(6, 12)
    p = rng.randint(18, 60)
    t = p * n
    out.append(mk("input",
                  f"李老师买 {n} 个篮球用了 {t} 元，篮球的单价是（ ）元/个", p,
                  "总价除以数量就是单价。",
                  "用一共的钱除以买的个数。",
                  f"{t} ÷ {n}＝{p}（元/个）", lv=1))
    p = rng.choice([18, 24, 26, 31, 36])
    n = rng.randint(2, 5)
    t = p * n
    out.append(mk("input",
                  f"《童话故事》的单价是 {p} 元/本，{t} 元可以买（ ）本", n,
                  "总价除以单价就是本数。",
                  "单价×数量＝总价，用总价除以单价。",
                  f"{t} ÷ {p}＝{n}（本）", lv=1))
    n = rng.randint(4, 15)
    p = rng.randint(6, 30)
    t = p * n
    out.append(mk("input",
                  f"买 {n} 本同样的练习本一共要 {t} 元，每本（ ）元", p,
                  "总价除以数量就是单价。",
                  "用一共的钱除以本数。",
                  f"{t} ÷ {n}＝{p}（元）", lv=1))
    p = rng.randint(6, 30)
    n = rng.randint(3, 12)
    t = p * n
    out.append(mk("input", f"每支钢笔 {p} 元，{t} 元可以买（ ）支", n,
                  "总价除以单价就是支数。",
                  "单价×数量＝总价，用总价除以单价。",
                  f"{t} ÷ {p}＝{n}（支）", lv=1))
    # ---- 中等（lv=2）
    n = rng.randint(6, 24)
    p = rng.randint(3, 26)
    t = p * n
    out.append(mk("input", f"一盒 {n} 支同样的彩笔一共 {t} 元，一支（ ）元", p,
                  "总价除以数量就是单价。",
                  "用一共的钱除以支数。",
                  f"{t} ÷ {n}＝{p}（元）", lv=2))
    n = rng.randint(300, 860)
    p0 = rng.randint(14, 20)
    p1 = p0 - rng.randint(1, 4)
    m = rng.randint(80, n - 40)
    out.append(mk("input",
                  f"商店运进 {n} 个玩具熊，已经按原价 {p0} 元/个卖出 {m} 个，"
                  f"剩下的按现价 {p1} 元/个卖出，还能收入（ ）元", p1 * (n - m),
                  H_TWO_STEP, "剩下的个数要用总数减去已经卖出的个数。",
                  f"还剩 {n} － {m}＝{n - m}（个），"
                  f"{p1} × {n - m}＝{p1 * (n - m)}（元）", lv=2))
    t = rng.randint(60, 480)
    p = rng.randint(8, 40)
    out.append(mk_choice(
        f"已知总价 {t} 元，单价 {p} 元，求可以买多少件，列式是（ ）",
        f"{t}÷{p}",
        [f"{t}×{p}", f"{p}÷{t}", f"{t}＋{p}"],
        "总价除以单价就是件数。",
        "单价×数量＝总价，反过来用除法。",
        f"单价×数量＝总价，所以数量＝总价÷单价，列式为 {t}÷{p}", lv=2))
    n = rng.randint(6, 24)
    p = rng.randint(3, 26)
    t = p * n
    out.append(mk("input",
                  f"一共买了 {n} 支同样的铅笔，用去 {t} 元，平均每支（ ）元", p,
                  "总价除以数量就是单价。",
                  "用一共的钱除以总支数。",
                  f"{t} ÷ {n}＝{p}（元）", lv=2))
    # ---- 拔高（lv=3）
    n = rng.randint(300, 860)
    p0 = rng.randint(14, 20)
    p1 = p0 - rng.randint(1, 4)
    m = rng.randint(80, n - 40)
    out.append(mk("input",
                  f"商店运进 {n} 个玩具熊，已经按原价 {p0} 元/个卖出 {m} 个，"
                  f"剩下的按现价 {p1} 元/个卖出，一共能收入（ ）元", p0 * m + p1 * (n - m),
                  H_TWO_STEP, "原价卖出的和现价卖出的要分开算。",
                  f"按原价收入 {p0} × {m}＝{p0 * m}（元）；"
                  f"还剩 {n} － {m}＝{n - m}（个），按现价收入 {p1} × {n - m}＝{p1 * (n - m)}（元）；"
                  f"一共 {p0 * m} ＋ {p1 * (n - m)}＝{p0 * m + p1 * (n - m)}（元）", lv=3))
    p0 = rng.randint(30, 90)
    d = rng.randint(3, 12)
    n = rng.randint(12, 48)
    out.append(mk("input",
                  f"一件商品原价 {p0} 元，现在降价 {d} 元卖出，卖出 {n} 件比按原价卖少收（ ）元",
                  d * n,
                  "每件少收的钱乘件数就是一共少收的钱。",
                  "先算每件少收多少元。",
                  f"每件少收 {p0} － {p0 - d}＝{d}（元），{d} × {n}＝{d * n}（元）", lv=3))
    n = rng.randint(6, 12)
    p = rng.randint(18, 60)
    t = p * n
    p2 = rng.randint(12, 40)
    out.append(mk("input",
                  f"李老师买 {n} 个篮球用了 {t} 元。改买单价 {p2} 元/个的足球，"
                  f"付同样的 {t} 元，可以买（ ）个", t // p2,
                  H_TWO_STEP, "钱不变，单价变小，能买的个数就变多。",
                  f"{t} ÷ {p2}＝{t // p2}（个）", lv=3))
    n = rng.randint(3, 12)
    unit_new = rng.choice([6, 8, 9, 10, 12, 15])
    d = None
    for _ in range(80):
        cand = rng.randint(2, 6)
        if (cand * n) % unit_new == 0:
            d = cand
            break
    if d is None:
        return gen_b2_5()
    p = unit_new + d
    t = p * n
    out.append(mk("input",
                  f"买 {n} 件同样的商品共 {t} 元，如果单价降低 {d} 元，"
                  f"那么用同样的钱可以买（ ）件", t // unit_new,
                  H_TWO_STEP, "先求出一件原来多少钱，再算降价后一件多少钱。",
                  f"原来每件 {t} ÷ {n}＝{p}（元），降价后每件 {p} － {d}＝{unit_new}（元），"
                  f"{t} ÷ {unit_new}＝{t // unit_new}（件）", lv=3))
    out.append(mk_choice(
        "甲商品单价高、买的件数少，乙商品单价低、买的件数多。"
        "比较两种买法一共花的钱，正确的做法是（ ）",
        "分别算出两种买法的总价，再比较",
        ["只比较两个单价", "只比较两个件数", "谁的数字大谁花的钱多"],
        H_COMPARE, "总价＝单价×数量，要先算总价。",
        "两种买法都要先算出一共花多少元，再比大小", lv=3))
    return out


def gen_b2_6():
    """三步计算的实际问题"""
    out = []
    # ---- 基础（lv=1）
    n = rng.choice([12, 16, 18, 24, 32])
    t = rng.randint(4, 12)
    out.append(mk("input",
                  f"李师傅每小时加工 {n} 个零件，{t} 小时加工（ ）个零件", n * t,
                  H_COUNT, "每小时加工的个数乘时间就是总数。",
                  f"{n} × {t}＝{n * t}（个）", lv=1))
    t = rng.randint(4, 12)
    p = 24 * t
    out.append(mk("input",
                  f"李师傅 {t} 小时加工了 {p} 个零件，平均每小时加工（ ）个", p // t,
                  "总数除以时间就是每小时加工的个数。",
                  "用一共加工的个数除以用的时间。",
                  f"{p} ÷ {t}＝{p // t}（个）", lv=1))
    a = rng.randint(12, 48)
    b = rng.choice([8, 12, 15, 20, 24])
    out.append(mk("input",
                  f"奶牛场有 {a} 头奶牛，每头奶牛每天吃草 {b} 千克，"
                  f"这些奶牛一天一共吃草（ ）千克", a * b,
                  H_COUNT, "头数乘每头的千克数就是一天的总量。",
                  f"{b} × {a}＝{a * b}（千克）", lv=1))
    c = rng.choice([95, 115, 120, 135, 150])
    t = rng.randint(20, 60)
    out.append(mk("input",
                  f"一份稿件有 {c * 100} 个字，张小红平均每分钟能打 {c} 个字，"
                  f"{t} 分钟能打（ ）个字", c * t,
                  H_COUNT, "每分钟打的字数乘时间就是能打的字数。",
                  f"{c} × {t}＝{c * t}（个字）", lv=1))
    # ---- 中等（lv=2）
    a = rng.randint(12, 48)
    b = rng.choice([8, 12, 15, 20, 24])
    d = rng.choice([20, 25, 30])
    out.append(mk("input",
                  f"奶牛场有 {a} 头奶牛，每头奶牛每天吃草 {b} 千克，照这样计算，"
                  f"这些奶牛 {d} 天一共吃草（ ）千克", a * b * d,
                  H_TWO_STEP, "先算一天吃多少，再算这些天吃多少。",
                  f"一天 {b} × {a}＝{a * b}（千克），{a * b} × {d}＝{a * b * d}（千克）", lv=2))
    n = rng.choice([12, 16, 18, 24])
    t = rng.randint(4, 12)
    out.append(mk("input", f"李师傅每小时加工 {n} 个零件，加工 {n * t} 个零件要（ ）小时", t,
                  "总数除以每小时加工的个数就是时间。",
                  "用加工的总数除以每小时加工的个数。",
                  f"{n * t} ÷ {n}＝{t}（小时）", lv=2))
    c = rng.choice([95, 115, 120, 135])
    t = rng.randint(20, 40)
    w = c * (t + rng.randint(2, 12))
    out.append(mk("input",
                  f"一份稿件有 {w} 个字，张小红平均每分钟能打 {c} 个字，"
                  f"她 {t} 分钟打了 {c * t} 个字，这份稿件还剩（ ）个字", w - c * t,
                  H_TWO_STEP, "先算已经打了多少字，再用总字数减去它。",
                  f"已经打了 {c} × {t}＝{c * t}（个字），"
                  f"还剩 {w} － {c * t}＝{w - c * t}（个字）", lv=2))
    p = rng.randint(6, 24)
    n = rng.randint(3, 14)
    t = p * n + rng.randint(10, 120)
    out.append(mk("input",
                  f"每千克苹果 {p} 元，买了 {n} 千克，付了 {t} 元，应找回（ ）元", t - p * n,
                  H_TWO_STEP, "先算买苹果一共要多少钱，再用付出的钱减去它。",
                  f"苹果一共 {p} × {n}＝{p * n}（元），应找回 {t} － {p * n}＝{t - p * n}（元）", lv=2))
    # ---- 拔高（lv=3）
    n = rng.randint(105, 165)
    w = rng.choice([48, 56, 64, 72])
    d = rng.choice([12, 16, 20, 24])
    out.append(mk("input",
                  f"胡明家有 {n} 棵银杏树，去年平均每棵收获银杏 {w} 千克。"
                  f"今年预计每棵比去年多收获 {d} 千克，今年预计能收获银杏（ ）千克",
                  n * (w + d),
                  H_TWO_STEP, "先算今年每棵能收获多少千克，再乘棵数。",
                  f"今年每棵 {w} ＋ {d}＝{w + d}（千克），"
                  f"{w + d} × {n}＝{n * (w + d)}（千克）", lv=3))
    n = rng.randint(18, 36)
    ps = sorted(rng.sample([68, 72, 78, 85, 92, 104], 3))
    p1, p2, p3 = ps
    out.append(mk("input",
                  f"星星服装店有三种鼓号队服，单价分别是 {p1} 元/套、{p2} 元/套和 {p3} 元/套。"
                  f"学校为鼓号队 {n} 名同学订购队服，最多要用（ ）元", n * p3,
                  H_TWO_STEP, "要花最多的钱，就选最贵的队服。",
                  f"最贵的是 {p3} 元/套，{p3} × {n}＝{n * p3}（元）", lv=3))
    ps = sorted(rng.sample([24, 26, 28, 31], 4))
    p1, p2, p3, p4 = ps
    n = rng.randint(8, 16)
    out.append(mk("input",
                  f"一套《历史故事》共 4 册，各册的单价分别是 {p1} 元/本、{p2} 元/本、"
                  f"{p3} 元/本和 {p4} 元/本。买 {n} 套《历史故事》一共要用（ ）元",
                  n * (p1 + p2 + p3 + p4),
                  H_TWO_STEP, "先算一套要多少钱，再算买这些套要多少钱。",
                  f"一套 {p1} ＋ {p2} ＋ {p3} ＋ {p4}＝{p1 + p2 + p3 + p4}（元），"
                  f"{p1 + p2 + p3 + p4} × {n}＝{n * (p1 + p2 + p3 + p4)}（元）", lv=3))
    c = rng.choice([95, 115, 120, 135])
    t = rng.randint(20, 40)
    w = c * (t + rng.randint(2, 12))
    out.append(mk("input",
                  f"一份稿件有 {w} 个字，张小红平均每分钟能打 {c} 个字，"
                  f"她 {t} 分钟打了 {c * t} 个字，还要（ ）分钟才能打完这份稿件", w // c - t,
                  H_TWO_STEP, "先算打完这份稿件一共要多少分钟，再减去已经用的时间。",
                  f"打完一共要 {w} ÷ {c}＝{w // c}（分钟），"
                  f"还要 {w // c} － {t}＝{w // c - t}（分钟）", lv=3))
    n = rng.randint(18, 36)
    ps = sorted(rng.sample([68, 72, 78, 85, 92, 104], 3))
    p1, p2, p3 = ps
    out.append(mk("input",
                  f"星星服装店有三种鼓号队服，单价分别是 {p1} 元/套、{p2} 元/套和 {p3} 元/套。"
                  f"学校为鼓号队 {n} 名同学订购队服，最少要用（ ）元", n * p1,
                  H_TWO_STEP, "要花最少的钱，就选最便宜的队服。",
                  f"最便宜的是 {p1} 元/套，{p1} × {n}＝{n * p1}（元）", lv=3))
    return out


def gen_b2_7():
    """积的变化规律"""
    out = []
    # ---- 基础（lv=1）：照着例子直接写出积
    a = rng.choice([12, 15, 16, 18, 20, 24, 25])
    b = rng.choice([3, 4, 5, 6, 8])
    p = a * b
    out.append(mk("input",
                  f"照着例子直接写出积：{a} × {b} ＝ {p}，那么 {a} × {b * 10} ＝（ ）", p * 10,
                  H_LAW, "一个因数乘十，积也乘十。",
                  f"{b * 10} 是 {b} 的 10 倍，积也是 {p} 的 10 倍：{p} × 10＝{p * 10}", lv=1))
    a = rng.choice([12, 15, 16, 18, 20, 24, 25])
    b = rng.choice([3, 4, 5, 6, 8])
    p = a * b
    out.append(mk("input",
                  f"照着例子直接写出积：{a} × {b} ＝ {p}，那么 {a * 10} × {b} ＝（ ）", p * 10,
                  H_LAW, "一个因数乘十，积也乘十。",
                  f"{a * 10} 是 {a} 的 10 倍，积也是 {p} 的 10 倍：{p} × 10＝{p * 10}", lv=1))
    a = rng.choice([12, 15, 16, 18, 20, 24, 25])
    b = rng.choice([3, 4, 5, 6, 8])
    p = a * b
    out.append(mk("input",
                  f"照着例子直接写出积：{a} × {b} ＝ {p}，那么 {a * 10} × {b * 10} ＝（ ）", p * 100,
                  H_LAW, "两个因数都乘十，积要乘十十得百。",
                  f"两个因数都扩大到原来的 10 倍，积扩大到原来的 10 × 10＝100 倍："
                  f"{p} × 100＝{p * 100}", lv=1))
    a = rng.choice([12, 15, 16, 18, 20, 24, 25])
    b = rng.choice([3, 4, 5, 6, 8])
    p = a * b
    out.append(mk("input",
                  f"照着例子直接写出积：{a} × {b} ＝ {p}，那么 {a} × {b * 2} ＝（ ）", p * 2,
                  H_LAW, "一个因数乘二，积也乘二。",
                  f"{b * 2} 是 {b} 的 2 倍，积也是 {p} 的 2 倍：{p} × 2＝{p * 2}", lv=1))
    # ---- 中等（lv=2）
    k = rng.choice([2, 3, 4, 5, 6, 8, 10])
    out.append(mk_choice(
        f"一个乘数不变，另一个乘数乘 {k}，得到的积就等于原来的积乘（ ）",
        f"{k}",
        ["1", f"{k + 1}", f"{k * 10}"],
        H_LAW, "积跟着变化的那个乘数一起变化。",
        f"一个乘数不变，另一个乘数乘 {k}，得到的积就等于原来的积乘 {k}", lv=2))
    a = rng.choice([12, 15, 16, 18, 20, 24, 25])
    b = rng.choice([3, 4, 5, 6, 8])
    p = a * b
    k = rng.choice([2, 3, 4, 5, 6, 8, 10])
    out.append(mk("input",
                  f"已知 {a} × {b} ＝ {p}，一个因数不变，另一个因数扩大到原来的 {k} 倍，积是（ ）",
                  p * k,
                  H_LAW, "积跟着扩大的那个因数一起扩大相同的倍数。",
                  f"{a} × {b}＝{p}，积扩大到原来的 {k} 倍：{p} × {k}＝{p * k}", lv=2))
    a = rng.choice([12, 15, 16, 18, 20, 24, 25])
    b = rng.choice([3, 4, 5, 6, 8])
    p = a * b
    m = rng.choice([2, 3, 4, 5, 6])
    n = rng.choice([2, 3, 4, 5, 6])
    out.append(mk("input",
                  f"已知 {a} × {b} ＝ {p}，两个因数分别扩大到原来的 {m} 倍和 {n} 倍，积是（ ）",
                  p * m * n,
                  "两个因数都扩大，积扩大的倍数是两者倍数的乘。",
                  "先把两个倍数的乘积算出来，再乘原来的积。",
                  f"积扩大到原来的 {m} × {n}＝{m * n} 倍：{p} × {m * n}＝{p * m * n}", lv=2))
    a = rng.choice([12, 15, 16, 18, 20, 24, 25])
    b = rng.choice([3, 4, 5, 6, 8])
    p = a * b
    k = rng.choice([2, 3, 4, 5, 6, 8, 10])
    out.append(mk("input",
                  f"照规律推算，已知 {a} × {b} ＝ {p}，那么 {a} × {b * k} ＝（ ）", p * k,
                  H_LAW, "先看乘数扩大了几倍，再把这个倍数乘到原来的积上。",
                  f"{b * k} 是 {b} 的 {k} 倍，所以积是 {p} 的 {k} 倍：{p} × {k}＝{p * k}", lv=2))
    # ---- 拔高（lv=3）
    k = rng.choice([2, 3, 4, 5, 6, 8, 10])
    out.append(mk_choice(
        f"一个乘数不变，另一个乘数乘 {k}，得到的积与原来的积相比（ ）",
        f"扩大到原来的 {k} 倍",
        [f"扩大到原来的 {k + 1} 倍", "和原来的积一样大", f"缩小到原来的 {k} 分之一"],
        H_LAW, "积跟着变化的乘数一起变化。",
        f"另一个乘数乘 {k}，积也乘 {k}，所以积扩大到原来的 {k} 倍", lv=3))
    a = rng.choice([12, 15, 16, 18, 20, 24, 25])
    b = rng.choice([3, 4, 5, 6, 8])
    p = a * b
    m = rng.choice([2, 3, 4, 5, 6])
    n = rng.choice([2, 3, 4, 5, 6])
    while (p * m) % n:
        n = rng.choice([2, 3, 4, 5, 6])
    out.append(mk("input",
                  f"已知 {a} × {b} ＝ {p}，一个因数扩大到原来的 {m} 倍，"
                  f"另一个因数缩小到原来的 {n} 分之一，积是（ ）", p * m // n,
                  H_LAW, "一个因数乘几，积就乘几。",
                  f"积先扩大到原来的 {m} 倍得 {p * m}，再缩小到原来的 {n} 分之一："
                  f"{p * m} ÷ {n}＝{p * m // n}", lv=3))
    a = rng.choice([12, 15, 16, 18, 20, 24, 25])
    b = rng.choice([3, 4, 5, 6, 8])
    k = rng.choice([2, 3, 4, 5, 6, 8, 10])
    out.append(mk_choice(
        f"比较 {a} × {b * k} 与 {a * k} × {b} 的积，（ ）",
        "两个积相等",
        ["第一个积大", "第二个积大", "无法比较"],
        H_COMPARE, "把两个算式都乘起来看看。",
        f"{a} × {b * k}＝{a * b * k}，{a * k} × {b}＝{a * b * k}，两个积相等", lv=3))
    a = rng.choice([12, 15, 16, 18, 20, 24, 25])
    b = rng.choice([3, 4, 5, 6, 8])
    p = a * b
    m = rng.choice([2, 3, 4, 5, 6])
    n = rng.choice([2, 3, 4, 5, 6])
    out.append(mk("input",
                  f"已知 {a} × {b} ＝ {p}，两个因数分别乘 {m} 和 {n}，"
                  f"积扩大到原来的（ ）倍", m * n,
                  H_LAW, "两个因数分别乘几，积就乘几的乘。",
                  f"积扩大到原来的 {m} × {n}＝{m * n} 倍", lv=3))
    p = rng.randint(18, 60)
    n = rng.randint(4, 12)
    k = rng.choice([2, 3, 4, 5, 6, 8])
    out.append(mk("input",
                  f"一种计算器的单价是 {p} 元/个。照这样计算，"
                  f"买 {n * k} 个这样的计算器要（ ）元", p * n * k,
                  H_LAW, "个数扩大了几倍，总价也扩大几倍。",
                  f"买 {n} 个要 {p} × {n}＝{p * n}（元），{n * k} 个是 {n} 的 {k} 倍，"
                  f"要 {p * n} × {k}＝{p * n * k}（元）", lv=3))
    return out


def gen_b2_8():
    """面积相关的乘法问题"""
    out = []
    # ---- 基础（lv=1）
    s = rng.choice([450, 650, 750, 850, 950])
    w = rng.choice([15, 18, 20, 25])
    out.append(mk("input",
                  f"月星小区有 {s} 平方米草坪，每平方米草坪每天大约能释放氧气 {w} 克，"
                  f"这些草坪每天大约能释放氧气（ ）克", s * w,
                  H_AREA, "每平方米的量乘面积就是总量。",
                  f"{w} × {s}＝{s * w}（克）", lv=1))
    s = rng.choice([450, 650, 750, 850, 950])
    w = rng.choice([15, 18, 20, 25])
    out.append(mk("input",
                  f"月星小区有 {s} 平方米草坪，每平方米草坪每天大约能吸收二氧化碳 {w} 克，"
                  f"这些草坪每天大约能吸收二氧化碳（ ）克", s * w,
                  H_AREA, "每平方米的量乘面积就是总量。",
                  f"{w} × {s}＝{s * w}（克）", lv=1))
    L = rng.choice([24, 36, 48, 60, 72])
    W = rng.choice([15, 20, 25, 30])
    out.append(mk("input", f"一个长方形花圃长 {L} 米、宽 {W} 米，它的面积是（ ）平方米", L * W,
                  H_AREA, "长方形面积＝长×宽。",
                  f"{L} × {W}＝{L * W}（平方米）", lv=1))
    e = rng.choice([15, 20, 25, 30, 40])
    out.append(mk("input", f"一个正方形苗圃边长 {e} 米，它的面积是（ ）平方米", e * e,
                  H_AREA, "正方形面积＝边长×边长。",
                  f"{e} × {e}＝{e * e}（平方米）", lv=1))
    # ---- 中等（lv=2）
    s = rng.choice([850, 750, 650])
    w = 20
    out.append(mk("input",
                  f"月星小区有 {s} 平方米草坪，每平方米草坪每天大约能吸收二氧化碳 {w} 克，"
                  f"用竖式计算这些草坪每天大约能吸收二氧化碳（ ）克", s * w,
                  H_ZERO_TAIL, "乘数末尾的零先不算，最后在积的末尾添上零。",
                  sol_mul(s, w, "克"), lv=2))
    a = rng.choice([120, 150, 230, 240, 310, 350])
    b = rng.choice([20, 30, 40, 50])
    out.append(mk_choice(
        f"用竖式计算 {a} × {b}，正确的做法是（ ）",
        f"先算 {a} × {b // 10}，再在积的末尾添 1 个 0",
        [f"把 {a} 和 {b} 的每一位都照着乘",
         f"先算 {a} × {b}，再把积除以 10",
         "把末尾的零去掉，算出来的积就是答案"],
        H_ZERO_TAIL,
        "乘数末尾有几个零，积的末尾就要补几个零。",
        f"{a} × {b // 10}＝{a * (b // 10)}，末尾添 1 个 0，得 {a * b}", lv=2))
    s = rng.choice([320, 450, 560, 680])
    k = rng.choice([8, 12, 15, 20])
    out.append(mk("input",
                  f"操场有 {s} 平方米，每平方米铺草皮需要 {k} 元，铺满这个操场需要（ ）元",
                  s * k, H_AREA, "每平方米的花费乘面积就是总花费。",
                  f"{k} × {s}＝{s * k}（元）", lv=2))
    a = rng.choice([20, 30, 40, 50])
    L = a * rng.randint(3, 8)
    W = a * rng.randint(3, 8)
    out.append(mk("input",
                  f"用边长 {a} 分米的地砖铺客厅地面，客厅长 {L} 分米、宽 {W} 分米，"
                  f"一共要用（ ）块地砖", (L // a) * (W // a),
                  H_TWO_STEP, "先算出沿长和沿宽各能铺多少块。",
                  f"沿长 {L} ÷ {a}＝{L // a}（块），沿宽 {W} ÷ {a}＝{W // a}（块），"
                  f"一共 {L // a} × {W // a}＝{(L // a) * (W // a)}（块）", lv=2))
    # ---- 拔高（lv=3）
    L = rng.choice([60, 80, 90, 120])
    W = rng.choice([40, 50, 60])
    e = rng.choice([90, 100, 110, 120])      # 苗圃面积一定大于花圃面积，差为正
    out.append(mk("input",
                  f"林庄有一个长方形花圃，长 {L} 米，宽 {W} 米；一个正方形苗圃，边长 {e} 米。"
                  f"苗圃的面积比花圃大（ ）平方米", e * e - L * W,
                  H_TWO_STEP, "分别算出两个面积，再比较相差多少。",
                  f"花圃 {L} × {W}＝{L * W}（平方米），苗圃 {e} × {e}＝{e * e}（平方米），"
                  f"{e * e} － {L * W}＝{e * e - L * W}（平方米）", lv=3))
    L = rng.choice([30, 40, 50, 60])
    W = rng.choice([20, 25, 30])
    k = rng.choice([3, 4, 5, 6])
    out.append(mk("input",
                  f"一块长方形菜地长 {L} 米、宽 {W} 米，每平方米收白菜 {k} 千克，"
                  f"这块菜地一共收白菜（ ）千克", L * W * k,
                  H_TWO_STEP, "先算面积，再乘每平方米的产量。",
                  f"面积 {L} × {W}＝{L * W}（平方米），"
                  f"{L * W} × {k}＝{L * W * k}（千克）", lv=3))
    L = rng.choice([40, 50, 60, 80])
    W = rng.choice([30, 40, 50])
    w = rng.choice([12, 15, 18, 20])
    out.append(mk("input",
                  f"一块长方形草坪长 {L} 米、宽 {W} 米，每平方米每天能释放氧气 {w} 克，"
                  f"这块草坪一天能释放氧气（ ）克", L * W * w,
                  H_TWO_STEP, "先算面积，再乘每平方米每天释放的克数。",
                  f"面积 {L} × {W}＝{L * W}（平方米），"
                  f"{L * W} × {w}＝{L * W * w}（克）", lv=3))
    s = rng.choice([450, 650, 750, 850])
    w1 = rng.choice([15, 18])
    w2 = w1 + rng.choice([5, 8, 10])
    out.append(mk("input",
                  f"月星小区有 {s} 平方米草坪，每平方米每天释放氧气 {w1} 克、"
                  f"吸收二氧化碳 {w2} 克，一天释放氧气比吸收二氧化碳少（ ）克",
                  s * w2 - s * w1,
                  H_TWO_STEP, "分别算出两种气体的总量，再比较相差多少。",
                  f"释放氧气 {w1} × {s}＝{s * w1}（克），"
                  f"吸收二氧化碳 {w2} × {s}＝{s * w2}（克），"
                  f"{s * w2} － {s * w1}＝{s * w2 - s * w1}（克）", lv=3))
    s = rng.choice([520, 640, 720])
    s2 = rng.choice([240, 320, 360])
    w = rng.choice([15, 18, 20])
    out.append(mk("input",
                  f"一块 {s} 平方米的稻田每年每平方米产稻谷 {w} 千克，"
                  f"比另一块 {s2} 平方米的稻田多产（ ）千克", (s - s2) * w,
                  H_TWO_STEP, "先算面积相差多少，再乘每平方米的产量。",
                  f"面积相差 {s} － {s2}＝{s - s2}（平方米），"
                  f"{s - s2} × {w}＝{(s - s2) * w}（千克）", lv=3))
    return out


def gen_b2_9():
    """乘法估算与简算"""
    out = []
    # ---- 基础（lv=1）：整十整百的口算
    a = rng.choice([100, 200, 300, 400, 500, 600, 700, 800])
    b = rng.choice([10, 20, 30, 40, 50, 60, 70, 80, 90])
    out.append(mk("input", f"口算 {a} × {b} ＝（ ）", a * b,
                  "先算去掉末尾零的两个数，再把零补回去。",
                  "两个因数末尾一共有几个零，积的末尾就补几个零。",
                  f"{a // 100} × {b // 10}＝{a // 100 * b // 10}，末尾补 3 个 0，得 {a * b}", lv=1))
    a = rng.choice([10, 20, 30, 40, 50, 60, 70, 80, 90])
    b = rng.choice([10, 20, 30, 40, 50, 60, 70, 80, 90])
    out.append(mk("input", f"口算 {a} × {b} ＝（ ）", a * b,
                  "先算两个几十相乘，再把零补回去。",
                  "两个因数末尾一共有几个零，积的末尾就补几个零。",
                  f"{a // 10} × {b // 10}＝{a // 10 * b // 10}，末尾补 2 个 0，得 {a * b}", lv=1))
    a = rng.choice([20, 30, 40, 50, 60, 70, 80, 90])
    b = rng.choice([2, 3, 4, 5, 6, 7, 8, 9])
    out.append(mk("input", f"口算 {a} × {b} ＝（ ）", a * b,
                  "先算几十乘几，再在积的末尾添上一个零。",
                  "末尾的零先不算，最后补上。",
                  f"{a // 10} × {b}＝{a // 10 * b}，末尾添 1 个 0，得 {a * b}", lv=1))
    a = rng.choice([2, 3, 4, 5, 6, 7, 8, 9])
    b = rng.choice([100, 200, 300, 400, 500, 600, 700, 800])
    out.append(mk("input", f"口算 {a} × {b} ＝（ ）", a * b,
                  "先算一位数乘一位数，再在积的末尾添上几个零。",
                  "末尾的零先不算，最后补上。",
                  f"{a} × {b // 100}＝{a * (b // 100)}，末尾补 2 个 0，得 {a * b}", lv=1))
    # ---- 中等（lv=2）
    a = rng.randint(137, 964)
    b = rng.randint(24, 87)
    e = est_hundred_ten(a, b)
    out.append(mk("input", f"估算 {a} × {b}，积大约是（ ）", e,
                  H_EST, "先估出一个大概的积，再和准确积比一比。",
                  f"把 {a} 看作 {((a + 50) // 100) * 100}，把 {b} 看作 {((b + 5) // 10) * 10}，"
                  f"相乘得 {e}；准确积是 {a * b}，与估计接近", lv=2))
    a = rng.randint(137, 964)
    b = rng.randint(24, 87)
    x = ((a + 50) // 100) * 100
    y = ((b + 5) // 10) * 10
    out.append(mk("input", f"把 {a} 看作 {x}，把 {b} 看作 {y}，{a} × {b} 的积大约是（ ）", x * y,
                  H_EST, "把数看成最接近的整十整百数再相乘。",
                  f"{x} × {y}＝{x * y}；准确积是 {a * b}，与估计接近", lv=2))
    a = rng.randint(137, 964)
    b = rng.randint(24, 87)
    e = est_hundred_ten(a, b)
    out.append(mk_choice(
        f"估算 {a} × {b} 的积大约是（ ）",
        f"约 {e}",
        [f"约 {e * 2}", f"约 {e // 2}", f"约 {e + 1000}"],
        H_EST, "先估出大概的积，再和准确积比一比。",
        f"把 {a} 看作 {((a + 50) // 100) * 100}，把 {b} 看作 {((b + 5) // 10) * 10}，"
        f"相乘得 {e}；准确积是 {a * b}，与估计接近", lv=2))
    L = rng.randint(36, 148)
    W = rng.randint(18, 72)
    e = est_ten_ten(L, W)
    out.append(mk("input",
                  f"一个长方形花圃长 {L} 米、宽 {W} 米，它的面积估计是（ ）平方米", e,
                  H_EST, "把长和宽都看成最接近的整十数再相乘。",
                  f"把 {L} 看作 {((L + 5) // 10) * 10}，把 {W} 看作 {((W + 5) // 10) * 10}，"
                  f"相乘得 {e}；准确面积是 {L * W} 平方米，与估计接近", lv=2))
    # ---- 拔高（lv=3）
    x = rng.choice([12, 15, 16, 18, 24, 25])
    y = rng.choice([12, 15, 16, 18, 24, 25])
    a, b = x * 10, y * 10
    out.append(mk("input", f"简便计算：{a} × {b} ＝（ ）", a * b,
                  H_SIMPLY, "把整十的部分先拆出来，再乘。",
                  f"{a} × {b}＝{x} × 10 × {y} × 10＝{x} × {y} × 100＝{x * y} × 100＝{a * b}", lv=3))
    a = rng.choice([200, 300, 400, 500])
    b = rng.choice([20, 30, 40, 50])
    out.append(mk("input", f"根据积的变化规律简便计算：{a} × {b} ＝（ ）", a * b,
                  H_LAW, "先把零去掉算出积，再按倍数补回来。",
                  f"{a} × {b}＝{a // 100} × {b // 10} × 100＝{a // 100 * b // 10} × 100＝{a * b}", lv=3))
    a = rng.randint(120, 980)
    b = rng.randint(3, 12)
    e = est_ten_ten(a, b)
    out.append(mk("input",
                  f"一台机器每小时加工 {a} 个零件，照这样计算，{b} 小时大约加工（ ）个零件", e,
                  H_EST, "把两个数都看成最接近的整十数再相乘。",
                  f"把 {a} 看作 {((a + 5) // 10) * 10}，把 {b} 看作 {((b + 5) // 10) * 10}，"
                  f"相乘得 {e}；准确的是 {a * b} 个，与估计接近", lv=3))
    p = rng.choice([15, 20, 25, 30, 35, 40])
    n = rng.randint(20, 45)
    exact = p * n
    est = ((p + 5) // 10) * 10 * n
    if est <= exact:
        m = (exact // 100 + 1) * 100
        enough = True
    else:
        m = (exact // 100 - 1) * 100
        enough = False
    out.append(mk_choice(
        f"某公园每张门票 {p} 元，{n} 人去参观，带 {m} 元（ ）",
        "够买门票" if enough else "不够买门票",
        ["不够买门票" if enough else "够买门票", "只能买一半人的门票", "无法确定"],
        "先估出门票大约要多少钱，再和带的钱比一比。",
        "总价＝单价×数量，可以先估一估总价。",
        f"估一估：门票大约要 {est}（元），带 {m} 元，"
        f"{m} {'不小于' if enough else '小于'} {est} 元，所以"
        f"{'够买门票' if enough else '不够买门票'}；"
        f"准确算 {p} × {n}＝{exact}（元），结论一样", lv=3))
    a = rng.randint(137, 964)
    b = rng.randint(24, 87)
    c = rng.randint(137, 964)
    d = rng.randint(24, 87)
    while abs(a * b - c * d) < max(a * b, c * d) // 5:
        c = rng.randint(137, 964)
        d = rng.randint(24, 87)
    out.append(mk_choice(
        f"不计算，估一估，{a} × {b} 和 {c} × {d} 的积，第一个算式的积（ ）",
        "大" if a * b > c * d else ("小" if a * b < c * d else "一样大"),
        ["大", "小", "一样大", "无法估计"],
        H_EST, "把两个数都看成最接近的整十整百数再比。",
        f"估计 {a} × {b} 与 {c} × {d}，第一个算式的积"
        f"{'大' if a * b > c * d else ('小' if a * b < c * d else '一样大')}", lv=3))
    return out


def gen_b2_10():
    """乘法的综合应用"""
    out = []
    # ---- 基础（lv=1）
    p = rng.randint(6, 24)
    n = rng.randint(3, 16)
    out.append(mk("input", f"每千克苹果 {p} 元，买 {n} 千克，一共要（ ）元", p * n,
                  H_PRICE, "总价＝单价×数量。",
                  f"{p} × {n}＝{p * n}（元）", lv=1))
    n = rng.randint(12, 48)
    m = rng.randint(3, 16)
    out.append(mk("input", f"每箱装 {n} 瓶牛奶，买了 {m} 箱，一共（ ）瓶牛奶", n * m,
                  H_COUNT, "每箱的瓶数乘箱数就是总瓶数。",
                  f"{n} × {m}＝{n * m}（瓶）", lv=1))
    v = rng.randint(45, 120)
    t = rng.randint(3, 12)
    out.append(mk("input", f"汽车每小时行 {v} 千米，行 {t} 小时，一共行（ ）千米", v * t,
                  H_SPEED, "路程＝速度×时间。",
                  f"{v} × {t}＝{v * t}（千米）", lv=1))
    w = rng.randint(4, 12)
    L = rng.randint(5, 9)
    out.append(mk("input",
                  f"一种自来水管每米重 {w} 千克，每根长 {L} 米，一根这样的水管重（ ）千克",
                  w * L,
                  H_TWO_STEP, "每米的重量乘长度就是一根的重量。",
                  f"{w} × {L}＝{w * L}（千克）", lv=1))
    # ---- 中等（lv=2）
    w = rng.randint(4, 12)
    L = rng.randint(5, 9)
    n = rng.randint(20, 45)
    out.append(mk("input",
                  f"一种自来水管每米重 {w} 千克，每根长 {L} 米，运这样的水管 {n} 根，"
                  f"一共重（ ）千克", w * L * n,
                  H_TWO_STEP, "先算一根多重，再算这些根一共多重。",
                  f"一根重 {w} × {L}＝{w * L}（千克），"
                  f"{w * L} × {n}＝{w * L * n}（千克）", lv=2))
    L = rng.choice([60, 80, 90, 120])
    W = rng.choice([40, 50, 60])
    e = rng.choice([90, 100, 110, 120])      # 苗圃面积一定大于花圃面积，差为正
    out.append(mk("input",
                  f"林庄有一个长方形花圃，长 {L} 米，宽 {W} 米；一个正方形苗圃，边长 {e} 米。"
                  f"苗圃的面积比花圃大（ ）平方米", e * e - L * W,
                  H_TWO_STEP, "分别算出两个面积，再比较相差多少。",
                  f"花圃 {L} × {W}＝{L * W}（平方米），苗圃 {e} × {e}＝{e * e}（平方米），"
                  f"{e * e} － {L * W}＝{e * e - L * W}（平方米）", lv=2))
    w = rng.choice([750, 800, 850, 900])
    T = rng.choice([12, 18, 24, 36])
    out.append(mk("input",
                  f"1 吨废纸可以造出 {w} 千克再生纸，某废品回收站上个月回收废纸 {T} 吨，"
                  f"用这些废纸能造出（ ）千克再生纸", w * T,
                  H_COUNT, "一吨废纸能造出的千克数乘吨数就是总量。",
                  f"{w} × {T}＝{w * T}（千克）", lv=2))
    out.append(g_ticket_each())
    # ---- 拔高（lv=3）
    out.append(g_ticket_all())
    out.append(g_ticket_save())
    out.append(g_pipe_truck())
    w = rng.choice([750, 800, 850, 900])
    T = rng.choice([12, 18, 24, 36])
    c = rng.choice([280, 300, 320, 360])
    out.append(mk("input",
                  f"1 吨废纸可以造出 {w} 千克再生纸，同时节省化工原料 {c} 千克。"
                  f"某废品回收站上个月回收废纸 {T} 吨，用这些废纸可以节约化工原料（ ）千克",
                  c * T,
                  H_COUNT, "一吨废纸节约的千克数乘吨数就是总量。",
                  f"{c} × {T}＝{c * T}（千克）", lv=3))
    out.append(g_digits_max())
    return out


def gen_b2_11():
    """乘法数量关系的整理"""
    out = []
    # ---- 基础（lv=1）：直接写出得数
    for a, b in [(50, 20), (6, 500), (400, 30), (20, 800), (70, 900), (900, 3)]:
        out.append(mk("input", f"直接写出得数：{a} × {b} ＝（ ）", a * b,
                      "先算去掉末尾零的数，再把零补回去。",
                      "两个因数末尾一共有几个零，积的末尾就补几个零。",
                      f"{a} × {b}＝{a * b}", lv=1))
    # ---- 中等（lv=2）
    a = rng.choice([67, 78, 86, 95, 104])
    b = rng.choice([14, 19, 23, 32, 45])
    out.append(mk("input", f"计算 {a} × {b}，积是（ ）", a * b,
                  H_STEP, H_SHIFT, sol_mul(a, b), lv=2))
    a = rng.choice([308, 406, 507, 608, 809])
    b = rng.choice([30, 40, 50, 60, 70])
    out.append(mk("input", f"计算 {a} × {b}，积是（ ）", a * b,
                  H_ZERO_TAIL, "乘数末尾的零先不算，最后在积的末尾添上零。",
                  sol_mul(a, b), lv=2))
    a = rng.choice([12, 14, 15, 16, 18])
    b = rng.choice([3, 4, 5, 6])
    p = a * b
    k = rng.choice([2, 3, 5, 6, 9])
    out.append(mk("input",
                  f"根据 {a} × {b} ＝ {p}，直接写出 {a} × {b * k} ＝（ ）", p * k,
                  H_LAW, "先看乘数扩大了几倍，再把这个倍数乘到原来的积上。",
                  f"{b * k} 是 {b} 的 {k} 倍，积也是 {p} 的 {k} 倍：{p} × {k}＝{p * k}", lv=2))
    v = rng.randint(60, 120)
    t = rng.randint(3, 12)
    out.append(mk("input", f"一列火车每小时行 {v} 千米，行 {t} 小时，一共行（ ）千米", v * t,
                  H_SPEED, "路程＝速度×时间。",
                  f"{v} × {t}＝{v * t}（千米）", lv=2))
    # ---- 拔高（lv=3）
    p = rng.randint(90, 180)
    n = rng.randint(24, 48)
    out.append(mk("input",
                  f"一种篮球运动服的单价是 {p} 元/套，长兴小学买了 {n} 套这样的运动服，"
                  f"一共要付（ ）元", p * n,
                  H_PRICE, "总价＝单价×数量。",
                  f"{p} × {n}＝{p * n}（元）", lv=3))
    d = rng.choice([595, 645, 715, 845, 935])
    t = rng.choice([5, 7, 11, 13])
    d = d // t * t
    out.append(mk("input",
                  f"甲、乙两地间的公路长 {d} 千米。一辆汽车从甲地开往乙地用了 {t} 小时，"
                  f"它的平均速度是（ ）千米/时", d // t,
                  "速度＝路程÷时间。",
                  "用一共走的路程除以用的时间。",
                  f"{d} ÷ {t}＝{d // t}（千米/时）", lv=3))
    v = rng.choice([55, 65, 75, 85])
    d = v * rng.randint(8, 25)
    out.append(mk("input",
                  f"小雨步行的速度是 {v} 米/分，他从家到剧院要走 {d} 米，需要（ ）分钟", d // v,
                  "时间＝路程÷速度。",
                  "用一共要走的路除以每分钟走的米数。",
                  f"{d} ÷ {v}＝{d // v}（分钟）", lv=3))
    n = rng.randint(6, 24)
    out.append(mk_choice(
        f"要解决「买 {n} 本同样的书一共要多少元」这个问题，正确的数量关系是（ ）",
        "总价＝单价×数量",
        ["总价＝单价÷数量", "单价＝总价×数量", "路程＝速度×时间"],
        H_PRICE, "想一想单价、数量和总价之间是什么关系。",
        "买同样的书，单价×数量就是总价", lv=3))
    p1 = rng.randint(6, 28)
    n1 = rng.randint(4, 16)
    p2 = rng.randint(6, 28)
    n2 = rng.randint(4, 16)
    if p1 * n1 == p2 * n2:
        n2 += 1
    out.append(mk_choice(
        f"甲种商品单价 {p1} 元、买 {n1} 件，乙种商品单价 {p2} 元、买 {n2} 件，"
        f"哪一种买法一共花的钱多（ ）",
        "甲种多" if p1 * n1 > p2 * n2 else ("乙种多" if p1 * n1 < p2 * n2 else "一样多"),
        ["甲种多", "乙种多", "一样多"],
        H_COMPARE, "分别算出两种买法的总价再比较。",
        f"甲种 {p1}×{n1}＝{p1 * n1}（元），乙种 {p2}×{n2}＝{p2 * n2}（元），"
        f"{'甲种多' if p1 * n1 > p2 * n2 else ('乙种多' if p1 * n1 < p2 * n2 else '一样多')}",
        lv=3))
    return out


# ================================================================ 汇总与补齐
def _uniq(fn):
    """同一关里题干不得重复"""
    def inner():
        seen, out = set(), []
        for it in fn():
            key = re.sub(r"\s+", "", it["q"]) + "|" + "|".join(
                str(o) for o in (it.get("opts") or []))
            if key in seen:
                continue
            seen.add(key)
            out.append(it)
        return out
    return inner


GENS = {
    "B2-1": _uniq(gen_b2_1),
    "B2-2": _uniq(gen_b2_2),
    "B2-3": _uniq(gen_b2_3),
    "B2-4": _uniq(gen_b2_4),
    "B2-5": _uniq(gen_b2_5),
    "B2-6": _uniq(gen_b2_6),
    "B2-7": _uniq(gen_b2_7),
    "B2-8": _uniq(gen_b2_8),
    "B2-9": _uniq(gen_b2_9),
    "B2-10": _uniq(gen_b2_10),
    "B2-11": _uniq(gen_b2_11),
}


def fill_lv1():
    a = rng.randint(102, 489)
    b = rng.randint(12, 48)
    return mk("input", f"笔算 {a} × {b}，积是（ ）", a * b,
              H_STEP, H_SHIFT, sol_mul(a, b), lv=1)


def fill_lv2():
    a = rng.randint(124, 468)
    b = rng.randint(23, 47)
    c = rng.randint(120, 980)
    return mk("input", f"计算 {a} × {b} ＋ {c}，结果是（ ）", a * b + c,
              "先算乘法，再算加法。",
              "同级运算先算乘法部分。",
              f"先算 {a} × {b}＝{a * b}，再算 {a * b} ＋ {c}＝{a * b + c}", lv=2)


def fill_lv3():
    a = rng.randint(124, 968)
    b = rng.randint(23, 86)
    p1, p2 = a * (b % 10), a * (b // 10)
    return mk("input",
              f"笔算 {a} × {b} 时，个位上的数乘 {a} 得 {p1}，十位上的数乘 {a} 得 {p2}，"
              f"两个部分积错位相加的积是（ ）", a * b,
              "两个部分积要错开一位再加上去。",
              "十位上的部分积末位向左挪一位，个位的部分积原地不动。",
              f"十位积 {p2} 末位左移写成 {p2 * 10}，个位积是 {p1}，"
              f"{p1} ＋ {p2 * 10}＝{a * b}", lv=3)


FILLERS = {1: [fill_lv1], 2: [fill_lv2], 3: [fill_lv3]}


# ---------------------------------------------------------------- 独立复算
def _trailing_zeros(n):
    s = str(n)
    return len(s) - len(s.rstrip("0"))


def _max_prod(digits):
    """独立复算用的穷举：两位数 × 三位数（数字各用一次）的最大乘积。"""
    best = 0
    for two in range(10, 100):
        s2 = str(two)
        if len(set(s2)) != 2 or not set(s2) <= set(digits):
            continue
        for three in range(100, 1000):
            s3 = str(three)
            if len(set(s3)) != 3 or not set(s3) <= set(digits):
                continue
            if set(s2) & set(s3):
                continue
            best = max(best, two * three)
    return best


def _ticket(n, p1, p2, p3):
    if n <= 50:
        return p1
    if n <= 100:
        return p2
    return p3


def _est_hundred_ten(a, b):
    return ((a + 50) // 100) * 100 * ((b + 5) // 10) * 10


def _est_ten_ten(a, b):
    return ((a + 5) // 10) * 10 * ((b + 5) // 10) * 10


def _pat_one(m):
    """照着例子直接写出积：已知 a×b＝p，求 a×(b 的另一倍数) 或 (a 的另一倍数)×b"""
    a, b, p = int(m[1]), int(m[2]), int(m[3])
    a2, b2 = int(m[4]), int(m[5])
    if a * b != p:
        return False
    if a2 == a and b2 % b == 0:
        return p * (b2 // b)
    if b2 == b and a2 % a == 0:
        return p * (a2 // a)
    if a2 % a == 0 and b2 % b == 0:
        return p * (a2 // a) * (b2 // b)
    return None


def _pat_guess(m):
    """已知 a×b＝p，那么 c×d＝（ ）：从题干里的倍数关系重新推算"""
    x, y, p = int(m[1]), int(m[2]), int(m[3])
    c, d = int(m[4]), int(m[5])
    if x * y != p:
        return False
    if c % x == 0 and d % y == 0:
        return p * (c // x) * (d // y)
    if c % x == 0:
        return p * (c // x)
    if d % y == 0:
        return p * (d // y)
    return None


# (正则, 复算函数)：只从题干解析数字重新计算，返回 True / False / None
_RULES_INPUT = [
    # ---- 纯乘法与混合运算
    (r"^笔算(\d+)×(\d+)，积是（）$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^计算(\d+)×(\d+)，积是（）$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^口算(\d+)×(\d+)＝（）$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^直接写出得数：(\d+)×(\d+)＝（）$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^计算(\d+)×(\d+)＋(\d+)，结果是（）$",
     lambda m: int(m[1]) * int(m[2]) + int(m[3])),
    (r"^口算(\d+)×(\d+)＋(\d+)＝（）$",
     lambda m: int(m[1]) * int(m[2]) + int(m[3])),
    (r"^计算(\d+)×(\d+)＋(\d+)×(\d+)，结果是（）$",
     lambda m: int(m[1]) * int(m[2]) + int(m[3]) * int(m[4])),
    (r"^计算(\d+)×(\d+)－(\d+)×(\d+)，结果是（）$",
     lambda m: int(m[1]) * int(m[2]) - int(m[3]) * int(m[4])),
    # ---- 笔算的局部
    (r"^笔算(\d+)×(\d+)时，十位上的数乘\d+得到的积是（）$",
     lambda m: int(m[1]) * (int(m[2]) // 10)),
    (r"^笔算(\d+)×(\d+)时，个位上的数乘\d+得(\d+)，十位上的数乘\d+得(\d+)，"
     r"两个部分积错位相加的积是（）$",
     lambda m: (int(m[3]) == int(m[1]) * (int(m[2]) % 10)
                and int(m[4]) == int(m[1]) * (int(m[2]) // 10)
                and int(m[1]) * int(m[2]))),
    (r"^笔算(\d+)×(\d+)，积的千位上的数字是（）$",
     lambda m: (int(m[1]) * int(m[2]) // 1000) % 10),
    (r"^小明笔算(\d+)×(\d+)时，把十位上的部分积直接写在了个位积的下面，没有向左错位，"
     r"算出的积是(\d+)，正确的积是（）$",
     lambda m: (int(m[3]) == int(m[1]) * (int(m[2]) % 10) + int(m[1]) * (int(m[2]) // 10)
                and int(m[1]) * int(m[2]))),
    (r"^笔算(\d+)×(\d+)的积，积的末尾有（）个0$",
     lambda m: _trailing_zeros(int(m[1]) * int(m[2]))),
    # ---- 单价与总价
    (r"^每千克苹果(\d+)元，买(\d+)千克，一共要（）元$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^每支钢笔(\d+)元，买(\d+)支，一共要（）元$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^每本练习本(\d+)元，买(\d+)本，一共要（）元$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^文具店里每支钢笔(\d+)元，买(\d+)支；每本练习本(\d+)元，买(\d+)本。一共要（）元$",
     lambda m: int(m[1]) * int(m[2]) + int(m[3]) * int(m[4])),
    (r"^每套运动服(\d+)元，买了(\d+)套，一共要（）元$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^课桌椅的单价是(\d+)元/套，学校买了(\d+)套这样的课桌椅，一共要付（）元$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^水果店卖出苹果(\d+)箱，每箱(\d+)元；卖出橘子(\d+)箱，每箱(\d+)元。"
     r"卖出这两种水果一共收入（）元$",
     lambda m: int(m[1]) * int(m[2]) + int(m[3]) * int(m[4])),
    (r"^一共要(\d+)元，单价(\d+)元/件，可以买（）件$",
     lambda m: int(m[1]) // int(m[2])),
    (r"^买(\d+)件同样的商品一共要(\d+)元，其中(\d+)件要（）元$",
     lambda m: (int(m[2]) // int(m[1])) * int(m[3])),
    (r"^一件商品原价(\d+)元，现价(\d+)元，商店卖出(\d+)件，共收入（）元$",
     lambda m: int(m[2]) * int(m[3])),
    (r"^商店运进(\d+)个玩具熊，已经按原价(\d+)元/个卖出(\d+)个，"
     r"剩下的按现价(\d+)元/个卖出，一共能收入（）元$",
     lambda m: int(m[2]) * int(m[3]) + int(m[4]) * (int(m[1]) - int(m[3]))),
    (r"^商店运进(\d+)个玩具熊，已经按原价(\d+)元/个卖出(\d+)个，"
     r"剩下的按现价(\d+)元/个卖出，还能收入（）元$",
     lambda m: int(m[4]) * (int(m[1]) - int(m[3]))),
    # ---- 求单价（逆向）
    (r"^李老师买(\d+)个篮球用了(\d+)元，篮球的单价是（）元/个$",
     lambda m: int(m[2]) // int(m[1])),
    (r"^《童话故事》的单价是(\d+)元/本，(\d+)元可以买（）本$",
     lambda m: int(m[2]) // int(m[1])),
    (r"^买(\d+)本同样的练习本一共要(\d+)元，每本（）元$",
     lambda m: int(m[2]) // int(m[1])),
    (r"^每支钢笔(\d+)元，(\d+)元可以买（）支$",
     lambda m: int(m[2]) // int(m[1])),
    (r"^一盒(\d+)支同样的彩笔一共(\d+)元，一支（）元$",
     lambda m: int(m[2]) // int(m[1])),
    (r"^一共买了(\d+)支同样的铅笔，用去(\d+)元，平均每支（）元$",
     lambda m: int(m[2]) // int(m[1])),
    (r"^李老师买(\d+)个篮球用了(\d+)元。改买单价(\d+)元/个的足球，"
     r"付同样的(\d+)元，可以买（）个$",
     lambda m: int(m[4]) // int(m[3])),
    (r"^买(\d+)件同样的商品共(\d+)元，如果单价降低(\d+)元，"
     r"那么用同样的钱可以买（）件$",
     lambda m: int(m[2]) // (int(m[2]) // int(m[1]) - int(m[3]))),
    (r"^一件商品原价(\d+)元，现在降价(\d+)元卖出，卖出(\d+)件比按原价卖少收（）元$",
     lambda m: int(m[2]) * int(m[3])),
    # ---- 速度与路程
    (r"^一列动车组列车每小时行(\d+)千米，行(\d+)小时，一共行（）千米$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^李冬骑自行车每分行(\d+)米，行(\d+)分钟，一共行（）米$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^声音在空气中传播的速度约(\d+)米/秒，(\d+)秒可传播（）米$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^这架飞机的速度是(\d+)米/秒，(\d+)秒可以飞行（）米$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^小华家到学校的路程是(\d+)米，他用(\d+)分钟从家走到学校，平均速度是（）米/分$",
     lambda m: int(m[1]) // int(m[2])),
    (r"^甲车每小时行(\d+)千米，乙车每小时行(\d+)千米，两车同行(\d+)小时，一共行（）千米$",
     lambda m: (int(m[1]) + int(m[2])) * int(m[3])),
    (r"^一辆汽车以(\d+)千米/时的速度从甲地开往乙地，(\d+)小时到达。"
     r"从乙地返回甲地时，因为下雨，用了(\d+)小时。这辆汽车返回时的平均速度是（）千米/时$",
     lambda m: int(m[1]) * int(m[2]) // int(m[3])),
    (r"^京沪高速列车的速度是(\d+)千米/时，大约(\d+)小时行完全程，全长大约（）千米$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^声音在空气中传播的速度约(\d+)米/秒，(\d+)秒能传播(\d+)米，合（）千米$",
     lambda m: (int(m[3]) == int(m[1]) * int(m[2])) and int(m[3]) // 1000),
    (r"^一辆汽车以(\d+)千米/时的速度从甲地开往乙地，(\d+)小时到达。"
     r"这辆汽车返回甲地时用了(\d+)小时，返回时的速度比去时每小时慢（）千米$",
     lambda m: int(m[1]) - int(m[1]) * int(m[2]) // int(m[3])),
    (r"^汽车以(\d+)千米/时的速度行驶(\d+)小时，离出发地还有(\d+)千米没有到达，"
     r"出发地到目的地的路程是（）千米$",
     lambda m: int(m[1]) * int(m[2]) + int(m[3])),
    (r"^汽车每小时行(\d+)千米，行(\d+)小时，一共行（）千米$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^一列火车每小时行(\d+)千米，行(\d+)小时，一共行（）千米$",
     lambda m: int(m[1]) * int(m[2])),
    # ---- 三步计算
    (r"^李师傅每小时加工(\d+)个零件，(\d+)小时加工（）个零件$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^李师傅(\d+)小时加工了(\d+)个零件，平均每小时加工（）个$",
     lambda m: int(m[2]) // int(m[1])),
    (r"^李师傅每小时加工(\d+)个零件，加工(\d+)个零件要（）小时$",
     lambda m: int(m[2]) // int(m[1])),
    (r"^奶牛场有(\d+)头奶牛，每头奶牛每天吃草(\d+)千克，这些奶牛一天一共吃草（）千克$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^奶牛场有(\d+)头奶牛，每头奶牛每天吃草(\d+)千克，照这样计算，"
     r"这些奶牛(\d+)天一共吃草（）千克$",
     lambda m: int(m[1]) * int(m[2]) * int(m[3])),
    (r"^一份稿件有(\d+)个字，张小红平均每分钟能打(\d+)个字，(\d+)分钟能打（）个字$",
     lambda m: int(m[2]) * int(m[3])),
    (r"^一份稿件有(\d+)个字，张小红平均每分钟能打(\d+)个字，她(\d+)分钟打了(\d+)个字，"
     r"这份稿件还剩（）个字$",
     lambda m: (int(m[4]) == int(m[2]) * int(m[3])) and int(m[1]) - int(m[4])),
    (r"^一份稿件有(\d+)个字，张小红平均每分钟能打(\d+)个字，她(\d+)分钟打了(\d+)个字，"
     r"还要（）分钟才能打完这份稿件$",
     lambda m: (int(m[4]) == int(m[2]) * int(m[3])) and int(m[1]) // int(m[2]) - int(m[3])),
    (r"^每千克苹果(\d+)元，买了(\d+)千克，付了(\d+)元，应找回（）元$",
     lambda m: int(m[3]) - int(m[1]) * int(m[2])),
    (r"^胡明家有(\d+)棵银杏树，去年平均每棵收获银杏(\d+)千克。"
     r"今年预计每棵比去年多收获(\d+)千克，今年预计能收获银杏（）千克$",
     lambda m: int(m[1]) * (int(m[2]) + int(m[3]))),
    (r"^星星服装店有三种鼓号队服，单价分别是(\d+)元/套、(\d+)元/套和(\d+)元/套。"
     r"学校为鼓号队(\d+)名同学订购队服，最多要用（）元$",
     lambda m: int(m[4]) * max(int(m[1]), int(m[2]), int(m[3]))),
    (r"^星星服装店有三种鼓号队服，单价分别是(\d+)元/套、(\d+)元/套和(\d+)元/套。"
     r"学校为鼓号队(\d+)名同学订购队服，最少要用（）元$",
     lambda m: int(m[4]) * min(int(m[1]), int(m[2]), int(m[3]))),
    (r"^一套《历史故事》共4册，各册的单价分别是(\d+)元/本、(\d+)元/本、"
     r"(\d+)元/本和(\d+)元/本。买(\d+)套《历史故事》一共要用（）元$",
     lambda m: int(m[5]) * (int(m[1]) + int(m[2]) + int(m[3]) + int(m[4]))),
    # ---- 口算与笔算综合
    (r"^大众粮油批发部一天卖出大米(\d+)袋，每袋(\d+)千克，卖出大米的总质量是（）千克$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^每盒装(\d+)支笔，买了(\d+)盒，平均分给(\d+)个班，每班分到（）支$",
     lambda m: int(m[1]) * int(m[2]) // int(m[3])),
    (r"^一个数乘(\d+)等于(\d+)，这个数乘(\d+)等于（）$",
     lambda m: int(m[2]) // int(m[1]) * int(m[3])),
    (r"^小明(\d+)分钟做(\d+)道题，照这样的速度，做(\d+)道题需要（）分钟$",
     lambda m: int(m[1]) * int(m[3]) // int(m[2])),
    # ---- 积的变化规律
    (r"^照着例子直接写出积：(\d+)×(\d+)＝(\d+)，那么(\d+)×(\d+)＝（）$",
     lambda m: _pat_one(m)),
    (r"^照规律推算，已知(\d+)×(\d+)＝(\d+)，那么(\d+)×(\d+)＝（）$",
     lambda m: _pat_guess(m)),
    (r"^根据(\d+)×(\d+)＝(\d+)，直接写出(\d+)×(\d+)＝（）$",
     lambda m: _pat_guess(m)),
    (r"^已知(\d+)×(\d+)＝(\d+)，一个因数不变，另一个因数扩大到原来的(\d+)倍，积是（）$",
     lambda m: int(m[3]) * int(m[4])),
    (r"^已知(\d+)×(\d+)＝(\d+)，两个因数分别扩大到原来的(\d+)倍和(\d+)倍，积是（）$",
     lambda m: int(m[3]) * int(m[4]) * int(m[5])),
    (r"^已知(\d+)×(\d+)＝(\d+)，一个因数扩大到原来的(\d+)倍，"
     r"另一个因数缩小到原来的(\d+)分之一，积是（）$",
     lambda m: int(m[3]) * int(m[4]) // int(m[5])),
    (r"^已知(\d+)×(\d+)＝(\d+)，两个因数分别乘(\d+)和(\d+)，积扩大到原来的（）倍$",
     lambda m: int(m[4]) * int(m[5])),
    (r"^一种计算器的单价是(\d+)元/个。照这样计算，买(\d+)个这样的计算器要（）元$",
     lambda m: int(m[1]) * int(m[2])),
    # ---- 面积相关的乘法
    (r"^月星小区有(\d+)平方米草坪，每平方米草坪每天大约能释放氧气(\d+)克，"
     r"这些草坪每天大约能释放氧气（）克$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^月星小区有(\d+)平方米草坪，每平方米草坪每天大约能吸收二氧化碳(\d+)克，"
     r"这些草坪每天大约能吸收二氧化碳（）克$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^月星小区有(\d+)平方米草坪，每平方米草坪每天大约能吸收二氧化碳(\d+)克，"
     r"用竖式计算这些草坪每天大约能吸收二氧化碳（）克$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^一个长方形花圃长(\d+)米、宽(\d+)米，它的面积是（）平方米$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^一个正方形苗圃边长(\d+)米，它的面积是（）平方米$",
     lambda m: int(m[1]) * int(m[1])),
    (r"^操场有(\d+)平方米，每平方米铺草皮需要(\d+)元，铺满这个操场需要（）元$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^用边长(\d+)分米的地砖铺客厅地面，客厅长(\d+)分米、宽(\d+)分米，一共要用（）块地砖$",
     lambda m: (int(m[2]) // int(m[1])) * (int(m[3]) // int(m[1]))),
    (r"^林庄有一个长方形花圃，长(\d+)米，宽(\d+)米；一个正方形苗圃，边长(\d+)米。"
     r"苗圃的面积比花圃大（）平方米$",
     lambda m: int(m[3]) * int(m[3]) - int(m[1]) * int(m[2])),
    (r"^一块长方形菜地长(\d+)米、宽(\d+)米，每平方米收白菜(\d+)千克，"
     r"这块菜地一共收白菜（）千克$",
     lambda m: int(m[1]) * int(m[2]) * int(m[3])),
    (r"^一块长方形草坪长(\d+)米、宽(\d+)米，每平方米每天能释放氧气(\d+)克，"
     r"这块草坪一天能释放氧气（）克$",
     lambda m: int(m[1]) * int(m[2]) * int(m[3])),
    (r"^月星小区有(\d+)平方米草坪，每平方米每天释放氧气(\d+)克、吸收二氧化碳(\d+)克，"
     r"一天释放氧气比吸收二氧化碳少（）克$",
     lambda m: int(m[1]) * (int(m[3]) - int(m[2]))),
    (r"^一块(\d+)平方米的稻田每年每平方米产稻谷(\d+)千克，"
     r"比另一块(\d+)平方米的稻田多产（）千克$",
     lambda m: (int(m[1]) - int(m[3])) * int(m[2])),
    # ---- 估算与简算
    (r"^估算(\d+)×(\d+)，积大约是（）$",
     lambda m: _est_hundred_ten(int(m[1]), int(m[2]))),
    (r"^把(\d+)看作(\d+)，把(\d+)看作(\d+)，(\d+)×(\d+)的积大约是（）$",
     lambda m: int(m[2]) * int(m[4])),
    (r"^一个长方形花圃长(\d+)米、宽(\d+)米，它的面积估计是（）平方米$",
     lambda m: _est_ten_ten(int(m[1]), int(m[2]))),
    (r"^简便计算：(\d+)×(\d+)＝（）$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^根据积的变化规律简便计算：(\d+)×(\d+)＝（）$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^一台机器每小时加工(\d+)个零件，照这样计算，(\d+)小时大约加工（）个零件$",
     lambda m: _est_ten_ten(int(m[1]), int(m[2]))),
    # ---- 乘法的综合应用
    (r"^每箱装(\d+)瓶牛奶，买了(\d+)箱，一共（）瓶牛奶$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^一种自来水管每米重(\d+)千克，每根长(\d+)米，一根这样的水管重（）千克$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^一种自来水管每米重(\d+)千克，每根长(\d+)米，运这样的水管(\d+)根，一共重（）千克$",
     lambda m: int(m[1]) * int(m[2]) * int(m[3])),
    (r"^1吨废纸可以造出(\d+)千克再生纸，某废品回收站上个月回收废纸(\d+)吨，"
     r"用这些废纸能造出（）千克再生纸$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^1吨废纸可以造出(\d+)千克再生纸，同时节省化工原料(\d+)千克。"
     r"某废品回收站上个月回收废纸(\d+)吨，用这些废纸可以节约化工原料（）千克$",
     lambda m: int(m[2]) * int(m[3])),
    (r"^长阳动物园的门票价格规定如下：购票人数1～50人每人是(\d+)元，"
     r"51～100人每人是(\d+)元，100人以上每人是(\d+)元。一班有(\d+)人，二班有(\d+)人，"
     r"三班有(\d+)人。每个班分别购票，一共需要（）元$",
     lambda m: (_ticket(int(m[4]), int(m[1]), int(m[2]), int(m[3])) * int(m[4])
                + _ticket(int(m[5]), int(m[1]), int(m[2]), int(m[3])) * int(m[5])
                + _ticket(int(m[6]), int(m[1]), int(m[2]), int(m[3])) * int(m[6]))),
    (r"^长阳动物园的门票价格规定如下：购票人数1～50人每人是(\d+)元，"
     r"51～100人每人是(\d+)元，100人以上每人是(\d+)元。一班有(\d+)人，二班有(\d+)人，"
     r"三班有(\d+)人。三个班合起来购票，一共需要（）元$",
     lambda m: (lambda n: _ticket(n, int(m[1]), int(m[2]), int(m[3])) * n)(
         int(m[4]) + int(m[5]) + int(m[6]))),
    (r"^长阳动物园的门票价格规定如下：购票人数1～50人每人是(\d+)元，"
     r"51～100人每人是(\d+)元，100人以上每人是(\d+)元。一班有(\d+)人，二班有(\d+)人，"
     r"三班有(\d+)人。如果三个班合起来购票，比每个班分别购票一共要少付（）元$",
     lambda m: (
         _ticket(int(m[4]), int(m[1]), int(m[2]), int(m[3])) * int(m[4])
         + _ticket(int(m[5]), int(m[1]), int(m[2]), int(m[3])) * int(m[5])
         + _ticket(int(m[6]), int(m[1]), int(m[2]), int(m[3])) * int(m[6])
         - _ticket(int(m[4]) + int(m[5]) + int(m[6]), int(m[1]), int(m[2]), int(m[3]))
         * (int(m[4]) + int(m[5]) + int(m[6])))),
    (r"^用0、1、2、3、4这五个数字组成一个两位数和一个三位数（每个数字只用一次），"
     r"要使乘积最大，最大的乘积是（）$",
     lambda m: _max_prod(set("01234"))),
    # ---- 乘法数量关系的整理
    (r"^一种篮球运动服的单价是(\d+)元/套，长兴小学买了(\d+)套这样的运动服，一共要付（）元$",
     lambda m: int(m[1]) * int(m[2])),
    (r"^甲、乙两地间的公路长(\d+)千米。一辆汽车从甲地开往乙地用了(\d+)小时，"
     r"它的平均速度是（）千米/时$",
     lambda m: int(m[1]) // int(m[2])),
    (r"^小雨步行的速度是(\d+)米/分，他从家到剧院要走(\d+)米，需要（）分钟$",
     lambda m: int(m[2]) // int(m[1])),
]


_RULES_CHOICE = [
    (r"^笔算(\d+)×(\d+)时，十位上的数乘\d+得到的积，末位应该（）$",
     lambda m: "与十位对齐"),
    (r"^笔算(\d+)×(\d+)时，下面哪种做法最容易出错（）$",
     lambda m: "十位上的部分积没有向左错一位就相加"),
    (r"^每支钢笔(\d+)元，单价可以写成（）$",
     lambda m: f"{m[1]} 元/支"),
    (r"^每千克草莓(\d+)元，买(\d+)千克，一共要（）元$",
     lambda m: f"{m[1]}×{m[2]}"),
    (r"^第一种买法：每件(\d+)元，买(\d+)件；第二种买法：每件(\d+)元，买(\d+)件。"
     r"哪种买法更省钱（）$",
     lambda m: ("第一种方案便宜" if int(m[1]) * int(m[2]) < int(m[3]) * int(m[4])
                else "第二种方案便宜")),
    (r"^每小时行(\d+)千米，速度可以写成（）$",
     lambda m: f"{m[1]} 千米/时"),
    (r"^狮子奔跑的速度是每秒(\d+)米，速度可以写成（）$",
     lambda m: f"{m[1]} 米/秒"),
    (r"^小丽说(\d+)×(\d+)＝(\d+)，她的计算（）$",
     lambda m: ("错了" if int(m[1]) * int(m[2]) != int(m[3]) else None)),
    (r"^比较(\d+)×(\d+)和(\d+)×(\d+)的积，（）$",
     lambda m: ("第一个积大" if int(m[1]) * int(m[2]) > int(m[3]) * int(m[4])
                else ("第二个积大" if int(m[1]) * int(m[2]) < int(m[3]) * int(m[4])
                      else "两个积相等"))),
    (r"^已知总价(\d+)元，单价(\d+)元，求可以买多少件，列式是（）$",
     lambda m: f"{m[1]}÷{m[2]}"),
    (r"^甲商品单价高、买的件数少，乙商品单价低、买的件数多。"
     r"比较两种买法一共花的钱，正确的做法是（）$",
     lambda m: "分别算出两种买法的总价，再比较"),
    (r"^一个乘数不变，另一个乘数乘(\d+)，得到的积就等于原来的积乘（）$",
     lambda m: m[1]),
    (r"^一个乘数不变，另一个乘数乘(\d+)，得到的积与原来的积相比（）$",
     lambda m: f"扩大到原来的 {m[1]} 倍"),
    (r"^比较(\d+)×(\d+)与(\d+)×(\d+)的积，（）$",
     lambda m: "两个积相等"),
    (r"^用竖式计算(\d+)×(\d+)，正确的做法是（）$",
     lambda m: f"先算 {m[1]} × {int(m[2]) // 10}，再在积的末尾添 1 个 0"),
    (r"^估算(\d+)×(\d+)的积大约是（）$",
     lambda m: f"约 {_est_hundred_ten(int(m[1]), int(m[2]))}"),
    (r"^某公园每张门票(\d+)元，(\d+)人去参观，带(\d+)元（）$",
     lambda m: ("够买门票" if int(m[1]) * int(m[2]) <= int(m[3]) else "不够买门票")),
    (r"^不计算，估一估，(\d+)×(\d+)和(\d+)×(\d+)的积，第一个算式的积（）$",
     lambda m: ("大" if int(m[1]) * int(m[2]) > int(m[3]) * int(m[4])
                else ("小" if int(m[1]) * int(m[2]) < int(m[3]) * int(m[4]) else "一样大"))),
    (r"^一种自来水管每米重(\d+)千克，每根长(\d+)米，运送这样的水管(\d+)根，"
     r"用一辆载重(\d+)千克的货车一次可以运完吗（）$",
     lambda m: ("可以运完" if int(m[1]) * int(m[2]) * int(m[3]) <= int(m[4])
                else "不能运完")),
    (r"^要解决「买(\d+)本同样的书一共要多少元」这个问题，正确的数量关系是（）$",
     lambda m: "总价＝单价×数量"),
    (r"^甲种商品单价(\d+)元、买(\d+)件，乙种商品单价(\d+)元、买(\d+)件，"
     r"哪一种买法一共花的钱多（）$",
     lambda m: ("甲种多" if int(m[1]) * int(m[2]) > int(m[3]) * int(m[4])
                else ("乙种多" if int(m[1]) * int(m[2]) < int(m[3]) * int(m[4]) else "一样多"))),
]


def verify_item(it):
    """独立复算：只从题干重新解析并复算，不复用出题时的变量。
    返回 True=一致 / False=不一致 / None=该题型还没覆盖。"""
    q = re.sub(r"\s+", "", it.get("q", ""))
    ans = it.get("a")
    if it.get("type") == "input":
        for pat, fn in _RULES_INPUT:
            m = re.fullmatch(pat, q)
            if m:
                try:
                    exp = fn(m)
                except Exception:
                    return None
                if exp is None:
                    return None
                return ans == exp
        return None
    opts = it.get("opts") or []
    for pat, fn in _RULES_CHOICE:
        m = re.fullmatch(pat, q)
        if m:
            try:
                exp = fn(m)
            except Exception:
                return None
            if exp is None:
                return None
            if not isinstance(ans, int) or not (0 <= ans < len(opts)):
                return False
            return str(opts[ans]) == str(exp)
    return None


# ---------------------------------------------------------------- 输出自检
def check_output(path):
    """检查每关题量、难度分布、题干重复与复算覆盖率"""
    import json
    with open(path, encoding="utf-8") as f:
        db = json.load(f)
    ok = True
    covered = 0
    total = 0
    for u in db["books"][0]["units"]:
        lv = {}
        for it in u["items"]:
            lv[it["lv"]] = lv.get(it["lv"], 0) + 1
        stems = [re.sub(r"\s+", "", it["q"]) for it in u["items"]]
        if len(set(stems)) != len(stems):
            ok = False
            print(f"  [异常] {u['id']} 存在重复题干")
        good = len(u["items"]) == 13 and lv == TARGET_LV
        ok = ok and good
        if not good:
            print(f"  [异常] {u['id']} {len(u['items'])} 题 lv={lv}")
        for it in u["items"]:
            total += 1
            ans = it.get("a")
            if it.get("type") == "input":
                if isinstance(ans, bool) or not isinstance(ans, (int, float)):
                    ok = False
                    print(f"  [异常] {it['id']} 答案不是数值：{ans!r}")
                elif ans <= 0:
                    ok = False
                    print(f"  [异常] {it['id']} 答案不是正数：{ans!r} {it['q']}")
            for o in (it.get("opts") or []):
                if str(o).startswith("-"):
                    ok = False
                    print(f"  [异常] {it['id']} 选项出现负数：{o}")
            res = verify_item(it)
            if res is True:
                covered += 1
            elif res is False:
                ok = False
                print(f"  [异常] {it['id']} 复算不一致：{it['q']} 答案={it.get('a')}")
            else:
                ok = False
                print(f"  [异常] {it['id']} 复算未覆盖：{it['q']}")
    print(f"[自检] 每关 13 题、难度 4/4/5 " + ("全部达标" if ok else "存在异常"))
    print(f"[自检] 独立复算覆盖 {covered}/{total} 题")
    return ok


if __name__ == "__main__":
    build("B2", 11, "二 三位数乘两位数", "P20–P32", "questions_dn_unit02.json",
          GENS, seed=20260702, title="苏教版四年级数学 · 下册第 2 单元",
          fillers=FILLERS, verifier=verify_item, book_id="dn", book_name="四年级下册",
          id_prefix="b2")
    check_output(OUT_FILE)
