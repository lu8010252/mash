# -*- coding: utf-8 -*-
"""
下册第 6 单元《六 三角形、平行四边形和梯形》题库生成器
输入：知识点地图.md（B6-1 … B6-19）
输出：questions/questions_dn_unit06.json

结构：每关 13 题 ＝ 基础 4 题（lv=1）＋中等 4 题（lv=2）＋拔高 5 题（lv=3）。
纪律：
  * 答案一律由 Python 计算后写入 JSON，不手写答案、不写表达式。
  * 每题带 hint / hint2 / sol；提示语里不出现任何阿拉伯数字（防泄题）。
  * 选择题一律用 mk_choice，选项不超过四个。
  * 独立复算 verify_item 只从题干重新解析，不复用出题变量。
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from _gen_common import build, mk, mk_choice, rng  # noqa: E402

SEED = 20260706
CHAPTER = "六 三角形、平行四边形和梯形"
CHAPTER_PAGES = "P67–P89"
OUT_FILE = "questions_dn_unit06.json"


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


def _ch(q, correct, distractors, hint, hint2, sol, lv):
    """文字型选择题：固定四个选项，并检查提示语没有泄露正确答案。"""
    if correct in hint or correct in hint2:
        raise SystemExit("提示语泄露正确答案：" + q)
    ds = []
    for d in distractors:
        if d != correct and d not in ds:
            ds.append(d)
    if len(ds) > 3:
        print("[选项过多] " + q)
        ds = ds[:3]
    return mk_choice(q, correct, ds, hint, hint2, sol, lv=lv)


def _nc(q, correct, cands, hint, hint2, sol, lv):
    """数值型选择题：选项统一写成字符串，最多四个选项。"""
    ds = _distractors(correct, cands, need=3)
    return _ch(q, str(correct), [str(d) for d in ds], hint, hint2, sol, lv)


def _angle_type(a, b, c):
    """按角判断三角形类型：三个角之和必须是 180 度。"""
    assert a + b + c == 180 and a > 0 and b > 0 and c > 0
    if a == 90 or b == 90 or c == 90:
        return "直角"
    if a > 90 or b > 90 or c > 90:
        return "钝角"
    return "锐角"


def _side_type(a, b, c):
    """按边判断三角形类型。"""
    if a == b == c:
        return "等边"
    if a == b or b == c or a == c:
        return "等腰"
    return "不等边"


def _can_form(a, b, c):
    """任意两边之和大于第三边才能围成三角形。"""
    return a + b > c and a + c > b and b + c > a


# ================================================================ 数值型模板（input）
def t_tri_third(a1, a2, lv):
    """已知两个内角求第三个内角"""
    a3 = 180 - a1 - a2
    return mk("input",
              f"在一个三角形中，两个内角的度数分别是 {a1} 度和 {a2} 度，第三个内角是（ ）度。",
              a3,
              "三个内角拼起来正好是一个平角。",
              "先想三个内角合起来是多少度，再减掉已经知道的两个角。",
              f"三角形内角和是 180 度，第三个角＝180－{a1}－{a2}＝{a3}（度）", lv=lv)


def t_tri_third2(a1, a2, lv):
    """已知两个内角求第三个内角（另一种说法）"""
    a3 = 180 - a1 - a2
    return mk("input",
              f"在三角形中，已知两个内角分别是 {a1} 度和 {a2} 度，第三个内角是（ ）度。",
              a3,
              "三角形三个内角合起来是一个平角。",
              "用内角和减去已知的两个角。",
              f"180－{a1}－{a2}＝{a3}（度）", lv=lv)


def t_right_other(a, lv):
    """直角三角形中求另一个锐角"""
    return mk("input",
              f"一个直角三角形中，一个锐角是 {a} 度，另一个锐角是（ ）度。",
              90 - a,
              "直角三角形中有一个角是直角。",
              "两个锐角加起来等于直角。",
              f"90－{a}＝{90 - a}（度）", lv=lv)


def t_right_small(a, lv):
    """直角三角形中较大的锐角求较小的锐角"""
    return mk("input",
              f"一个直角三角形中较大的锐角是 {a} 度，较小的那个锐角是（ ）度。",
              90 - a,
              "两个锐角的和等于直角的度数。",
              "用直角减去较大的那个锐角。",
              f"90－{a}＝{90 - a}（度）", lv=lv)


def t_isos_top2base(a, lv):
    """等腰三角形由顶角求底角"""
    return mk("input",
              f"一个等腰三角形的顶角是 {a} 度，它的底角是（ ）度。",
              (180 - a) // 2,
              "两个底角是相等的。",
              "先减去顶角，再把剩下的平均分成两份。",
              f"180－{a}＝{180 - a}（度），底角＝{180 - a}÷2＝{(180 - a) // 2}（度）", lv=lv)


def t_isos_base2top(a, lv):
    """等腰三角形由底角求顶角"""
    return mk("input",
              f"一个等腰三角形的一个底角是 {a} 度，它的顶角是（ ）度。",
              180 - 2 * a,
              "两个底角一样大。",
              "先用内角和减去两个底角。",
              f"180－{a}×2＝{180 - 2 * a}（度）", lv=lv)


def t_isos_diff(d, lv):
    """等腰三角形顶角比底角大若干度，求顶角"""
    base = (180 - d) // 3
    top = base + d
    return mk("input",
              f"一个等腰三角形的顶角比它的底角大 {d} 度，它的顶角是（ ）度。",
              top,
              "顶角比底角大，两个底角又一样大。",
              "把顶角看成底角再多出的部分，三个角合起来是平角。",
              f"底角＝（180－{d}）÷3＝{base}（度），顶角＝{base}＋{d}＝{top}（度）", lv=lv)


def t_isos_base_sum(a, lv):
    """等腰三角形两个底角之和"""
    return mk("input",
              f"一个等腰三角形的顶角是 {a} 度，它的两个底角的度数之和是（ ）度。",
              180 - a,
              "三个内角合起来是一个平角。",
              "用内角和减去顶角。",
              f"180－{a}＝{180 - a}（度）", lv=lv)


def t_isos_base_sum2(a, lv):
    """等腰三角形两个底角之和（另一种说法）"""
    return mk("input",
              f"等腰三角形的顶角是 {a} 度，那么它的两个底角加起来是（ ）度。",
              180 - a,
              "三角形的内角和是固定的。",
              "用内角和减去顶角的度数。",
              f"180－{a}＝{180 - a}（度）", lv=lv)


def t_equi_angle(lv):
    """等边三角形每个内角"""
    return mk("input",
              "等边三角形的每个内角是（ ）度。",
              60,
              "等边三角形的三个角一样大。",
              "三个一样的角合起来是平角。",
              "180÷3＝60（度）", lv=lv)


def t_equi_peri(a, lv):
    """等边三角形周长"""
    return mk("input",
              f"一个等边三角形的每条边长 {a} 厘米，它的周长是（ ）厘米。",
              3 * a,
              "等边三角形的三条边一样长。",
              "周长就是三条边加起来。",
              f"{a}×3＝{3 * a}（厘米）", lv=lv)


def t_equi_peri2(a, lv):
    """等边三角形周长（另一种说法）"""
    return mk("input",
              f"等边三角形的一条边长 {a} 厘米，它的周长是（ ）厘米。",
              3 * a,
              "三条边都和这一条边一样长。",
              "把三条边的长度加起来。",
              f"{a}＋{a}＋{a}＝{3 * a}（厘米）", lv=lv)


def t_equi_side(p, lv):
    """由等边三角形周长求边长"""
    return mk("input",
              f"一个等边三角形的周长是 {p} 厘米，每条边的长是（ ）厘米。",
              p // 3,
              "三条边一样长。",
              "把周长平均分成三份。",
              f"{p}÷3＝{p // 3}（厘米）", lv=lv)


def t_equi_side2(p, lv):
    """由等边三角形周长求边长（另一种说法）"""
    return mk("input",
              f"一个等边三角形的周长是 {p} 厘米，用同样长的铁丝围成一个等边三角形，"
              f"每条边长是（ ）厘米。",
              p // 3,
              "三条边一样长。",
              "周长平均分成三份就是一条边的长度。",
              f"{p}÷3＝{p // 3}（厘米）", lv=lv)


def t_tri_peri(a, b, c, lv):
    """三角形周长"""
    return mk("input",
              f"一个三角形的三条边长分别是 {a} 厘米、{b} 厘米、{c} 厘米，周长是（ ）厘米。",
              a + b + c,
              "周长是围一周的长度。",
              "把三条边的长度加起来。",
              f"{a}＋{b}＋{c}＝{a + b + c}（厘米）", lv=lv)


def t_tri_peri2(a, b, c, lv):
    """三角形周长（另一种说法）"""
    return mk("input",
              f"一个三角形有两条边长分别是 {a} 厘米和 {b} 厘米，第三条边长 {c} 厘米，"
              f"三条边的长度之和是（ ）厘米。",
              a + b + c,
              "三条边合起来就是周长。",
              "把三条边的长度依次相加。",
              f"{a}＋{b}＋{c}＝{a + b + c}（厘米）", lv=lv)


def t_isos_peri(leg, base, lv):
    """等腰三角形周长"""
    return mk("input",
              f"一个等腰三角形的两条腰长都是 {leg} 厘米，底边长 {base} 厘米，周长是（ ）厘米。",
              2 * leg + base,
              "两条腰一样长。",
              "把两条腰和底边加起来。",
              f"{leg}×2＋{base}＝{2 * leg + base}（厘米）", lv=lv)


def t_isos_peri2(leg, base, lv):
    """等腰三角形周长（另一种说法）"""
    return mk("input",
              f"一个三角形有两条边长都是 {leg} 厘米，第三条边长 {base} 厘米，"
              f"它的周长是（ ）厘米。",
              2 * leg + base,
              "两条边一样长，加起来就是两条边的长度。",
              "两条相等的边先相加，再加上第三条边。",
              f"{leg}＋{leg}＋{base}＝{2 * leg + base}（厘米）", lv=lv)


def t_par_peri(a, b, lv):
    """平行四边形周长"""
    return mk("input",
              f"一个平行四边形相邻的两条边分别长 {a} 厘米和 {b} 厘米，周长是（ ）厘米。",
              2 * (a + b),
              "平行四边形的对边分别相等。",
              "先求出一条长加一条宽，再乘二。",
              f"（{a}＋{b}）×2＝{2 * (a + b)}（厘米）", lv=lv)


def t_par_peri2(a, b, lv):
    """平行四边形周长（另一种说法）"""
    return mk("input",
              f"平行四边形的两条邻边分别长 {a} 厘米和 {b} 厘米，它的周长是（ ）厘米。",
              2 * (a + b),
              "两条邻边各出现两次。",
              "先加再乘二。",
              f"（{a}＋{b}）×2＝{2 * (a + b)}（厘米）", lv=lv)


def t_par_peri3(a, b, lv):
    """平行四边形两条对边求周长"""
    return mk("input",
              f"平行四边形的两条对边分别长 {a} 厘米和 {b} 厘米，它的周长是（ ）厘米。",
              2 * (a + b),
              "对边分别相等。",
              "两条不同的边各乘二再相加。",
              f"{a}×2＋{b}×2＝{2 * (a + b)}（厘米）", lv=lv)


def t_par_sum_two(a, b, lv):
    """平行四边形两条邻边的和"""
    return mk("input",
              f"平行四边形的两条对边分别长 {a} 厘米和 {b} 厘米，两条邻边的长度和是（ ）厘米。",
              a + b,
              "两条邻边一条长一条短。",
              "把两条不同的边的长度相加。",
              f"{a}＋{b}＝{a + b}（厘米）", lv=lv)


def t_par_high_eq(h, lv):
    """平行四边形两条平行边上的高相等"""
    return mk("input",
              f"平行四边形一条边上的高是 {h} 厘米，与这条边平行的另一条边上的高是（ ）厘米。",
              h,
              "两条边互相平行。",
              "两条平行边之间的距离就是高。",
              f"两条平行边之间的距离相等，都是 {h} 厘米", lv=lv)


def t_par_high_eq2(h, lv):
    """平行四边形对边上的高相等（另一种说法）"""
    return mk("input",
              f"平行四边形一条边上的高是 {h} 厘米，与这条边相邻的边长是 {h + 3} 厘米，"
              f"与这条边平行的对边上的高是（ ）厘米。",
              h,
              "两条边是互相平行的。",
              "平行线之间的距离处处相等。",
              f"两条平行边上的高相等，都是 {h} 厘米", lv=lv)


def t_poly_sum(n, lv):
    """多边形内角和"""
    return mk("input",
              f"{n} 边形的内角和是（ ）度。",
              (n - 2) * 180,
              "多边形可以分成若干个三角形。",
              "分成的三角形个数比边数少二。",
              f"（{n}－2）×180＝{(n - 2) * 180}（度）", lv=lv)


def t_poly_sum2(n, lv):
    """多边形内角和（另一种说法）"""
    return mk("input",
              f"一个多边形有 {n} 条边，它的内角和是（ ）度。",
              (n - 2) * 180,
              "从顶点连线可以把它分成三角形。",
              "分成的三角形个数是边数减二。",
              f"（{n}－2）×180＝{(n - 2) * 180}（度）", lv=lv)


def t_poly_sides(S, lv):
    """由内角和求边数"""
    return mk("input",
              f"一个多边形的内角和是 {S} 度，它是（ ）边形。",
              S // 180 + 2,
              "内角和是三角形个数的倍数。",
              "先求能分成多少个三角形，再加二。",
              f"{S}÷180＝{S // 180}，{S // 180}＋2＝{S // 180 + 2}（边形）", lv=lv)


def t_poly_diff(n, m, lv):
    """两个多边形内角和比较"""
    return mk("input",
              f"一个 {n} 边形的内角和比一个 {m} 边形的内角和大（ ）度。",
              (n - m) * 180,
              "边数每多一条，内角和就多一个平角。",
              "先算边数相差多少，再乘一个平角的度数。",
              f"（{n}－{m}）×180＝{(n - m) * 180}（度）", lv=lv)


def t_poly_step(lv):
    """多边形边数增加时内角和的变化"""
    return mk("input",
              "多边形的边数每增加 1 条，它的内角和就增加（ ）度。",
              180,
              "每多一条边，就能多分出一个三角形。",
              "一个三角形的内角和是一个平角。",
              "每多分成一个三角形，内角和就多 180 度", lv=lv)


def t_poly_step2(lv):
    """多边形边数增加时内角和的变化（另一种说法）"""
    return mk("input",
              "多边形的边数每增加一条，内角和增加的度数是（ ）。",
              180,
              "边数增加，多分出的部分是一个三角形。",
              "一个三角形的三个内角合起来是一个平角。",
              "每增加一条边，内角和就增加 180 度", lv=lv)


def t_poly_split(n, lv):
    """从一个顶点把多边形分成三角形"""
    return mk("input",
              f"从一个 {n} 边形的顶点向其他顶点连线，可以把它分成（ ）个三角形。",
              n - 2,
              "分成的三角形首尾相连。",
              "三角形个数比边数少二。",
              f"{n}－2＝{n - 2}（个）", lv=lv)


def t_poly_more(d, lv):
    """由内角和比三角形多多少度求边数"""
    return mk("input",
              f"一个多边形的内角和比一个三角形的内角和多 {d} 度，"
              f"这个多边形是（ ）边形。",
              d // 180 + 3,
              "先求出多出来的部分相当于几个三角形。",
              "比三角形多一个三角形就是四边形。",
              f"{d}÷180＝{d // 180}，{d // 180}＋3＝{d // 180 + 3}（边形）", lv=lv)


def t_poly_step_n(m, n, lv):
    """边数从 m 增加到 n，内角和增加多少"""
    return mk("input",
              f"一个多边形的边数从 {m} 条增加到 {n} 条，它的内角和增加了（ ）度。",
              (n - m) * 180,
              "每多一条边就多出一个三角形。",
              "边数相差多少乘一个平角的度数。",
              f"（{n}－{m}）×180＝{(n - m) * 180}（度）", lv=lv)


def t_asm_peri(a, b, lv):
    """两个相同三角形拼成平行四边形的周长"""
    return mk("input",
              f"把两个完全一样的三角形拼成一个平行四边形，三角形的两条边分别是 {a} 厘米"
              f"和 {b} 厘米，拼成的平行四边形相邻的两条边正好是这两条边，"
              f"它的周长是（ ）厘米。",
              2 * (a + b),
              "拼成的平行四边形有两条边和三角形的一条边一样长。",
              "平行四边形相邻的两条边各出现两次。",
              f"（{a}＋{b}）×2＝{2 * (a + b)}（厘米）", lv=lv)


def t_asm_peri_by_p(p, a, lv):
    """由拼成的平行四边形周长和底求另一条边"""
    return mk("input",
              f"把两个完全一样的三角形拼成一个平行四边形，平行四边形的周长是 {p} 厘米，"
              f"底边长 {a} 厘米，另一条边长是（ ）厘米。",
              p // 2 - a,
              "周长的一半是一条长加一条宽。",
              "先算周长的一半，再减去底边。",
              f"{p}÷2－{a}＝{p // 2 - a}（厘米）", lv=lv)


def t_third_max(a, b, lv):
    """第三边最长可以是多少"""
    return mk("input",
              f"三角形的两条边长分别是 {a} 厘米和 {b} 厘米，第三边最长可以是（ ）厘米。",
              a + b - 1,
              "两边之和一定要比第三边长。",
              "第三边比另外两边之和少一厘米时还可以围成。",
              f"第三边＜{a}＋{b}＝{a + b}，所以最长是 {a + b - 1} 厘米", lv=lv)


def t_third_min(a, b, lv):
    """第三边最短可以是多少"""
    return mk("input",
              f"三角形的两条边长分别是 {a} 厘米和 {b} 厘米，第三边最短可以是（ ）厘米。",
              abs(a - b) + 1,
              "最长的一边不能超过另外两边之和。",
              "第三边要比两边之差长一厘米。",
              f"第三边＞{abs(a - b)}，所以最短是 {abs(a - b) + 1} 厘米", lv=lv)


def t_third_count(a, b, lv):
    """第三边可以取多少个整厘米数"""
    lo, hi = abs(a - b), a + b
    return mk("input",
              f"一个三角形的两条边长分别是 {a} 厘米和 {b} 厘米，"
              f"如果第三边的长度是整厘米数，那么第三边共有（ ）种不同的长度。",
              hi - lo - 1,
              "第三边既要比两边之差长，又要比两边之和短。",
              "先算出第三边的取值范围，再数一数有多少个整数。",
              f"第三边取 {lo + 1} 厘米到 {hi - 1} 厘米，共 {hi - lo - 1} 种", lv=lv)


def t_iron(p, lv):
    """用一根铁丝围三角形，最长边的限制"""
    return mk("input",
              f"用一根长 {p} 厘米的铁丝围成一个三角形（不许折断），"
              f"围成的三角形最长的一条边不能超过（ ）厘米。",
              (p - 1) // 2,
              "最长的一条边要比另外两条边的和短。",
              "最长边不能等于另外两边之和的一半。",
              f"最长边＜{p}÷2，所以最长不能超过 {(p - 1) // 2} 厘米", lv=lv)


def t_max_angle(c, d, lv):
    """已知最大角和其余两角之差求较小的角"""
    small = (180 - c - d) // 2
    return mk("input",
              f"一个三角形中，最大的角是 {c} 度，其余两个角的度数相差 {d} 度，"
              f"较小的那个角是（ ）度。",
              small,
              "三个内角合起来是一个平角。",
              "先求出其余两个角的和，再根据相差的度数分成两份。",
              f"其余两角和＝180－{c}＝{180 - c}（度），较小角＝（{180 - c}－{d}）÷2＝{small}（度）",
              lv=lv)


def t_max_angle2(c, d, lv):
    """已知最大角和其余两角之差求较小的角（另一种说法）"""
    small = (180 - c - d) // 2
    return mk("input",
              f"一个三角形的最大角是 {c} 度，另外两个角相差 {d} 度，"
              f"其中较小的是（ ）度。",
              small,
              "三个内角的和是固定的。",
              "用内角和减去最大角，再减去相差的度数。",
              f"（180－{c}－{d}）÷2＝{small}（度）", lv=lv)


def t_mid_angle(c, a, lv):
    """已知最大角和最小角求中间那个角"""
    return mk("input",
              f"一个三角形中，最大的角是 {c} 度，最小的角是 {a} 度，"
              f"中间的那个角是（ ）度。",
              180 - c - a,
              "三个内角合起来是一个平角。",
              "用内角和减去最大角和最小角。",
              f"180－{c}－{a}＝{180 - c - a}（度）", lv=lv)


def t_peri_minus(p, a, lv):
    """三角形周长中除去一条边"""
    return mk("input",
              f"一个三角形的周长是 {p} 厘米，其中一条边长 {a} 厘米，"
              f"另外两条边的长度之和是（ ）厘米。",
              p - a,
              "周长是三条边的长度之和。",
              "用周长减去已知的那一条边。",
              f"{p}－{a}＝{p - a}（厘米）", lv=lv)


def t_count_vertex(lv):
    """三角形的顶点个数"""
    return mk("input", "三角形有（ ）个顶点。", 3,
              "数一数三角形有几个尖尖的角。",
              "每个角就是三角形的顶点。",
              "三角形由三条线段首尾相接围成，有 3 个顶点", lv=lv)


def t_count_side(lv):
    """三角形的边数"""
    return mk("input", "三角形有（ ）条边。", 3,
              "数一数围成三角形有几条线段。",
              "每两个顶点之间连一条线段。",
              "三角形有 3 条边", lv=lv)


def t_count_angle(lv):
    """三角形的角数"""
    return mk("input", "三角形有（ ）个角。", 3,
              "数一数三角形有几个角。",
              "每个顶点处都有一个角。",
              "三角形有 3 个角", lv=lv)


def t_count_two_line(lv):
    """两条线段围成的图形边数"""
    return mk("input", "两条线段首尾相接围成的图形有（ ）条边。", 3,
              "数一数这个图形由几条线段围成。",
              "两条线段加上连接它们的那条线段。",
              "两条线段首尾相接围成的图形有 3 条边", lv=lv)


def t_count_high(lv):
    """三角形的高有几条"""
    return mk("input", "一个三角形有（ ）条高。", 3,
              "每一条边都可以当作底。",
              "一条边作底，就有对应的一条高。",
              "三角形有 3 条边作底，所以有 3 条高", lv=lv)


# -*- coding: utf-8 -*-
def t_count_high2(lv, a=3, b=4, c=5):
    """三角形的高有几条（另一种说法）"""
    return mk("input", f"一个三角形的三条边长分别是 {a} 厘米、{b} 厘米、{c} 厘米，"
                       f"这个三角形有（ ）条高。", 3,
              "每条边都可以作底。",
              "有几条边作底就有几条高。",
              "三角形有 3 条边作底，所以有 3 条高", lv=lv)


def t_count_high3(lv):
    """三角形的高有几条（第三种说法）"""
    return mk("input", "在三角形中，与一条边对应的高是从对着的顶点画出的垂线段，"
                       "这样的高一共有（ ）条。", 3,
              "每条边都能当底。",
              "有几条底边就有几条高。",
              "三角形有 3 条高", lv=lv)


def t_sum_const(lv):
    """三角形内角和"""
    return mk("input", "三角形的内角和是（ ）度。", 180,
              "三个内角拼起来是一个平角。",
              "平角就是一条直线形成的角。",
              "三角形的内角和是 180 度", lv=lv)


def t_sum_const2(lv):
    """三角形内角和（另一种说法）"""
    return mk("input", "任意一个三角形的三个内角的度数和都是（ ）度。", 180,
              "不管三角形怎么变，这个和都不变。",
              "三个内角合起来是一个平角。",
              "三角形的内角和是 180 度", lv=lv)


def t_peri_from_p(a, p, lv):
    """由平行四边形周长和一条边求另一条边"""
    return mk("input",
              f"一个平行四边形的周长是 {p} 厘米，相邻两条边中的一条是 {a} 厘米，"
              f"另一条是（ ）厘米。",
              p // 2 - a,
              "周长的一半等于两条邻边的和。",
              "先算周长的一半，再减去已知的那条边。",
              f"{p}÷2－{a}＝{p // 2 - a}（厘米）", lv=lv)


# ================================================================ 选择型模板（choice）
def t_can_form(a, b, c, lv):
    """三根小棒能不能围成三角形"""
    ok = _can_form(a, b, c)
    correct = "能围成三角形" if ok else "不能围成三角形"
    return _ch(f"三根小棒的长度分别是 {a} 厘米、{b} 厘米、{c} 厘米，能围成一个三角形吗？",
               correct,
               ["不能围成三角形" if ok else "能围成三角形", "不能确定"],
               "把三根小棒首尾相接试一试。",
               "先看最短的两根之和与最长的一根比一比。",
               f"把三根小棒首尾相接，{'两根短棒之和大于长棒，能围成三角形' if ok else '两根短棒之和不大于长棒，不能围成三角形'}。",
               lv)


def t_third_can_be(a, b, lv):
    """第三边可以取哪个长度"""
    lo, hi = abs(a - b), a + b
    c = lo + 1 + (hi - lo - 1) // 2
    return _nc(f"三角形的两条边长分别是 {a} 厘米和 {b} 厘米，第三边长可以是（ ）厘米。",
               c,
               [hi, hi + 1, lo],
               "第三边既不能太长，也不能太短。",
               "第三边要比两边之差长，还要比两边之和短。",
               f"第三边要大于 {lo} 厘米、小于 {hi} 厘米，所以可以是 {c} 厘米", lv)


def t_third_range(a, b, lv):
    """第三边的取值范围"""
    lo, hi = abs(a - b), a + b
    correct = f"{lo} 厘米<第三边<{hi} 厘米"
    return _ch(f"一个三角形的两条边长分别是 {a} 厘米和 {b} 厘米，第三边的长度范围是（ ）",
               correct,
               [f"{lo} 厘米≤第三边<{hi} 厘米",
                f"{lo} 厘米<第三边≤{hi} 厘米",
                f"{lo + 1} 厘米<第三边<{hi + 1} 厘米"],
               "第三边要同时满足两边之和与两边之差两个条件。",
               "两边之差是下界，两边之和是上界。",
               f"第三边大于两边之差 {lo} 厘米，小于两边之和 {hi} 厘米", lv)


def t_angle_type(a, b, c, lv):
    """按角分类"""
    t = _angle_type(a, b, c)
    return _ch(f"一个三角形的三个内角分别是 {a} 度、{b} 度、{c} 度，这个三角形是（ ）三角形。",
               t,
               ["锐角", "直角", "钝角", "等腰"],
               "三个内角的和是一百八十度，先和九十度比一比。",
               "有一个角正好是九十度是一类，有一个角比九十度大是另一类。",
               f"三个内角是 {a} 度、{b} 度、{c} 度，是{t}三角形", lv)


def t_side_type(a, b, c, lv):
    """按边分类"""
    t = _side_type(a, b, c)
    return _ch(f"一个三角形的三条边长分别是 {a} 厘米、{b} 厘米、{c} 厘米，它是（ ）三角形。",
               t,
               ["等边", "等腰", "不等边", "直角"],
               "先比一比有没有两条边一样长。",
               "三条边都一样的和只有两条边一样的要分清楚。",
               f"三条边是 {a} 厘米、{b} 厘米、{c} 厘米，是{t}三角形", lv)


def t_two_angles_type(a, b, lv):
    """由两个内角判断三角形类型"""
    s = a + b
    t = "直角" if s == 90 else ("锐角" if s > 90 else "钝角")
    return _ch(f"一个三角形的两个内角分别是 {a} 度和 {b} 度，这个三角形是（ ）三角形。",
               t,
               ["锐角", "直角", "钝角", "不能确定"],
               "先求出第三个内角的度数。",
               "用内角和减去已知的两个角，再和九十度比一比。",
               f"第三个角是 180－{a}－{b}＝{180 - s} 度，所以是{t}三角形", lv)


def t_one_angle(c, lv):
    """只露出一个角时能否判断类型"""
    t = "直角" if c == 90 else ("钝角" if c > 90 else "不能确定")
    return _ch(f"一个三角形只露出其中一个角，这个角是 {c} 度，这个三角形一定是（ ）三角形。",
               t,
               ["锐角", "直角", "钝角", "不能确定"],
               "只露出一个角，能确定的只有几种情况。",
               "和九十度比一比就能定下类型。",
               f"露出的角是 {c} 度，只能确定是{t}三角形", lv)


def t_one_angle2(c, lv):
    """只露出一个角时能否判断类型（另一种说法）"""
    t = "直角" if c == 90 else ("钝角" if c > 90 else "不能确定")
    return _ch(f"一个三角形的三个角中只露出了一个，这个露出的角是 {c} 度，"
               f"那么这个三角形一定是（ ）三角形。",
               t,
               ["锐角", "直角", "钝角", "不能确定"],
               "只露出一个角，能确定的情况不多。",
               "和九十度比一比就能定下类型。",
               f"露出的角是 {c} 度，只能确定是{t}三角形", lv)


def t_third_bigger(a, b, d, lv):
    """第三个内角比第二个内角大若干度，判断类型"""
    third = b + d
    t = _angle_type(a, b, third)
    return _ch(f"一个三角形的两个内角分别是 {a} 度和 {b} 度，"
               f"第三个内角比第二个内角大 {d} 度，这个三角形是（ ）三角形。",
               t,
               ["锐角", "直角", "钝角", "不能确定"],
               "先求出第三个内角是多少度。",
               "用第二个内角加上多出来的度数。",
               f"第三个内角＝{b}＋{d}＝{third} 度，是{t}三角形", lv)


def t_peri_can(p, a, lv):
    """由周长和最长边判断能否围成三角形"""
    ok = p > 2 * a
    return _ch(f"一个三角形的周长是 {p} 厘米，最长的一条边是 {a} 厘米，"
               f"它（ ）围成三角形。",
               "能" if ok else "不能",
               ["不能" if ok else "能", "不能确定"],
               "先算出另外两条边的长度和。",
               "最长的一条边要比另外两条边的和短。",
               f"另外两条边共 {p}－{a}＝{p - a} 厘米，"
               f"{'大于' if ok else '不大于'} {a} 厘米，所以{'能' if ok else '不能'}围成三角形", lv)


def t_max_angle_ch(c, d, lv):
    """最大角与两角之差求较小角（选择）"""
    small = (180 - c - d) // 2
    return _nc(f"一个三角形中，最大的角是 {c} 度，其余两个角的度数相差 {d} 度，"
               f"较小的那个角是（ ）度。",
               small,
               [(180 - c + d) // 2, small + 10, (180 - c) // 2],
               "先算出其余两个角的度数和。",
               "度数和再减去相差的部分，就得到较小角的度数。",
               f"其余两角和＝180－{c}＝{180 - c}（度），较小角＝（{180 - c}－{d}）÷2＝{small}（度）",
               lv)


def t_tri_third_ch(a1, a2, lv):
    """求第三个内角（选择）"""
    a3 = 180 - a1 - a2
    return _nc(f"一个三角形的两个内角分别是 {a1} 度和 {a2} 度，第三个内角是（ ）度。",
               a3,
               [180 - a1, 180 - a2, a1 + a2],
               "三个内角合起来是一个平角。",
               "用内角和减去已知的两个角。",
               f"180－{a1}－{a2}＝{a3}（度）", lv)


def t_isos_top2base_ch(a, lv):
    """等腰三角形顶角求底角（选择）"""
    base = (180 - a) // 2
    return _nc(f"一个等腰三角形的顶角是 {a} 度，它的底角是（ ）度。",
               base,
               [180 - a, a // 2, base + 5],
               "两个底角是相等的。",
               "剩下的度数要平均分给两个底角。",
               f"180－{a}＝{180 - a}（度），底角＝{180 - a}÷2＝{base}（度）", lv)


def t_two_sides_type(a, b, lv):
    """只知道两条边能否确定按边分类"""
    return _ch(f"一个三角形的两条边长分别是 {a} 厘米和 {b} 厘米，它是（ ）三角形。",
               "不能确定",
               ["等边", "等腰", "不等边"],
               "第三边的长度还没有说。",
               "第三边可能等于其中一条，也可能都不相等。",
               f"两条边是 {a} 厘米和 {b} 厘米，第三边未知，"
               f"所以按边分类还不能确定", lv)


def t_poly_sides_ch(S, lv):
    """由内角和求边数（选择）"""
    n = S // 180 + 2
    return _nc(f"一个多边形的内角和是 {S} 度，它是（ ）边形。",
               n,
               [n + 1, n - 1, n + 2],
               "内角和能分成多少个三角形。",
               "三角形个数再加二就是边数。",
               f"{S}÷180＝{S // 180}，{S // 180}＋2＝{n}（边形）", lv)


def t_poly_sum_tri_ch(S, lv):
    """内角和比三角形多多少度（选择）"""
    return _nc(f"一个多边形的内角和是 {S} 度，它比一个三角形的内角和多（ ）度。",
               S - 180,
               [S, S + 180, S - 90],
               "先想三角形的内角和是多少。",
               "用多边形的内角和减去三角形的内角和。",
               f"{S}－180＝{S - 180}（度）", lv)


def t_max_angle_of_tri(a, b, c, lv):
    """三个内角中的最大角（选择）"""
    mx = max(a, b, c)
    return _nc(f"一个三角形的三个内角分别是 {a} 度、{b} 度、{c} 度，"
               f"其中最大的一个角是（ ）度。",
               mx,
               [min(a, b, c), 180 - mx, 90],
               "把三个角从大到小排一排。",
               "先找出三个数中最大的那一个。",
               f"三个内角是 {a} 度、{b} 度、{c} 度，最大的是 {mx} 度", lv)


def t_right_tri_small_ch(a, lv):
    """直角三角形两锐角（选择）"""
    return _nc(f"一个直角三角形中较大的锐角是 {a} 度，较小的那个锐角是（ ）度。",
               90 - a,
               [a, 180 - a, 90 + a],
               "两个锐角合起来等于直角。",
               "用直角减去较大的那个锐角。",
               f"90－{a}＝{90 - a}（度）", lv)


def t_tri_sum_const_ch(lv):
    """三角形内角和（选择）"""
    return _nc("三角形的内角和是（ ）度。", 180,
               [90, 360, 270],
               "三个内角拼起来是一个平角。",
               "平角就是一条直线形成的角。",
               "三角形的内角和是 180 度", lv)


# === END OF PART 2 ===

# ================================================================ 随机参数助手
def _angles_of(kind):
    """生成三个自洽的内角（和为 180 度，且符合指定类型）"""
    while True:
        if kind == "直角":
            a = rng.randint(20, 80)
            triple = [a, 90 - a, 90]
        elif kind == "钝角":
            c = rng.randint(95, 140)
            rest = 180 - c
            a = rng.randint(10, rest - 10)
            triple = [a, rest - a, c]
        else:
            a = rng.randint(35, 75)
            b = rng.randint(35, 75)
            c = 180 - a - b
            if not (0 < c < 90):
                continue
            triple = [a, b, c]
        rng.shuffle(triple)
        if _fresh("ang3", *triple):
            return tuple(triple)


_USED = set()


def _fresh(tag, *vals):
    """登记一组参数，保证整套题里不出现重复的题面"""
    key = (tag,) + tuple(vals)
    if key in _USED:
        return False
    _USED.add(key)
    return True


def _sides_of(kind):
    """生成三条自洽的边长"""
    for _ in range(300):
        if kind == "等边":
            a = rng.randint(3, 12)
            triple = (a, a, a)
        elif kind == "等腰":
            a = rng.randint(4, 12)
            b = rng.randint(1, a - 1)
            triple = (a, a, b)
        else:
            a = rng.randint(4, 12)
            b = rng.randint(4, 12)
            c = rng.randint(4, 12)
            if len({a, b, c}) != 3 or not _can_form(a, b, c):
                continue
            triple = (a, b, c)
        if _fresh("side", *triple):
            return triple
    return triple


def _triple(ok=True, equal=False):
    """生成三根小棒：能围成 / 不能围成 / 两边之和正好等于第三边"""
    for _ in range(300):
        if equal:
            a = rng.randint(4, 12)
            b = rng.randint(4, 12)
            triple = (a, b, a + b)
        elif ok:
            a = rng.randint(4, 12)
            b = rng.randint(4, 12)
            triple = (a, b, rng.randint(abs(a - b) + 1, a + b - 1))
        else:
            a = rng.randint(3, 9)
            b = rng.randint(3, 9)
            triple = (a, b, a + b + rng.randint(1, 4))
        if _fresh("triple", *triple):
            return triple
    return triple


def _acute_pair():
    """两个锐角，且与第三个角组成合法的三角形"""
    for _ in range(300):
        a = rng.randint(25, 80)
        b = rng.randint(25, 80)
        if _fresh("ang", a, b):
            return a, b
    return a, b


def _pick_pair(a_choices, b_choices):
    """取一组不重复的组合"""
    for _ in range(300):
        x = rng.choice(a_choices)
        y = rng.choice(b_choices)
        if _fresh("pair", x, y):
            return x, y
    return rng.choice(a_choices), rng.choice(b_choices)


def _num(lo, hi):
    """取一个没用过的数"""
    for _ in range(300):
        v = rng.randint(lo, hi)
        if _fresh("num", v):
            return v
    return v


def _pair_num(a_lo, a_hi, b_lo, b_hi):
    """取一组没用过的两个数"""
    for _ in range(300):
        a = rng.randint(a_lo, a_hi)
        b = rng.randint(b_lo, b_hi)
        if _fresh("num2", a, b):
            return a, b
    return a, b


def _trap_sides(a_lo, a_hi, gap_lo, gap_hi, c_lo=3, c_hi=10):
    """梯形的一组数据：上底、下底、两条腰，保证两条腰跨得过上下底之差"""
    for _ in range(300):
        a = rng.randint(a_lo, a_hi)
        b = a + rng.randint(gap_lo, gap_hi)
        c = rng.randint(max(c_lo, (b - a) // 2 + 1), c_hi)
        if 2 * c > b - a:
            return a, b, c
    return a, b, c


def _peri_can_pair():
    """周长与最长边的一组数据"""
    for _ in range(300):
        p = rng.randint(20, 70)
        a = rng.randint(4, max(4, p // 2 - 1))
        if _fresh("perican", p, a):
            return p, a
    return p, a


def _max_angle_pair():
    """最大角与另外两个角相差的度数（保证较小的角不小于十度）"""
    for _ in range(300):
        c = rng.randint(96, 140)
        d = 2 * ((180 - c - 20) // 2)
        if d < 2:
            d = 2
        if (180 - c - d) // 2 < 10:
            continue
        if _fresh("maxang", c, d):
            return c, d
    return c, d


def _mid_angle_pair():
    """最大角与最小角（要保证中间的角确实夹在两者之间）"""
    for _ in range(300):
        c = rng.randint(95, 138)
        lim = (180 - c) // 2          # a < (180 - c) / 2 时第三角才比 a 大
        a = rng.randint(10, max(10, lim - 1))
        if a >= lim or 180 - c - a <= a:
            continue
        if _fresh("midang", c, a):
            return c, a
    return c, a


def _third_bigger_triple():
    """两个内角与第三个内角多出的度数"""
    for _ in range(300):
        a = rng.randint(25, 75)
        b = rng.randint(25, 75)
        d = 180 - a - 2 * b
        if d <= 0:
            continue
        if _fresh("thirdbig", a, b, d):
            return a, b, d
    return a, b, d


# ================================================================ B6-1 三角形的定义与各部分
def gen_b6_1():
    out = []
    # ---------------- 基础 ----------------
    out.append(t_count_vertex(1))
    out.append(t_count_side(1))
    out.append(t_count_angle(1))
    out.append(_ch("两条线段首尾相接围成的图形是（ ）。", "三角形",
                   ["四边形", "五边形", "六边形"],
                   "看看围成的图形有几条边。",
                   "两条线段首尾相接就围成了一个图形。",
                   "两条线段首尾相接围成的是三角形", 1))
    # ---------------- 中等 ----------------
    out.append(_ch("三角形中，连接两个顶点的线段叫做（ ）。", "边",
                   ["角", "高", "底"],
                   "想一想两个顶点之间连的那条线段。",
                   "两个顶点之间的那一小段线段画出来就是它。",
                   "连接两个顶点的线段叫做三角形的边", 2))
    out.append(_ch("三角形中，由两条线段组成的图形叫做（ ）。", "角",
                   ["边", "顶点", "高"],
                   "两条线段有一个公共的端点。",
                   "两条线段合在一起围成的图形就是它。",
                   "由两条线段组成的图形叫做角", 2))
    out.append(_ch("三角形中，与一个顶点相对的那条边叫做这个顶点的（ ）。", "对边",
                   ["邻边", "腰", "高"],
                   "相对就是面对面。",
                   "和这个顶点不相邻的那一条线段。",
                   "与一个顶点相对的那条边叫做这个顶点的对边", 2))
    a, b, c = _sides_of("不等边")
    out.append(t_tri_peri(a, b, c, 2))
    # ---------------- 拔高 ----------------
    p = rng.randint(30, 80)
    a = rng.randint(5, p // 3)
    out.append(t_peri_minus(p, a, 3))
    out.append(t_count_two_line(3))
    out.append(_ch("下面关于三角形的说法，正确的是（ ）。",
                   "三角形有三条边、三个顶点、三个角",
                   ["三角形有四条边、四个顶点", "三角形只有一条高",
                    "三角形的三条边互相垂直"],
                   "数一数它的边、顶点和角。",
                   "边、顶点和角的个数都要数清楚。",
                   "三角形有三条边、三个顶点、三个角", 3))
    out.append(_nc("一个三角形的三个内角中，最大的那个角至少是（ ）度。", 60,
                   [30, 45, 90],
                   "三个内角平均分的时候每个角最小。",
                   "三角形的内角和平均分成三份。",
                   "180÷3＝60（度）", 3))
    out.append(t_sum_const2(3))
    return out


# ================================================================ B6-2 三角形的高和底
def gen_b6_2():
    out = []
    # ---------------- 基础 ----------------
    out.append(_ch("从三角形的顶点向它的对边画一条垂线，这段垂线段叫做三角形的（ ）。",
                   "高", ["底", "腰", "对边"],
                   "这段线段和一条边互相垂直。",
                   "从顶点出发画垂线，垂线段就是它。",
                   "从顶点向对边画的垂线段叫做三角形的高", 1))
    out.append(_ch("三角形中，和高互相垂直的那条边叫做三角形的（ ）。", "底",
                   ["高", "腰", "对边"],
                   "高是从顶点出发的那条线段。",
                   "和高垂直的那一条线段所在的边。",
                   "和高互相垂直的那条边叫做三角形的底", 1))
    out.append(t_count_high(1))
    out.append(_ch("三角形中，每一条边都可以看作三角形的（ ）。", "底",
                   ["高", "腰", "对边"],
                   "把边换个角色来看一看。",
                   "每条边都可以找到和它对应的高。",
                   "三角形的三条边都可以看作三角形的底", 1))
    # ---------------- 中等 ----------------
    out.append(_ch("三角形中，底边上的高与这条底边（ ）。", "互相垂直",
                   ["互相平行", "长度相等", "互相重合"],
                   "高是用三角尺的直角边画出来的。",
                   "画垂线时两条线段相交成直角。",
                   "底边上的高与这条底边互相垂直", 2))
    a, b, c = _sides_of("不等边")
    out.append(t_tri_peri2(a, b, c, 2))
    out.append(_ch("画三角形指定边上的高时，要把三角尺的直角边与这条边（ ）。", "重合",
                   ["平行", "垂直", "相交"],
                   "三角尺的直角边要压在所画的边上面。",
                   "直角边和这条边贴在一起才能画垂线。",
                   "画三角形指定边上的高时，三角尺的直角边与这条边重合", 2))
    out.append(_ch("直角三角形的两条直角边互相（ ）。", "垂直",
                   ["平行", "相等", "重合"],
                   "两条直角边拼成了一个直角。",
                   "直角三角形的两条直角边成直角。",
                   "直角三角形的两条直角边互相垂直", 2))
    # ---------------- 拔高 ----------------
    out.append(_ch("在一个钝角三角形中，画在三角形外部的高有（ ）条。", "2",
                   ["1", "3", "无数条"],
                   "钝角三角形的两个锐角顶点都在外面。",
                   "想一想哪两条高会跑到三角形外面。",
                   "钝角三角形有 2 条高画在三角形外部", 3))
    out.append(_ch("同一个三角形中，最长的那条边上的高是（ ）。", "最短",
                   ["最长", "一样长", "无法确定"],
                   "边越长，贴在它上面的高反而越短。",
                   "想一想底和高的关系。",
                   "同一个三角形中，最长的边上的高最短", 3))
    a = rng.randint(15, 60)
    out.append(t_right_other(a, 3))
    x, y, z = _sides_of("不等边")
    out.append(t_count_high2(3, x, y, z))
    out.append(_ch("三角形中，与底相对应的高，是从（ ）向底边画的垂线段。", "顶点",
                   ["对边的中点", "底上的任意一点", "边的中点"],
                   "高是画在底边对面那条线段上的。",
                   "垂线段的起点是与底相对的那个顶角。",
                   "与底相对应的高，是从顶点向底边画的垂线段", 3))
    return out


# ================================================================ B6-3 三角形三边关系
def gen_b6_3():
    out = []
    # ---------------- 基础 ----------------
    for _ in range(2):
        a, b, c = _triple(ok=True)
        out.append(t_can_form(a, b, c, 1))
    for _ in range(2):
        a, b, c = _triple(ok=False)
        out.append(t_can_form(a, b, c, 1))
    # ---------------- 中等 ----------------
    a, b = _pair_num(4, 12, 4, 12)
    out.append(t_third_range(a, b, 2))
    a, b = _pair_num(4, 12, 4, 12)
    out.append(t_third_can_be(a, b, 2))
    a, b = _pair_num(5, 15, 5, 15)
    out.append(t_third_max(a, b, 2))
    a, b = _pair_num(6, 16, 6, 16)
    out.append(t_third_min(a, b, 2))
    # ---------------- 拔高 ----------------
    a, b, c = _triple(equal=True)
    out.append(t_can_form(a, b, c, 3))
    p = rng.choice([13, 15, 17, 21, 25, 29, 31])
    out.append(t_iron(p, 3))
    p, a = _peri_can_pair()
    out.append(t_peri_can(p, a, 3))
    a, b = _pair_num(3, 10, 3, 14)
    out.append(t_third_count(a, b, 3))
    a, b = _pair_num(7, 18, 7, 18)
    out.append(t_third_max(a, b, 3))
    return out


# ================================================================ B6-4 判断能否围成三角形
def gen_b6_4():
    out = []
    # ---------------- 基础 ----------------
    for _ in range(2):
        a, b, c = _triple(ok=True)
        out.append(t_can_form(a, b, c, 1))
    for _ in range(2):
        a, b, c = _triple(ok=False)
        out.append(t_can_form(a, b, c, 1))
    # ---------------- 中等 ----------------
    a, b = _pair_num(4, 12, 4, 12)
    out.append(t_third_can_be(a, b, 2))
    a, b = _pair_num(4, 12, 4, 12)
    out.append(t_third_can_be(a, b, 2))
    a, b = _pair_num(5, 15, 5, 15)
    out.append(t_third_range(a, b, 2))
    p, a = _peri_can_pair()
    out.append(t_peri_can(p, a, 2))
    # ---------------- 拔高 ----------------
    a, b, c = _triple(equal=True)
    out.append(t_can_form(a, b, c, 3))
    p = rng.choice([14, 16, 18, 22, 26, 30])
    out.append(t_iron(p, 3))
    a, b = _pair_num(2, 9, 3, 15)
    out.append(t_third_count(a, b, 3))
    a, b = _pair_num(8, 19, 8, 19)
    out.append(t_third_min(a, b, 3))
    a, b, c = _triple(ok=True)
    out.append(t_can_form(a, b, c, 3))
    return out


# ================================================================ B6-5 三角形的内角和
def gen_b6_5():
    out = []
    # ---------------- 基础 ----------------
    out.append(t_sum_const(1))
    a1, a2 = _acute_pair()
    out.append(t_tri_third(a1, a2, 1))
    a1, a2 = _acute_pair()
    out.append(t_tri_third(a1, a2, 1))
    a1, a2 = _acute_pair()
    out.append(t_tri_third_ch(a1, a2, 1))
    # ---------------- 中等 ----------------
    out.append(t_right_other(_num(15, 45), 2))
    a1, a2 = _acute_pair()
    out.append(t_tri_third2(a1, a2, 2))
    a1, a2 = _acute_pair()
    out.append(t_tri_third_ch(a1, a2, 2))
    x, y, z = _angles_of("钝角")
    out.append(t_max_angle_of_tri(x, y, z, 2))
    # ---------------- 拔高 ----------------
    c, d = _max_angle_pair()
    out.append(t_max_angle(c, d, 3))
    c, d = _max_angle_pair()
    out.append(t_max_angle2(c, d, 3))
    c, a = _mid_angle_pair()
    out.append(t_mid_angle(c, a, 3))
    out.append(t_right_small(rng.randint(15, 60), 3))
    out.append(_nc("一个三角形的三个内角中，最多可以有（ ）个直角。", 1,
                   [2, 3, 0],
                   "三个内角合起来是一个平角。",
                   "两个直角合起来已经超过一个平角了。",
                   "两个直角相加超过 180 度，所以最多只能有 1 个直角", 3))
    return out


# ================================================================ B6-6 画三角形的高
def gen_b6_6():
    out = []
    # ---------------- 基础 ----------------
    out.append(_ch("三角形中，底边上的高与底边（ ）。", "互相垂直",
                   ["互相平行", "长度相等", "互相重合"],
                   "高是用三角尺的直角边画出来的。",
                   "画出来的这条线段和底边成直角。",
                   "底边上的高与这条底边互相垂直", 1))
    out.append(_ch("画三角形一条边上的高时，要把三角尺的直角边与这条边（ ）。", "重合",
                   ["平行", "垂直", "相交"],
                   "三角尺的直角边要压在所画的边上面。",
                   "直角边贴在这条边上面才好画垂线。",
                   "画指定边上的高时，三角尺的直角边与这条边重合", 1))
    out.append(t_count_high3(1))
    out.append(_ch("在三角形中，与底相对应的高，是从（ ）向底边画垂线段。", "顶点",
                   ["对边的中点", "底上的任意一点", "边的中点"],
                   "高的起点与底相对。",
                   "与底相对的那个顶角是高的起点。",
                   "与底相对应的高，是从顶点向底边画的垂线段", 1))
    # ---------------- 中等 ----------------
    out.append(_ch("一个钝角三角形中，画在三角形外部的高有（ ）条。", "2",
                   ["1", "3", "无数条"],
                   "钝角三角形的两个锐角顶点都在三角形外面。",
                   "想一想哪两条高会跑到三角形外面。",
                   "钝角三角形有 2 条高画在三角形外部", 2))
    out.append(_ch("画三角形的高时，三角尺的（ ）边与所画的边重合。", "直角",
                   ["斜", "长", "短"],
                   "只有三角尺上带九十度的那条边能画垂线。",
                   "要画垂线必须用三角尺上带九十度的那条边。",
                   "画三角形的高时，三角尺的直角边与所画的边重合", 2))
    out.append(t_right_other(_num(46, 70), 2))
    out.append(_ch("在一个三角形中，三条边与三条高是（ ）的。", "一一对应",
                   ["互相平行", "互相垂直", "长度相等"],
                   "每条边都能找到与它对应的那条高。",
                   "一条边对一条高，边和高是一一搭配的。",
                   "三角形的三条边与三条高是一一对应的", 2))
    # ---------------- 拔高 ----------------
    out.append(_ch("下面图形中，高一定画在图形外部的是（ ）。", "钝角三角形",
                   ["锐角三角形", "直角三角形", "等腰三角形"],
                   "有些三角形的高会跑到图形外面。",
                   "有一个角很大的三角形，两个高会落在外面。",
                   "钝角三角形的高有一部分画在三角形外部", 3))
    x, y, z = _sides_of("不等边")
    out.append(t_count_high2(3, x, y, z))
    out.append(_ch("在一个三角形中，高的条数与边的条数（ ）。", "相等",
                   ["不相等", "无法确定"],
                   "每条边都能当底。",
                   "有几条边就有几条高。",
                   "三角形有 3 条边，也有 3 条高，条数相等", 3))
    out.append(t_right_tri_small_ch(rng.randint(20, 60), 3))
    out.append(_ch("在直角三角形中，画出的两条高正好是两条（ ）。", "直角边",
                   ["斜边", "对边", "邻边"],
                   "高就是从顶点作出的垂线段。",
                   "直角三角形的两个直角顶点就在那两条边上。",
                   "直角三角形的两条高正好是它的两条直角边", 3))
    return out


# ================================================================ B6-7 三角形按角分类
def gen_b6_7():
    out = []
    # ---------------- 基础 ----------------
    for kind in ("锐角", "直角", "钝角", "锐角"):
        x, y, z = _angles_of(kind)
        out.append(t_angle_type(x, y, z, 1))
    # ---------------- 中等 ----------------
    out.append(_ch("比直角小的角叫做（ ）。", "锐角",
                   ["钝角", "平角", "周角"],
                   "拿直角和这个角比一比。",
                   "比直角小的角就是这一类。",
                   "比直角小的角叫做锐角", 2))
    out.append(_ch("比直角大的角叫做（ ）。", "钝角",
                   ["锐角", "平角", "周角"],
                   "拿直角和这个角比一比。",
                   "比直角大的角就是这一类。",
                   "比直角大的角叫做钝角", 2))
    a1, a2 = _acute_pair()
    out.append(t_two_angles_type(a1, a2, 2))
    a1, a2 = _acute_pair()
    out.append(t_tri_third(a1, a2, 2))
    # ---------------- 拔高 ----------------
    out.append(t_one_angle(90, 3))
    out.append(t_one_angle(_num(95, 130), 3))
    out.append(t_one_angle(_num(25, 85), 3))
    a, b, d = _third_bigger_triple()
    out.append(t_third_bigger(a, b, d, 3))
    c, d = _max_angle_pair()
    out.append(t_max_angle(c, d, 3))
    return out


# === END OF PART 3 ===

def t_asm_rect(a, b, lv):
    """两个直角三角形拼成的长方形面积"""
    return mk("input",
              f"两个完全一样的直角三角形拼成的长方形，长是 {a} 厘米、宽是 {b} 厘米，"
              f"这个长方形的面积是（ ）平方厘米。",
              a * b,
              "长方形的面积用长乘宽来算。",
              "长乘宽就是长方形的面积。",
              f"{a}×{b}＝{a * b}（平方厘米）", lv=lv)


# ---------------------------------------------------------------- 四下范围内的模板（不用面积公式）
def t_par_peri_three(a, b, c, lv):
    """平行四边形：已知三条边求周长（对边分别相等）"""
    return mk("input",
              f"平行四边形的三条边长分别是 {a} 厘米、{b} 厘米、{c} 厘米，"
              f"它的周长是（ ）厘米。",
              2 * (a + b),
              "平行四边形的对边分别相等。",
              "先求出一条长加一条宽，再乘二。",
              f"对边分别相等，周长＝（{a}＋{b}）×2＝{2 * (a + b)}（厘米）", lv=lv)


def t_par_peri_three2(a, b, c, lv):
    """平行四边形：已知三条边（给出相对的两条）求周长"""
    return mk("input",
              f"平行四边形的三条边长分别是 {a} 厘米、{b} 厘米、{c} 厘米"
              f"（{a} 厘米与 {c} 厘米是相对的两条边），它的周长是（ ）厘米。",
              2 * (a + b),
              "相对的两条边一样长。",
              "周长是两条不同邻边的长度和乘二。",
              f"周长＝（{a}＋{b}）×2＝{2 * (a + b)}（厘米）", lv=lv)


def t_par_peri_more(a, b, c, lv):
    """平行四边形：周长比三条边的长度和多多少"""
    return mk("input",
              f"平行四边形的三条边长分别是 {a} 厘米、{b} 厘米、{c} 厘米，"
              f"其中 {a} 厘米与 {b} 厘米的两条边相邻，周长比这三条边的长度和多（ ）厘米。",
              a + b - c,
              "周长是四条边的长度之和。",
              "先算周长，再减去这三条边的长度和。",
              f"周长＝（{a}＋{b}）×2＝{2 * (a + b)}（厘米），"
              f"三条边共 {a}＋{b}＋{c}＝{a + b + c}（厘米），"
              f"{2 * (a + b)}－{a + b + c}＝{a + b - c}（厘米）", lv=lv)


def t_par_sum_peri(s, lv):
    """平行四边形：相邻两条边的长度和求周长"""
    return mk("input",
              f"平行四边形相邻两条边的长度和是 {s} 厘米，它的周长是（ ）厘米。",
              2 * s,
              "平行四边形的对边分别相等。",
              "周长是两条邻边长度和的两倍。",
              f"周长＝{s}×2＝{2 * s}（厘米）", lv=lv)


def t_par_peri_from_p_ch(a, p, lv):
    """平行四边形：由周长与一条边求相邻的另一边（选择）"""
    ans = p // 2 - a
    return _nc(f"平行四边形的周长是 {p} 厘米，其中一条边长 {a} 厘米，"
               f"与它相邻的另一边长是（ ）厘米。",
               ans,
               [p // 2 + a, a, p - a],
               "周长的一半等于一条长加一条宽。",
               "先算周长的一半，再减去已知的那条边。",
               f"周长的一半＝{p}÷2＝{p // 2}（厘米），"
               f"另一边＝{p // 2}－{a}＝{ans}（厘米）", lv)


def t_par_opposite_side(a, b, lv):
    """平行四边形：与某条边相对的那条边有多长"""
    return mk("input",
              f"平行四边形相邻的两条边分别长 {a} 厘米和 {b} 厘米，"
              f"与 {a} 厘米那条边相对的那条边长（ ）厘米。",
              a,
              "平行四边形的对边分别相等。",
              "先找哪一条边与它相对。",
              f"与 {a} 厘米那条边相对的那条边也长 {a} 厘米", lv=lv)


def t_par_grid_side(a, b, lv):
    """方格纸上量平行四边形的边"""
    return mk("input",
              f"在方格纸上画出一个平行四边形，量得它的底是 {a} 厘米，"
              f"与底相邻的另一边长是 {b} 厘米，与这条边相对的那条边长是（ ）厘米。",
              b,
              "平行四边形的对边分别相等。",
              "与它相对的那条边和它一样长。",
              f"与底相邻的另一边长 {b} 厘米，与它相对的那条边也长 {b} 厘米", lv=lv)


def t_par_high_def(lv):
    """平行四边形的高的定义（选择）"""
    return _ch("在平行四边形中，从一条边上的一点向对边引垂线，"
               "这点到垂足之间的线段叫做平行四边形的（ ）。",
               "高", ["底", "对角线", "腰"],
               "从一条边上的一点向对边引垂线，垂线段就是它。",
               "它和那条边互相垂直。",
               "这条垂线段叫做平行四边形的高", lv)


def t_par_high_other(h, lv):
    """与这条边平行的另一条边上量得的高"""
    return mk("input",
              f"平行四边形一条边上的高是 {h} 厘米，在与这条边平行的另一条边上量一量，"
              f"量得的高是（ ）厘米。",
              h,
              "两条平行的边之间，距离处处相等。",
              "量的时候要量同一组底边之间的垂线段。",
              f"两条平行边之间的距离相等，量得的高都是 {h} 厘米", lv=lv)


def t_par_two_highs(h, lv):
    """换一组底边后，高还能不能比较（选择）"""
    return _ch(f"平行四边形有两组对边，量得其中一组对边上的高是 {h} 厘米，"
               f"另一组对边上的高与这组高（ ）。",
               "无法确定",
               ["相等", "不相等", "无法确定"],
               "同一组底边之间量的是同一个距离。",
               "换了一组底边，底的长度变了，量出来的距离也可能变。",
               "只有同一组底边上的高才一定相等，换一组底边就不能确定了", lv)


def t_trap_peri(a, b, c, lv):
    """梯形周长"""
    return mk("input",
              f"一个梯形的上底是 {a} 厘米，下底是 {b} 厘米，两条腰长都是 {c} 厘米，"
              f"周长是（ ）厘米。",
              a + b + 2 * c,
              "梯形的周长是四条边的长度之和。",
              "把上底、下底和两条腰都加起来。",
              f"周长＝{a}＋{b}＋{c}×2＝{a + b + 2 * c}（厘米）", lv=lv)


def t_trap_peri2(a, b, c, lv):
    """梯形周长（另一种说法）"""
    return mk("input",
              f"梯形的两条腰长都是 {c} 厘米，上底是 {a} 厘米、下底是 {b} 厘米，"
              f"这个梯形的周长是（ ）厘米。",
              a + b + 2 * c,
              "梯形的周长是四条边的长度之和。",
              "上底、下底和两条腰都要算进去。",
              f"周长＝{a}＋{b}＋{c}＋{c}＝{a + b + 2 * c}（厘米）", lv=lv)


def t_trap_leg_from_p(a, b, p, lv):
    """由梯形周长与上下底求腰长"""
    return mk("input",
              f"一个梯形的上底是 {a} 厘米，下底是 {b} 厘米，周长是 {p} 厘米，"
              f"两条腰的长度都是（ ）厘米。",
              (p - a - b) // 2,
              "梯形两条腰的长度相等。",
              "先用周长减去上底和下底，再平均分成两份。",
              f"两腰共 {p}－{a}－{b}＝{p - a - b}（厘米），"
              f"每条腰＝{p - a - b}÷2＝{(p - a - b) // 2}（厘米）", lv=lv)


def t_trap_leg_sum_from_p(a, b, p, lv):
    """由梯形周长与上下底求两腰的长度和"""
    return mk("input",
              f"一个梯形的周长是 {p} 厘米，上底是 {a} 厘米，下底是 {b} 厘米，"
              f"两条腰的长度和是（ ）厘米。",
              p - a - b,
              "周长是四条边的长度之和。",
              "用周长减去上底和下底。",
              f"两腰的长度和＝{p}－{a}－{b}＝{p - a - b}（厘米）", lv=lv)


def t_trap_leg_sum_from_p2(p, s, lv):
    """由梯形周长与上下底的长度和求两腰的长度和"""
    return mk("input",
              f"梯形的周长是 {p} 厘米，上底与下底的长度和是 {s} 厘米，"
              f"两条腰的长度和是（ ）厘米。",
              p - s,
              "周长是四条边的长度之和。",
              "用周长减去上底与下底的长度和。",
              f"两腰的长度和＝{p}－{s}＝{p - s}（厘米）", lv=lv)


def t_trap_extend_shape(a, b, c, lv):
    """梯形上底延长后得到的图形（选择）"""
    return _ch(f"一个梯形的上底是 {a} 厘米，下底是 {b} 厘米，两条腰长都是 {c} 厘米。"
               f"把上底延长到和下底一样长，得到的图形是（ ）。",
               "三角形",
               ["三角形", "平行四边形", "梯形", "五边形"],
               "上底延长以后，原来的两条腰会相交。",
               "两条腰延长后交于一个点。",
               "上底延长到和下底一样长，两条腰相交成一个顶点，得到的是三角形", lv)


def t_trap_vs_par_peri(a, b, c, lv):
    """梯形周长比平行四边形周长多多少"""
    return mk("input",
              f"一个梯形的上底是 {a} 厘米，下底是 {b} 厘米，两条腰长都是 {c} 厘米，"
              f"它的周长比相邻两边分别为 {a} 厘米和 {c} 厘米的平行四边形的周长多（ ）厘米。",
              b - a,
              "分别算出两个图形的周长再比较。",
              "平行四边形的周长是两条邻边长度和的两倍。",
              f"梯形周长＝{a}＋{b}＋{c}×2＝{a + b + 2 * c}（厘米），"
              f"平行四边形周长＝（{a}＋{c}）×2＝{2 * (a + c)}（厘米），"
              f"{a + b + 2 * c}－{2 * (a + c)}＝{b - a}（厘米）", lv=lv)


def t_trap_peri_more(a, b, c, lv):
    """梯形周长比上下底之和多多少"""
    return mk("input",
              f"一个梯形的上底是 {a} 厘米，下底是 {b} 厘米，两条腰长都是 {c} 厘米，"
              f"它的周长比上底与下底的长度和大（ ）厘米。",
              2 * c,
              "周长是四条边的长度之和。",
              "比上底与下底之和多出来的，是两条腰。",
              f"周长＝{a}＋{b}＋{c}×2＝{a + b + 2 * c}（厘米），"
              f"比上底与下底之和 {a}＋{b}＝{a + b}（厘米）多 "
              f"{a + b + 2 * c}－{a + b}＝{2 * c}（厘米）", lv=lv)


def t_asm_rect_peri(a, b, lv):
    """两个直角三角形拼成长方形的周长之和"""
    return mk("input",
              f"两个完全一样的直角三角形拼成一个长方形，长方形的长是 {a} 厘米、"
              f"宽是 {b} 厘米，这两个直角三角形的周长之和是（ ）厘米。",
              2 * (a + b),
              "每个直角三角形的三条边加起来就是它的周长。",
              "两个三角形的周长之和就是把两个周长加起来。",
              f"每个直角三角形的周长＝{a}＋{b}＝{a + b}（厘米），"
              f"两个三角形的周长和＝{a + b}×2＝{2 * (a + b)}（厘米）", lv=lv)


def t_asm_peri_less(a, b, c, lv):
    """拼成平行四边形后周长少多少"""
    return mk("input",
              f"把两个完全一样的三角形沿着 {c} 厘米的边拼在一起，"
              f"拼成的平行四边形相邻的两条边长分别是 {a} 厘米和 {b} 厘米，"
              f"这个平行四边形的周长比两个三角形的周长之和少（ ）厘米。",
              2 * c,
              "拼起来以后，有两条边藏到里面去了。",
              "少的就是藏在里面的那两条边。",
              f"平行四边形周长＝（{a}＋{b}）×2＝{2 * (a + b)}（厘米），"
              f"两个三角形的周长和＝（{a}＋{b}＋{c}）×2＝{2 * (a + b + c)}（厘米），"
              f"{2 * (a + b + c)}－{2 * (a + b)}＝{2 * c}（厘米）", lv=lv)


def t_asm_peri_from_tri(p, c, lv):
    """由三角形的周长和最长边求拼成平行四边形的周长"""
    return mk("input",
              f"把两个完全一样的三角形拼成一个平行四边形，每个三角形的周长是 {p} 厘米，"
              f"三角形中最长的那条边长 {c} 厘米，拼成的平行四边形的周长是（ ）厘米。",
              2 * (p - c),
              "拼成的平行四边形的两条邻边，就是三角形中除最长边以外的两条边。",
              "先求出三角形另外两条边的长度和。",
              f"另外两条边的长度和＝{p}－{c}＝{p - c}（厘米），"
              f"平行四边形周长＝{p - c}×2＝{2 * (p - c)}（厘米）", lv=lv)


def t_which_peri2(lv):
    """周长一定是邻边和两倍的图形（选择）"""
    return _ch("三角形、平行四边形和梯形这三个图形中，"
               "周长一定等于两条邻边长度和的 2 倍的是（ ）。",
               "平行四边形",
               ["三角形", "平行四边形", "梯形", "五边形"],
               "题目说的是这三个图形里选一个。",
               "看看哪个图形的对边分别相等。",
               "平行四边形的对边分别相等，周长是两条邻边长度和的两倍", lv)



# ================================================================ B6-8 等腰三角形
def gen_b6_8():
    out = []
    # ---------------- 基础 ----------------
    out.append(_ch("等腰三角形的两条相等的边叫做（ ）。", "腰",
                   ["底", "高", "对边"],
                   "这两条边夹着顶角。",
                   "不是底的那两条相等的边。",
                   "等腰三角形相等的这两条边叫做腰", 1))
    out.append(_ch("等腰三角形的两个底角（ ）。", "相等",
                   ["不相等", "有时相等有时不相等", "无法确定"],
                   "等腰三角形是轴对称图形。",
                   "沿着顶角的平分线对折，两边正好重合。",
                   "等腰三角形的两个底角相等", 1))
    out.append(_ch("等腰三角形的形状由（ ）决定。", "顶角的大小",
                   ["腰的长短", "底角的大小", "周长"],
                   "想想顶角变大以后图形会怎样变化。",
                   "顶角一变，整个图形就跟着变。",
                   "等腰三角形的形状由顶角的大小决定", 1))
    leg = rng.randint(5, 14)
    base = rng.randint(2, leg - 1)
    out.append(t_isos_peri(leg, base, 1))
    # ---------------- 中等 ----------------
    out.append(t_isos_top2base(rng.choice([40, 50, 60, 70, 80, 90, 100]), 2))
    out.append(t_isos_base2top(rng.randint(20, 70), 2))
    out.append(t_isos_base_sum(rng.choice([30, 40, 50, 60, 70, 80]), 2))
    out.append(_ch("等腰三角形的另外一条边叫做（ ）。", "底",
                   ["腰", "高", "对边"],
                   "它和两条相等的边不一样长。",
                   "和两条腰相对的那一条边。",
                   "等腰三角形不相等的这一条边叫做底", 2))
    # ---------------- 拔高 ----------------
    d = rng.choice([30, 60, 90, 120])
    out.append(t_isos_diff(d, 3))
    out.append(t_isos_top2base_ch(rng.choice([40, 60, 80, 100, 120]), 3))
    out.append(t_isos_base_sum2(rng.choice([30, 50, 70, 90]), 3))
    out.append(_ch("等腰三角形和等边三角形的关系是（ ）。",
                   "等边三角形是特殊的等腰三角形",
                   ["等腰三角形是特殊的等边三角形", "两种图形完全一样", "两种图形没有关系"],
                   "想一想等边三角形有几条边相等。",
                   "等边三角形的三条边都相等。",
                   "等边三角形是特殊的等腰三角形", 3))
    leg = rng.randint(6, 15)
    base = rng.randint(2, leg - 1)
    out.append(t_isos_peri2(leg, base, 3))
    return out


# ================================================================ B6-9 等边三角形
def gen_b6_9():
    out = []
    # ---------------- 基础 ----------------
    out.append(t_equi_angle(1))
    out.append(t_equi_peri(rng.randint(3, 15), 1))
    out.append(_ch("等边三角形一定是（ ）三角形。", "等腰",
                   ["等边", "直角", "不等腰"],
                   "等边三角形有几条边相等。",
                   "三条边都相等的图形，两条边也相等。",
                   "等边三角形一定是等腰三角形", 1))
    out.append(_ch("等边三角形的三条边（ ）。", "相等",
                   ["不相等", "其中两条相等", "无法确定"],
                   "它的三条边都一样长。",
                   "等边就是三边都一样的意思。",
                   "等边三角形的三条边相等", 1))
    # ---------------- 中等 ----------------
    out.append(t_equi_side(rng.choice([12, 15, 18, 21, 24, 27]), 2))
    out.append(t_equi_peri2(rng.randint(4, 16), 2))
    out.append(_ch("等边三角形的三个内角（ ）。", "都相等",
                   ["有两个相等", "都不相等", "无法确定"],
                   "等边三角形是对称图形。",
                   "三个角都是同样的度数。",
                   "等边三角形的三个内角都相等", 2))
    out.append(_nc("等边三角形的三个内角的度数都是（ ）度。", 60,
                   [45, 90, 120],
                   "三个角一样大。",
                   "三个一样的角合起来是平角。",
                   "180÷3＝60（度）", 2))
    # ---------------- 拔高 ----------------
    x, y, z = _sides_of("等边")
    out.append(t_side_type(x, y, z, 3))
    out.append(t_equi_side2(rng.choice([12, 15, 18, 21, 24]), 3))
    out.append(_nc("把一个等边三角形分成两个完全一样的直角三角形，"
                   "每个直角三角形的两个锐角都是（ ）度。", 45,
                   [30, 60, 90],
                   "等边三角形的顶角被分成了两个直角。",
                   "两个锐角合起来等于分出来的那半个顶角。",
                   "等边三角形的每个内角是 60 度，分成两个直角三角形后每个锐角是 45 度", 3))
    a = rng.randint(3, 12)
    out.append(t_tri_peri(a, a, a, 3))
    out.append(_ch("等边三角形、锐角三角形、直角三角形、钝角三角形中，"
                   "等边三角形一定是（ ）。", "锐角三角形",
                   ["直角三角形", "钝角三角形", "不能确定"],
                   "等边三角形的每个角都是同样的度数。",
                   "每个角都比直角小。",
                   "等边三角形的每个内角是 60 度，所以一定是锐角三角形", 3))
    return out


# ================================================================ B6-10 三角形的分类练习
def gen_b6_10():
    out = []
    # ---------------- 基础 ----------------
    x, y, z = _angles_of("锐角")
    out.append(t_angle_type(x, y, z, 1))
    x, y, z = _angles_of("钝角")
    out.append(t_angle_type(x, y, z, 1))
    x, y, z = _sides_of("等腰")
    out.append(t_side_type(x, y, z, 1))
    x, y, z = _sides_of("不等边")
    out.append(t_side_type(x, y, z, 1))
    # ---------------- 中等 ----------------
    out.append(t_one_angle2(90, 2))
    out.append(t_one_angle2(_num(96, 126), 2))
    a1, a2 = _acute_pair()
    out.append(t_two_angles_type(a1, a2, 2))
    x, y, z = _sides_of("等边")
    out.append(t_side_type(x, y, z, 2))
    # ---------------- 拔高 ----------------
    out.append(t_one_angle2(_num(20, 78), 3))
    a, b, d = _third_bigger_triple()
    out.append(t_third_bigger(a, b, d, 3))
    c, d = _max_angle_pair()
    out.append(t_max_angle(c, d, 3))
    a = rng.randint(4, 12)
    b = rng.randint(4, 12)
    while b == a:
        b = rng.randint(4, 12)
    out.append(t_two_sides_type(a, b, 3))
    x, y, z = _angles_of("直角")
    out.append(t_max_angle_of_tri(x, y, z, 3))
    return out


# ================================================================ B6-11 平行四边形的特征
def gen_b6_11():
    out = []
    # ---------------- 基础 ----------------
    out.append(_ch("平行四边形的两组对边分别（ ）。", "平行且相等",
                   ["平行但不相等", "相等但不平行", "既不相等也不平行"],
                   "看一组对边是不是既平行又一样长。",
                   "两组对边都是这样。",
                   "平行四边形的两组对边分别平行且相等", 1))
    out.append(_ch("一个四边形有两组对边分别平行，它是（ ）。", "平行四边形",
                   ["梯形", "三角形", "长方形"],
                   "这种四边形有专门的名称。",
                   "两组对边分别平行且相等。",
                   "两组对边分别平行的四边形是平行四边形", 1))
    out.append(t_par_peri(rng.randint(4, 18), rng.randint(3, 15), 1))
    out.append(_nc("平行四边形有（ ）条边。", 4, [3, 5, 6],
                   "数一数它有几条边。",
                   "它是四边形。",
                   "平行四边形有 4 条边", 1))
    # ---------------- 中等 ----------------
    out.append(t_par_peri2(rng.randint(5, 19), rng.randint(4, 16), 2))
    out.append(t_par_peri3(rng.randint(6, 20), rng.randint(5, 17), 2))
    out.append(_nc("平行四边形有（ ）条高。", "无数条", ["1", "2", "3"],
                   "底边可以随便选一条边。",
                   "每一条边上都可以画出高。",
                   "平行四边形有无数条高", 2))
    out.append(_ch("两组对边分别平行且相等的四边形叫做（ ）。", "平行四边形",
                   ["梯形", "三角形", "长方形"],
                   "这种图形有专门的名称。",
                   "两组对边分别平行且相等。",
                   "两组对边分别平行且相等的四边形叫平行四边形", 2))
    # ---------------- 拔高 ----------------
    out.append(_ch("下面关于平行四边形的说法，正确的是（ ）。", "平行四边形有两组对边平行",
                   ["平行四边形只有一组对边平行", "平行四边形的四条边都相等",
                    "平行四边形是特殊的梯形"],
                   "看它有几组对边是平行的。",
                   "一组还是两组平行要想清楚。",
                   "平行四边形有两组对边平行", 3))
    p = rng.choice([40, 44, 48, 52, 56, 60])
    a = rng.randint(6, p // 2 - 3)
    out.append(t_peri_from_p(a, p, 3))
    out.append(_ch("把一个平行四边形沿一条对角线剪开，得到两个完全一样的（ ）。",
                   "三角形", ["梯形", "长方形", "五边形"],
                   "剪开以后两块合起来还是原来的图形。",
                   "对角线把它分成了两块。",
                   "平行四边形沿对角线剪开得到两个完全一样的三角形", 3))
    out.append(t_par_sum_two(rng.randint(5, 18), rng.randint(4, 16), 3))
    out.append(_nc("平行四边形的四条边中，有（ ）组互相平行。", "两",
                   ["一", "三", "四"],
                   "数一数有几组对边是平行的。",
                   "对边分别是平行的。",
                   "平行四边形有两组对边互相平行", 3))
    return out


# ================================================================ B6-12 平行四边形的高
def gen_b6_12():
    out = []
    # ---------------- 基础 ----------------
    out.append(t_par_high_def(1))
    out.append(_ch("平行四边形的高与这条底边（ ）。", "互相垂直",
                   ["互相平行", "长度相等", "互相重合"],
                   "高是用三角尺的直角边画出来的。",
                   "画出来以后与底边成直角。",
                   "平行四边形的高与这条底边互相垂直", 1))
    out.append(t_par_high_other(rng.randint(4, 18), 1))
    out.append(_ch("画平行四边形的高时，三角尺的直角边要与（ ）重合。", "底边",
                   ["高", "另一条边", "对角线"],
                   "直角边要压在所选的底上面。",
                   "贴着要当作底的那一条边。",
                   "画平行四边形的高时，三角尺的直角边要与底边重合", 1))
    # ---------------- 中等 ----------------
    out.append(t_par_two_highs(rng.randint(4, 18), 2))
    out.append(t_par_high_eq(rng.randint(4, 18), 2))
    a, b = _pair_num(5, 16, 4, 14)
    out.append(t_par_peri_three(a, b, a, 2))
    a, b = _pair_num(4, 16, 4, 15)
    out.append(t_par_opposite_side(a, b, 2))
    # ---------------- 拔高 ----------------
    a, b = _pair_num(5, 18, 4, 16)
    out.append(t_par_peri_more(a, b, a, 3))
    a = rng.randint(6, 20)
    p = 2 * (a + rng.randint(3, 12))
    out.append(t_par_peri_from_p_ch(a, p, 3))
    a, b = _pair_num(4, 15, 4, 14)
    out.append(t_par_grid_side(a, b, 3))
    out.append(_ch("在平行四边形中，底和高必须（ ）。", "一一对应",
                   ["互相平行", "长度相等", "互相重合"],
                   "高的起点在底边上。",
                   "哪条高是对着这条底的，要先找清楚。",
                   "平行四边形中，底和高必须一一对应", 3))
    out.append(t_par_high_eq2(rng.randint(5, 19), 3))
    return out


# ================================================================ B6-13 梯形的特征
def gen_b6_13():
    out = []
    # ---------------- 基础 ----------------
    out.append(_ch("只有一组对边平行的四边形叫做（ ）。", "梯形",
                   ["平行四边形", "三角形", "长方形"],
                   "数一数有几组对边是平行的。",
                   "一组平行，另一组不平行。",
                   "只有一组对边平行的四边形是梯形", 1))
    out.append(_ch("平行四边形是梯形吗？（ ）", "不是",
                   ["是", "不能确定"],
                   "想一想平行四边形有几组对边平行。",
                   "它有两组对边平行。",
                   "平行四边形有两组对边平行，不是梯形", 1))
    out.append(_ch("等腰梯形是梯形吗？（ ）", "是",
                   ["不是", "不能确定"],
                   "看它有几组对边平行。",
                   "它只有一组对边平行。",
                   "等腰梯形只有一组对边平行，所以是梯形", 1))
    out.append(_nc("梯形有（ ）条边。", 4, [3, 5, 6],
                   "数一数它有几条边。",
                   "它是四边形。",
                   "梯形有 4 条边", 1))
    # ---------------- 中等 ----------------
    out.append(_ch("一个四边形中，一组对边平行，另一组对边不平行，它是（ ）。", "梯形",
                   ["平行四边形", "三角形", "长方形"],
                   "只有一组对边平行的四边形有专门的名字。",
                   "另一组对边并不平行。",
                   "只有一组对边平行的四边形是梯形", 2))
    out.append(_ch("既是平行四边形又是梯形的图形（ ）。", "没有这样的图形",
                   ["长方形", "正方形", "等腰梯形"],
                   "梯形和平行四边形的平行情况不一样。",
                   "一组对边平行的四边形不可能有两组平行。",
                   "平行四边形有两组对边平行，梯形只有一组，没有既是又是的图形", 2))
    out.append(_ch("平行四边形有两组对边平行，梯形（ ）。", "只有一组对边平行",
                   ["有两组对边平行", "没有平行的边", "只有一条边平行"],
                   "比较两者的平行情况。",
                   "梯形少一组平行的对边。",
                   "梯形只有一组对边平行", 2))
    out.append(_ch("下面关于梯形的说法，正确的是（ ）。", "只有一组对边平行的四边形是梯形",
                   ["平行四边形是梯形", "梯形有两组对边平行", "等腰梯形的两腰互相平行"],
                   "按定义想一想。",
                   "梯形的定义里说了几组对边平行。",
                   "只有一组对边平行的四边形是梯形", 2))
    # ---------------- 拔高 ----------------
    out.append(_ch("等腰梯形的两腰（ ）。", "相等",
                   ["不相等", "互相平行", "长度不等"],
                   "等腰的意思是两边一样。",
                   "它的两条腰一样长。",
                   "等腰梯形的两腰相等", 3))
    out.append(_ch("梯形的上底和下底（ ）。", "互相平行",
                   ["互相垂直", "长度相等", "互相重合"],
                   "上底和下底就是那组平行的对边。",
                   "它们是那组平行的对边。",
                   "梯形的上底和下底互相平行", 3))
    a, b, c = _trap_sides(3, 12, 2, 10)
    out.append(t_trap_peri(a, b, c, 3))
    out.append(_nc("直角梯形中，至少有（ ）个直角。", 2, [1, 3, 4],
                   "直角梯形有一边是直的。",
                   "梯形的两个上底角中有一个是直角。",
                   "直角梯形有两个直角", 3))
    out.append(_ch("在梯形中，两个底角（ ）。", "不一定相等",
                   ["一定相等", "一定不相等", "无法确定"],
                   "梯形的两腰可以一样长，也可以不一样长。",
                   "只有特殊的梯形两个底角才相等。",
                   "梯形的两个底角不一定相等", 3))
    return out


# ================================================================ B6-14 图形的拼组
def gen_b6_14():
    out = []
    # ---------------- 基础 ----------------
    out.append(_ch("两个完全一样的锐角三角形可以拼成一个（ ）。", "平行四边形",
                   ["长方形", "梯形", "三角形"],
                   "把两个一样的三角形沿一条边拼起来。",
                   "两个锐角拼不成直角。",
                   "两个完全一样的锐角三角形可以拼成一个平行四边形", 1))
    out.append(t_asm_peri(rng.randint(4, 14), rng.randint(3, 12), 1))
    out.append(_ch("两个完全一样的三角形拼成的平行四边形，它的对边（ ）。",
                   "互相平行且相等",
                   ["互相垂直", "长度不相等", "互相平行但不相等"],
                   "拼成的图形是四边形。",
                   "它的两组对边分别平行且相等。",
                   "拼成的平行四边形对边互相平行且相等", 1))
    out.append(t_asm_peri(rng.randint(20, 32), rng.randint(14, 26), 1))
    # ---------------- 中等 ----------------
    out.append(t_asm_rect_peri(rng.randint(4, 15), rng.randint(3, 13), 2))
    out.append(_ch("用四个完全一样的等腰直角三角形可以拼成一个（ ）。", "正方形",
                   ["长方形", "平行四边形", "梯形"],
                   "两条直角边一样长。",
                   "两个一样的三角形拼一拼。",
                   "四个完全一样的等腰直角三角形可以拼成一个正方形", 2))
    a = rng.randint(4, 14)
    b = rng.randint(4, 14)
    c = rng.randint(abs(a - b) + 1, a + b - 1)
    out.append(t_asm_peri_less(a, b, c, 2))
    out.append(_ch("两个完全一样的三角形拼成一个平行四边形，"
                   "这个平行四边形的周长（ ）两个三角形的周长之和。", "小于",
                   ["等于", "大于", "无法确定"],
                   "拼起来以后中间的边藏到里面去了。",
                   "两个三角形的周长里都算上了拼进去的那条边。",
                   "拼成的平行四边形周长小于两个三角形的周长之和", 2))
    # ---------------- 拔高 ----------------
    a = rng.randint(4, 12)
    b = rng.randint(4, 12)
    c = rng.randint(max(a, b), a + b - 1)
    out.append(t_asm_peri_from_tri(a + b + c, c, 3))
    out.append(_ch("用两个完全一样的三角形拼成的平行四边形，"
                   "每个三角形的面积是这个平行四边形面积的（ ）。", "一半",
                   ["两倍", "三分之一", "四分之一"],
                   "两个三角形完全一样。",
                   "两个一样的图形把面积平均分成了两份。",
                   "每个三角形的面积是平行四边形面积的一半", 3))
    p = rng.choice([30, 36, 40, 44, 50, 56])
    a = rng.randint(6, p // 2 - 2)
    out.append(t_asm_peri_by_p(p, a, 3))
    out.append(_ch("一个三角形可以剪成两个完全一样的（ ）。", "三角形",
                   ["梯形", "平行四边形", "四边形"],
                   "从顶角到底边中间的那条线。",
                   "沿着顶角的平分线剪开。",
                   "一个三角形可以剪成两个完全一样的三角形", 3))
    out.append(t_asm_rect(rng.randint(4, 15), rng.randint(3, 13), 3))
    return out


# === END OF PART 4 ===

# ================================================================ B6-15 梯形的各部分名称
def gen_b6_15():
    out = []
    # ---------------- 基础 ----------------
    out.append(_ch("在梯形中，平行的两条边分别叫做（ ）和（ ）。", "上底和下底",
                   ["两腰", "高和对角线", "底和高"],
                   "看哪两条边互相平行。",
                   "一条在上面的平边和一条在下面的平边。",
                   "梯形中平行的两条边分别叫上底和下底", 1))
    out.append(_ch("在梯形中，不平行的两条边叫做（ ）。", "两腰",
                   ["上底和下底", "高", "对角线"],
                   "它们是斜着的两条边。",
                   "不是平行的那两条边。",
                   "梯形中不平行的两条边叫做两腰", 1))
    out.append(_ch("梯形的高是与两底（ ）的线段。", "互相垂直",
                   ["互相平行", "长度相等", "互相重合"],
                   "高是上下两条底之间距离。",
                   "高和两条底都成直角。",
                   "梯形的高是与两底互相垂直的线段", 1))
    a, b, c = _trap_sides(6, 20, 2, 12)
    out.append(t_trap_peri2(a, b, c, 1))
    # ---------------- 中等 ----------------
    a, b, c = _trap_sides(4, 14, 2, 9)
    out.append(t_trap_leg_from_p(a, b, a + b + 2 * c, 2))
    out.append(_ch("在梯形中，与上底和下底都垂直的是（ ）。", "高",
                   ["两腰", "对角线", "上底"],
                   "它是上下两条底之间的距离。",
                   "梯形中上下方向的那条线段。",
                   "梯形中与上底和下底都垂直的是高", 2))
    a, b, c = _trap_sides(12, 26, 2, 10)
    out.append(t_trap_leg_sum_from_p(a, b, a + b + 2 * c, 2))
    out.append(_nc("一个梯形有（ ）条腰。", 2, [1, 3, 4],
                   "数一数不平行的边有几条。",
                   "不平行的一边算一条腰。",
                   "梯形有 2 条腰", 2))
    # ---------------- 拔高 ----------------
    a, b, c = _trap_sides(4, 12, 3, 11)
    out.append(t_trap_extend_shape(a, b, c, 3))
    a, b, c = _trap_sides(4, 14, 3, 12)
    out.append(t_trap_vs_par_peri(a, b, c, 3))
    out.append(_nc("直角梯形的两个底角中，一定有一个是（ ）度。", 90,
                   [45, 60, 120],
                   "直角梯形有一边是直的。",
                   "有一个角就是直角。",
                   "直角梯形有一个角是直角，即 90 度", 3))
    a, b, c = _trap_sides(5, 15, 2, 9)
    out.append(t_trap_peri_more(a, b, c, 3))
    out.append(_ch("梯形的上底、下底和两腰中，不一定相等的一组是（ ）。", "两腰",
                   ["上底和下底", "都是相等的", "无法确定"],
                   "梯形的两条底有时长有时短。",
                   "两条斜边可能一样长，也可能不一样长。",
                   "梯形中只有两腰不一定相等", 3))
    return out


# ================================================================ B6-16 图形特征的整理
def gen_b6_16():
    out = []
    # ---------------- 基础 ----------------
    out.append(_ch("三角形、平行四边形和梯形中，只有一组对边平行的是（ ）。", "梯形",
                   ["平行四边形", "三角形", "长方形"],
                   "比较它们的平行情况。",
                   "只有一组对边平行。",
                   "只有一组对边平行的是梯形", 1))
    out.append(_ch("下面关于这三种图形边数的说法，正确的是（ ）。",
                   "三角形有三条边，平行四边形和梯形都有四条边",
                   ["三角形有四条边", "平行四边形有三条边", "梯形有五条边"],
                   "数一数每种图形的边。",
                   "三角形比另外两种少一条边。",
                   "三角形有三条边，平行四边形和梯形都有四条边", 1))
    out.append(_ch("平行四边形的对边（ ）。", "互相平行且相等",
                   ["互相垂直", "长度都相等", "互相平行但不相等"],
                   "对边就是相对的那两条边。",
                   "两组对边分别平行且相等。",
                   "平行四边形的对边互相平行且相等", 1))
    out.append(_ch("等边三角形是特殊的（ ）三角形。", "等腰",
                   ["等边", "直角", "不等腰"],
                   "它的三条边都相等。",
                   "两条边相等的图形就包含它。",
                   "等边三角形是特殊的等腰三角形", 1))
    # ---------------- 中等 ----------------
    out.append(_ch("平行四边形和梯形比较，说法正确的是（ ）。",
                   "平行四边形有两组对边平行，梯形只有一组对边平行",
                   ["平行四边形只有一组对边平行", "梯形有两组对边平行",
                    "两者的对边都相等"],
                   "比较两者的平行情况。",
                   "梯形比平行四边形少一组平行。",
                   "平行四边形有两组对边平行，梯形只有一组对边平行", 2))
    out.append(_ch("下面各图形中，一定有两组对边分别平行的是（ ）。", "平行四边形",
                   ["三角形", "梯形", "都不能确定"],
                   "两组对边分别平行且相等。",
                   "只有一种图形满足这个条件。",
                   "一定有两组对边分别平行的是平行四边形", 2))
    out.append(t_par_sum_peri(rng.randint(12, 40), 2))
    p = rng.randint(30, 70)
    s = rng.randint(8, p - 8)
    out.append(t_trap_leg_sum_from_p2(p, s, 2))
    # ---------------- 拔高 ----------------
    out.append(t_which_peri2(3))
    a, b = _pair_num(5, 18, 4, 16)
    out.append(t_par_peri_three2(a, b, a, 3))
    out.append(_ch("下面关于这三种图形的说法，正确的是（ ）。",
                   "等边三角形一定是等腰三角形",
                   ["等腰三角形一定是等边三角形", "平行四边形是梯形",
                    "梯形的两腰一定相等"],
                   "按定义逐条判断。",
                   "想清楚哪一种包含关系是对的。",
                   "等边三角形一定是等腰三角形", 3))
    x, y, z = _sides_of("等腰")
    out.append(t_side_type(x, y, z, 3))
    out.append(t_poly_sum2(rng.choice([11, 12, 13]), 3))
    return out


# ================================================================ B6-17 用内角和求角
def gen_b6_17():
    out = []
    # ---------------- 基础 ----------------
    a1, a2 = _acute_pair()
    out.append(t_tri_third(a1, a2, 1))
    a1, a2 = _acute_pair()
    out.append(t_tri_third(a1, a2, 1))
    out.append(t_right_other(_num(20, 45), 1))
    a1, a2 = _acute_pair()
    out.append(t_tri_third2(a1, a2, 1))
    # ---------------- 中等 ----------------
    c, a = _mid_angle_pair()
    out.append(t_mid_angle(c, a, 2))
    out.append(t_isos_top2base(rng.choice([36, 54, 72, 96, 108]), 2))
    a1, a2 = _acute_pair()
    out.append(t_tri_third_ch(a1, a2, 2))
    c, d = _max_angle_pair()
    out.append(t_max_angle(c, d, 2))
    # ---------------- 拔高 ----------------
    out.append(t_isos_diff(rng.choice([24, 48, 72, 96]), 3))
    c, d = _max_angle_pair()
    out.append(t_max_angle_ch(c, d, 3))
    a1, a2 = _acute_pair()
    out.append(t_tri_third_ch(a1, a2, 3))
    out.append(t_right_small(rng.randint(18, 58), 3))
    x, y, z = _angles_of("直角")
    out.append(t_angle_type(x, y, z, 3))
    return out


# ================================================================ B6-18 多边形的内角和
def gen_b6_18():
    out = []
    # ---------------- 基础 ----------------
    out.append(t_poly_sum(4, 1))
    out.append(t_poly_sum(5, 1))
    out.append(t_poly_sum(6, 1))
    out.append(t_poly_split(rng.choice([5, 7, 9, 11]), 1))
    # ---------------- 中等 ----------------
    out.append(t_poly_sides(rng.choice([360, 540, 720, 900, 1080]), 2))
    out.append(t_poly_sum2(rng.choice([7, 8, 9, 10]), 2))
    n, m = _pick_pair([6, 7, 8, 9], [3, 4, 5])
    out.append(t_poly_diff(n, m, 2))
    out.append(t_poly_split(rng.choice([4, 6, 8, 10]), 2))
    # ---------------- 拔高 ----------------
    out.append(t_poly_more(rng.choice([180, 360, 540, 720]), 3))
    n, m = _pick_pair([10, 11, 12], [4, 5, 6])
    out.append(t_poly_diff(n, m, 3))
    out.append(t_poly_sides_ch(rng.choice([1080, 1260, 1440, 1620]), 3))
    out.append(t_poly_step(3))
    out.append(t_poly_sum_tri_ch(rng.choice([720, 900, 1080, 1260]), 3))
    return out


# ================================================================ B6-19 内角和的规律
def gen_b6_19():
    out = []
    # ---------------- 基础 ----------------
    out.append(t_poly_step2(1))
    out.append(t_poly_sum(rng.choice([13, 14, 15, 16]), 1))
    out.append(t_poly_sides(rng.choice([1440, 1620, 1800]), 1))
    n, m = _pick_pair([7, 8, 9], [3, 4, 5])
    out.append(t_poly_diff(n, m, 1))
    # ---------------- 中等 ----------------
    n, m = _pick_pair([9, 10, 11], [4, 5, 6])
    out.append(t_poly_diff(n, m, 2))
    out.append(t_poly_sum2(rng.choice([14, 15, 16]), 2))
    out.append(t_poly_split(rng.choice([12, 13, 14, 15]), 2))
    out.append(t_poly_more(rng.choice([900, 1080, 1260]), 2))
    # ---------------- 拔高 ----------------
    m = rng.randint(4, 8)
    out.append(t_poly_step_n(m, m + rng.randint(2, 6), 3))
    out.append(t_poly_sides_ch2(rng.choice([1440, 1620, 1800, 1980]), 3))
    out.append(t_poly_split(rng.choice([16, 17, 18, 19]), 3))
    out.append(t_poly_vs_five_ch(rng.choice([1080, 1260, 1440]), 3))
    out.append(t_poly_sum(rng.choice([7, 8, 9, 10]), 3))
    return out


def t_poly_sides_ch2(S, lv):
    """由内角和求边数（选择题）"""
    n = S // 180 + 2
    return _nc(f"一个多边形的内角和是 {S} 度，它有（ ）条边。", n,
               [n + 1, n - 1, n + 2],
               "内角和里包含多少个三角形。",
               "三角形个数再加二就是边数。",
               f"{S}÷180＝{S // 180}，{S // 180}＋2＝{n}（条）", lv)


def t_poly_vs_five_ch(S, lv):
    """内角和比五边形多多少度（选择题）"""
    return _nc(f"一个多边形的内角和是 {S} 度，它比一个五边形的内角和多（ ）度。",
               S - 540,
               [S, S + 540, S - 360],
               "先算出五边形的内角和。",
               "用多边形的内角和减去五边形的内角和。",
               f"五边形内角和是 540 度，{S}－540＝{S - 540}（度）", lv)


# ================================================================ 独立复算规则
def _chk(cond, val):
    """题干前提必须成立，否则复算直接报错。"""
    if not cond:
        raise AssertionError("题干前提不成立")
    return val


_NUM_RULES = [
    (r"在一个三角形中，两个内角的度数分别是 (\d+) 度和 (\d+) 度，第三个内角是（ ）度。",
     lambda g: 180 - g[0] - g[1]),
    (r"在三角形中，已知两个内角分别是 (\d+) 度和 (\d+) 度，第三个内角是（ ）度。",
     lambda g: 180 - g[0] - g[1]),
    (r"一个直角三角形中，一个锐角是 (\d+) 度，另一个锐角是（ ）度。",
     lambda g: 90 - g[0]),
    (r"一个直角三角形中较大的锐角是 (\d+) 度，较小的那个锐角是（ ）度。",
     lambda g: 90 - g[0]),
    (r"一个等腰三角形的顶角是 (\d+) 度，它的底角是（ ）度。",
     lambda g: (180 - g[0]) // 2),
    (r"一个等腰三角形的一个底角是 (\d+) 度，它的顶角是（ ）度。",
     lambda g: 180 - 2 * g[0]),
    (r"一个等腰三角形的顶角比它的底角大 (\d+) 度，它的顶角是（ ）度。",
     lambda g: (180 - g[0]) // 3 + g[0]),
    (r"一个等腰三角形的顶角是 (\d+) 度，它的两个底角的度数之和是（ ）度。",
     lambda g: 180 - g[0]),
    (r"等腰三角形的顶角是 (\d+) 度，那么它的两个底角加起来是（ ）度。",
     lambda g: 180 - g[0]),
    (r"等边三角形的每个内角是（ ）度。", lambda g: 60),
    (r"一个等边三角形的每条边长 (\d+) 厘米，它的周长是（ ）厘米。",
     lambda g: 3 * g[0]),
    (r"等边三角形的一条边长 (\d+) 厘米，它的周长是（ ）厘米。",
     lambda g: 3 * g[0]),
    (r"一个等边三角形的周长是 (\d+) 厘米，每条边的长是（ ）厘米。",
     lambda g: g[0] // 3),
    (r"一个等边三角形的周长是 (\d+) 厘米，用同样长的铁丝围成一个等边三角形，每条边长是（ ）厘米。",
     lambda g: g[0] // 3),
    (r"一个三角形的三条边长分别是 (\d+) 厘米、(\d+) 厘米、(\d+) 厘米，周长是（ ）厘米。",
     lambda g: g[0] + g[1] + g[2]),
    (r"一个三角形有两条边长分别是 (\d+) 厘米和 (\d+) 厘米，第三条边长 (\d+) 厘米，三条边的长度之和是（ ）厘米。",
     lambda g: g[0] + g[1] + g[2]),
    (r"一个等腰三角形的两条腰长都是 (\d+) 厘米，底边长 (\d+) 厘米，周长是（ ）厘米。",
     lambda g: 2 * g[0] + g[1]),
    (r"一个三角形有两条边长都是 (\d+) 厘米，第三条边长 (\d+) 厘米，它的周长是（ ）厘米。",
     lambda g: 2 * g[0] + g[1]),
    (r"一个平行四边形相邻的两条边分别长 (\d+) 厘米和 (\d+) 厘米，周长是（ ）厘米。",
     lambda g: 2 * (g[0] + g[1])),
    (r"平行四边形的两条邻边分别长 (\d+) 厘米和 (\d+) 厘米，它的周长是（ ）厘米。",
     lambda g: 2 * (g[0] + g[1])),
    (r"平行四边形的两条对边分别长 (\d+) 厘米和 (\d+) 厘米，它的周长是（ ）厘米。",
     lambda g: 2 * (g[0] + g[1])),
    (r"平行四边形的两条对边分别长 (\d+) 厘米和 (\d+) 厘米，两条邻边的长度和是（ ）厘米。",
     lambda g: g[0] + g[1]),
    (r"平行四边形一条边上的高是 (\d+) 厘米，与这条边平行的另一条边上的高是（ ）厘米。",
     lambda g: g[0]),
    (r"平行四边形一条边上的高是 (\d+) 厘米，与这条边相邻的边长是 (\d+) 厘米，与这条边平行的对边上的高是（ ）厘米。",
     lambda g: g[0]),
    (r"(\d+) 边形的内角和是（ ）度。", lambda g: (g[0] - 2) * 180),
    (r"一个多边形有 (\d+) 条边，它的内角和是（ ）度。", lambda g: (g[0] - 2) * 180),
    (r"一个多边形的内角和是 (\d+) 度，它是（ ）边形。", lambda g: g[0] // 180 + 2),
    (r"一个 (\d+) 边形的内角和比一个 (\d+) 边形的内角和大（ ）度。",
     lambda g: (g[0] - g[1]) * 180),
    (r"多边形的边数每增加 1 条，它的内角和就增加（ ）度。", lambda g: 180),
    (r"多边形的边数每增加一条，内角和增加的度数是（ ）。", lambda g: 180),
    (r"从一个 (\d+) 边形的顶点向其他顶点连线，可以把它分成（ ）个三角形。",
     lambda g: g[0] - 2),
    (r"一个多边形的内角和比一个三角形的内角和多 (\d+) 度，这个多边形是（ ）边形。",
     lambda g: g[0] // 180 + 3),
    (r"一个多边形的边数从 (\d+) 条增加到 (\d+) 条，它的内角和增加了（ ）度。",
     lambda g: (g[1] - g[0]) * 180),
    (r"把两个完全一样的三角形拼成一个平行四边形，三角形的两条边分别是 (\d+) 厘米和 (\d+) 厘米，拼成的平行四边形相邻的两条边正好是这两条边，它的周长是（ ）厘米。",
     lambda g: 2 * (g[0] + g[1])),
    (r"把两个完全一样的三角形拼成一个平行四边形，平行四边形的周长是 (\d+) 厘米，底边长 (\d+) 厘米，另一条边长是（ ）厘米。",
     lambda g: g[0] // 2 - g[1]),
    (r"三角形的两条边长分别是 (\d+) 厘米和 (\d+) 厘米，第三边最长可以是（ ）厘米。",
     lambda g: g[0] + g[1] - 1),
    (r"三角形的两条边长分别是 (\d+) 厘米和 (\d+) 厘米，第三边最短可以是（ ）厘米。",
     lambda g: abs(g[0] - g[1]) + 1),
    (r"一个三角形的两条边长分别是 (\d+) 厘米和 (\d+) 厘米，如果第三边的长度是整厘米数，那么第三边共有（ ）种不同的长度。",
     lambda g: g[0] + g[1] - 1 - abs(g[0] - g[1])),
    (r"用一根长 (\d+) 厘米的铁丝围成一个三角形（不许折断），围成的三角形最长的一条边不能超过（ ）厘米。",
     lambda g: (g[0] - 1) // 2),
    (r"一个三角形中，最大的角是 (\d+) 度，其余两个角的度数相差 (\d+) 度，较小的那个角是（ ）度。",
     lambda g: (180 - g[0] - g[1]) // 2),
    (r"一个三角形的最大角是 (\d+) 度，另外两个角相差 (\d+) 度，其中较小的是（ ）度。",
     lambda g: (180 - g[0] - g[1]) // 2),
    (r"一个三角形中，最大的角是 (\d+) 度，最小的角是 (\d+) 度，中间的那个角是（ ）度。",
     lambda g: 180 - g[0] - g[1]),
    (r"一个三角形的周长是 (\d+) 厘米，其中一条边长 (\d+) 厘米，另外两条边的长度之和是（ ）厘米。",
     lambda g: g[0] - g[1]),
    (r"三角形有（ ）个顶点。", lambda g: 3),
    (r"三角形有（ ）条边。", lambda g: 3),
    (r"三角形有（ ）个角。", lambda g: 3),
    (r"两条线段首尾相接围成的图形有（ ）条边。", lambda g: 3),
    (r"一个三角形有（ ）条高。", lambda g: 3),
    (r"一个三角形的三条边长分别是 (\d+) 厘米、(\d+) 厘米、(\d+) 厘米，这个三角形有（ ）条高。",
     lambda g: 3),
    (r"在三角形中，与一条边对应的高是从对着的顶点画出的垂线段，这样的高一共有（ ）条。",
     lambda g: 3),
    (r"三角形的内角和是（ ）度。", lambda g: 180),
    (r"任意一个三角形的三个内角的度数和都是（ ）度。", lambda g: 180),
    (r"一个平行四边形的周长是 (\d+) 厘米，相邻两条边中的一条是 (\d+) 厘米，另一条是（ ）厘米。",
     lambda g: g[0] // 2 - g[1]),
    (r"两个完全一样的直角三角形拼成的长方形，长是 (\d+) 厘米、宽是 (\d+) 厘米，这个长方形的面积是（ ）平方厘米。",
     lambda g: g[0] * g[1]),
    (r"平行四边形的三条边长分别是 (\d+) 厘米、(\d+) 厘米、(\d+) 厘米，它的周长是（ ）厘米。",
     lambda g: _chk(g[2] in (g[0], g[1]), 2 * (g[0] + g[1]))),
    (r"平行四边形的三条边长分别是 (\d+) 厘米、(\d+) 厘米、(\d+) 厘米（\d+ 厘米与 \d+ 厘米是相对的两条边），它的周长是（ ）厘米。",
     lambda g: _chk(g[2] == g[0], 2 * (g[0] + g[1]))),
    (r"平行四边形的三条边长分别是 (\d+) 厘米、(\d+) 厘米、(\d+) 厘米，其中 \d+ 厘米与 \d+ 厘米的两条边相邻，周长比这三条边的长度和多（ ）厘米。",
     lambda g: _chk(g[2] in (g[0], g[1]), g[0] + g[1] - g[2])),
    (r"平行四边形相邻两条边的长度和是 (\d+) 厘米，它的周长是（ ）厘米。",
     lambda g: 2 * g[0]),
    (r"平行四边形相邻的两条边分别长 (\d+) 厘米和 (\d+) 厘米，与 \d+ 厘米那条边相对的那条边长（ ）厘米。",
     lambda g: g[0]),
    (r"在方格纸上画出一个平行四边形，量得它的底是 (\d+) 厘米，与底相邻的另一边长是 (\d+) 厘米，与这条边相对的那条边长是（ ）厘米。",
     lambda g: g[1]),
    (r"平行四边形一条边上的高是 (\d+) 厘米，在与这条边平行的另一条边上量一量，量得的高是（ ）厘米。",
     lambda g: g[0]),
    (r"一个梯形的上底是 (\d+) 厘米，下底是 (\d+) 厘米，两条腰长都是 (\d+) 厘米，周长是（ ）厘米。",
     lambda g: g[0] + g[1] + 2 * g[2]),
    (r"梯形的两条腰长都是 (\d+) 厘米，上底是 (\d+) 厘米、下底是 (\d+) 厘米，这个梯形的周长是（ ）厘米。",
     lambda g: g[1] + g[2] + 2 * g[0]),
    (r"一个梯形的上底是 (\d+) 厘米，下底是 (\d+) 厘米，周长是 (\d+) 厘米，两条腰的长度都是（ ）厘米。",
     lambda g: (g[2] - g[0] - g[1]) // 2),
    (r"一个梯形的周长是 (\d+) 厘米，上底是 (\d+) 厘米，下底是 (\d+) 厘米，两条腰的长度和是（ ）厘米。",
     lambda g: g[0] - g[1] - g[2]),
    (r"梯形的周长是 (\d+) 厘米，上底与下底的长度和是 (\d+) 厘米，两条腰的长度和是（ ）厘米。",
     lambda g: g[0] - g[1]),
    (r"一个梯形的上底是 (\d+) 厘米，下底是 (\d+) 厘米，两条腰长都是 (\d+) 厘米，它的周长比相邻两边分别为 \d+ 厘米和 \d+ 厘米的平行四边形的周长多（ ）厘米。",
     lambda g: _chk(g[1] > g[0], g[1] - g[0])),
    (r"一个梯形的上底是 (\d+) 厘米，下底是 (\d+) 厘米，两条腰长都是 (\d+) 厘米，它的周长比上底与下底的长度和大（ ）厘米。",
     lambda g: 2 * g[2]),
    (r"两个完全一样的直角三角形拼成一个长方形，长方形的长是 (\d+) 厘米、宽是 (\d+) 厘米，这两个直角三角形的周长之和是（ ）厘米。",
     lambda g: 2 * (g[0] + g[1])),
    (r"把两个完全一样的三角形沿着 (\d+) 厘米的边拼在一起，拼成的平行四边形相邻的两条边长分别是 (\d+) 厘米和 (\d+) 厘米，这个平行四边形的周长比两个三角形的周长之和少（ ）厘米。",
     lambda g: 2 * g[0]),
    (r"把两个完全一样的三角形拼成一个平行四边形，每个三角形的周长是 (\d+) 厘米，三角形中最长的那条边长 (\d+) 厘米，拼成的平行四边形的周长是（ ）厘米。",
     lambda g: 2 * (g[0] - g[1])),
]

_CHOICE_RULES = [
    (r"三根小棒的长度分别是 (\d+) 厘米、(\d+) 厘米、(\d+) 厘米，能围成一个三角形吗？",
     lambda g: "能围成三角形" if (g[0] + g[1] > g[2] and g[0] + g[2] > g[1]
                               and g[1] + g[2] > g[0]) else "不能围成三角形"),
    (r"一个三角形的三个内角分别是 (\d+) 度、(\d+) 度、(\d+) 度，这个三角形是（ ）三角形。",
     lambda g: _angle_type(g[0], g[1], g[2])),
    (r"一个三角形的三条边长分别是 (\d+) 厘米、(\d+) 厘米、(\d+) 厘米，它是（ ）三角形。",
     lambda g: _side_type(g[0], g[1], g[2])),
    (r"一个三角形的两个内角分别是 (\d+) 度和 (\d+) 度，这个三角形是（ ）三角形。",
     lambda g: "直角" if g[0] + g[1] == 90 else ("锐角" if g[0] + g[1] > 90 else "钝角")),
    (r"一个三角形只露出其中一个角，这个角是 (\d+) 度，这个三角形一定是（ ）三角形。",
     lambda g: "直角" if g[0] == 90 else ("钝角" if g[0] > 90 else "不能确定")),
    (r"一个三角形的两个内角分别是 (\d+) 度和 (\d+) 度，第三个内角比第二个内角大 (\d+) 度，这个三角形是（ ）三角形。",
     lambda g: _angle_type(g[0], g[1], g[1] + g[2])),
    (r"一个三角形的周长是 (\d+) 厘米，最长的一条边是 (\d+) 厘米，它（ ）围成三角形。",
     lambda g: "能" if g[0] > 2 * g[1] else "不能"),
    (r"一个三角形中，最大的角是 (\d+) 度，其余两个角的度数相差 (\d+) 度，较小的那个角是（ ）度。",
     lambda g: (180 - g[0] - g[1]) // 2),
    (r"一个三角形的两个内角分别是 (\d+) 度和 (\d+) 度，第三个内角是（ ）度。",
     lambda g: 180 - g[0] - g[1]),
    (r"一个等腰三角形的顶角是 (\d+) 度，它的底角是（ ）度。",
     lambda g: (180 - g[0]) // 2),
    (r"一个三角形的两条边长分别是 (\d+) 厘米和 (\d+) 厘米，它是（ ）三角形。",
     lambda g: "等腰" if g[0] == g[1] else "不能确定"),
    (r"一个多边形的内角和是 (\d+) 度，它是（ ）边形。", lambda g: g[0] // 180 + 2),
    (r"一个多边形的内角和是 (\d+) 度，它比一个三角形的内角和多（ ）度。",
     lambda g: g[0] - 180),
    (r"一个三角形的三个内角分别是 (\d+) 度、(\d+) 度、(\d+) 度，其中最大的一个角是（ ）度。",
     lambda g: max(g[0], g[1], g[2])),
    (r"一个直角三角形中较大的锐角是 (\d+) 度，较小的那个锐角是（ ）度。",
     lambda g: 90 - g[0]),
    (r"三角形的内角和是（ ）度。", lambda g: 180),
    (r"一个三角形的三个内角中，最大的那个角至少是（ ）度。", lambda g: 60),
    (r"平行四边形有（ ）条边。", lambda g: 4),
    (r"平行四边形有（ ）条高。", lambda g: "无数条"),
    (r"平行四边形的四条边中，有（ ）组互相平行。", lambda g: "两"),
    (r"梯形有（ ）条边。", lambda g: 4),
    (r"一个梯形有（ ）条腰。", lambda g: 2),
    (r"直角梯形中，至少有（ ）个直角。", lambda g: 2),
    (r"直角梯形的两个底角中，一定有一个是（ ）度。", lambda g: 90),
    (r"等边三角形的三个内角的度数都是（ ）度。", lambda g: 60),
    (r"把一个等边三角形分成两个完全一样的直角三角形，每个直角三角形的两个锐角都是（ ）度。",
     lambda g: 45),
    (r"一个多边形的内角和是 (\d+) 度，它有（ ）条边。", lambda g: g[0] // 180 + 2),
    (r"一个多边形的内角和是 (\d+) 度，它比一个五边形的内角和多（ ）度。",
     lambda g: g[0] - 540),
    (r"一个三角形的三个内角中，最多可以有（ ）个直角。", lambda g: 1),
    (r"一个三角形的两条边长分别是 (\d+) 厘米和 (\d+) 厘米，第三边的长度范围是（ ）",
     lambda g: f"{abs(g[0] - g[1])} 厘米<第三边<{g[0] + g[1]} 厘米"),
    (r"两条线段首尾相接围成的图形是（ ）。", lambda g: "三角形"),
    (r"三角形中，连接两个顶点的线段叫做（ ）。", lambda g: "边"),
    (r"三角形中，由两条线段组成的图形叫做（ ）。", lambda g: "角"),
    (r"三角形中，与一个顶点相对的那条边叫做这个顶点的（ ）。", lambda g: "对边"),
    (r"从三角形的顶点向它的对边画一条垂线，这段垂线段叫做三角形的（ ）。", lambda g: "高"),
    (r"三角形中，和高互相垂直的那条边叫做三角形的（ ）。", lambda g: "底"),
    (r"三角形中，每一条边都可以看作三角形的（ ）。", lambda g: "底"),
    (r"三角形中，底边上的高与这条底边（ ）。", lambda g: "互相垂直"),
    (r"三角形中，底边上的高与底边（ ）。", lambda g: "互相垂直"),
    (r"画三角形指定边上的高时，要把三角尺的直角边与这条边（ ）。", lambda g: "重合"),
    (r"画三角形一条边上的高时，要把三角尺的直角边与这条边（ ）。", lambda g: "重合"),
    (r"直角三角形的两条直角边互相（ ）。", lambda g: "垂直"),
    (r"一个钝角三角形中，画在三角形外部的高有（ ）条。", lambda g: "2"),
    (r"在一个钝角三角形中，画在三角形外部的高有（ ）条。", lambda g: "2"),
    (r"在三角形中，与底相对应的高，是从（ ）向底边画垂线段。", lambda g: "顶点"),
    (r"一个三角形的三个角中只露出了一个，这个露出的角是 (\d+) 度，那么这个三角形一定是（ ）三角形。",
     lambda g: "直角" if g[0] == 90 else ("钝角" if g[0] > 90 else "不能确定")),
    (r"同一个三角形中，最长的那条边上的高是（ ）。", lambda g: "最短"),
    (r"三角形中，与底相对应的高，是从（ ）向底边画的垂线段。", lambda g: "顶点"),
    (r"比直角小的角叫做（ ）。", lambda g: "锐角"),
    (r"比直角大的角叫做（ ）。", lambda g: "钝角"),
    (r"等腰三角形的两条相等的边叫做（ ）。", lambda g: "腰"),
    (r"等腰三角形的两个底角（ ）。", lambda g: "相等"),
    (r"等腰三角形的形状由（ ）决定。", lambda g: "顶角的大小"),
    (r"等腰三角形的另外一条边叫做（ ）。", lambda g: "底"),
    (r"等腰三角形和等边三角形的关系是（ ）。",
     lambda g: "等边三角形是特殊的等腰三角形"),
    (r"等边三角形一定是（ ）三角形。", lambda g: "等腰"),
    (r"等边三角形的三条边（ ）。", lambda g: "相等"),
    (r"等边三角形的三个内角（ ）。", lambda g: "都相等"),
    (r"等边三角形、锐角三角形、直角三角形、钝角三角形中，等边三角形一定是（ ）。",
     lambda g: "锐角三角形"),
    (r"平行四边形的两组对边分别（ ）。", lambda g: "平行且相等"),
    (r"一个四边形有两组对边分别平行，它是（ ）。", lambda g: "平行四边形"),
    (r"两组对边分别平行且相等的四边形叫做（ ）。", lambda g: "平行四边形"),
    (r"下面关于三角形的说法，正确的是（ ）。",
     lambda g: "三角形有三条边、三个顶点、三个角"),
    (r"下面关于平行四边形的说法，正确的是（ ）。",
     lambda g: "平行四边形有两组对边平行"),
    (r"下面关于梯形的说法，正确的是（ ）。",
     lambda g: "只有一组对边平行的四边形是梯形"),
    (r"下面关于这三种图形边数的说法，正确的是（ ）。",
     lambda g: "三角形有三条边，平行四边形和梯形都有四条边"),
    (r"下面关于这三种图形的说法，正确的是（ ）。",
     lambda g: "等边三角形一定是等腰三角形"),
    (r"平行四边形和梯形比较，说法正确的是（ ）。",
     lambda g: "平行四边形有两组对边平行，梯形只有一组对边平行"),
    (r"只有一组对边平行的四边形叫做（ ）。", lambda g: "梯形"),
    (r"平行四边形是梯形吗？（ ）", lambda g: "不是"),
    (r"等腰梯形是梯形吗？（ ）", lambda g: "是"),
    (r"一个四边形中，一组对边平行，另一组对边不平行，它是（ ）。", lambda g: "梯形"),
    (r"既是平行四边形又是梯形的图形（ ）。", lambda g: "没有这样的图形"),
    (r"平行四边形有两组对边平行，梯形（ ）。", lambda g: "只有一组对边平行"),
    (r"等腰梯形的两腰（ ）。", lambda g: "相等"),
    (r"梯形的上底和下底（ ）。", lambda g: "互相平行"),
    (r"在梯形中，两个底角（ ）。", lambda g: "不一定相等"),
    (r"在梯形中，平行的两条边分别叫做（ ）和（ ）。", lambda g: "上底和下底"),
    (r"在梯形中，不平行的两条边叫做（ ）。", lambda g: "两腰"),
    (r"梯形的高是与两底（ ）的线段。", lambda g: "互相垂直"),
    (r"在梯形中，与上底和下底都垂直的是（ ）。", lambda g: "高"),
    (r"梯形的上底、下底和两腰中，不一定相等的一组是（ ）。", lambda g: "两腰"),
    (r"三角形、平行四边形和梯形中，只有一组对边平行的是（ ）。", lambda g: "梯形"),
    (r"平行四边形的对边（ ）。", lambda g: "互相平行且相等"),
    (r"等边三角形是特殊的（ ）三角形。", lambda g: "等腰"),
    (r"下面各图形中，一定有两组对边分别平行的是（ ）。", lambda g: "平行四边形"),
    (r"两个完全一样的锐角三角形可以拼成一个（ ）。", lambda g: "平行四边形"),
    (r"两个完全一样的三角形拼成的平行四边形，它的对边（ ）。", lambda g: "互相平行且相等"),
    (r"用四个完全一样的等腰直角三角形可以拼成一个（ ）。", lambda g: "正方形"),
    (r"两个完全一样的三角形拼成一个平行四边形，这个平行四边形的周长（ ）两个三角形的周长之和。",
     lambda g: "小于"),
    (r"用两个完全一样的三角形拼成的平行四边形，每个三角形的面积是这个平行四边形面积的（ ）。",
     lambda g: "一半"),
    (r"一个三角形可以剪成两个完全一样的（ ）。", lambda g: "三角形"),
    (r"把一个平行四边形沿一条对角线剪开，得到两个完全一样的（ ）。", lambda g: "三角形"),
    (r"画三角形的高时，三角尺的（ ）边与所画的边重合。", lambda g: "直角"),
    (r"在一个三角形中，三条边与三条高是（ ）的。", lambda g: "一一对应"),
    (r"下面图形中，高一定画在图形外部的是（ ）。", lambda g: "钝角三角形"),
    (r"在一个三角形中，高的条数与边的条数（ ）。", lambda g: "相等"),
    (r"在直角三角形中，画出的两条高正好是两条（ ）。", lambda g: "直角边"),
    (r"平行四边形的高与这条底边（ ）。", lambda g: "互相垂直"),
    (r"画平行四边形的高时，三角尺的直角边要与（ ）重合。", lambda g: "底边"),
    (r"在平行四边形中，底和高必须（ ）。", lambda g: "一一对应"),
    (r"平行四边形的周长是 (\d+) 厘米，其中一条边长 (\d+) 厘米，与它相邻的另一边长是（ ）厘米。",
     lambda g: g[0] // 2 - g[1]),
    (r"在平行四边形中，从一条边上的一点向对边引垂线，这点到垂足之间的线段叫做平行四边形的（ ）。",
     lambda g: "高"),
    (r"平行四边形有两组对边，量得其中一组对边上的高是 (\d+) 厘米，另一组对边上的高与这组高（ ）。",
     lambda g: "无法确定"),
    (r"一个梯形的上底是 (\d+) 厘米，下底是 (\d+) 厘米，两条腰长都是 (\d+) 厘米。把上底延长到和下底一样长，得到的图形是（ ）。",
     lambda g: "三角形"),
    (r"三角形、平行四边形和梯形这三个图形中，周长一定等于两条邻边长度和的 2 倍的是（ ）。",
     lambda g: "平行四边形"),
]

_NUM_COMPILED = [(re.compile(p), f) for p, f in _NUM_RULES]
_CHOICE_COMPILED = [(re.compile(p), f) for p, f in _CHOICE_RULES]

_THIRD_SIDE_RE = re.compile(
    r"三角形的两条边长分别是 (\d+) 厘米和 (\d+) 厘米，第三边长可以是（ ）厘米。")


def verify_item(it):
    """独立复算：只从题干重新解析并复算，不复用出题时的变量。

    返回 True（复算一致）/ False（不一致）/ None（该题型还没覆盖）。
    """
    q = it.get("q", "")
    typ = it.get("type")
    a = it.get("a")
    opts = it.get("opts") or []

    if typ == "choice":
        m = _THIRD_SIDE_RE.fullmatch(q)
        if m:
            g1, g2 = int(m.group(1)), int(m.group(2))
            lo, hi = abs(g1 - g2), g1 + g2
            good = [str(o) for o in opts
                    if str(o).isdigit() and lo < int(o) < hi]
            if len(good) != 1:
                return False
            if not isinstance(a, int) or not (0 <= a < len(opts)):
                return False
            return str(opts[a]) == good[0]
        rules = _CHOICE_COMPILED
    else:
        rules = _NUM_COMPILED

    for pat, fn in rules:
        m = pat.fullmatch(q)
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        exp = fn(g)
        if typ == "input":
            if not isinstance(exp, int) or isinstance(exp, bool):
                return False
            return isinstance(a, (int, float)) and a == exp
        if not isinstance(a, int) or not (0 <= a < len(opts)):
            return False
        return str(opts[a]) == str(exp)
    return None


# ================================================================ 补题（万一被去重删掉时补位）
def fill_lv1():
    a1, a2 = _acute_pair()
    return t_tri_third(a1, a2, 1)


def fill_lv2():
    a1, a2 = _acute_pair()
    return t_tri_third_ch(a1, a2, 2)


def fill_lv3():
    c = rng.randint(98, 140)
    d = 2 * ((180 - c - 6) // 2)
    if d < 2:
        d = 2
    return t_max_angle(c, d, 3)


GENS = {
    "B6-1": gen_b6_1, "B6-2": gen_b6_2, "B6-3": gen_b6_3, "B6-4": gen_b6_4,
    "B6-5": gen_b6_5, "B6-6": gen_b6_6, "B6-7": gen_b6_7, "B6-8": gen_b6_8,
    "B6-9": gen_b6_9, "B6-10": gen_b6_10, "B6-11": gen_b6_11, "B6-12": gen_b6_12,
    "B6-13": gen_b6_13, "B6-14": gen_b6_14, "B6-15": gen_b6_15, "B6-16": gen_b6_16,
    "B6-17": gen_b6_17, "B6-18": gen_b6_18, "B6-19": gen_b6_19,
}


def _check_dups():
    """写盘前先自查：同一道题（题干＋选项）不要出现两次。

    这里用与 build 相同的种子，得到的结果与真正写盘的一致。
    """
    rng.seed(SEED)
    seen = {}
    dups = 0
    for k in sorted(GENS):
        for it in GENS[k]():
            key = re.sub(r"\s+", "", it.get("q", "")) + "|" + "|".join(
                str(o) for o in (it.get("opts") or []))
            if key in seen:
                dups += 1
                print(f"[重复] {k} 与 {seen[key]}：{it.get('q')}")
            else:
                seen[key] = k
    print(f"[自查] 题干重复 {dups} 处")
    _USED.clear()


def main():
    _check_dups()
    build("B6", 19, CHAPTER, CHAPTER_PAGES, OUT_FILE, GENS,
          seed=SEED,
          title="苏教版四年级数学 · 下册第 6 单元",
          fillers={1: [fill_lv1], 2: [fill_lv2], 3: [fill_lv3]},
          verifier=verify_item,
          book_id="dn", book_name="四年级下册", id_prefix="b6")


if __name__ == "__main__":
    main()

# === END OF PART 1 ===
