# -*- coding: utf-8 -*-
"""上册第 1 单元《两、三位数除以两位数》拔高档（lv=3）重做。

用法：python _gen_up_hard01.py

做法：
1) normalize_levels()：先把每关的难度档位整理成「4 基础 + 4 中等 + 5 拔高」
   （只改 lv 标签，基础/中等的题目内容一字不动；多出来的拔高题降为中等，
    腾出来的位置放新拔高题）。
2) rewrite_hard()：用下面 21 类拔高模板重写每关的 5 道拔高题
   （保留原 id 与 kp，lv=3，跑结构自检）。
3) verify_hard()：只从题干文本重新解析、独立复算全部拔高题。

纪律：
- 答案一律由 Python 计算后写入，不手写答案、不把算式当答案。
- hint / hint2 一律不含阿拉伯数字，不泄露答案和中间结果。
- 每道拔高题至少命中两条难度特征：两步以上推理 / 错因分析 / 方案比较择优 /
  逆向求条件 / 变式对照 / 说理判断 / 估算与精确值对照。
- 只用本单元已有题目体现过的知识点，不超纲。
"""
import json
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gen_up_hard_common import mk, mk_choice, rewrite_hard

ROOT = os.path.dirname(os.path.abspath(__file__))
QDIR = os.path.join(ROOT, "questions")
UNIT_FILE = "questions_unit01.json"
CN_NAMES = ["小明", "小红", "小华", "小丽", "小美"]


# ---------------------------------------------------------------- 小工具
def round10(x):
    """看成最接近的整十数（与本单元原有题目口径一致）"""
    return int(math.floor(x / 10.0 + 0.5)) * 10


def ceil_div(a, b):
    return (a + b - 1) // b


def pick_divisor(rng, lo=13, hi=58):
    """取一个个位不为 0 的两位数除数"""
    while True:
        b = rng.randint(lo, hi)
        if b % 10 != 0:
            return b


def pick_case(rng, lo=13, hi=58, q_lo=3, q_hi=16, max_a=999, rem=True):
    """造一个 a ÷ b = q …… r 的算例"""
    for _ in range(4000):
        b = pick_divisor(rng, lo, hi)
        q = rng.randint(q_lo, q_hi)
        r = rng.randint(1, b - 1) if rem else 0
        a = b * q + r
        if a <= max_a:
            return a, b, q, r


# ---------------------------------------------------------------- 拔高模板
# 每个模板至少命中两条难度特征；verify_hard() 里都有对应的独立复算。

def t_trial_err(rng, v, scene):
    """试商偏小 → 错因分析 + 回乘检验（两步）"""
    who = CN_NAMES[v % len(CN_NAMES)]
    for _ in range(6000):
        b = rng.choice([15, 16, 25, 26, 35, 36, 45, 46])
        b10 = round10(b)
        t = rng.randint(3, 11)
        lo = max(b10 * t, b * (t + 1))
        hi = b10 * (t + 1) - 1
        if lo > hi or hi > 999:
            continue
        a = rng.randint(lo, hi)
        r = a - b * t
        if r < b:
            continue
        qa, ra = divmod(a, b)
        if qa == t:
            continue
        break
    else:
        raise SystemExit("t_trial_err 找不到合适的算例")
    q = (f"{who}用四舍法试商计算 {a} ÷ {b} 时，把除数 {b} 看作 {b10} 试商，"
         f"写出的商是 {t}，余数是 {r}。{who}错在哪里？正确的商是（ ）")
    sol = (f"把 {b} 看作 {b10} 试商，商写成 {t}；{b}×{t}={b * t}，{a}－{b * t}={r}。"
           f"余数 {r} 比除数 {b} 还大，说明商试小了，要调大。"
           f"{a}÷{b}={qa}……{ra}，所以正确的商是 {qa}。")
    return mk("input", q, qa,
              "用商乘除数回乘一下，看看剩下的数比除数大还是小。",
              "余数必须比除数小，余数偏大说明商试小了。",
              sol)


def t_rem_err(rng, v, scene):
    """余数比除数大还说不用调商 → 错因分析 + 余数规则（两步）"""
    who = CN_NAMES[v % len(CN_NAMES)]
    a, b, qa, ra = pick_case(rng)
    qw = qa - 1
    rw = a - b * qw
    q = (f"{who}算 {a} ÷ {b} 时，商写成 {qw}，余数写成 {rw}。"
         f"{who}认为余数比除数大也没关系，不用调商。{who}错在哪里？正确的商是（ ）")
    sol = (f"按 {who}的算法，余数 {rw} 比除数 {b} 大，说明商试小了，要调大。"
           f"验算：{b}×{qw}＋{rw}={a}，商 {qw} 偏小。"
           f"{a}÷{b}={qa}……{ra}，正确的商是 {qa}。")
    return mk("input", q, qa,
              "余数和除数比一比，再把商乘除数回乘验算。",
              "余数一定要比除数小，余数偏大说明商偏小。",
              sol)


def t_rev_two(rng, v, scene):
    """已知商和余数求这个数，再除以另一个数 → 逆向求条件 + 两步"""
    clauses = ["这个数除以 {d2} 的商是（ ）",
               "再除以 {d2}，商是（ ）",
               "用这个数去除以 {d2}，商是（ ）",
               "这个数再除以 {d2} 得到的商是（ ）"]
    for _ in range(4000):
        d = rng.randint(21, 58)
        quo = rng.randint(4, 14)
        r = rng.randint(1, d - 1)
        d2 = rng.randint(11, d - 1)
        n = d * quo + r
        if n // d2 < 1:
            continue
        break
    else:
        raise SystemExit("t_rev_two 找不到合适的算例")
    ans = n // d2
    q = f"一个数除以 {d}，商是 {quo}，余数是 {r}。" + clauses[v % len(clauses)].format(d2=d2)
    sol = (f"这个数是 {d}×{quo}＋{r}={n}，"
           f"{n}÷{d2}={ans}……{n % d2}，所以商是 {ans}。")
    return mk("input", q, ans,
              "先用商乘除数再加上余数，求出这个数。",
              "求出这个数以后，再除以另一个数。",
              sol)


def t_rev_min(rng, v, scene):
    """已知商求最小的被除数 → 逆向求条件 + 余数规则"""
    forms = ["一个数除以 {d}，商是 {q}，这个数最小是（ ）",
             "一个数除以 {d}，商是 {q}，要使余数最小，这个数最小是（ ）",
             "被除数除以 {d} 的商是 {q}，这个数最小是（ ）",
             "已知一个数除以 {d} 的商是 {q}，这个数最小是（ ）"]
    d = pick_divisor(rng, 21, 58)
    quo = rng.randint(4, 14)
    ans = d * quo
    q = forms[v % len(forms)].format(d=d, q=quo)
    sol = (f"余数最小是 0，所以被除数最小是 {d}×{quo}＝{ans}；"
           f"验算：{d}×{quo}＋0＝{ans}，余数 0 比除数 {d} 小。")
    return mk("input", q, ans,
              "想想余数最小时是多少，再看被除数。",
              "被除数等于商乘除数，再加上余数。",
              sol)


def t_rev_max(rng, v, scene):
    """商是两位数，求最大的被除数 → 逆向求条件 + 余数规则 + 说理"""
    forms = ["一个数除以 {d}，商是两位数，这个数最大是（ ）",
             "一个数除以 {d}，商是两位数，余数取最大时这个数最大是（ ）",
             "被除数除以 {d} 的商是两位数，这个数最大是（ ）",
             "已知一个数除以 {d} 的商是两位数，这个数最大是（ ）"]
    d = pick_divisor(rng, 21, 39)
    ans = d * 100 - 1
    q = forms[v % len(forms)].format(d=d)
    sol = (f"商最大是 99，余数最大是 {d - 1}，"
           f"所以被除数最大是 {d}×99＋{d - 1}＝{ans}。")
    return mk("input", q, ans,
              "商和余数各取到最大时，被除数最大。",
              "余数要比除数小，最大只能比除数少一。",
              sol)


def t_plan_choice(rng, v, scene):
    """两种装法比较 → 方案比较择优 + 进一法"""
    for _ in range(4000):
        n = rng.randint(60, 400)
        m1 = rng.randint(8, 20)
        m2 = rng.randint(8, 20)
        if m1 == m2:
            continue
        c1 = ceil_div(n, m1)
        c2 = ceil_div(n, m2)
        if c1 == c2:
            continue
        break
    else:
        raise SystemExit("t_plan_choice 找不到合适的算例")
    noun, unit = scene
    correct = "方案一" if c1 < c2 else "方案二"
    q = (f"有 {n} {unit}{noun}，方案一每 {m1} {unit}装一盒，方案二每 {m2} {unit}装一盒。"
         f"哪种方案用的盒子更少？")
    sol = (f"方案一每盒装 {m1} {unit}，要 {c1} 盒；方案二每盒装 {m2} {unit}，要 {c2} 盒；"
           f"{c1} 和 {c2} 相比，{correct}用的盒子更少")
    return mk_choice(q, correct, ["方案一", "方案二", "一样多"],
                     "两种方案都要先算需要几个盒子。",
                     "每盒装得越多，盒子数往往越少。",
                     sol, rng)


def t_append_zero(rng, v, scene):
    """被除数末尾添 0 → 变式对照 + 两步"""
    forms = ["在 {a} ÷ {b} = {q} …… {r} 的算式中，只把被除数末尾添上一个 0，新的算式的商是（ ）",
             "把 {a} ÷ {b} = {q} …… {r} 的被除数末尾添上一个 0（除数不变），新的算式的商是（ ）",
             "在 {a} ÷ {b} = {q} …… {r} 中，只把被除数末尾添上一个 0，新的算式的商是（ ）",
             "已知 {a} ÷ {b} = {q} …… {r}，把被除数末尾添上一个 0，新的算式的商是（ ）"]
    a, b, q, r = pick_case(rng)
    ans = (a * 10) // b
    q = forms[v % len(forms)].format(a=a, b=b, q=q, r=r)
    sol = (f"被除数变成 {a * 10}，除数不变，"
           f"{a * 10}÷{b}={ans}……{(a * 10) % b}，所以商是 {ans}。")
    return mk("input", q, ans,
              "被除数变大了十倍，除数却没有变。",
              "先把新的被除数写出来，再去除数。",
              sol)


def t_mul_rem(rng, v, scene):
    """被除数与除数同时乘 → 变式对照 + 规律"""
    forms = ["在 {a} ÷ {b} = {q} …… {r} 中，把被除数和除数同时乘 {k}，新的算式的余数是（ ）",
             "把 {a} ÷ {b} = {q} …… {r} 的被除数和除数同时乘 {k}，新的算式的余数是（ ）"]
    a, b, quo, r = pick_case(rng)
    k = rng.choice([2, 3, 4, 5])
    ans = r * k
    q = forms[v % len(forms)].format(a=a, b=b, q=quo, r=r, k=k)
    sol = (f"被除数变成 {a * k}，除数变成 {b * k}，商仍然是 {quo}，"
           f"余数也乘 {k}：{r}×{k}＝{ans}；{a * k}÷{b * k}={quo}……{ans}。")
    return mk("input", q, ans,
              "被除数和除数同时乘了同一个数。",
              "商不变，余数跟着乘相同的数。",
              sol)


def t_talk_const(rng, v, scene):
    """说理判断：商不变的规律"""
    forms = ["{who}说：'在除法里，被除数和除数同时乘 {k}，商也乘 {k}。' {pron}说得对吗？",
             "{who}说：'把被除数和除数同时乘 {k}，商也会乘 {k}。' {pron}说得对吗？",
             "{who}说：'在除法算式中，被除数和除数同时乘 {k}，商就乘 {k}。' {pron}说得对吗？",
             "{who}说：'被除数和除数同时乘 {k}，商也要乘 {k}。' {pron}说得对吗？"]
    who = CN_NAMES[v % len(CN_NAMES)]
    pron = "她" if who in ("小红", "小丽", "小美") else "他"
    k = rng.choice([2, 3, 4, 5, 6])
    correct = f"说得不对，被除数和除数同时乘 {k}，商不变"
    q = forms[v % len(forms)].format(who=who, k=k, pron=pron)
    sol = (f"被除数和除数同时乘 {k}，就是把这个算式整体扩大了 {k} 倍，"
           f"被除数里仍然有同样多个除数，所以商不变（商不变的规律），"
           f"{who}说商也乘 {k}，说错了")
    return mk_choice(q, correct,
                     [f"说得对，商也乘 {k}", correct,
                      f"说得不对，被除数和除数同时乘 {k}，余数也乘 {k}"],
                     "想一想被除数里有几个除数。",
                     "被除数和除数一起变大几倍，这份数不变。",
                     sol, rng)


def t_scale_claim(rng, v, scene):
    """把被除数、除数同时乘后说商也乘了几 → 错因分析 + 变式对照（商不变）"""
    for _ in range(4000):
        b = pick_divisor(rng, 13, 45)
        quo = rng.randint(3, 14)
        a = b * quo
        if a > 999:
            continue
        k = rng.choice([2, 3, 4, 5])
        break
    else:
        raise SystemExit("t_scale_claim 找不到合适的算例")
    q = (f"小明把 {a} ÷ {b} = {quo} 的被除数和除数同时乘 {k} 后，"
         f"说新的商是 {quo * k}。他说得对吗？新的算式的商是（ ）")
    sol = (f"被除数和除数同时乘 {k}，商不变，仍是 {quo}；"
           f"{a * k}÷{b * k}={quo}。小明说商也乘 {k}，说错了，"
           f"所以新的商是 {quo}。")
    return mk("input", q, quo,
              "被除数和除数同时乘了同一个数，想一想商有什么变化。",
              "商是被除数里面有几个除数，除数变大几倍份数不变。",
              sol)


def t_talk_rem(rng, v, scene):
    """说理判断：余数必须比除数小"""
    forms = ["{who}说：'余数可以和除数一样大。' {pron}说得对吗？",
             "在除法竖式中，{who}说：'余数和除数可以一样大。' {pron}说得对吗？"]
    who = CN_NAMES[v % len(CN_NAMES)]
    pron = "她" if who in ("小红", "小丽", "小美") else "他"
    correct = "说得不对，余数必须比除数小"
    q = forms[v % len(forms)].format(who=who, pron=pron)
    sol = ("除法竖式里，每求出一部分商，余数都必须比除数小；"
           "余数等于或超过除数，说明商试小了，还要调大")
    return mk_choice(q, correct,
                     ["说得对，余数可以和除数一样大", correct,
                      "说得不对，余数一定比被除数小"],
                     "想一想商乘除数以后，剩下的数能比除数大吗。",
                     "余数要比除数小，还要小于被除数。",
                     sol, rng)


def t_est_cmp(rng, v, scene):
    """估算值与精确商对照 → 估算与精确值对照 + 判断"""
    forms = ["{who}估算 {a} ÷ {b} 的商大约是 {est}，{pron}估计的商比精确的商（ ）",
             "{who}估算 {a} ÷ {b} 的商大约是 {est}，{pron}的估计比竖式算出的商（ ）",
             "估算 {a} ÷ {b} 的商大约是 {est}，这个估计值比精确的商（ ）",
             "{who}估算 {a} ÷ {b} 的商大约是 {est}，{pron}估计的商比竖式算出的商（ ）"]
    who = CN_NAMES[v % len(CN_NAMES)]
    pron = "她" if who in ("小红", "小丽", "小美") else "他"
    a, b, q, r = pick_case(rng, lo=21, hi=68, q_lo=5, q_hi=20)
    est = a // round10(b)
    if est == q:
        est = q + 1
    exact = a // b
    correct = "偏大" if est > exact else ("偏小" if est < exact else "正好")
    q = forms[v % len(forms)].format(who=who, pron=pron, a=a, b=b, est=est)
    sol = (f"把除数 {b} 看作 {round10(b)} 估算，商大约是 {est}；"
           f"精确计算 {a}÷{b}={exact}……{a % b}，"
           f"估算值比精确的商{correct}")
    return mk_choice(q, correct, ["偏大", "偏小", "正好"],
                     "先估一遍，再用竖式算出精确的商。",
                     "把估算的数和精确的数比一比。",
                     sol, rng)


def t_est_exact(rng, v, scene):
    """估算之后再求精确商 → 估算与精确值对照 + 两步"""
    forms = ["{who}估算 {a} ÷ {b} 时，把除数 {b} 看作最接近的整十数 {b10}，估得商是 {est}。用竖式算出的精确商是（ ）",
             "{who}估算 {a} ÷ {b} 时，把除数看作 {b10}，估得商是 {est}。用竖式算出的精确商是（ ）",
             "把 {a} ÷ {b} 的除数看作最接近的整十数 {b10} 估算，估得商是 {est}。精确的商是（ ）"]
    who = CN_NAMES[v % len(CN_NAMES)]
    for _ in range(4000):
        b = pick_divisor(rng, 21, 68)
        a = rng.randint(120, 999)
        b10 = round10(b)
        est = a // b10
        exact = a // b
        if est != exact and exact >= 2:
            break
    else:
        raise SystemExit("t_est_exact 找不到合适的算例")
    q = forms[v % len(forms)].format(who=who, a=a, b=b, b10=b10, est=est)
    sol = (f"把除数 {b} 看作 {b10} 估算，{a}÷{b10}≈{est}；"
           f"用竖式精确计算 {a}÷{b}={exact}……{a % b}，所以精确的商是 {exact}。")
    return mk("input", q, exact,
              "估算只是估计，精确的商还要用竖式算。",
              "先估出商的大致范围，再算出准确的商。",
              sol)


def t_est_round(rng, v, scene):
    """除数看成哪个整十数更接近精确商 → 估算与精确值对照 + 比较"""
    for _ in range(6000):
        b = pick_divisor(rng, 23, 68)
        b10 = round10(b)
        if b10 == b:
            continue
        balt = b10 - 10 if b10 > b else b10 + 10
        a = rng.randint(150, 900)
        exact = a // b
        e1 = a // b10
        e2 = a // balt
        if abs(e1 - exact) != abs(e2 - exact):
            break
    else:
        raise SystemExit("t_est_round 找不到合适的算例")
    correct = f"看作 {b10} 更接近" if abs(e1 - exact) < abs(e2 - exact) else f"看作 {balt} 更接近"
    q = (f"估算 {a} ÷ {b} 的商时，把除数 {b} 看作 {b10} 或 {balt}，"
         f"用哪个作除数估得的商更接近精确的商？")
    sol = (f"看作 {b10}：{a}÷{b10}={e1}；看作 {balt}：{a}÷{balt}={e2}；"
           f"精确的商是 {exact}，{correct}")
    return mk_choice(q, correct, [f"看作 {b10} 更接近", f"看作 {balt} 更接近"],
                     "两个整十数都试算一次，再和精确的商比较。",
                     "离真正的除数越近，估出来的商越接近。",
                     sol, rng)


def t_three_step(rng, v, scene):
    """三层装箱 → 两步以上推理 + 进一法"""
    forms = ["工厂有 {n} {unit}{noun}，每 {k} {unit}装一袋，每 {s} 袋装一箱。要把这些{noun}全部装进箱子，至少需要（ ）个箱子",
             "仓库有 {n} {unit}{noun}，每 {k} {unit}装一袋，每 {s} 袋装一箱。把这些{noun}全部装进箱子，至少需要（ ）个箱子"]
    for _ in range(4000):
        k = rng.randint(6, 20)
        bags = rng.randint(5, 20)
        s = rng.randint(2, 5)
        if bags % s == 0:
            continue
        n = k * bags
        if n > 999:
            continue
        break
    else:
        raise SystemExit("t_three_step 找不到合适的算例")
    ans = ceil_div(bags, s)
    noun, unit = scene
    q = forms[v % len(forms)].format(n=n, k=k, s=s, noun=noun, unit=unit)
    sol = (f"{n}÷{k}={bags}（袋），{bags}÷{s}={bags // s}……{bags % s}，"
           f"剩下的 {bags % s} 袋还要再装一箱，至少要 {ans} 个箱子。")
    return mk("input", q, ans,
              "先算能装满几袋，再算能装满几箱。",
              "剩下的袋子装不满一箱，也得再要一个箱子。",
              sol)


def t_uniform(rng, v, scene):
    """归一后再分 → 两步以上推理 + 去尾法"""
    for _ in range(4000):
        n = rng.randint(3, 8)
        p = rng.randint(4, 12)
        total = n * p
        m = rng.randint(n + 1, total)
        break
    ans = total // m
    noun, unit = scene
    q = (f"有 {total} {unit}{noun}，先平均分给 {n} 个小组，每组分到 {p} {unit}。"
         f"照这样计算，如果分给 {m} 个小组，每个小组最多能分到（ ）{unit}")
    sol = (f"每组分到 {total}÷{n}＝{p}（{unit}）；"
           f"{total}÷{m}={ans}……{total % m}，"
           f"分不完的可以先剩下，所以每个小组最多分到 {ans} {unit}。")
    return mk("input", q, ans,
              "先求一份是多少，再看平均分给更多小组时能分多少。",
              "分不完的可以先剩下，所以要除到整份。",
              sol)


def t_chain_rev(rng, v, scene):
    """连除倒着推 → 逆向求条件 + 连除"""
    forms = ["学校有 {total} {unit}{noun}，先按每个年级 {c} 个班分成若干个年级，再把每 {b} 本分给一个班。这样分下去一共可以分给（ ）个年级",
             "学校有 {total} {unit}{noun}，先按每个年级 {c} 个班分年级，再把每 {b} 本分给一个班。这样分下去一共可以分给（ ）个年级"]
    for _ in range(4000):
        b = rng.randint(5, 14)
        c = rng.randint(2, 8)
        k = rng.randint(2, 12)
        total = b * c * k
        if total > 999:
            continue
        break
    else:
        raise SystemExit("t_chain_rev 找不到合适的算例")
    ans = total // b // c
    noun, unit = scene
    q = forms[v % len(forms)].format(total=total, c=c, b=b, noun=noun, unit=unit)
    sol = (f"{total}÷{b}={total // b}（个班），"
           f"{total // b}÷{c}={ans}（个年级），一共 {ans} 个年级。")
    return mk("input", q, ans,
              "先算出有多少个班，再算有多少个年级。",
              "从最下面一层往上倒着数。",
              sol)


def t_chain_floor(rng, v, scene):
    """连除倒推 + 剩下的书 → 逆向求条件 + 连除"""
    noun, unit = scene
    for _ in range(4000):
        c = rng.randint(2, 8)          # 每个年级的班数
        p = rng.randint(3, 12)         # 每班分到的本数
        g = rng.randint(2, 9)          # 年级数
        r = rng.randint(1, c * p - 1)   # 没分完的
        total = g * c * p + r
        if total > 999:
            continue
        break
    else:
        raise SystemExit("t_chain_floor 找不到合适的算例")
    ans = g
    q = (f"图书馆有 {total} {unit}{noun}，先平均分给若干个年级，"
         f"每个年级再平均分给 {c} 个班，每个班分到 {p} {unit}，"
         f"还剩下 {r} {unit}没有分完。一共有（ ）个年级")
    sol = (f"每个年级要分给 {c}×{p}＝{c * p}（{unit}），"
           f"分掉的本是 {total}－{r}＝{total - r}（{unit}），"
           f"{total - r}÷{c * p}＝{ans}（个年级），所以一共有 {ans} 个年级。")
    return mk("input", q, ans,
              "先算每个年级分到多少，再倒着求年级数。",
              "用分掉的本数去除以每个年级分到的本数。",
              sol)


def t_rel_move(rng, v, scene):
    """关联条件倒推 + 条件变化 → 关联条件 + 变式对照"""
    forms = ["果园里梨树和桃树一共有 {s} 棵，桃树的棵数是梨树的 {k} 倍。如果再栽 {m} 棵梨树，桃树比梨树多（ ）棵",
             "果园里梨树和桃树一共有 {s} 棵，桃树的棵数是梨树的 {k} 倍。如果再种 {m} 棵梨树，桃树比梨树多（ ）棵",
             "果园里梨树和桃树一共有 {s} 棵，桃树的棵数是梨树的 {k} 倍。如果又栽 {m} 棵梨树，桃树比梨树多（ ）棵"]
    for _ in range(4000):
        x = rng.randint(6, 30)
        k = rng.randint(2, 5)
        s = x * (k + 1)
        m = rng.randint(1, x - 1)
        if m >= 1:
            break
    else:
        raise SystemExit("t_rel_move 找不到合适的算例")
    ans = x * (k - 1) - m
    q = forms[v % len(forms)].format(s=s, k=k, m=m)
    sol = (f"把两种树看成 {k + 1} 份，梨树：{s}÷{k + 1}＝{x}（棵），"
           f"桃树：{x}×{k}＝{x * k}（棵）；再栽 {m} 棵梨树后梨树有 {x + m} 棵，"
           f"桃树比梨树多 {x * k}－{x + m}＝{ans} 棵。")
    return mk("input", q, ans,
              "先找出一种树有多少棵，再看两种树相差几棵。",
              "总数被分成同样多的几份，先求一份是多少。",
              sol)


def t_rel_diff(rng, v, scene):
    """关联条件求相差多少 → 关联条件 + 两步"""
    for _ in range(4000):
        x = rng.randint(6, 30)
        k = rng.randint(2, 5)
        break
    ans = x * (k - 1)
    q = f"果园里梨树有 {x} 棵，桃树的棵数是梨树的 {k} 倍，桃树比梨树多（ ）棵"
    sol = (f"桃树：{x}×{k}＝{x * k}（棵），"
           f"桃树比梨树多 {x * k}－{x}＝{ans} 棵。")
    return mk("input", q, ans,
              "先求出桃树有多少棵，再和梨树比。",
              "求相差多少，用大数减小数。",
              sol)


def t_div_only(rng, v, scene):
    """只把被除数乘几 → 变式对照 + 两步"""
    forms = ["在除法算式 {a} ÷ {b} = {q} …… {r} 中，把被除数乘 {k}，除数不变，新的算式的商是（ ）",
             "把除法算式 {a} ÷ {b} = {q} …… {r} 的被除数乘 {k}（除数不变），新的算式的商是（ ）",
             "在除法算式 {a} ÷ {b} = {q} …… {r} 中，把被除数扩大 {k} 倍，除数不变，新的算式的商是（ ）"]
    for _ in range(4000):
        b = pick_divisor(rng, 13, 45)
        q = rng.randint(3, 12)
        r = rng.randint(1, b - 1)
        a = b * q + r
        k = rng.choice([2, 3, 4, 5])
        if a * k > 999 or r * k < b:
            continue
        break
    else:
        raise SystemExit("t_div_only 找不到合适的算例")
    ans = (a * k) // b
    q = forms[v % len(forms)].format(a=a, b=b, q=q, r=r, k=k)
    sol = (f"被除数变成 {a * k}，除数仍然是 {b}，"
           f"{a * k}÷{b}={ans}……{(a * k) % b}，所以新的商是 {ans}。")
    return mk("input", q, ans,
              "被除数变大了，除数没有变。",
              "把新的被除数写出来再去除数。",
              sol)


def t_split_err(rng, v, scene):
    """拆分除数时算错 → 错因分析 + 两步"""
    who = CN_NAMES[v % len(CN_NAMES)]
    for _ in range(4000):
        f = rng.randint(2, 9)
        g = rng.randint(2, 9)
        b = f * g
        if b < 12 or b > 99 or f == g:
            continue
        quo = rng.randint(3, 20)
        a = b * quo
        if a > 999:
            continue
        v0 = a // g
        wrong = (v0 - 1) // f
        break
    else:
        raise SystemExit("t_split_err 找不到合适的算例")
    q = (f"{who}计算 {a} ÷ {b} 时用拆分除数的方法：{b} = {f} × {g}，"
         f"先算 {a} ÷ {g} 得 {v0}，再把 {v0} 减 1 后除以 {f}，得到 {wrong}。"
         f"{who}错在哪里？正确的商是（ ）")
    sol = (f"拆分除数：{b} = {f} × {g}，先算 {a} ÷ {g} ＝ {v0}，"
           f"再算 {v0} ÷ {f} ＝ {quo}；{who}多减了 1，所以商算成了 {wrong}。"
           f"{a}÷{b}={quo}，正确的商是 {quo}。")
    return mk("input", q, quo,
              "把除数拆开以后，每一步都要算准。",
              "先除以其中一个因数，再除以另一个因数。",
              sol)


def t_check_err(rng, v, scene):
    """验算时余数对不上 → 错因分析 + 验算"""
    who = CN_NAMES[v % len(CN_NAMES)]
    pron = "她" if who in ("小红", "小丽", "小美") else "他"
    a, b, quo, rem = pick_case(rng, lo=14, hi=58, q_lo=4, q_hi=20)
    her_r = (rem + 3) % b
    s = b * quo + her_r
    q = (f"{who}用验算的方法检验 {a} ÷ {b}，{pron}写出商是 {quo}、余数是 {her_r}。"
         f"验算时商×除数＋余数算得 {s}，和被除数不相等。正确的余数应该是（ ）")
    ans = a - b * quo
    sol = (f"验算：商×除数＋余数＝{b}×{quo}＋{her_r}＝{s}，{s}≠{a}，"
           f"说明余数写错了。正确余数是 {a}－{b}×{quo}＝{ans}，"
           f"{a}÷{b}={quo}……{ans}。")
    return mk("input", q, ans,
              "用被除数减去商乘除数，看剩下的数是多少。",
              "余数一定要比除数小。",
              sol)


# ---------------------------------------------------------------- 关卡编排
# 每关 5 道拔高题，5 个不同模板；21 类模板在 15 关之间轮换。
TEMPLATES = {
    "t_trial_err": t_trial_err,
    "t_rem_err": t_rem_err,
    "t_rev_two": t_rev_two,
    "t_rev_min": t_rev_min,
    "t_rev_max": t_rev_max,
    "t_plan_choice": t_plan_choice,
    "t_append_zero": t_append_zero,
    "t_mul_rem": t_mul_rem,
    "t_talk_const": t_talk_const,
    "t_scale_claim": t_scale_claim,
    "t_talk_rem": t_talk_rem,
    "t_est_cmp": t_est_cmp,
    "t_est_exact": t_est_exact,
    "t_est_round": t_est_round,
    "t_three_step": t_three_step,
    "t_uniform": t_uniform,
    "t_chain_rev": t_chain_rev,
    "t_chain_floor": t_chain_floor,
    "t_rel_move": t_rel_move,
    "t_rel_diff": t_rel_diff,
    "t_div_only": t_div_only,
    "t_split_err": t_split_err,
    "t_check_err": t_check_err,
}

PLAN = {
    "u1-1": ["t_talk_const", "t_div_only", "t_rev_two", "t_append_zero", "t_plan_choice"],
    "u1-2": ["t_split_err", "t_rev_min", "t_plan_choice", "t_rev_max", "t_div_only"],
    "u1-3": ["t_trial_err", "t_est_cmp", "t_est_exact", "t_rem_err", "t_talk_rem"],
    "u1-4": ["t_rem_err", "t_trial_err", "t_check_err", "t_rev_two", "t_est_cmp"],
    "u1-5": ["t_three_step", "t_rev_max", "t_plan_choice", "t_split_err", "t_trial_err"],
    "u1-6": ["t_rev_max", "t_rev_min", "t_talk_rem", "t_rem_err", "t_append_zero"],
    "u1-7": ["t_uniform", "t_chain_rev", "t_three_step", "t_chain_floor", "t_rev_min"],
    "u1-8": ["t_rel_move", "t_rel_diff", "t_rev_two", "t_chain_rev", "t_check_err"],
    "u1-9": ["t_check_err", "t_rem_err", "t_rev_min", "t_rev_two", "t_talk_const"],
    "u1-10": ["t_split_err", "t_talk_const", "t_rev_max", "t_append_zero", "t_est_exact"],
    "u1-11": ["t_talk_const", "t_mul_rem", "t_append_zero", "t_div_only", "t_scale_claim"],
    "u1-12": ["t_est_cmp", "t_est_exact", "t_est_round", "t_trial_err", "t_rev_min"],
    "u1-13": ["t_three_step", "t_plan_choice", "t_uniform", "t_rel_move", "t_rev_two"],
    "u1-14": ["t_check_err", "t_split_err", "t_est_cmp", "t_three_step", "t_rev_two"],
    "u1-15": ["t_append_zero", "t_mul_rem", "t_talk_const", "t_rev_max", "t_check_err"],
}

# 每类模板用到的素材（名词 + 量词），让情境贴合关卡主题
SCENE_MAP = {
    ("t_plan_choice", "u1-1"): ("零件", "个"),
    ("t_plan_choice", "u1-2"): ("钉子", "个"),
    ("t_plan_choice", "u1-5"): ("积木", "块"),
    ("t_plan_choice", "u1-13"): ("零件", "个"),
    ("t_three_step", "u1-5"): ("粉笔", "支"),
    ("t_three_step", "u1-7"): ("图书", "本"),
    ("t_three_step", "u1-13"): ("零件", "个"),
    ("t_three_step", "u1-14"): ("糖果", "颗"),
    ("t_uniform", "u1-7"): ("图书", "本"),
    ("t_uniform", "u1-13"): ("照片", "张"),
    ("t_chain_rev", "u1-7"): ("图书", "本"),
    ("t_chain_rev", "u1-8"): ("练习册", "本"),
    ("t_chain_rev", "u1-13"): ("故事书", "本"),
    ("t_chain_floor", "u1-7"): ("图书", "本"),
}
DEFAULT_SCENE = ("零件", "个")

_used = {}


def build(u, rng):
    """u 是关卡 dict，返回 5 道拔高题。"""
    uid = u["id"]
    plan = PLAN.get(uid)
    if not plan:
        raise SystemExit("没有为关卡 " + uid + " 安排拔高题")
    out = []
    for i, tname in enumerate(plan):
        fn = TEMPLATES[tname]
        n = _used.get(tname, 0)
        _used[tname] = n + 1
        scene = SCENE_MAP.get((tname, uid), DEFAULT_SCENE)
        out.append(fn(rng, n, scene))
    return out


# ---------------------------------------------------------------- 独立复算
def _num(pattern, text, groups=1):
    m = re.search(pattern, text)
    if not m:
        return None
    if groups == 1:
        return int(m.group(1))
    return [int(x) for x in m.groups()]


def verify_hard(it):
    """只从题干文本重新解析并独立复算答案；返回 True / False / None（未覆盖）。"""
    q = it.get("q", "")
    a = it.get("a")
    opts = it.get("opts") or []
    expect = None

    m = re.search(r"试商计算 (\d+) ÷ (\d+) 时，把除数 \d+ 看作 \d+ 试商，写出的商是 (\d+)，余数是 (\d+)", q)
    if m:
        x, b, t, r = [int(g) for g in m.groups()]
        if not (r == x - b * t and r >= b):
            return False
        expect = x // b

    if expect is None:
        m = re.search(r"算 (\d+) ÷ (\d+) 时，商写成 (\d+)，余数写成 (\d+)", q)
        if m:
            x, b, qw, rw = [int(g) for g in m.groups()]
            if not (rw == x - b * qw and rw >= b):
                return False
            expect = x // b

    if expect is None:
        m = re.search(r"一个数除以 (\d+)，商是 (\d+)，余数是 (\d+)。"
                      r"(?:这个数除以|再除以|用这个数去除以|这个数再除以) (\d+)", q)
        if m:
            d, quo, r, d2 = [int(g) for g in m.groups()]
            expect = (d * quo + r) // d2

    if expect is None:
        m = re.search(r"除以 (\d+)[^0-9]{0,4}商是 (\d+)[^（]*最小是（ ）", q)
        if m:
            d, quo = [int(g) for g in m.groups()]
            expect = d * quo

    if expect is None:
        m = re.search(r"除以 (\d+)[^0-9]{0,6}商是两位数[^（]*最大是（ ）", q)
        if m:
            d = int(m.group(1))
            expect = d * 100 - 1

    if expect is None:
        m = re.search(r"有 (\d+).{0,6}，方案一每 (\d+).{0,6}装一盒，方案二每 (\d+).{0,6}装一盒", q)
        if m:
            n, m1, m2 = [int(g) for g in m.groups()]
            c1 = ceil_div(n, m1)
            c2 = ceil_div(n, m2)
            expect = "方案一" if c1 < c2 else ("方案二" if c2 < c1 else "一样多")

    if expect is None:
        m = re.search(r"(\d+) ÷ (\d+) = (\d+) …… (\d+)", q)
        if m:
            x, b, quo, r = [int(g) for g in m.groups()]
            if x != b * quo + r:
                return False
            if "末尾添上一个 0" in q:
                expect = (x * 10) // b
            elif "同时乘" in q:
                k = int(re.search(r"同时乘 (\d+)", q).group(1))
                if (x * k) % (b * k) != r * k:
                    return False
                expect = r * k
            elif "被除数乘" in q or "被除数扩大" in q:
                k = int(re.search(r"被除数(?:乘|扩大) (\d+)", q).group(1))
                expect = (x * k) // b
            else:
                return None

    if expect is None:
        m = re.search(r"被除数和除数同时乘 (\d+)，商", q)
        if m:
            k = int(m.group(1))
            expect = f"说得不对，被除数和除数同时乘 {k}，商不变"

    if expect is None:
        m = re.search(r"(\d+) ÷ (\d+) = (\d+) 的被除数和除数同时乘 (\d+) 后，说新的商是 (\d+)", q)
        if m:
            x, b, quo, k, claim = [int(g) for g in m.groups()]
            if x != b * quo or claim != quo * k or (x * k) // (b * k) != quo:
                return False
            expect = quo

    if expect is None:
        if "余数" in q and "一样大" in q:
            expect = "说得不对，余数必须比除数小"

    if expect is None:
        m = re.search(r"(\d+) ÷ (\d+) 的商大约是 (\d+)", q)
        if m:
            x, b, est = [int(g) for g in m.groups()]
            exact = x // b
            expect = "偏大" if est > exact else ("偏小" if est < exact else "正好")

    if expect is None:
        m = re.search(r"(\d+) ÷ (\d+).*?估得商是 (\d+)", q)
        if m:
            x, b, est = [int(g) for g in m.groups()]
            if est != x // round10(b):
                return False
            expect = x // b

    if expect is None:
        m = re.search(r"(\d+) ÷ (\d+)[^（]*看作 (\d+) 或 (\d+)[^（]*更接近", q)
        if m:
            x, b, b10, balt = [int(g) for g in m.groups()]
            exact = x // b
            e1 = x // b10
            e2 = x // balt
            expect = f"看作 {b10} 更接近" if abs(e1 - exact) < abs(e2 - exact) else f"看作 {balt} 更接近"

    if expect is None:
        m = re.search(r"(?:工厂|仓库)有 (\d+).{0,6}，每 (\d+).{0,6}装一袋，每 (\d+) 袋装一箱", q)
        if m:
            n, k, s = [int(g) for g in m.groups()]
            if n % k:
                return False
            expect = ceil_div(n // k, s)

    if expect is None:
        m = re.search(r"有 (\d+).{0,6}，先平均分给 (\d+) 个小组，每组分到 (\d+).{0,6}。照这样计算，如果分给 (\d+) 个小组", q)
        if m:
            total, n, p, m2 = [int(g) for g in m.groups()]
            if total != n * p:
                return False
            expect = total // m2

    if expect is None:
        m = re.search(r"图书馆有 (\d+).{0,6}，先平均分给若干个年级，每个年级再平均分给 (\d+) 个班，"
                      r"每个班分到 (\d+).{0,6}，还剩下 (\d+).{0,6}没有分完", q)
        if m:
            total, c, p, r = [int(g) for g in m.groups()]
            if (total - r) % (c * p):
                return False
            expect = (total - r) // (c * p)

    if expect is None:
        m = re.search(r"学校有 (\d+) 本[^，]*，先按每个年级 (\d+) 个班分[^，]*，再把每 (\d+) 本分给一个班", q)
        if m:
            total, c, b = [int(g) for g in m.groups()]
            if total % b:
                return False
            expect = total // b // c

    if expect is None:
        m = re.search(r"果园里梨树和桃树一共有 (\d+) 棵，桃树的棵数是梨树的 (\d+) 倍[^（]*[再又][栽种] (\d+) 棵梨树", q)
        if m:
            s, k, m2 = [int(g) for g in m.groups()]
            if s % (k + 1):
                return False
            x = s // (k + 1)
            expect = x * (k - 1) - m2

    if expect is None:
        m = re.search(r"果园里梨树有 (\d+) 棵，桃树的棵数是梨树的 (\d+) 倍[^（]*桃树比梨树多", q)
        if m:
            x, k = [int(g) for g in m.groups()]
            expect = x * (k - 1)

    if expect is None:
        m = re.search(r"除法算式 (\d+) ÷ (\d+) = (\d+) …… (\d+)[^（]*把被除数(乘|扩大) (\d+)", q)
        if m:
            x, b, quo, r, k = [int(g) for g in m.groups()]
            if x != b * quo + r:
                return False
            expect = (x * k) // b

    if expect is None:
        m = re.search(r"计算 (\d+) ÷ (\d+) 时用拆分除数的方法：\d+ = (\d+) × (\d+)，[^，]*先算 \d+ ÷ \d+ 得 (\d+)", q)
        if m:
            x, b, f, g, v0 = [int(g) for g in m.groups()]
            if b != f * g or v0 != x // g:
                return False
            expect = x // b

    if expect is None:
        m = re.search(r"检验 (\d+) ÷ (\d+)，[他她]写出商是 (\d+)、余数是 (\d+)。验算时商×除数＋余数算得 (\d+)", q)
        if m:
            x, b, quo, r, s = [int(g) for g in m.groups()]
            if s != b * quo + r or s == x:
                return False
            expect = x - b * quo

    if expect is None:
        return None

    if it.get("type") == "choice":
        if not isinstance(a, int) or not (0 <= a < len(opts)):
            return False
        return opts[a] == expect
    return a == expect


# ---------------------------------------------------------------- 关卡档位整理
def normalize_levels():
    """把每关整理成 4 基础 + 4 中等 + 5 拔高（只改 lv 标签，不动题目内容）。"""
    path = os.path.join(QDIR, UNIT_FILE)
    data = json.load(open(path, encoding="utf-8"))
    changed = 0
    for u in data["books"][0]["units"]:
        items = u["items"]
        l3 = [i for i, it in enumerate(items) if it.get("lv") == 3]
        l2 = [i for i, it in enumerate(items) if it.get("lv") == 2]
        l1 = [i for i, it in enumerate(items) if it.get("lv") == 1]
        hard = list(l3[:5])
        if len(hard) < 5:                      # 原来拔高题不足 5 道，从中等题里补位置
            hard += (l2 + l1)[:5 - len(hard)]
        rest = [i for i in range(len(items)) if i not in hard]
        base = [i for i in rest if items[i].get("lv") == 1][:4]
        if len(base) < 4:                     # 基础题不足，从中等题里提
            for i in rest:
                if len(base) >= 4:
                    break
                if items[i].get("lv") == 2 and i not in base:
                    base.append(i)
        for i, it in enumerate(items):
            new = 3 if i in hard else (1 if i in base else 2)
            if it.get("lv") != new:
                it["lv"] = new
                changed += 1
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("已整理档位：%d 个 lv 标签被调整（4 基础 + 4 中等 + 5 拔高）" % changed)


# ---------------------------------------------------------------- 主流程
def main():
    normalize_levels()
    rewrite_hard(UNIT_FILE, build)
    print("已重写 questions/questions_unit01.json")

    path = os.path.join(QDIR, UNIT_FILE)
    data = json.load(open(path, encoding="utf-8"))
    units = data["books"][0]["units"]
    items = [it for u in units for it in u["items"]]

    # 全单元题干不重复
    seen = {}
    for it in items:
        key = re.sub(r"\s+", "", it["q"])
        if key in seen:
            raise SystemExit("题干重复：%s 与 %s" % (it["id"], seen[key]))
        seen[key] = it["id"]

    hard = [it for it in items if it.get("lv") == 3]
    ok = 0
    bad = []
    for it in hard:
        res = verify_hard(it)
        if res is True:
            ok += 1
        else:
            bad.append((it, res))
    print("拔高题独立复算：通过 %d / %d（未覆盖 %d）" %
          (ok, len(hard), sum(1 for it, r in bad if r is None)))
    for it, r in bad[:10]:
        print("  [FAIL] %s %s 答案=%s" % (it["id"], it["q"], it["a"]))
    if ok != len(hard):
        raise SystemExit("独立复算未全部通过")


if __name__ == "__main__":
    main()
