# -*- coding: utf-8 -*-
"""上册第 6 单元《大数的运算》题库生成器

输入：知识点地图.md（A6-1 … A6-12）
输出：questions/questions_unit06.json

结构：每关 13 题 ＝ 基础 4 题（lv=1）＋ 中等 4 题（lv=2）＋ 拔高 5 题（lv=3）。
纪律：
  * 每题答案一律由 Python 计算后写入 JSON，不手写答案、不写表达式。
  * 每题都带 hint / hint2 / sol；提示语里不出现任何阿拉伯数字（防泄题）。
  * 笔算题的解答写出竖式过程：个位积、十位积、错位相加。
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# 注：框架里的 g_composite_expr 把「还剩」算成了 乘积＋吃掉的，与题意和它自己的解答
# 不一致（框架文件不改动），本单元改用本文件内语义正确的 g_biscuit_left。
from _gen_common import (mk, mk_choice, build, rng, TARGET_LV,
                         g_mul_3x2, g_mul_zero, g_calc_key, g_law_pattern,
                         g_estimate_huge, g_two_step, g_composite_expr,
                         g_price_compare, g_speed_compare)

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_FILE = os.path.join(ROOT, "questions", "questions_unit06.json")


# ---------------------------------------------------------------- 常用提示语
H_STEP = "先用个位上的数去乘，再用十位上的数去乘，最后错位相加。"
H_SHIFT = "十位上的部分积末位要向左错一位再相加。"
H_ZERO_TAIL = "末尾的零先不算，最后在积的末尾补上。"
H_ZERO_MID = "中间的零要占着位置，零乘任何数都得零。"
H_KEY = "计算器有固定的按键顺序，先想清楚要按哪几个键。"
H_CHECK = "算完想一想结果和实际情况对不对得上。"
H_LAW = "一个因数不变，另一个因数扩大几倍，积也扩大同样多的倍。"
H_EST = "先量出一小份，再按倍数推算整体。"
H_EST_RULE = "把三位数看成最接近的整百数，把两位数看成最接近的整十数再相乘。"
H_EST_CHECK = "先估一估积大约是多少，再和算出来的结果比一比。"


# ---------------------------------------------------------------- 竖式解答
def sol_mul(a, b, unit=""):
    """写出三位数乘两位数的竖式过程：个位积、十位积、错位相加。"""
    tail = f"（{unit}）" if unit else ""
    if b >= 100:                                   # 乘数是三位数（中间可能有零）
        h, t, u = b // 100, (b // 10) % 10, b % 10
        step = []
        if h:
            step.append(f"百位：{a} × {h}＝{a * h}，末位向左错两位写成 {a * h * 100}")
        if t:
            step.append(f"十位：{a} × {t}＝{a * t}，末位向左错一位写成 {a * t * 10}")
        else:
            step.append("十位上的零先不算，十位这一行写 0")
        step.append(f"个位：{a} × {u}＝{a * u}")
        return "；\n".join(step) + f"；\n最后错位相加：{a * b}{tail}"
    u, t = b % 10, b // 10
    p1, p2 = a * u, a * t
    if u == 0:                                     # 乘数末尾有零
        return (f"个位上的零先不算：{a} × {t}＝{p2}，末位向左错一位写成 {p2 * 10}；\n"
                f"末尾的零最后补上，积是 {a * b}{tail}")
    return (f"先算个位：{a} × {u}＝{p1}；\n"
            f"再算十位：{a} × {t}＝{p2}，末位向左错一位写成 {p2 * 10}；\n"
            f"最后错位相加：{p1} ＋ {p2 * 10}＝{a * b}{tail}")


def est_mul(a, b):
    """估算：三位数看成最接近的整百数，两位数看成最接近的整十数。"""
    return ((a + 50) // 100) * 100 * ((b + 5) // 10) * 10


# ---------------------------------------------------------------- 本单元拔高题型
def g_vertical_gap():
    """给出两个部分积，求错位相加的积"""
    a = rng.randint(124, 968)
    b = rng.randint(23, 86)
    p1, p2 = a * (b % 10), a * (b // 10)
    return mk("input",
              f"计算 {a} × {b}，十位上的数乘 {a} 得 {p2}，个位上的数乘 {a} 得 {p1}，"
              f"错位相加的积是（ ）", a * b,
              "两个部分积都要错开一位再加上去。",
              "十位上的部分积末位向左挪一位，个位的部分积原地不动。",
              f"十位积 {p2} 末位左移写成 {p2 * 10}，个位积是 {p1}，"
              f"{p1} ＋ {p2 * 10}＝{a * b}", lv=3)


def g_mul_digit():
    """求积的某一位上的数字"""
    a = rng.randint(132, 986)
    b = rng.randint(24, 89)
    p = a * b
    digit = (p // 1000) % 10
    return mk("input",
              f"计算 {a} × {b}，积的千位上的数字是（ ）", digit,
              "先算出完整的积，再从右往左数出千位。",
              "先算准积，再一位一位地去看。",
              f"{a} × {b}＝{p}，从右往左数第四位是千位，数字是 {digit}", lv=3)


def g_est_mul():
    """估算三位数乘两位数"""
    a = rng.randint(137, 964)
    b = rng.randint(24, 87)
    e = est_mul(a, b)
    return mk("input",
              f"估算 {a} × {b}，积大约是（ ）", e,
              H_EST_RULE,
              H_EST_CHECK,
              f"把 {a} 看作 {((a + 50) // 100) * 100}，把 {b} 看作 {((b + 5) // 10) * 10}，"
              f"相乘得 {e}；准确积是 {a * b}，和估计接近", lv=3)


def g_zero_shift():
    """乘数末尾有零：先乘前面部分，再补零"""
    a = rng.randint(132, 967)
    k = rng.randint(2, 9)
    b = k * 10
    return mk("input",
              f"计算 {a} × {b}，先把 {k} 与 {a} 相乘，再在积的末尾添上 1 个 0，"
              f"积是（ ）", a * b,
              "末尾的零先不算，最后在积的末尾补上。",
              "先把乘数前面部分乘起来，再在积的末尾添零。",
              f"{a} × {k}＝{a * k}，末尾添上 1 个 0，{a * k} × 10＝{a * b}", lv=3)


def g_zero_count():
    """积的末尾有几个 0"""
    a = rng.choice([120, 150, 240, 300, 450, 600, 720, 900])
    b = rng.choice([10, 20, 30, 40, 50])
    p = a * b
    z = len(str(p)) - len(str(p).rstrip("0"))
    return mk("input",
              f"计算 {a} × {b}，积的末尾有（ ）个 0", z,
              "末尾的零先不算，最后在积的末尾补上同样多的零。",
              "先算出去掉末尾零的积，再数一数要补几个零。",
              f"{a} × {b}＝{p}，积的末尾有 {z} 个 0", lv=3)


def g_biscuit_left():
    """两步合成：买来的减去吃掉的"""
    a = rng.randint(3, 12)
    b = rng.randint(2, 9)
    c = rng.randint(2, 9)
    mid = a * b
    return mk("input",
              f"每盒有 {b} 块饼干，买了 {a} 盒，又吃掉了 {c} 块，"
              f"现在还剩（ ）块饼干", mid - c,
              "先算买来多少块，再减去吃掉的。",
              "用乘法和减法合成一道算式。",
              f"（{a}×{b}）－{c}＝{mid}－{c}＝{mid - c}（块）", lv=3)


def g_pattern_one():
    """一个因数不变，另一个因数扩大几倍"""
    a = rng.randint(12, 46)
    b = rng.randint(3, 9)
    k = rng.randint(2, 9)
    p = a * b
    return mk("input",
              f"已知 {a} × {b} ＝ {p}，一个因数不变，另一个因数扩大到原来的 {k} 倍，"
              f"积是（ ）", p * k,
              H_LAW,
              "积跟着扩大的那个因数一起扩大相同的倍数。",
              f"{a} × {b}＝{p}，一个因数扩大到原来的 {k} 倍，"
              f"积就扩大到原来的 {k} 倍：{p} × {k}＝{p * k}", lv=3)


def g_pattern_both():
    """两个因数同时扩大"""
    a = rng.randint(11, 38)
    b = rng.randint(3, 8)
    m = rng.randint(2, 7)
    n = rng.randint(2, 6)
    p = a * b
    return mk("input",
              f"已知 {a} × {b} ＝ {p}，两个因数分别扩大到原来的 {m} 倍和 {n} 倍，"
              f"积是（ ）", p * m * n,
              "两个因数都扩大，积扩大的倍数是两者倍数的乘。",
              "先把一个因数扩大的倍数算出来，再乘另一个扩大的倍数。",
              f"{a} × {b}＝{p}，积扩大到原来的 {m} × {n}＝{m * n} 倍，"
              f"即 {p} × {m} × {n}＝{p * m * n}", lv=3)


def g_pattern_guess():
    """照规律推算积"""
    a = rng.randint(12, 45)
    b = rng.randint(3, 9)
    k = rng.randint(2, 9)
    p = a * b
    return mk("input",
              f"照规律推算，已知 {a} × {b} ＝ {p}，那么 {a} × {b * k} ＝（ ）", p * k,
              H_LAW,
              "先看乘数扩大了几倍，再把这个倍数乘到原来的积上。",
              f"{b * k} 是 {b} 的 {k} 倍，所以积是 {p} 的 {k} 倍："
              f"{p} × {k}＝{p * k}", lv=3)


def g_calc_key2():
    """计算器混合运算的按键顺序"""
    a = rng.randint(12, 89)
    b = rng.randint(2, 9)
    c = rng.randint(3, 20)
    correct = "先按数字键和乘号键算出积，再按加号键和数字键，最后按等号键"
    opts = ["先按等号键，再按数字键和运算键",
            "先按加号键，再按数字键和乘号键，最后按等号键",
            "只按数字键，不用按运算键和等号键"]
    return mk_choice(f"用计算器算 {a} × {b} ＋ {c} 时，按键的顺序是（ ）",
                     correct, opts,
                     "先想清楚算式里有几处运算，再按顺序输入。",
                     "先算出乘积，再把加数加上去。",
                     f"先按数字键 {a}、乘号键、数字键 {b}，再按加号键、数字键 {c}，"
                     "最后按等号键", lv=3)


def g_calc_estimate():
    """用计算器算并估计结果"""
    a = rng.randint(136, 967)
    b = rng.randint(24, 88)
    e = est_mul(a, b)
    return mk("input",
              f"用计算器算 {a} × {b} 的积大约是（ ）", e,
              H_EST_RULE,
              "用计算器算出准确值，再和估计值比一比。",
              f"把 {a} 看作 {((a + 50) // 100) * 100}，把 {b} 看作 {((b + 5) // 10) * 10}，"
              f"相乘得 {e}；计算器算得准确积是 {a * b}", lv=3)


def g_calc_two():
    """计算器算两个乘积之和"""
    a = rng.randint(13, 89)
    b = rng.randint(2, 9)
    c = rng.randint(12, 78)
    d = rng.randint(2, 8)
    return mk("input",
              f"用计算器算 {a} × {b} ＋ {c} × {d}，结果是（ ）", a * b + c * d,
              "先算两个乘法，再把两个积加起来。",
              "混合运算先算乘除，再算加减。",
              f"{a} × {b}＝{a * b}，{c} × {d}＝{c * d}，"
              f"{a * b} ＋ {c * d}＝{a * b + c * d}", lv=3)


def g_calc_mixed():
    """计算器算两个乘积之差"""
    a = rng.randint(14, 88)
    b = rng.randint(3, 9)
    c = rng.randint(12, 76)
    d = rng.randint(2, 7)
    return mk("input",
              f"用计算器算 {a} × {b} － {c} × {d}，结果是（ ）", a * b - c * d,
              "先算两个乘法，再用大积减小积。",
              "混合运算先算乘除，再算加减。",
              f"{a} × {b}＝{a * b}，{c} × {d}＝{c * d}，"
              f"{a * b} － {c * d}＝{a * b - c * d}", lv=3)


def g_hair_length():
    """一亿根头发有多长"""
    x = rng.choice([0.01, 0.02])
    n = 100000000
    a = round(x * n / 100000)
    return mk("input",
              f"一根头发约长 {x} 厘米，一亿根头发接起来大约长（ ）千米", a,
              H_EST,
              "先用一小段头发的长度乘出头发的总长度，再换算成千米。",
              f"{x} × {n}＝{round(x * n)}（厘米），"
              f"{round(x * n)} 厘米是 {round(x * n / 100000)} 千米", lv=3)


def g_paper_stack():
    """一亿张纸叠起来有多高"""
    t = rng.choice([0.08, 0.09, 0.11, 0.12])
    n = 100000000
    a = round(t * n / 1000000)
    return mk("input",
              f"一张纸大约厚 {t} 毫米，一亿张纸叠起来大约高（ ）千米", a,
              H_EST,
              "先用一张纸的厚度乘出总厚度，再换算成千米。",
              f"{t} × {n}＝{round(t * n)}（毫米），"
              f"{round(t * n)} 毫米是 {round(t * n / 1000000)} 千米", lv=3)


def g_grain_weight():
    """一亿粒大米有多重"""
    w = rng.choice([0.02, 0.03, 0.05])
    n = 100000000
    a = round(w * n / 1000000)
    return mk("input",
              f"一粒大米约重 {w} 毫克，一亿粒大米大约重（ ）千克", a,
              H_EST,
              "先用一粒大米的重量乘出总重量，再换算成千克。",
              f"{w} × {n}＝{round(w * n)}（毫克），"
              f"{round(w * n)} 毫克是 {round(w * n / 1000000)} 千克", lv=3)


def g_estimate_scale():
    """按份数推算整体"""
    s = rng.choice([10, 20, 25])
    mult = rng.choice([100, 200, 400])
    w = rng.randint(3, 12)
    k = s * mult
    return mk("input",
              f"每 {s} 支笔约重 {w} 克，{k} 支笔大约重（ ）克", w * mult,
              H_EST,
              "先算出一小份的重量，再看它包含几个这样的小份。",
              f"{k} 支里有 {k // s} 个 {s} 支，"
              f"{w} × {k // s}＝{w * mult}（克）", lv=3)


def g_yi_book():
    """一亿本练习本有多少页"""
    p = rng.choice([32, 40, 48, 56])
    n = 100000000
    return mk("input",
              f"每本练习本 {p} 页，一亿本练习本摞起来大约有（ ）页", p * n,
              H_EST,
              "先用一本的页数乘出一亿本的页数。",
              f"{p} × {n}＝{p * n}（页）", lv=3)


def g_yi_grain2():
    """一亿袋大米有多重（吨）"""
    w = rng.choice([10, 20, 25, 50])
    n = 100000000
    a = w * n // 1000
    return mk("input",
              f"一袋大米约重 {w} 千克，一亿袋大米一共重（ ）吨", a,
              H_EST,
              "先用一袋大米的重量乘袋数，再把千克换算成吨。",
              f"{w} × {n}＝{w * n}（千克），{w * n} 千克是 {a}（吨）", lv=3)


def g_yi_people():
    """一亿人每天节约多少水"""
    x = rng.choice([0.2, 0.3, 0.5])
    n = 100000000
    a = round(x * n / 1000)
    return mk("input",
              f"一亿人每人每天节约 {x} 毫升水，一天共节约（ ）升水", a,
              H_EST,
              "先用每人节约的水量乘出一亿人节约的水量，再换算成升。",
              f"{x} × {n}＝{round(x * n)}（毫升），"
              f"{round(x * n)} 毫升是 {round(x * n / 1000)} 升", lv=3)


def g_yi_paper2():
    """每张纸约厚，一亿张纸有多高"""
    t = rng.choice([0.05, 0.06, 0.07])
    n = 100000000
    a = round(t * n / 1000000)
    return mk("input",
              f"每张纸约厚 {t} 毫米，一亿张纸叠起来大约高（ ）千米", a,
              H_EST,
              "先用一张纸的厚度乘出一亿张纸的总厚度，再换算成千米。",
              f"{t} × {n}＝{round(t * n)}（毫米），"
              f"{round(t * n)} 毫米是 {round(t * n / 1000000)} 千米", lv=3)


def g_paper_weight():
    """大数推算：按每张纸的重量推算很多张
    （沿用框架 g_estimate_huge 的题干与答案；框架解答里把张数按整千份取整，
      张数不是整千份时算式不成立，这里改写成准确的乘法）"""
    it = g_estimate_huge()
    m = re.search(r"一张纸大约重 (\d+) 克，照这样估计，(\d+) 张纸大约重", it["q"])
    per, k = int(m.group(1)), int(m.group(2))
    it["sol"] = (f"先算一千张纸的重量：{per} × 1000＝{per * 1000}（克），\n"
                 f"再按张数推算：{per} × {k}＝{per * k}（克）")
    return it


def g_zero_mul():
    """乘数中间或末尾有零的乘法
    （沿用框架 g_mul_zero 的题干与答案，解答统一写成准确的两步算式）"""
    it = g_mul_zero()
    m = re.match(r"^(\d+) × (\d+) ＝", it["q"])
    if m:
        a, b = int(m.group(1)), int(m.group(2))
        it["sol"] = (f"末尾的零先不算：{a} × {b // 10}＝{a * (b // 10)}，\n"
                     f"末尾的零最后补上，积是 {a * b}")
    return it


def g_law_pattern2():
    """乘法分配律（避免两个因数取成同样的数）"""
    it = None
    for _ in range(10):
        it = g_law_pattern()
        m = re.match(r"^(\d+) × (\d+) ＋ (\d+) × (\d+) ＝", it["q"])
        if m and m.group(2) != m.group(4):
            return it
    return it


# ================================================================ 各关出题
def gen_a6_1():
    """三位数乘两位数的笔算"""
    out = []
    # ---- 基础（lv=1）：直接笔算
    for _ in range(2):
        a = rng.randint(113, 487)
        b = rng.randint(21, 48)
        out.append(mk("input",
                      f"用竖式计算 {a} × {b}，积是（ ）", a * b,
                      H_STEP, H_SHIFT, sol_mul(a, b), lv=1))
    # ---- 基础（lv=1）：笔算步骤辨析
    for _ in range(2):
        a = rng.randint(106, 493)
        b = rng.randint(13, 47)
        out.append(mk_choice(
            f"笔算 {a} × {b} 时，十位上的数乘出来的积，末位应该（ ）",
            "与十位对齐",
            ["与个位对齐", "与百位对齐", "写在个位积的右边"],
            "错位相乘，第二个部分积要向左挪一位。",
            "十位上的数表示几个十，想一想它的积该写在哪一行。",
            f"{a} × {b} 的竖式中，十位上的数乘出的积末位要与十位对齐，再与个位积错位相加",
            lv=1))
    # ---- 中等（lv=2）：先乘后加
    for _ in range(2):
        a = rng.randint(124, 468)
        b = rng.randint(23, 47)
        c = rng.randint(120, 980)
        out.append(mk("input",
                      f"计算 {a} × {b} ＋ {c}，结果是（ ）", a * b + c,
                      "先算乘法，再算加法。",
                      "同级运算先算乘法部分。",
                      f"先算 {a} × {b}＝{a * b}，再算 {a * b} ＋ {c}＝{a * b + c}", lv=2))
    # ---- 中等（lv=2）：估算
    for _ in range(2):
        a = rng.randint(137, 964)
        b = rng.randint(24, 87)
        e = est_mul(a, b)
        out.append(mk_choice(
            f"估算 {a} × {b} 的积大约是（ ）",
            f"约 {e}",
            [f"约 {e * 2}", f"约 {e // 2}", f"约 {e + 1000}"],
            H_EST_RULE, H_EST_CHECK,
            f"把 {a} 看作 {((a + 50) // 100) * 100}，把 {b} 看作 {((b + 5) // 10) * 10}，"
            f"相乘得 {e}，准确积是 {a * b}，与估计接近",
            lv=2))
    out.append(g_mul_3x2())
    out.append(g_mul_3x2())
    out.append(g_vertical_gap())
    out.append(g_mul_digit())
    out.append(g_est_mul())
    return out


def gen_a6_2():
    """乘数中间或末尾有 0"""
    out = []
    # ---- 基础（lv=1）：乘数末尾有零
    for _ in range(2):
        a = rng.randint(124, 968)
        b = rng.choice([20, 30, 40, 50, 60, 70])
        out.append(mk("input",
                      f"用竖式计算 {a} × {b}，积是（ ）", a * b,
                      H_ZERO_TAIL, H_SHIFT, sol_mul(a, b), lv=1))
    # ---- 基础（lv=1）：中间有零要占位
    for _ in range(2):
        a = rng.choice([105, 205, 305, 405, 502, 604, 703, 806])
        b = rng.randint(12, 47)
        out.append(mk("input",
                      f"用竖式计算 {a} × {b}，积是（ ）", a * b,
                      H_ZERO_MID, H_STEP, sol_mul(a, b), lv=1))
    # ---- 中等（lv=2）：末尾零的处理办法
    for _ in range(2):
        a = rng.randint(126, 957)
        b = rng.choice([30, 40, 60, 80])
        out.append(mk_choice(
            f"用竖式计算 {a} × {b} 时，对末尾的零正确的处理是（ ）",
            "先用前面部分相乘，最后在积的末尾补上同样多的 0",
            ["从头到尾每一位都照乘，零也占着位置",
             "把乘数末尾的零直接去掉，算出来的积就是答案",
             "把末尾的零提前加到另一个因数上，再把积除以十"],
            H_ZERO_TAIL,
            "乘数末尾有几个零，积的末尾就要补几个零。",
            f"{a} × {b} 时末尾的零先不算，先算 {a} × {b // 10}＝{a * (b // 10)}，"
            f"再在积的末尾补 0，得 {a * b}",
            lv=2))
    # ---- 中等（lv=2）：十位上的部分积
    for _ in range(2):
        a = rng.randint(132, 948)
        b = rng.choice([30, 50, 70, 90])
        out.append(mk("input",
                      f"计算 {a} × {b}，十位上的数乘 {a} 的积是（ ）", a * (b // 10),
                      "十位上的数表示几个十，要用它去乘另一个因数。",
                      "先找出乘数十位上的数，再去乘被乘数。",
                      f"{b} 的十位上是 {b // 10}，{a} × {b // 10}＝{a * (b // 10)}", lv=2))
    out.append(g_zero_mul())
    out.append(g_zero_mul())
    out.append(g_zero_shift())
    out.append(g_zero_count())
    out.append(g_mul_3x2())
    return out


def gen_a6_3():
    """三位数乘两位数的应用"""
    out = []
    # ---- 基础（lv=1）：每份几个乘份数
    for _ in range(2):
        m = rng.randint(12, 48)
        n = rng.randint(4, 19)
        out.append(mk("input",
                      f"每盒装 {m} 支笔，买了 {n} 盒，一共（ ）支笔", m * n,
                      "求几个几，用乘法。",
                      "把每盒的支数和盒数配成一组来算。",
                      f"{m} × {n}＝{m * n}（支）", lv=1))
    # ---- 基础（lv=1）：速度乘时间
    for _ in range(2):
        v = rng.randint(45, 120)
        t = rng.randint(3, 12)
        out.append(mk("input",
                      f"一辆汽车每小时行 {v} 千米，{t} 小时行（ ）千米", v * t,
                      "每小时行的路程乘上行驶的时间就是总路程。",
                      "路程等于速度乘时间。",
                      f"{v} × {t}＝{v * t}（千米）", lv=1))
    # ---- 中等（lv=2）：总价
    for _ in range(2):
        p = rng.randint(25, 180)
        n = rng.randint(3, 16)
        out.append(mk("input",
                      f"每套桌椅 {p} 元，买了 {n} 套，一共要（ ）元", p * n,
                      "总价等于单价乘数量。",
                      "把每套的价钱和套数配成一组来算。",
                      f"{p} × {n}＝{p * n}（元）", lv=2))
    # ---- 中等（lv=2）：列式
    for _ in range(2):
        m = rng.randint(13, 46)
        n = rng.randint(4, 18)
        out.append(mk_choice(
            f"每箱有 {m} 个零件，买了 {n} 箱，求一共有多少个零件，列式是（ ）",
            f"{m} × {n}",
            [f"{m} ＋ {n}", f"{m} ÷ {n}", f"{n} － {m}"],
            "每箱的个数和箱数放在一起考虑。",
            "求几个几就用乘法。",
            f"每箱 {m} 个，共 {n} 箱，列式为 {m} × {n}＝{m * n}（个）",
            lv=2))
    out.append(g_two_step())
    out.append(g_biscuit_left())
    out.append(g_mul_3x2())
    out.append(g_price_compare())
    out.append(g_speed_compare())
    return out


def gen_a6_4():
    """计算器的按键与用法"""
    out = []
    # ---- 基础（lv=1）：清除键
    for _ in range(2):
        a = rng.randint(12, 89)
        b = rng.randint(2, 9)
        out.append(mk_choice(
            f"用计算器算 {a} × {b} 时，想把刚才输入的数字清掉，应该按（ ）",
            "清除键",
            ["等号键", "乘号键", "数字键"],
            "计算器上有一个专门用来清掉刚才输入内容的键。",
            "它和退格键有点像，但一次能把全部输入都清掉。",
            "把已经输入的数字清掉，要按清除键",
            lv=1))
    # ---- 基础（lv=1）：算完得结果
    for _ in range(2):
        a = rng.randint(13, 96)
        b = rng.randint(3, 9)
        out.append(mk("input",
                      f"用计算器算 {a} × {b}，结果是（ ）", a * b,
                      H_KEY,
                      "先按数字键，再按乘号键和第二个数字键，最后按等号键。",
                      f"{a} × {b}＝{a * b}", lv=1))
    # ---- 中等（lv=2）：最后一个按什么键
    for _ in range(2):
        a = rng.randint(14, 97)
        b = rng.randint(3, 9)
        out.append(mk_choice(
            f"用计算器算 {a} × {b} 时，最后按的键应该是（ ）",
            "等号键",
            ["清除键", "乘号键", "数字键"],
            "算式输入完整以后，要按一个键把结果显示出来。",
            "这个键的作用是把屏上已经输入的算式算出结果。",
            "算式的数字和运算符都按完后，按等号键显示屏上出现结果",
            lv=2))
    # ---- 中等（lv=2）：计算器算两步
    for _ in range(2):
        a = rng.randint(12, 86)
        b = rng.randint(3, 9)
        c = rng.randint(120, 960)
        out.append(mk("input",
                      f"用计算器算 {a} × {b} ＋ {c}，结果是（ ）", a * b + c,
                      "先算乘法，再算加法。",
                      "输入算式时先把乘的部分算完，再加上去。",
                      f"{a} × {b}＝{a * b}，{a * b} ＋ {c}＝{a * b + c}", lv=2))
    out.append(g_calc_key())
    out.append(g_calc_key2())
    out.append(g_calc_estimate())
    out.append(g_calc_two())
    out.append(g_mul_3x2())
    return out


def gen_a6_5():
    """用计算器解决实际问题"""
    out = []
    # ---- 基础（lv=1）：两步计算
    for _ in range(2):
        a = rng.randint(12, 86)
        b = rng.randint(3, 9)
        c = rng.randint(110, 950)
        out.append(mk("input",
                      f"用计算器算 {a} × {b} ＋ {c}，结果是（ ）", a * b + c,
                      "先算乘法，再算加法。",
                      "输入算式时先把乘的部分算完，再加上去。",
                      f"{a} × {b}＝{a * b}，{a * b} ＋ {c}＝{a * b + c}", lv=1))
    # ---- 基础（lv=1）：已知几倍求这个数
    for _ in range(2):
        k = rng.randint(3, 12)
        base = rng.randint(12, 96)
        p = k * base
        out.append(mk("input",
                      f"一个数的 {k} 倍是 {p}，这个数是（ ）", base,
                      "用几倍的数除以倍数就得到这个数。",
                      "求一个数用除法，把倍数和它的积一起用。",
                      f"{p} ÷ {k}＝{base}", lv=1))
    # ---- 中等（lv=2）：找零
    for _ in range(2):
        p = rng.randint(28, 165)
        n = rng.randint(3, 12)
        cash = p * n + rng.randint(10, 200)
        out.append(mk("input",
                      f"每套 {p} 元，买了 {n} 套，付 {cash} 元，应找回（ ）元",
                      cash - p * n,
                      "先算一共花了多少钱，再从付出的钱里减掉。",
                      "找回的钱等于付出的钱减去花掉的钱。",
                      f"一共花了 {p} × {n}＝{p * n}（元），"
                      f"{cash} － {p * n}＝{cash - p * n}（元）", lv=2))
    # ---- 中等（lv=2）：怎样用计算器
    for _ in range(2):
        a = rng.randint(126, 964)
        b = rng.randint(24, 87)
        out.append(mk_choice(
            f"用计算器算 {a} × {b} 这样的题目时，下面哪种做法是合理的（ ）",
            "先估一估积大约是多少，算完再和估计值比一比",
            ["算完什么也不检查，直接把屏上的数抄下来",
             "先想出答案再按键，看看能不能对上",
             "只按数字键，把运算键和等号键省掉"],
            H_CHECK,
            "计算器算得快，更要留一步检查。",
            "先估一估积大约有多大，心里有个数。" + "先估积再计算，用估计值检验计算结果是否合理",
            lv=2))
    out.append(g_paper_weight())
    out.append(g_two_step())
    out.append(g_biscuit_left())
    out.append(g_mul_3x2())
    out.append(g_price_compare())
    return out


def gen_a6_6():
    """探索乘法规律"""
    out = []
    # ---- 基础（lv=1）：一个因数扩大
    for _ in range(2):
        a = rng.randint(12, 46)
        b = rng.randint(3, 9)
        k = rng.randint(2, 9)
        p = a * b
        out.append(mk("input",
                      f"已知 {a} × {b} ＝ {p}，一个因数不变，另一个因数扩大到原来的 {k} 倍，"
                      f"积是（ ）", p * k,
                      H_LAW,
                      "积跟着扩大的那个因数一起扩大相同的倍数。",
                      f"{a} × {b}＝{p}，积扩大到原来的 {k} 倍：{p} × {k}＝{p * k}", lv=1))
    # ---- 基础（lv=1）：规律的结论
    for k in rng.sample(range(2, 10), 2):
        out.append(mk_choice(
            f"一个因数不变，另一个因数扩大到原来的 {k} 倍，积就（ ）",
            f"也扩大到原来的 {k} 倍",
            [f"也扩大到原来的 {k} 倍再多 {k}",
             f"只扩大到原来的 {k} 倍的一半",
             "和原来一样大"],
            H_LAW,
            "想一想积的大小跟因数的变化是不是同步的。",
            f"因数扩大 {k} 倍，积也跟着扩大 {k} 倍",
            lv=1))
    # ---- 中等（lv=2）：两个因数同时扩大
    for _ in range(2):
        a = rng.randint(11, 38)
        b = rng.randint(3, 8)
        m = rng.randint(2, 7)
        n = rng.randint(2, 6)
        p = a * b
        out.append(mk("input",
                      f"已知 {a} × {b} ＝ {p}，两个因数分别扩大到原来的 {m} 倍和 {n} 倍，"
                      f"积是（ ）", p * m * n,
                      "两个因数都扩大，积扩大的倍数是两个倍数的乘。",
                      "先把两个扩大的倍数相乘，再去乘原来的积。",
                      f"{a} × {b}＝{p}，积扩大到原来的 {m} × {n}＝{m * n} 倍，"
                      f"即 {p} × {m} × {n}＝{p * m * n}", lv=2))
    # ---- 中等（lv=2）：怎样探索规律
    for _ in range(2):
        a = rng.randint(13, 47)
        b = rng.randint(3, 9)
        out.append(mk_choice(
            f"要用 {a} × {b} 这类算式去观察乘法规律，最妥当的做法是（ ）",
            "多算几组数，把因数和积的变化放在一起看",
            ["只算一组数就下结论",
             "只看积的变化，不看因数的变化",
             "直接记住结论，不动手算一算"],
            "规律要靠一组一组的数比较出来。",
            "把因数怎么变、积怎么变写在一起看。",
            "多算几组数，把因数和积的变化放在一起观察，才能发现规律",
            lv=2))
    out.append(g_law_pattern2())
    out.append(g_law_pattern2())
    out.append(g_pattern_one())
    out.append(g_pattern_both())
    out.append(g_mul_3x2())
    return out


def gen_a6_7():
    """用规律推算积"""
    out = []
    # ---- 基础（lv=1）：乘数扩大推积
    for _ in range(2):
        a = rng.randint(12, 45)
        b = rng.randint(3, 9)
        k = rng.randint(2, 9)
        p = a * b
        out.append(mk("input",
                      f"已知 {a} × {b} ＝ {p}，那么 {a} × {b * k} ＝（ ）", p * k,
                      H_LAW,
                      "先看乘数扩大了几倍，再把这个倍数乘到原来的积上。",
                      f"{b * k} 是 {b} 的 {k} 倍，所以积是 {p} 的 {k} 倍："
                      f"{p} × {k}＝{p * k}", lv=1))
    # ---- 基础（lv=1）：因数扩大推积
    for _ in range(2):
        a = rng.randint(12, 45)
        b = rng.randint(3, 9)
        k = rng.randint(2, 9)
        p = a * b
        out.append(mk("input",
                      f"已知 {a} × {b} ＝ {p}，那么 {a * k} × {b} ＝（ ）", p * k,
                      H_LAW,
                      "被乘数扩大几倍，积就扩大几倍。",
                      f"{a * k} 是 {a} 的 {k} 倍，所以积是 {p} 的 {k} 倍："
                      f"{p} × {k}＝{p * k}", lv=1))
    # ---- 中等（lv=2）：两个因数同时扩大
    for _ in range(2):
        a = rng.randint(11, 36)
        b = rng.randint(3, 8)
        k = rng.randint(2, 8)
        p = a * b
        out.append(mk("input",
                      f"已知 {a} × {b} ＝ {p}，那么 {a * k} × {b * k} ＝（ ）", p * k * k,
                      "两个因数同时扩大，积扩大的是两个倍数的乘。",
                      "把两个扩大的倍数相乘，再去乘原来的积。",
                      f"两个因数都扩大到原来的 {k} 倍，积扩大到 {k * k} 倍："
                      f"{p} × {k * k}＝{p * k * k}", lv=2))
    # ---- 中等（lv=2）：推算先看什么
    for _ in range(2):
        a = rng.randint(12, 44)
        b = rng.randint(3, 9)
        k = rng.randint(2, 9)
        out.append(mk_choice(
            f"用规律推算 {a} × {b * k} 的积时，先要（ ）",
            "看清乘数扩大了几倍",
            ["先把两个因数加起来",
             "先估一估积有几位",
             "先把积算出来再倒着推"],
            "推算要先找到因数变化的倍数。",
            "比较一下两个乘数，它们相差几倍。",
            f"{b * k} 是 {b} 的 {k} 倍，积也是原来积的 {k} 倍",
            lv=2))
    out.append(g_pattern_one())
    out.append(g_pattern_both())
    out.append(g_pattern_guess())
    out.append(g_law_pattern2())
    out.append(g_mul_3x2())
    return out


def gen_a6_8():
    """计算器的综合运用"""
    out = []
    # ---- 基础（lv=1）：乘加
    for _ in range(2):
        a = rng.randint(12, 86)
        b = rng.randint(3, 9)
        c = rng.randint(110, 960)
        out.append(mk("input",
                      f"用计算器算 {a} × {b} ＋ {c}，结果是（ ）", a * b + c,
                      "先算乘法，再算加法。",
                      "输入时先把乘的部分算完，再加上去。",
                      f"{a} × {b}＝{a * b}，{a * b} ＋ {c}＝{a * b + c}", lv=1))
    # ---- 基础（lv=1）：含括号
    for _ in range(2):
        a = rng.randint(12, 48)
        b = rng.randint(13, 57)
        c = rng.randint(3, 9)
        out.append(mk("input",
                      f"用计算器算（ {a} ＋ {b} ）× {c}，结果是（ ）", (a + b) * c,
                      "括号里的先算。",
                      "先把两个数加起来，再乘后面的数。",
                      f"（ {a} ＋ {b} ）＝{a + b}，{a + b} × {c}＝{(a + b) * c}", lv=1))
    # ---- 中等（lv=2）：混合运算顺序
    for _ in range(2):
        a = rng.randint(12, 68)
        b = rng.randint(3, 9)
        c = rng.randint(11, 57)
        d = rng.randint(2, 8)
        out.append(mk_choice(
            f"在计算器上算 {a} × {b} ＋ {c} × {d}，按键的顺序是（ ）",
            "先按数字键和乘号键算出两个积，再按加号键把两个积加起来，最后按等号键",
            ["先按加号键，再按数字键和乘号键，最后按等号键",
             "只按数字键，不用按运算键和等号键",
             "先按等号键，再按数字键和运算键"],
            "混合运算先算乘除，再算加减。",
            "先把两个乘积分别算出来，再把它们加起来。",
            f"先按 {a}、乘号键、{b}、加号键、{c}、乘号键、{d}，最后按等号键",
            lv=2))
    # ---- 中等（lv=2）：含中括号
    for _ in range(2):
        a = rng.randint(12, 47)
        b = rng.randint(13, 46)
        c = rng.randint(3, 8)
        d = rng.randint(100, 900)
        out.append(mk("input",
                      f"用计算器算 {a} ×（ {b} ＋ {c} ）－ {d}，结果是（ ）",
                      a * (b + c) - d,
                      "括号里的先算，再乘，再减。",
                      "先算出括号里的和，再乘前面的数，最后减掉。",
                      f"（ {b} ＋ {c} ）＝{b + c}，{a} × {b + c}＝{a * (b + c)}，"
                      f"{a * (b + c)} － {d}＝{a * (b + c) - d}", lv=2))
    out.append(g_calc_key())
    out.append(g_calc_key2())
    out.append(g_calc_mixed())
    out.append(g_biscuit_left())
    out.append(g_two_step())
    return out


def gen_a6_9():
    """大数运算的评价反思"""
    out = []
    # ---- 基础（lv=1）：方法对不对
    for _ in range(2):
        a = rng.randint(123, 976)
        b = rng.randint(21, 86)
        out.append(mk_choice(
            f"算三位数乘两位数 {a} × {b} 时，下面做法正确的是（ ）",
            "先算个位的积，再算十位的积，最后错位相加",
            ["把两个因数每一位分别相乘后直接相加",
             "先算十位的积，再算个位的积，然后相加",
             "用估算的结果代替准确的积"],
            "笔算有固定的步骤，一步都不能少。",
            "想一想十位上的数乘出来的积为什么要向左挪一位。",
            f"{a} × {b} 要先算个位积，再算十位积，最后把两个部分积错位相加",
            lv=1))
    # ---- 基础（lv=1）：算得对不对
    for _ in range(2):
        a = rng.randint(134, 887)
        b = rng.randint(23, 76)
        out.append(mk("input",
                      f"用竖式计算 {a} × {b}，积是（ ）", a * b,
                      H_STEP, H_SHIFT, sol_mul(a, b), lv=1))
    # ---- 中等（lv=2）：计算器算两步
    for _ in range(2):
        a = rng.randint(12, 86)
        b = rng.randint(3, 9)
        c = rng.randint(120, 960)
        out.append(mk("input",
                      f"用计算器算 {a} × {b} ＋ {c}，结果是（ ）", a * b + c,
                      "先算乘法，再算加法。",
                      "先把乘的部分算完，再加上去。",
                      f"{a} × {b}＝{a * b}，{a * b} ＋ {c}＝{a * b + c}", lv=2))
    # ---- 中等（lv=2）：结果不对劲怎么办
    for _ in range(2):
        a = rng.randint(126, 964)
        b = rng.randint(24, 87)
        out.append(mk_choice(
            f"用计算器算 {a} × {b} 得到的结果和估算差得很多，应该（ ）",
            "重新检查按键过程和竖式计算",
            ["直接用估算的结果当作答案",
             "把两个因数都改小一点再算",
             "算过一次了，不必再管它"],
            H_CHECK,
            "结果不合常理时，要回头找一找错在哪里。",
            "先看看数字有没有按错，再把竖式重新算一遍。" + "要和估算结果比较，发现差得远就重新检查按键和竖式",
            lv=2))
    out.append(g_mul_3x2())
    out.append(g_mul_3x2())
    out.append(g_zero_mul())
    out.append(g_law_pattern2())
    out.append(g_paper_weight())
    return out


def gen_a6_10():
    """感受大数的实际大小"""
    out = []
    # ---- 基础（lv=1）：页数
    for _ in range(2):
        p = rng.randint(32, 96)
        n = rng.randint(12, 48)
        out.append(mk("input",
                      f"每本练习本 {p} 页，{n} 本一共有（ ）页", p * n,
                      "用每本的页数乘本数。",
                      "把每本的页数和本数配成一组来算。",
                      f"{p} × {n}＝{p * n}（页）", lv=1))
    # ---- 基础（lv=1）：大米的重量
    for _ in range(2):
        w = rng.choice([0.02, 0.03, 0.05])
        n = rng.randint(200, 900)
        out.append(mk("input",
                      f"一颗大米约重 {w} 毫克，{n} 颗大米大约重（ ）毫克", round(w * n),
                      H_EST,
                      "用一粒的重量乘粒数。",
                      "先算一小份，再按倍数推算整体。" + f"{w} × {n}＝{round(w * n)}（毫克）", lv=1))
    # ---- 中等（lv=2）：头发的长度
    for x, n in rng.sample([(0.01, 300), (0.01, 500), (0.01, 800),
                            (0.02, 300), (0.02, 500), (0.02, 800)], 2):
        out.append(mk("input",
                      f"一根头发约长 {x} 厘米，{n} 根头发接起来大约长（ ）厘米",
                      round(x * n),
                      H_EST,
                      "用一根的长度乘根数。",
                      "先算出一小段的长度，再按倍数推算整体。" + f"{x} × {n}＝{round(x * n)}（厘米）", lv=2))
    # ---- 中等（lv=2）：怎样感受大数
    for n in rng.sample([100, 1000, 10000], 2):
        out.append(mk_choice(
            f"要感受 {n} 这个数有多大，比较可行的做法是（ ）",
            "先量出一小份，再按倍数推算整体",
            ["把它一个一个地写出来",
             "只看它有几位数字",
             "问计算器这个数有多大"],
            "光看数字没有感觉，要和具体的量联系起来。",
            "具体的量比抽象的数字更有说服力。",
            "找出和它有关的实际事物，先量一小份。" + "先测或量出一小份，再按倍数推算，才能具体感受到这个数有多大",
            lv=2))
    out.append(g_paper_weight())
    out.append(g_hair_length())
    out.append(g_paper_stack())
    out.append(g_grain_weight())
    out.append(g_two_step())
    return out


def gen_a6_11():
    """用推算估计大数"""
    out = []
    # ---- 基础（lv=1）：按张数推重量
    for p, k in rng.sample([(p, k) for p in range(3, 10)
                            for k in (1000, 2000, 5000)], 2):
        out.append(mk("input",
                      f"一张纸约重 {p} 克，{k} 张纸大约重（ ）克", p * k,
                      H_EST,
                      "先用一张纸的重量按倍数推算整体。",
                      "把张数看成很多个一千来推算。" + f"{p} × {k}＝{p * k}（克）", lv=1))
    # ---- 基础（lv=1）：按页数推厚度
    for _ in range(2):
        m = rng.choice([10, 20, 50])
        mult = rng.choice([100, 200, 400])
        t = rng.randint(3, 15)
        k = m * mult
        out.append(mk("input",
                      f"每 {m} 页大约厚 {t} 毫米，{k} 页大约厚（ ）毫米", t * mult,
                      H_EST,
                      "先量一小叠的厚度，再按倍数推算。",
                      f"{k} 页里有 {k // m} 个 {m} 页，"
                      f"{t} × {k // m}＝{t * mult}（毫米）", lv=1))
    # ---- 中等（lv=2）：按支数推重量
    for w, n in rng.sample([(w, n) for w in range(3, 16)
                            for n in (20, 50, 100)], 2):
        out.append(mk("input",
                      f"每支笔约重 {w} 克，{n} 支笔大约重（ ）克", w * n,
                      H_EST,
                      "用一支的重量乘支数。",
                      "先算一小份，再按倍数推算整体。" + f"{w} × {n}＝{w * n}（克）", lv=2))
    # ---- 中等（lv=2）：推算先做什么
    for k in rng.sample([1000, 2000, 5000], 2):
        out.append(mk_choice(
            f"用推算估计 {k} 张纸的重量时，应该先（ ）",
            "量出一小份的重量",
            ["把每张纸的重量直接乘出来",
             "凭感觉猜一个数",
             "先写出最终结果再倒着推"],
            H_EST,
            "推算要有真实的、小的一份作依据。",
            "把大的整体分成好多个小份。" + "先量出一小份的实际重量，再按倍数推算整体",
            lv=2))
    out.append(g_paper_weight())
    out.append(g_paper_weight())
    out.append(g_estimate_scale())
    out.append(g_two_step())
    out.append(g_biscuit_left())
    return out


def gen_a6_12():
    """一亿有多大的实验"""
    out = []
    # ---- 基础（lv=1）：用一天、一年作单位推算一亿
    for from_unit, to_unit in [("秒", "天"), ("天", "年")]:
        if to_unit == "天":
            value = round(100000000 / 86400)
            sol = f"一天 24 × 60 × 60＝86400（秒），100000000 ÷ 86400≈{value}（天）"
        else:
            value = round(100000000 / 365)
            sol = f"一年 365（天），100000000 ÷ 365≈{value}（年）"
        out.append(mk("input",
                      f"一亿{from_unit}大约是（ ）{to_unit}", value,
                      f"先算一个{to_unit}有多少{from_unit}，再推算一亿{from_unit}是多少{to_unit}。",
                      "把一亿看成很多个一" + to_unit + "，用除法推算。",
                      sol, lv=1))
    # ---- 基础（lv=1）：一亿张纸有多高
    for _ in range(2):
        t = rng.choice([0.05, 0.06, 0.07])
        out.append(mk("input",
                      f"一张纸大约厚 {t} 毫米，一亿张纸叠起来大约高（ ）千米",
                      round(t * 100000000 / 1000000),
                      H_EST,
                      "先用一张纸的厚度乘出一亿张纸的总厚度。",
                      f"{t} × 100000000＝{round(t * 100000000)}（毫米），"
                      f"再换算成千米是 {round(t * 100000000 / 1000000)}（千米）", lv=1))
    # ---- 中等（lv=2）：一亿张纸有多重
    for _ in range(2):
        w = rng.choice([4, 5, 6])
        out.append(mk("input",
                      f"每张纸约重 {w} 克，一亿张纸约重（ ）吨",
                      round(w * 100000000 / 1000000),
                      H_EST,
                      "先用一张纸的重量乘出一亿张纸的总重量，再换算成吨。",
                      f"{w} × 100000000＝{round(w * 100000000)}（克），"
                      f"再换算成吨是 {round(w * 100000000 / 1000000)}（吨）", lv=2))
    # ---- 中等（lv=2）：实验结果怎么说明
    for _ in range(2):
        n = rng.choice([100, 1000, 10000])
        out.append(mk_choice(
            f"做实验说明 {n} 这个数有多大时，下面哪种做法最有说服力（ ）",
            "先测一小份，再按倍数推算，并把推算过程写下来",
            ["只把最后算出的数字写出来",
             "把数字取整到最好看的样子",
             "直接抄一个大数上去"],
            H_EST,
            "别人要能照着你的方法重新算一遍。",
            "把每一步的量都写清楚。" + "先测一小份，再按倍数推算，并写清推算过程，别人才能验证",
            lv=2))
    out.append(g_yi_book())
    out.append(g_yi_grain2())
    out.append(g_yi_people())
    out.append(g_yi_paper2())
    out.append(g_two_step())
    return out


def _no_dup_stems(fn):
    """同一关里题干不得重复（选项顺序不同的同题干也要去掉）"""
    def inner():
        seen, out = set(), []
        for it in fn():
            key = re.sub(r"\s+", "", it["q"])
            if key in seen:
                continue
            seen.add(key)
            out.append(it)
        return out
    return inner


GENS = {
    "A6-1": _no_dup_stems(gen_a6_1),
    "A6-2": _no_dup_stems(gen_a6_2),
    "A6-3": _no_dup_stems(gen_a6_3),
    "A6-4": _no_dup_stems(gen_a6_4),
    "A6-5": _no_dup_stems(gen_a6_5),
    "A6-6": _no_dup_stems(gen_a6_6),
    "A6-7": _no_dup_stems(gen_a6_7),
    "A6-8": _no_dup_stems(gen_a6_8),
    "A6-9": _no_dup_stems(gen_a6_9),
    "A6-10": _no_dup_stems(gen_a6_10),
    "A6-11": _no_dup_stems(gen_a6_11),
    "A6-12": _no_dup_stems(gen_a6_12),
}


# ---------------------------------------------------------------- 补齐用的备用题
def fill_lv1():
    a = rng.randint(113, 487)
    b = rng.randint(21, 48)
    return mk("input",
              f"用竖式计算 {a} × {b}，积是（ ）", a * b,
              H_STEP, H_SHIFT, sol_mul(a, b), lv=1)


def fill_lv2():
    a = rng.randint(124, 468)
    b = rng.randint(23, 47)
    c = rng.randint(120, 980)
    return mk("input",
              f"计算 {a} × {b} ＋ {c}，结果是（ ）", a * b + c,
              "先算乘法，再算加法。",
              "同级运算先算乘法部分。",
              f"先算 {a} × {b}＝{a * b}，再算 {a * b} ＋ {c}＝{a * b + c}", lv=2)


def fill_lv3():
    return g_mul_3x2()


FILLERS = {1: [fill_lv1], 2: [fill_lv2], 3: [fill_lv3]}


# ---------------------------------------------------------------- 独立复算
def _trailing_zeros(n):
    s = str(n)
    return len(s) - len(s.rstrip("0"))


def _rule_know_product(m, a):
    """已知 a×b＝p，那么 c×d＝（ ）：从题干里的倍数关系重新推算"""
    x, y, p = int(m.group(1)), int(m.group(2)), int(m.group(3))
    c, d = int(m.group(4)), int(m.group(5))
    if x * y != p:
        return False
    k1 = c // x if x and c % x == 0 else None
    k2 = d // y if y and d % y == 0 else None
    if k1 is not None and k2 is not None:
        return a == p * k1 * k2
    if k1 is not None:
        return a == p * k1
    if k2 is not None:
        return a == p * k2
    return None


def _rule_est(m, a):
    """估算：三位数看成最接近的整百数，两位数看成最接近的整十数"""
    x, y = int(m.group(1)), int(m.group(2))
    e = ((x + 50) // 100) * 100 * ((y + 5) // 10) * 10
    return a == e


# (正则, 复算函数)：只从题干解析数字重新计算，返回 True / False / None
_RULES = [
    (r"^用竖式计算(\d+)×(\d+)，积是（）$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2))),
    (r"^计算(\d+)×(\d+)，积是（）$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2))),
    (r"^(\d+)×(\d+)＝（）$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2))),
    (r"^计算(\d+)×(\d+)＋(\d+)×(\d+)，结果是（）$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2)) + int(m.group(3)) * int(m.group(4))),
    (r"^(\d+)×(\d+)＋(\d+)×(\d+)＝（）$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2)) + int(m.group(3)) * int(m.group(4))),
    (r"^计算(\d+)×(\d+)＋(\d+)，结果是（）$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2)) + int(m.group(3))),
    (r"^(\d+)×(\d+)＋(\d+)＝（）$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2)) + int(m.group(3))),
    (r"^计算(\d+)×(\d+)－(\d+)，结果是（）$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2)) - int(m.group(3))),
    (r"^(\d+)×(\d+)－(\d+)＝（）$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2)) - int(m.group(3))),
    (r"^计算(\d+)×(\d+)，十位上的数乘\1的积是（）$",
     lambda m, a: a == int(m.group(1)) * (int(m.group(2)) // 10)),
    (r"^计算(\d+)×(\d+)，个位上的数乘\1的积是（）$",
     lambda m, a: a == int(m.group(1)) * (int(m.group(2)) % 10)),
    (r"^计算(\d+)×(\d+)，积的末尾有（）个0$",
     lambda m, a: a == _trailing_zeros(int(m.group(1)) * int(m.group(2)))),
    (r"^计算(\d+)×(\d+)，积的千位上的数字是（）$",
     lambda m, a: a == (int(m.group(1)) * int(m.group(2)) // 1000) % 10),
    (r"^计算(\d+)×(\d+)，十位上的数乘\1得(\d+)，个位上的数乘\1得(\d+)，错位相加的积是（）$",
     lambda m, a: (int(m.group(3)) == int(m.group(1)) * (int(m.group(2)) // 10)
                   and int(m.group(4)) == int(m.group(1)) * (int(m.group(2)) % 10)
                   and a == int(m.group(1)) * int(m.group(2)))),
    (r"^一个数乘(\d+)等于(\d+)，这个数是（）$",
     lambda m, a: int(m.group(2)) % int(m.group(1)) == 0 and a == int(m.group(2)) // int(m.group(1))),
    (r"^一个数的(\d+)倍是(\d+)，这个数是（）$",
     lambda m, a: int(m.group(2)) % int(m.group(1)) == 0 and a == int(m.group(2)) // int(m.group(1))),
    (r"^已知(\d+)×(\d+)＝(\d+)，那么(\d+)×(\d+)＝（）$",
     lambda m, a: _rule_know_product(m, a)),
    (r"^照规律推算，已知(\d+)×(\d+)＝(\d+)，那么(\d+)×(\d+)＝（）$",
     lambda m, a: _rule_know_product(m, a)),
    (r"^已知(\d+)×(\d+)＝(\d+)，一个因数不变，另一个因数扩大到原来的(\d+)倍，积是（）$",
     lambda m, a: a == int(m.group(3)) * int(m.group(4))),
    (r"^已知(\d+)×(\d+)＝(\d+)，两个因数分别扩大到原来的(\d+)倍和(\d+)倍，积是（）$",
     lambda m, a: a == int(m.group(3)) * int(m.group(4)) * int(m.group(5))),
    (r"^用计算器算(\d+)×(\d+)，结果是（）$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2))),
    (r"^用计算器算(\d+)×(\d+)＋(\d+)，结果是（）$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2)) + int(m.group(3))),
    (r"^用计算器算(\d+)×(\d+)－(\d+)，结果是（）$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2)) - int(m.group(3))),
    (r"^用计算器算（(\d+)＋(\d+)）×(\d+)，结果是（）$",
     lambda m, a: a == (int(m.group(1)) + int(m.group(2))) * int(m.group(3))),
    (r"^用计算器算(\d+)×（(\d+)＋(\d+)）－(\d+)，结果是（）$",
     lambda m, a: a == int(m.group(1)) * (int(m.group(2)) + int(m.group(3))) - int(m.group(4))),
    (r"^用计算器算(\d+)×(\d+)＋(\d+)×(\d+)，结果是（）$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2)) + int(m.group(3)) * int(m.group(4))),
    (r"^用计算器算(\d+)×(\d+)－(\d+)×(\d+)，结果是（）$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2)) - int(m.group(3)) * int(m.group(4))),
    (r"^估算(\d+)×(\d+)，积大约是（）$", _rule_est),
    (r"^用计算器算(\d+)×(\d+)的积大约是（）$", _rule_est),
    (r"^一张纸大约重(\d+)克，照这样估计，(\d+)张纸大约重（）克$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2))),
    (r"^一张纸约重(\d+)克，(\d+)张纸大约重（）克$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2))),
    (r"^每(\d+)页大约厚(\d+)毫米，(\d+)页大约厚（）毫米$",
     lambda m, a: (int(m.group(3)) % int(m.group(1)) == 0
                   and a == int(m.group(2)) * (int(m.group(3)) // int(m.group(1))))),
    (r"^每盒装(\d+)支笔，买了(\d+)盒，一共（）支笔$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2))),
    (r"^每本(\d+)页，(\d+)本一共有（）页$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2))),
    (r"^一颗大米约重([\d.]+)毫克，(\d+)颗大米大约重（）毫克$",
     lambda m, a: a == round(float(m.group(1)) * int(m.group(2)))),
    (r"^一张纸大约厚([\d.]+)毫米，(\d+)张纸大约厚（）毫米$",
     lambda m, a: a == round(float(m.group(1)) * int(m.group(2)))),
    (r"^一根头发约长([\d.]+)厘米，(\d+)根头发接起来大约长（）厘米$",
     lambda m, a: a == round(float(m.group(1)) * int(m.group(2)))),
    (r"^每(\d+)盒有(\d+)个，(\d+)盒共有（）个$",
     lambda m, a: a == int(m.group(2)) * int(m.group(3))),
    (r"^每支笔约重(\d+)克，(\d+)支笔大约重（）克$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2))),
    (r"^每(\d+)支笔约重(\d+)克，(\d+)支笔大约重（）克$",
     lambda m, a: a == int(m.group(2)) * (int(m.group(3)) // int(m.group(1)))),
    (r"^一盒(\d+)块饼干约重(\d+)克，(\d+)盒饼干大约重（）克$",
     lambda m, a: a == int(m.group(2)) * int(m.group(3))),
    (r"^一粒大米约重([\d.]+)毫克，一亿粒大米大约重（）千克$",
     lambda m, a: a == round(float(m.group(1)) * 100000000 / 1000000)),
    (r"^一袋大米约重(\d+)千克，一亿袋大米一共重（）吨$",
     lambda m, a: a == int(m.group(1)) * 100000000 // 1000),
    (r"^一张纸大约厚([\d.]+)毫米，一亿张纸叠起来大约高（）千米$",
     lambda m, a: a == round(float(m.group(1)) * 100000000 / 1000000)),
    (r"^每张纸约厚([\d.]+)毫米，一亿张纸叠起来大约高（）千米$",
     lambda m, a: a == round(float(m.group(1)) * 100000000 / 1000000)),
    (r"^一根头发约长([\d.]+)厘米，一亿根头发接起来大约长（）千米$",
     lambda m, a: a == round(float(m.group(1)) * 100000000 / 100000)),
    (r"^一亿人每人每天节约([\d.]+)毫升水，一天共节约（）升水$",
     lambda m, a: a == round(float(m.group(1)) * 100000000 / 1000)),
    (r"^每张纸约重(\d+)克，一亿张纸约重（）吨$",
     lambda m, a: a == round(int(m.group(1)) * 100000000 / 1000000)),
    (r"^每本练习本(\d+)页，一亿本练习本摞起来大约有（）页$",
     lambda m, a: a == int(m.group(1)) * 100000000),
    (r"^一亿秒大约是（）天$",
     lambda m, a: a == round(100000000 / 86400)),
    (r"^每箱(\d+)瓶，买了(\d+)箱，又买来(\d+)瓶，一共有（）瓶$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2)) + int(m.group(3))),
    (r"^每箱有(\d+)瓶牛奶，买了(\d+)箱，又买来(\d+)瓶，一共有（）瓶牛奶$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2)) + int(m.group(3))),
    (r"^每套桌椅(\d+)元，买了(\d+)套，一共要（）元$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2))),
    (r"^每袋装(\d+)个苹果，买了(\d+)袋，一共（）个苹果$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2))),
    (r"^每箱(\d+)个零件，买了(\d+)箱，另外又买了(\d+)个，一共有（）个零件$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2)) + int(m.group(3))),
    (r"^一辆汽车每小时行(\d+)千米，(\d+)小时行（）千米$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2))),
    (r"^每套(\d+)元，买了(\d+)套，付(\d+)元，应找回（）元$",
     lambda m, a: a == int(m.group(3)) - int(m.group(1)) * int(m.group(2))),
    (r"^每盒(\d+)个，买了(\d+)盒，一共（）个$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2))),
    (r"^每盒有(\d+)块饼干，买了(\d+)盒，又吃掉了(\d+)块，现在还剩（）块饼干$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2)) - int(m.group(3))),
    (r"^每本练习本(\d+)页，(\d+)本一共有（）页$",
     lambda m, a: a == int(m.group(1)) * int(m.group(2))),
    (r"^计算(\d+)×(\d+)，先把(\d+)与\1相乘，再在积的末尾添上(\d+)个0，积是（）$",
     lambda m, a: a == int(m.group(1)) * int(m.group(3)) * (10 ** int(m.group(4)))),
]


def verify_item(it):
    """独立复算：只从题干重新解析，不复用出题时的变量。
    返回 True=一致 / False=不一致 / None=不覆盖该题型。"""
    if it.get("type") != "input":
        return None
    q = re.sub(r"\s+", "", it.get("q", ""))
    ans = it.get("a")
    for pat, fn in _RULES:
        m = re.match(pat, q)
        if m:
            try:
                res = fn(m, ans)
            except Exception:
                return None
            if res is None:
                return None
            return bool(res)
    return None


# ---------------------------------------------------------------- 输出自检
def check_output(path):
    """检查每关题量与难度分布"""
    with open(path, encoding="utf-8") as f:
        db = json.load(f)
    ok = True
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
    print("[自检] 每关 13 题、难度 4/4/5 " + ("全部达标" if ok else "存在异常"))
    return ok


if __name__ == "__main__":
    build("A6", 12, "六 大数的运算", "P94–P107", "questions_unit06.json",
          GENS, seed=20260601, title="苏教版四年级数学 · 上册第 6 单元",
          fillers=FILLERS, verifier=verify_item)
    check_output(OUT_FILE)
