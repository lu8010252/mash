# -*- coding: utf-8 -*-
r"""上册第 2 单元《周长与面积》拔高档（lv=3）重做脚本。

用法： .\.venv\Scripts\python.exe _gen_up_hard02.py

纪律：
- 只改写 questions/questions_unit02.json 的 5 道拔高题（lv=3），基础/中等题不动。
- 每道拔高题至少命中两条「难度特征」：两步以上推理 / 错因分析 / 方案比较择优 /
  逆向求条件 / 变式对照 / 说理判断 / 估算与精确值对照。
- 只用本单元已有题目体现过的知识点（长方形、正方形的周长与面积，剪拼、拼摆、
  面积单位与进率、估测），不超纲。
- 答案一律由 Python 计算后写入 JSON，不手写答案、不写表达式。
- hint / hint2 一律不含阿拉伯数字。
- 同一关 5 道题是 5 种不同模板；相邻关不撞模板；全单元 47 类模板轮换。
- 脚本末尾用 verify_hard() 只从题干文本重新解析并独立复算每一道拔高题。
"""
import json
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gen_up_hard_common import mk, mk_choice, rewrite_hard, bank_questions  # noqa: E402

UNIT_FILE = "questions_unit02.json"

CM = ("厘米", "平方厘米")
DM = ("分米", "平方分米")
MM = ("米", "平方米")
CTX = {"cm": CM, "dm": DM, "m": MM}

# ======================================================================
# 一、47 类拔高模板（生成器）
# 每个生成器返回：kind/q/a 或 correct+distractors/hint/hint2/sol/mark
# mark 是该模板题干中的唯一标记串，用于 verify_hard 从文本识别模板。
# ======================================================================


def gF1(rng, c):
    """F1 周长与面积都要用（两个量分别用对）"""
    L, A = c
    a = rng.randint(6, 15)
    b = rng.randint(4, 12)
    P = 2 * (a + b)
    S = a * b
    correct = f"花边要 {P} {L}，铺地要 {S} {A}"
    dis = [
        f"花边要 {P} {L}，铺地要 {S} {L}",
        f"花边要 {S} {L}，铺地要 {P} {A}",
        f"花边要 {a + b} {L}，铺地要 {S} {A}",
        f"花边要 {P} {L}，铺地要 {a + b} {A}",
    ]
    q = (f"给一个长 {a} {L}、宽 {b} {L} 的长方形做一圈花边，"
         f"并且把它的内部全部铺上地砖。下面说法正确的是（ ）")
    hint = "做花边和铺地用的量不一样，先分清哪个量管哪件事。"
    hint2 = "围一圈用的是边线的长度，铺满内部用的是面的大小。"
    sol = (f"做花边用的是周长：（{a}＋{b}）×2＝{P}（{L}）；"
           f"铺满内部用的是面积：{a}×{b}＝{S}（{A}）。"
           f"所以花边要 {P} {L}，铺地要 {S} {A}。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "并且把它的内部全部铺上地砖"}


def gF2(rng, c):
    """F2 错因分析：周长只算了一条长加一条宽"""
    L, A = c
    a = rng.randint(6, 15)
    b = rng.randint(4, 12)
    ans = 2 * (a + b)
    q = (f"小华计算一个长 {a} {L}、宽 {b} {L} 的长方形的周长，写成了 {a + b} {L}。"
         f"他错在哪里？正确的周长是（ ）{L}")
    hint = "周长要围一整圈，纸条的长和宽各要数两条。"
    hint2 = "先想围一圈有两条长和两条宽，再把长加宽的结果乘二。"
    sol = (f"周长是围成图形一周的长度，有两条长和两条宽。小华只算了一条长加一条宽，"
           f"漏掉了一半。正确算法：（{a}＋{b}）×2＝{ans}（{L}）。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "小华计算一个长"}


def gF3(rng, c):
    """F3 错因分析：面积用加法算"""
    L, A = c
    a = rng.randint(6, 15)
    b = rng.randint(4, 12)
    ans = a * b
    q = (f"小丽算一个长 {a} {L}、宽 {b} {L} 的长方形的面积时，"
         f"把长和宽加起来算成了 {a + b} {A}。她错在哪里？正确的面积是（ ）{A}")
    hint = "面积是面的大小，不能把两条边加起来。"
    hint2 = "想一想一行摆几个小方格，一列摆几行。"
    sol = (f"面积表示图形所占平面的大小，要用长乘宽去算，不能把长和宽加起来。"
           f"正确算法：{a}×{b}＝{ans}（{A}）。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "小丽算一个长"}


def gF4(rng, c):
    """F4 错因分析：面积单位进率用错"""
    x = rng.randint(2, 9)
    ans = x * 100
    q = (f"把 {x} 平方分米换算成平方厘米，小明按进率是十算，"
         f"得出了 {x * 10} 平方厘米。他这样算对吗？正确的答案是（ ）平方厘米")
    hint = "相邻两个面积单位之间的进率不是十。"
    hint2 = "想一想一个平方分米里面能装多少个平方厘米。"
    sol = (f"平方分米和平方厘米是相邻的面积单位，进率是百，不是十。"
           f"{x} 平方分米＝{x}×100＝{ans} 平方厘米，小明算错了。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "小明按进率是十算"}


def gF5(rng, c):
    """F5 错因分析：剪开后两个小长方形的周长和不是原来的周长"""
    L, A = c
    a = rng.randint(8, 16)
    b = rng.randint(4, 10)
    P = 2 * (a + b)
    ans = P + 2 * b
    q = (f"小明把一个长 {a} {L}、宽 {b} {L} 的长方形，沿一条与宽平行的线剪一刀"
         f"（剪口长 {b} {L}），分成两个小长方形后说“周长和与原来的周长相等”。"
         f"他说的对吗？两个小长方形的周长和是（ ）{L}")
    hint = "剪开以后，剪口的两条边也要算进周长里。"
    hint2 = "先算原来长方形的周长，再加上多出来的那两条剪口边。"
    sol = (f"原来的周长＝（{a}＋{b}）×2＝{P}（{L}）。剪开以后，两个小长方形多出一条剪口的"
           f"两条边，剪口长 {b} {L}，所以周长和＝{P}＋{b}＋{b}＝{ans}（{L}）。"
           f"面积没有变，还是 {a * b}（{A}）。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "沿一条与宽平行的线剪一刀"}


def gF6(rng, c):
    """F6 逆向：周长和一条边 → 另一条边 → 面积"""
    L, A = c
    b = rng.randint(3, 9)
    a = rng.randint(b + 2, b + 12)
    P = 2 * (a + b)
    ans = b * a
    q = f"一个长方形的周长是 {P} {L}，长是 {a} {L}，它的面积是（ ）{A}"
    hint = "周长的一半，正好是一条长加一条宽。"
    hint2 = "先用周长的一半减去长求出宽，再用长乘宽求面积。"
    sol = (f"周长的一半是一条长加一条宽：{P}÷2＝{P // 2}（{L}）。"
           f"宽＝{P // 2}－{a}＝{b}（{L}）。面积＝{a}×{b}＝{ans}（{A}）。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "一个长方形的周长是"}


def gF7(rng, c):
    """F7 逆向：面积和一条边 → 另一条边 → 周长"""
    L, A = c
    a = rng.randint(4, 14)
    b = rng.randint(3, 10)
    S = a * b
    ans = 2 * (a + b)
    q = f"一个长方形的面积是 {S} {A}，长是 {a} {L}，它的周长是（ ）{L}"
    hint = "用面积去除以长，就能得到宽。"
    hint2 = "求出宽以后，再把长和宽加起来乘二。"
    sol = f"宽＝{S}÷{a}＝{b}（{L}）。周长＝（{a}＋{b}）×2＝{ans}（{L}）。"
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "一个长方形的面积是"}


def gF8(rng, c):
    """F8 逆向：正方形周长 → 边长 → 面积"""
    L, A = c
    s = rng.randint(4, 15)
    P = 4 * s
    ans = s * s
    q = f"一个正方形的周长是 {P} {L}，它的面积是（ ）{A}"
    hint = "正方形的四条边一样长。"
    hint2 = "先用周长求出边长，再用边长乘边长求面积。"
    sol = (f"正方形四条边一样长，边长＝{P}÷4＝{s}（{L}）。"
           f"面积＝{s}×{s}＝{ans}（{A}）。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "一个正方形的周长是"}


def gF9(rng, c):
    """F9 逆向：正方形面积 → 边长 → 周长"""
    L, A = c
    s = rng.randint(4, 13)
    S = s * s
    ans = 4 * s
    q = f"一个正方形的面积是 {S} {A}，它的周长是（ ）{L}"
    hint = "面积就是两个相同的边长相乘。"
    hint2 = "先找出哪两个相同的数相乘正好是这个面积，再求周长。"
    sol = (f"因为 {s}×{s}＝{S}（{A}），所以边长是 {s} {L}。"
           f"周长＝{s}×4＝{ans}（{L}）。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "一个正方形的面积是"}


def gF10(rng, c):
    """F10 方案比较：一根铁丝围长方形有几种围法，哪种面积最大"""
    L, A = c
    s = rng.choice([11, 12, 13, 14])
    P = 2 * s
    n = s // 2
    ba = (s + 1) // 2
    bb = s // 2
    correct = f"一共有 {n} 种围法，其中长 {ba} {L}、宽 {bb} {L} 时面积最大"
    dis = [
        f"一共有 {n + 1} 种围法，其中长 {ba} {L}、宽 {bb} {L} 时面积最大",
        f"一共有 {n} 种围法，其中长 {ba} {L}、宽 {bb} {L} 时面积最小",
        f"一共有 {n} 种围法，长和宽越接近面积反而越小",
    ]
    q = (f"用一根长 {P} {L} 的铁丝围成一个长方形（长和宽都取整{L}）。"
         f"下面说法正确的是（ ）")
    hint = "先算出长与宽的和，再看宽最小能取到几。"
    hint2 = "铁丝长度固定时，长和宽越接近围出的面积越大。"
    sol = (f"围成的长方形周长是 {P} {L}，所以长＋宽＝{P}÷2＝{s}（{L}）。"
           f"宽最小取一{L}、且宽不大于长，共有 {n} 种围法。"
           f"周长一定时，长和宽越接近面积越大，所以长 {ba} {L}、宽 {bb} {L} 时面积最大，"
           f"这时面积是 {ba * bb}（{A}）。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "的铁丝围成一个长方形（长和宽都取整"}


def gF11(rng, c):
    """F11 方案比较：同样长的铁丝围正方形还是长方形"""
    L, A = c
    sq_side = rng.randint(5, 11)
    P = 4 * sq_side
    a2 = sq_side + 1
    b2 = sq_side - 1
    sa = sq_side * sq_side
    ra = a2 * b2
    correct = (f"两种图形的周长都是 {P} {L}，正方形面积 {sa} {A}，"
               f"长方形面积 {ra} {A}，正方形的面积大")
    dis = [
        f"两种图形的周长不同，正方形的周长是 {P + 4} {L}",
        f"两种图形的面积相等，都是 {sa} {A}",
        f"正方形面积 {sa} {A}，长方形面积 {ra} {A}，长方形的面积大",
    ]
    q = (f"用一根长 {P} {L} 的铁丝，可以围成一个正方形，"
         f"也可以围成一个长 {a2} {L}、宽 {b2} {L} 的长方形。下面说法正确的是（ ）")
    hint = "两种图形用的铁丝一样长，先比周长再比面积。"
    hint2 = "周长一样时，长和宽越接近的图形面积越大。"
    sol = (f"围正方形时每条边是 {P}÷4＝{sq_side}（{L}），面积是 {sa}（{A}）；"
           f"围长方形时长与宽是 {a2} {L} 和 {b2} {L}，面积是 {ra}（{A}）。"
           f"两种图形周长都是 {P} {L}，周长相同时越接近正方形面积越大，"
           f"所以正方形的面积大。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "也可以围成一个长"}


def gF12(rng, c):
    """F12 方案比较：两种方砖哪种铺得省"""
    L, A = c
    s1 = rng.choice([2, 4])
    s2 = 1
    k = rng.choice([2, 3, 4])
    a = s1 * k
    b = s1 * k * rng.choice([1, 2])
    n1 = (a // s1) * (b // s1)
    n2 = (a // s2) * (b // s2)
    correct = f"小明用得少，他要用 {n1} 块，小红要用 {n2} 块"
    dis = [
        f"小红用得少，她要用 {n2} 块，小明要用 {n1} 块",
        f"两个人用得一样多，都要用 {n1} 块",
        f"小明用得少，他要用 {n1 + 1} 块，小红要用 {n2} 块",
    ]
    q = (f"用方砖铺一个长 {a} {L}、宽 {b} {L} 的长方形地面。小明用边长 {s1} {L} 的方砖，"
         f"小红用边长 {s2} {L} 的方砖，两人都能正好铺满。谁用的砖少（ ）")
    hint = "先算教室地面有多大，再看每块砖能盖多大。"
    hint2 = "砖块越大，需要的块数就越少。"
    sol = (f"要铺的地面面积＝{a}×{b}＝{a * b}（{A}）。"
           f"小明每块砖是 {s1}×{s1}＝{s1 * s1}（{A}），要 {a * b}÷{s1 * s1}＝{n1}（块）；"
           f"小红每块砖是 {s2}×{s2}＝{s2 * s2}（{A}），要 {a * b}÷{s2 * s2}＝{n2}（块）。"
           f"所以小明用得少。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "都能正好铺满。谁用的砖少"}


def gF13(rng, c):
    """F13 方案比较：两种测周长的方法量的是同一个量"""
    L, A = c
    a = rng.randint(6, 15)
    b = rng.randint(4, 12)
    P = 2 * (a + b)
    correct = f"两次量的是同一个量，都是花坛的周长 {P} {L}"
    dis = [
        "两次量的不是同一个量，小红量的是面积",
        f"两次量的结果不一样，说明小明量的那一次错了",
        f"两次量的都是周长，可是周长只能是 {P // 2} {L}",
    ]
    q = (f"小明用细线绕一个长 {a} {L}、宽 {b} {L} 的长方形花坛一周后拉直，"
         f"量得 {P} {L}；小红用尺子分别量出四条边再相加，也得 {P} {L}。"
         f"下面说法正确的是（ ）")
    hint = "想一想绕线和量四条边，量的都是哪一部分。"
    hint2 = "绕线拉直的长度就是图形一周的长度，和把四条边加起来一样。"
    sol = (f"小明用细线绕一周拉直，量到的正是图形一周的长度；"
           f"小红把四条边加起来，量的也是这一圈。"
           f"长方形周长＝（{a}＋{b}）×2＝{P}（{L}），所以两次量的是同一个量。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "小红用尺子分别量出四条边再相加"}


def gF14(rng, c):
    """F14 变式对照：一条边加长，周长和面积各变多少"""
    L, A = c
    a = rng.randint(6, 14)
    b = rng.randint(4, 11)
    dP = 2 * a
    dS = a * b
    correct = f"周长多 {dP} {L}，面积多 {dS} {A}"
    dis = [
        f"周长多 {dS} {L}，面积多 {dP} {A}",
        f"周长多 {dP} {A}，面积多 {dS} {L}",
        f"周长不变，面积多 {dS} {A}",
    ]
    q = (f"一个长 {a} {L}、宽 {b} {L} 的长方形，把长扩大到原来的两倍，宽不变。"
         f"下面说法正确的是（ ）")
    hint = "长变成了原来的两倍，宽没有变，两个量都要重新算。"
    hint2 = "先算原来的周长和面积，再算新的，最后看各多了多少。"
    sol = (f"原来周长＝（{a}＋{b}）×2＝{2 * (a + b)}（{L}），原来面积＝{a}×{b}＝{a * b}（{A}）。"
           f"新长＝{a}×2＝{2 * a}（{L}），新周长＝（{2 * a}＋{b}）×2＝{2 * (2 * a + b)}（{L}），"
           f"新面积＝{2 * a}×{b}＝{2 * a * b}（{A}）。"
           f"所以周长多 {dP} {L}，面积多 {dS} {A}。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "把长扩大到原来的两倍"}


def gF15(rng, c):
    """F15 变式对照：正方形边长扩到几倍，周长和面积各是多少"""
    L, A = c
    a = rng.randint(3, 9)
    k = rng.choice([2, 3, 4])
    p = 4 * a * k
    s = (a * k) ** 2
    correct = f"新正方形的周长是 {p} {L}，面积是 {s} {A}"
    dis = [
        f"新正方形的周长是 {p} {A}，面积是 {s} {L}",
        f"新正方形的周长是 {4 * a} {L}，面积是 {a * a * k} {A}",
        f"新正方形的周长是 {p} {L}，面积还是 {a * a} {A}",
    ]
    q = f"一个正方形的边长是 {a} {L}，把边长扩大到原来的 {k} 倍。下面说法正确的是（ ）"
    hint = "边长变了以后，周长和面积都要用新的边长重新算。"
    hint2 = "面积是边长乘边长，边长变了就要连着乘两次。"
    sol = (f"新边长＝{a}×{k}＝{a * k}（{L}）。"
           f"新周长＝{a * k}×4＝{p}（{L}）。"
           f"新面积＝{a * k}×{a * k}＝{s}（{A}）。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "把边长扩大到原来的"}


def gF16(rng, c):
    """F16 变式对照：剪去一个角，周长不变面积变小"""
    L, A = c
    a = rng.randint(10, 18)
    b = rng.randint(7, 12)
    c2 = rng.randint(2, a - 3)
    d = rng.randint(2, b - 2)
    if c2 == 2 and d == 2:
        d = 3
    P = 2 * (a + b)
    cut = c2 * d
    correct = f"剩下的图形周长还是 {P} {L}，面积减少了 {cut} {A}"
    dis = [
        f"剩下的图形周长是 {P - 2 * min(c2, d)} {L}，面积减少了 {cut} {A}",
        f"剩下的图形周长还是 {P} {L}，面积减少了 {c2 + d} {A}",
        f"剩下的图形周长是 {P + 2 * min(c2, d)} {L}，面积减少了 {cut} {A}",
    ]
    q = (f"一个长 {a} {L}、宽 {b} {L} 的长方形，从一个角上剪去一个长 {c2} {L}、"
         f"宽 {d} {L} 的小长方形。下面说法正确的是（ ）")
    hint = "从角上剪掉一块，有两条边变短，又多出两条一样长的边。"
    hint2 = "剪掉的角上，那两条新边正好补上变短的两条边。"
    sol = (f"原来周长＝（{a}＋{b}）×2＝{P}（{L}），原来面积＝{a}×{b}＝{a * b}（{A}）。"
           f"剪掉一个角后，长变成 {a - c2 + d} {L}，宽变成 {b - d + c2} {L}，"
           f"周长仍是 {P} {L}；面积减少 {c2}×{d}＝{cut}（{A}）。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "的小长方形。下面说法正确的是"}


def gF17(rng, c):
    """F17 变式对照：中间剪去缺口，周长变长面积变小"""
    L, A = c
    a = rng.randint(10, 18)
    b = rng.randint(7, 12)
    c2 = rng.randint(2, min(5, a - 4))
    d = rng.randint(2, b - 2)
    if c2 == 2 * d:
        c2 += 1
    P = 2 * (a + b)
    cut = c2 * d
    correct = f"剩下的图形周长是 {P + 2 * d} {L}，面积减少了 {cut} {A}"
    dis = [
        f"剩下的图形周长是 {P} {L}，面积减少了 {cut} {A}",
        f"剩下的图形周长是 {P + 2 * d} {A}，面积减少了 {cut} {L}",
        f"剩下的图形周长是 {P + c2} {L}，面积减少了 {cut} {A}",
    ]
    q = (f"一个长 {a} {L}、宽 {b} {L} 的长方形，从一条长边的中间剪去一个长 {c2} {L}、"
         f"深 {d} {L} 的缺口。下面说法正确的是（ ）")
    hint = "剪出缺口以后，边界上多出两条竖着的边。"
    hint2 = "先算原来长方形的周长，再加上多出来的那两条边。"
    sol = (f"原来周长＝（{a}＋{b}）×2＝{P}（{L}），原来面积＝{a}×{b}＝{a * b}（{A}）。"
           f"剪出缺口以后多出两条 {d} {L} 的边，周长＝{P}＋{d}＋{d}＝{P + 2 * d}（{L}）；"
           f"面积减少 {c2}×{d}＝{cut}（{A}）。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "从一条长边的中间剪去一个长"}


def gF18(rng, c):
    """F18 说理判断：周长相等的两个长方形面积不一定相等"""
    L, A = c
    b = rng.randint(3, 8)
    a = rng.randint(b + 2, b + 8)
    b2 = b + rng.randint(1, 3)
    a2 = a + b - b2
    P = 2 * (a + b)
    s1 = a * b
    s2 = a2 * b2
    if s1 == s2 or a2 <= b2:
        b2 = b + 1
        a2 = a + b - b2
        s2 = a2 * b2
    correct = f"不对，它们的面积分别是 {s1} {A} 和 {s2} {A}，并不相等"
    dis = [
        "对，周长相等就说明长和宽的和一样，面积也就一样",
        f"不对，它们的面积分别是 {s1} {A} 和 {s1} {A}，是一样的",
        f"不对，它们的面积分别是 {s1} {A} 和 {s2} {A}，周长越小的面积越小",
    ]
    q = (f"两个长方形，一个长 {a} {L}、宽 {b} {L}，另一个长 {a2} {L}、宽 {b2} {L}，"
         f"它们的周长都是 {P} {L}。小红说“它们的面积一定相等”。她说得对吗？"
         f"下面说法正确的是（ ）")
    hint = "周长一样，只说明长与宽的和一样。"
    hint2 = "把两个长方形的面积分别算出来比一比。"
    sol = (f"第一个长方形面积＝{a}×{b}＝{s1}（{A}），"
           f"第二个长方形面积＝{a2}×{b2}＝{s2}（{A}）。"
           f"两个长方形的周长确实都是 {P} {L}，可是面积并不相等，"
           f"所以小红说错了。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "小红说“它们的面积一定相等”"}


def gF19(rng, c):
    """F19 说理判断：剪拼以后面积会不会变"""
    L, A = c
    a = rng.randint(6, 15)
    b = rng.randint(4, 12)
    S = a * b
    correct = f"面积不变，还是 {S} {A}；形状变了，周长可能变长也可能变短"
    dis = [
        f"面积会变小，剪开以后两块之间空出了 {a} {L}",
        "面积会变大，拼起来以后比原来更紧凑了",
        f"面积不变，还是 {S} {A}，可是周长一定变短",
    ]
    q = (f"把一个长 {a} {L}、宽 {b} {L} 的长方形剪一刀，分成两块后再拼成别的形状。"
         f"下面说法正确的是（ ）")
    hint = "剪开只是把图形分开，拼起来又是原来的那些部分。"
    hint2 = "想一想拼好以后占的地方和原来有没有多出来或少掉。"
    sol = (f"剪开再拼，图形占的地方没有多也没有少，所以面积不变，"
           f"还是 {a}×{b}＝{S}（{A}）。剪口变成了外轮廓，"
           f"周长可能变长也可能变短，要按新的轮廓重新算。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "分成两块后再拼成别的形状"}


def gF20(rng, c):
    """F20 说理判断：同样多的小正方形拼法不同，周长不一定相同"""
    L, A = c
    n = rng.choice([9, 16, 25])
    a = rng.choice([2, 3, 4])
    side = int(math.isqrt(n))
    S = n * a * a
    p_sq = 4 * side * a
    p_strip = 2 * (n * a + a)
    correct = (f"两种拼法的面积都是 {S} {A}，周长却不同，"
               f"拼成正方形是 {p_sq} {L}，拼成长条是 {p_strip} {L}")
    dis = [
        f"两种拼法的面积和周长都相同，都是 {p_sq} {L}",
        f"两种拼法周长相同，都是 {p_sq} {L}，只是形状不一样",
        f"两种拼法面积不同，拼得越散面积越大",
    ]
    q = (f"用 {n} 个边长 {a} {L} 的小正方形，拼成一个大正方形和拼成一条长条"
         f"（每排只摆一个）。下面说法正确的是（ ）")
    hint = "小正方形一样多，面积就一样；周长看的是外轮廓。"
    hint2 = "拼成正方形时每边的小正方形个数一样多，拼成长条时外轮廓更长。"
    sol = (f"拼成正方形：每边 {side} 个，边长 {side * a} {L}，周长 {p_sq} {L}；"
           f"拼成长条：长 {n * a} {L}、宽 {a} {L}，周长 {p_strip} {L}。"
           f"两种拼法的面积都是 {n}×{a * a}＝{S}（{A}），周长却不一样。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "拼成一个大正方形和拼成一条长条"}


def gF21(rng, c):
    """F21 估算与精确值对照：估得偏大还是偏小"""
    L, A = c
    a = rng.randint(8, 16)
    b = rng.randint(6, 14)
    ea = a + rng.choice([-2, -1, 1, 2])
    eb = b + rng.choice([-2, -1, 1, 2])
    act = a * b
    est = ea * eb
    if est == act:
        est = act - 1
    diff = abs(act - est)
    if est < act:
        correct = (f"估得偏小，估的是 {est} {A}，实际是 {act} {A}，相差 {diff} {A}")
        dis = [
            f"估得偏小，估的是 {est} {A}，实际是 {act} {A}，相差 {act} {A}",
            f"估得偏大，估的是 {est} {A}，实际是 {act} {A}，相差 {diff} {A}",
            f"估得正好，实际面积就是 {est} {A}",
        ]
    else:
        correct = (f"估得偏大，估的是 {est} {A}，实际是 {act} {A}，相差 {diff} {A}")
        dis = [
            f"估得偏大，估的是 {est} {A}，实际是 {act} {A}，相差 {act} {A}",
            f"估得偏小，估的是 {est} {A}，实际是 {act} {A}，相差 {diff} {A}",
            f"估得正好，实际面积就是 {est} {A}",
        ]
    q = (f"一块长方形菜地长大约 {ea} {L}、宽大约 {eb} {L}，小丽估它的面积大约是 {est} {A}。"
         f"后来量得长是 {a} {L}、宽是 {b} {L}。下面说法正确的是（ ）")
    hint = "先算出准确的面积，再和估的数比一比。"
    hint2 = "估的数和准确的数谁大谁小，差了多少。"
    sol = (f"准确的面积＝{a}×{b}＝{act}（{A}），估的面积是 {est}（{A}），"
           f"两者相差 {act}－{est}＝{diff}（{A}）。"
           f"估的数{'偏小' if est < act else '偏大'}，说明估测只能得到大概的结果。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "后来量得长是"}


def gF22(rng, c):
    """F22 估算与精确值对照：用步子估测后再和实际比"""
    L, A = c
    s = rng.choice([5, 6])
    n = rng.randint(6, 9)
    m = rng.randint(4, 7)
    L1 = n * s
    W1 = m * s
    est = L1 * W1
    a = L1 + rng.randint(1, 3)
    b = W1 + rng.randint(1, 3)
    act = a * b
    ans = act - est
    q = (f"小丽用步子量一块长方形菜地：长走了 {n} 步，每步大约 {s} {L}；"
         f"宽走了 {m} 步。她估的面积是 {est} {A}，后来量得长 {a} {L}、宽 {b} {L}。"
         f"估的和实际的相差（ ）{A}")
    hint = "先把步子换成长和宽，再和准确的面积比一比。"
    hint2 = "估的面积偏小的时候，用实际面积减去估的面积。"
    sol = (f"每步约 {s} {L}，长约 {n}×{s}＝{L1}（{L}），宽约 {m}×{s}＝{W1}（{L}），"
           f"估的面积约 {L1}×{W1}＝{est}（{A}）。"
           f"实际面积＝{a}×{b}＝{act}（{A}）。"
           f"相差 {act}－{est}＝{ans}（{A}），估的比实际小一些。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "长走了"}


def gF23(rng, c):
    """F23 组合图形周长：凸字形的外轮廓"""
    L, A = c
    a = rng.randint(8, 16)
    b = rng.randint(3, 7)
    d = rng.randint(2, 5)
    ans = 2 * (a + b + d)
    q = (f"把一个长 {a} {L}、宽 {b} {L} 的长方形和另一个长 {a} {L}、宽 {d} {L} 的长方形，"
         f"按同一个长度方向上下拼在一起，下面的一块更宽。拼成的图形外轮廓的周长是（ ）{L}")
    hint = "沿着图形的外轮廓走一圈，内部的边不算。"
    hint2 = "上面窄的那一块多出两条竖边，要算进去。"
    sol = (f"原来长方形的周长＝（{a}＋{b}）×2＝{2 * (a + b)}（{L}），"
           f"拼成的图形比它多出两条 {d} {L} 的边。"
           f"沿外轮廓走一圈：下面一条长 {a} {L}，上面一条长 {a} {L}，"
           f"左右两条高都是 {b}＋{d}＝{b + d}（{L}）。"
           f"周长＝{a}＋{a}＋（{b}＋{d}）×2＝{ans}（{L}）。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "按同一个长度方向上下拼在一起"}


def gF24(rng, c):
    """F24 组合图形面积：剪去一块后的面积"""
    L, A = c
    a = rng.randint(10, 18)
    b = rng.randint(7, 12)
    c2 = rng.randint(2, a - 3)
    d = rng.randint(2, b - 2)
    ans = a * b - c2 * d
    q = (f"一个长 {a} {L}、宽 {b} {L} 的长方形，从一个角上剪去一个长 {c2} {L}、"
         f"宽 {d} {L} 的小长方形。剩下这个图形的面积是（ ）{A}")
    hint = "剩下的面积等于原来的面积减去剪掉的那一块。"
    hint2 = "先算整块长方形的面积，再算剪掉的小长方形的面积。"
    sol = (f"原来面积＝{a}×{b}＝{a * b}（{A}），"
           f"剪掉的小长方形面积＝{c2}×{d}＝{c2 * d}（{A}），"
           f"剩下的是 {a * b}－{c2 * d}＝{ans}（{A}）。"
           f"从角上剪掉一块，周长没有变，面积变小了。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "剩下这个图形的面积是"}


def gF25(rng, c):
    """F25 逆向换算：平方厘米换算成平方米"""
    x = rng.randint(2, 9)
    ans = x
    q = f"把 {x * 10000} 平方厘米换算成平方米，是（ ）平方米"
    hint = "平方米比平方厘米大，换算时要连着换两次。"
    hint2 = "平方厘米先换成平方分米，再换成平方米。"
    sol = (f"1 平方分米＝100 平方厘米，1 平方米＝100 平方分米，"
           f"所以 1 平方米＝10000 平方厘米。"
           f"{x * 10000} 平方厘米＝{x * 10000}÷100＝{x * 100} 平方分米"
           f"＝{x * 100}÷100＝{ans} 平方米。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "换算成平方米，是"}


def gF26(rng, c):
    """F26 单位辨析：周长与面积的单位不能用错"""
    L, A = c
    a = rng.randint(6, 15)
    b = rng.randint(4, 12)
    P = 2 * (a + b)
    S = a * b
    correct = f"周长要用长度单位，写成 {P} {L}；面积要用 {A}，是 {S} {A}"
    dis = [
        f"周长也可以用 {A} 作单位，写成 {S} {A}",
        f"面积也可以用 {L} 作单位，写成 {S} {L}",
        f"周长和面积的单位可以换着写，写成 {P} {A} 也不算错",
    ]
    q = (f"小马虎把一个长 {a} {L}、宽 {b} {L} 的长方形的周长写成了“面积是 {S} {A}”。"
         f"下面说法正确的是（ ）")
    hint = "周长和面积表示的意义不同，单位也不能互相换着写。"
    hint2 = "先算真正的周长，再看看该用哪个单位。"
    sol = (f"这个长方形的周长＝（{a}＋{b}）×2＝{P}（{L}），"
           f"面积＝{a}×{b}＝{S}（{A}）。"
           f"周长是围一圈的长度，要用长度单位；面积是面的大小，要用 {A}，"
           f"两个量的单位不能互相换着写。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "小马虎把一个长"}


def gF27(rng, c):
    """F27 拼摆：两种拼法的周长相差多少"""
    L, A = c
    n = rng.choice([9, 16, 25])
    a = rng.choice([2, 3, 4])
    side = int(math.isqrt(n))
    p_sq = 4 * side * a
    p_strip = 2 * (n * a + a)
    ans = p_strip - p_sq
    q = (f"把 {n} 个边长 {a} {L} 的小正方形拼成一个大正方形，"
         f"又把这 {n} 个小正方形排成一条长条。两种拼法的周长相差（ ）{L}")
    hint = "分别算出两种拼法的周长，再比一比。"
    hint2 = "拼成正方形时每边的小正方形个数一样多，拼成长条时外轮廓更长。"
    sol = (f"拼成正方形：每边 {side} 个，边长 {side * a} {L}，周长 {p_sq} {L}；"
           f"拼成长条：长 {n * a} {L}、宽 {a} {L}，周长 {p_strip} {L}。"
           f"相差 {p_strip}－{p_sq}＝{ans}（{L}）。"
           f"两种拼法的小正方形一样多，所以面积一样，只有周长不一样。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "又把这"}


def gF28(rng, c):
    """F28 周长最短的拼法：用同样多的小正方形"""
    L, A = c
    n = rng.choice([9, 16, 25])
    a = rng.choice([2, 3, 4])
    side = int(math.isqrt(n))
    ans = 4 * side * a
    q = f"用 {n} 个边长 {a} {L} 的小正方形，拼成周长最短的图形，这个图形的周长是（ ）{L}"
    hint = "同样多的正方形，拼得越接近正方形，外轮廓越短。"
    hint2 = "先想每边能摆几个小正方形，再乘小正方形的边长。"
    sol = (f"同样多的小正方形，拼成正方形时外轮廓最短。{n} 个能摆成每边 {side} 个的大正方形，"
           f"边长 {side * a} {L}，周长 {side * a}×4＝{ans}（{L}），"
           f"面积是 {n * a * a}（{A}）。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "拼成周长最短的图形"}


def gF29(rng, c):
    """F29 用小正方形铺满：需要多少个"""
    L, A = c
    a = rng.randint(5, 13)
    b = rng.randint(4, 11)
    ans = a * b
    q = f"一个长 {a} {L}、宽 {b} {L} 的长方形，用边长 1 {L} 的小正方形铺满，一共需要（ ）个"
    hint = "沿着长摆一摆能摆几个，沿着宽又能摆几行。"
    hint2 = "每行的小正方形个数乘行数，就是需要的小正方形个数。"
    sol = (f"沿长摆 {a} 个，沿宽摆 {b} 行，一共需要 {a}×{b}＝{ans}（个），"
           f"这个长方形的面积是 {ans}（{A}）。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "的小正方形铺满，一共需要"}


def gF30(rng, c):
    """F30 数格子求面积"""
    L, A = c
    n = rng.randint(12, 36)
    q = f"一个图形用边长 1 {L} 的小正方形铺满，一共铺了 {n} 个，这个图形的面积是（ ）{A}"
    hint = "一个小正方形表示一个平方单位。"
    hint2 = "铺了几个小正方形，面积就是几个平方单位。"
    sol = f"每个小正方形的面积是 1（{A}），铺了 {n} 个，所以这个图形的面积是 {n}（{A}）。"
    return {"kind": "input", "q": q, "a": n, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "一共铺了"}


def gF31(rng, c):
    """F31 实际问题：每平方米要多少"""
    L, A = c
    a = rng.randint(5, 13)
    b = rng.randint(4, 10)
    k = rng.choice([2, 3, 4])
    ans = a * b * k
    q = (f"一块长方形菜地长 {a} {L}、宽 {b} {L}，如果每平方米收白菜 {k} 千克，"
         f"这块地一共可以收白菜（ ）千克")
    hint = "先求出这块地的面积，再乘每平方米的产量。"
    hint2 = "总面积乘上每平方米的收成，就是总的产量。"
    sol = (f"菜地面积＝{a}×{b}＝{a * b}（{A}），"
           f"一共收白菜 {a * b}×{k}＝{ans}（千克）。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "每平方米收白菜"}


def gF32(rng, c):
    """F32 实际问题：四周留出小路，中间那块有多大"""
    L, A = c
    t = rng.choice([1, 2])
    a = rng.randint(10, 18)
    b = rng.randint(9, 16)
    if a - 2 * t < 3 or b - 2 * t < 3:
        b = b + 4
    ans = (a - 2 * t) * (b - 2 * t)
    q = (f"一个长方形花坛长 {a} {L}、宽 {b} {L}，四周留出一样宽的小路，"
         f"小路的宽是 {t} {L}。花坛的面积是（ ）{A}")
    hint = "小路在四周各占去一段，先算里面的长和宽。"
    hint2 = "长和宽各减去两边小路占的宽度，就是里面的长和宽。"
    sol = (f"里面的长＝{a}－{t}×2＝{a - 2 * t}（{L}），"
           f"里面的宽＝{b}－{t}×2＝{b - 2 * t}（{L}），"
           f"花坛面积＝{a - 2 * t}×{b - 2 * t}＝{ans}（{A}）。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "四周留出一样宽的小路"}


def gF33(rng, c):
    """F33 变式对照：周长不变时拉长，面积反而变小"""
    L, A = c
    a = rng.randint(9, 16)
    b = rng.randint(6, 12)
    d = rng.randint(1, b - 3)
    P = 2 * (a + b)
    ans = (a + d) * (b - d)
    q = (f"一个长方形长 {a} {L}、宽 {b} {L}。把它拉长 {d} {L}，同时把宽缩短 {d} {L}，"
         f"周长仍然保持 {P} {L} 不变。这时它的面积是（ ）{A}")
    hint = "周长没变，说明长与宽的和没变，可是长与宽的差变大了。"
    hint2 = "算出新的长和宽，再用新长乘新宽。"
    sol = (f"原来面积＝{a}×{b}＝{a * b}（{A}）。"
           f"新长＝{a}＋{d}＝{a + d}（{L}），新宽＝{b}－{d}＝{b - d}（{L}），"
           f"新面积＝{a + d}×{b - d}＝{ans}（{A}），"
           f"比原来少了 {a * b - ans}（{A}）。"
           f"周长不变时，长和宽越接近面积越大，拉长以后反而变小。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "把它拉长"}


def gF34(rng, c):
    """F34 展开比较：把边展开成线段比周长"""
    L, A = c
    a = rng.randint(6, 15)
    b = rng.randint(4, 12)
    c2 = rng.randint(5, 14)
    d = rng.randint(4, 11)
    p1 = 2 * (a + b)
    p2 = 2 * (c2 + d)
    if p1 == p2:
        c2 = c2 + 1
        p2 = 2 * (c2 + d)
    correct = (f"第一个图形的周长是 {p1} {L}，第二个是 {p2} {L}，"
               f"第一个周长比第二个长 {abs(p1 - p2)} {L}")
    dis = [
        f"第一个图形的周长是 {p2} {L}，第二个是 {p1} {L}",
        f"两个图形的周长一样长，展开只是为了看得清楚",
        f"第一个图形的周长是 {p1} {L}，第二个是 {p2} {L}，相差 {p1 + p2} {L}",
    ]
    q = (f"把两个长方形的边依次展开在同一条直线上，第一个展开后长 {p1} {L}，"
         f"第二个长 {p2} {L}。下面说法正确的是（ ）")
    hint = "边展开成的线段有多长，图形的周长就是多长。"
    hint2 = "再把两个线段的长度比一比。"
    sol = (f"第一个长方形周长＝（{a}＋{b}）×2＝{p1}（{L}），"
           f"第二个长方形周长＝（{c2}＋{d}）×2＝{p2}（{L}）。"
           f"展开后线段长的那个周长就长，"
           f"第一个比第二个长 {abs(p1 - p2)}（{L}）。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "依次展开在同一条直线上"}


def gF35(rng, c):
    """F35 展开逆推：知道周长和两条边，求另外两条边"""
    L, A = c
    b = rng.randint(4, 10)
    a = rng.randint(b + 2, b + 10)
    x = rng.randint(3, 9)
    y = rng.randint(3, 9)
    P = 2 * (a + b)
    if (P - x - y) % 2 != 0 or P - x - y <= 0:
        y = y + 1
    ans = (P - x - y) // 2
    q = (f"一个长方形的边依次展开后是一条长 {P} {L} 的线段，其中一条边长 {x} {L}，"
         f"和它相对的那条边长 {y} {L}，另外两条边长（ ）{L}")
    hint = "长方形的周长里有两条这样的边，先把它们去掉。"
    hint2 = "剩下的两条边一样长，再平分成两份。"
    sol = (f"展开后的线段长就是周长＝{P}（{L}）。"
           f"已知的两条边一共 {x}＋{y}＝{x + y}（{L}），"
           f"另外两条边一共 {P}－{x}－{y}＝{P - x - y}（{L}），"
           f"它们一样长，每条是 {P - x - y}÷2＝{ans}（{L}）。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "展开后是一条长"}


def gF36(rng, c):
    """F36 展开后线段一样长，但面积不一定相等"""
    L, A = c
    b = rng.randint(3, 8)
    a = rng.randint(b + 2, b + 8)
    b2 = b + rng.randint(1, 3)
    a2 = a + b - b2
    P = 2 * (a + b)
    s1 = a * b
    s2 = a2 * b2
    if s1 == s2:
        b2 = b + 1
        a2 = a + b - b2
        s2 = a2 * b2
    correct = (f"两个图形的周长都是 {P} {L}，可是面积分别是 {s1} {A} 和 {s2} {A}，"
               f"并不相等")
    dis = [
        "周长相同，面积也一定相同",
        f"两个图形的面积都是 {s1} {A}",
        f"第二个图形的面积是 {s1} {A}，比第一个大",
    ]
    q = (f"把两个长方形的边展开成同样长的线段，都是 {P} {L}。"
         f"一个长 {a} {L}、宽 {b} {L}，另一个长 {a2} {L}、宽 {b2} {L}。"
         f"下面说法正确的是（ ）")
    hint = "线段一样长只说明周长一样，面积还要分别算。"
    hint2 = "把两个长方形的面积分别算出来再比较。"
    sol = (f"第一个长方形面积＝{a}×{b}＝{s1}（{A}），"
           f"第二个长方形面积＝{a2}×{b2}＝{s2}（{A}）。"
           f"两个长方形的周长确实都是 {P} {L}，面积却不相等，"
           f"所以周长相同不能说明面积相同。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "展开成同样长的线段"}


def gF37(rng, c):
    """F37 绕线测量：细线剪成两段量，反求周长"""
    L, A = c
    l1 = rng.randint(18, 30)
    diff = rng.choice([2, 4, 6, 8])
    l2 = l1 - diff
    ans = l1 + l2
    q = (f"小明用细线绕一个长方形花坛一周，把细线拉直后剪成两段来量，"
         f"两段的长度相差 {diff} {L}，其中长的一段长 {l1} {L}。"
         f"这个花坛的周长是（ ）{L}")
    hint = "短的一段比长的一段少的长度，正好是相差的那个数。"
    hint2 = "两段合起来的长度就是图形一周的长度。"
    sol = (f"短的一段＝{l1}－{diff}＝{l2}（{L}），"
           f"两段合起来就是花坛一周的长度：{l1}＋{l2}＝{ans}（{L}）。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "把细线拉直后剪成两段来量"}


def gF38(rng, c):
    """F38 平方分米：算出面积再换算成平方厘米"""
    a = rng.randint(4, 12)
    b = rng.randint(3, 9)
    S = a * b
    ans = S * 100
    q = f"一块长方形玻璃长 {a} 分米、宽 {b} 分米，它的面积是 {S} 平方分米，合（ ）平方厘米"
    hint = "平方分米比平方厘米大，换算时要乘进率。"
    hint2 = "相邻两个面积单位之间的进率是一百。"
    sol = (f"面积＝{a}×{b}＝{S}（平方分米）。"
           f"1 平方分米＝100 平方厘米，所以 {S} 平方分米＝{S}×100＝{ans} 平方厘米。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "合（ ）平方厘米"}


def gF39(rng, c):
    """F39 平方米：算出面积再换算成平方分米"""
    a = rng.randint(4, 12)
    b = rng.randint(3, 9)
    S = a * b
    ans = S * 100
    q = f"一间教室长 {a} 米、宽 {b} 米，它的面积是 {S} 平方米，合（ ）平方分米"
    hint = "平方米比平方分米大，换算时要乘进率。"
    hint2 = "相邻两个面积单位之间的进率是一百。"
    sol = (f"面积＝{a}×{b}＝{S}（平方米）。"
           f"1 平方米＝100 平方分米，所以 {S} 平方米＝{S}×100＝{ans} 平方分米。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "合（ ）平方分米"}


def gF40(rng, c):
    """F40 估算与精确值对照：两种估法哪一种更可靠"""
    L, A = c
    a = rng.randint(9, 16)
    b = rng.randint(6, 13)
    ea = a + rng.choice([-2, -1, 1, 2])
    eb = b + rng.choice([-2, -1, 1, 2])
    act = a * b
    est = ea * eb
    if est == act:
        est = act - 2
    diff = abs(act - est)
    correct = (f"小丽先量再算更可靠，估的 {est} {A} 与实际的 {act} {A} 相差 {diff} {A}")
    dis = [
        f"小明把长宽看成整十数更可靠，估的 {est} {A} 就是准确的面积",
        f"两种方法得到的都是准确面积，实际面积就是 {est} {A}",
        "估得偏小或偏大都不要紧，估的结果和实际一定相同",
    ]
    q = (f"小明估一块长方形菜地的面积，把长看作 {ea} {L}、宽看作 {eb} {L}，"
         f"估出 {est} {A}；小丽先量得长 {a} {L}、宽 {b} {L}，算出 {act} {A}。"
         f"下面说法正确的是（ ）")
    hint = "可靠的结果要有测量和计算作依据。"
    hint2 = "先看谁的方法有测量依据，再看两个数相差多少。"
    sol = (f"小明只是把长宽看成约数再相乘，估的是 {est}（{A}）；"
           f"小丽先测量再计算，得到 {act}（{A}），两个数相差 {diff}（{A}）。"
           f"所以小丽先量再算的方法更可靠。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "小丽先量得长"}


def gF41(rng, c):
    """F41 校园估测：两种方法谁更可靠"""
    L, A = c
    L1 = rng.choice([8, 9, 10, 11])
    W1 = rng.choice([6, 7, 8])
    est = L1 * W1
    est2 = est + rng.choice([-8, -6, 6, 8])
    if est2 <= 0:
        est2 = est + 5
    correct = (f"小明先量再算有依据，估得约 {est} {A} 比较可靠；"
               f"小红的 {est2} {A} 只是凭感觉，可能不准")
    dis = [
        f"小红目测一下更快，凭感觉估的 {est2} {A} 更准",
        f"两种估法的结果不同，说明小丽的估测方法有问题",
        f"估出来的都是准确的，实际面积就是 {est} {A}",
    ]
    q = (f"在校园里估测教室的面积，小明用步子量出长约 {L1} {L}、宽约 {W1} {L}，"
         f"算出面积约 {est} {A}；小红只是看一眼，说大约 {est2} {A}。"
         f"下面说法正确的是（ ）")
    hint = "可靠的结果要有测量和计算作依据。"
    hint2 = "先量再算和只凭感觉，哪一种更让人信服。"
    sol = (f"小明先量出长约 {L1} {L}、宽约 {W1} {L}，再算出面积约 {L1}×{W1}＝{est}（{A}），"
           f"有测量和计算作依据；小红只是凭感觉，{est2}（{A}）可能不准。"
           f"所以小明的方法更可靠。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "小红只是看一眼，说大约"}


def gF42(rng, c):
    """F42 校园估测：估的值和实际值差多少"""
    L, A = c
    a = rng.choice([10, 12, 15, 20])
    b = rng.choice([6, 8, 10])
    ea = a + rng.choice([-1, 1])
    eb = b + rng.choice([-1, 1])
    est = ea * eb
    act = a * b
    if est >= act:
        ea = a - 1
        est = ea * eb
    ans = act - est
    q = (f"校园里有一块长方形花圃，小丽量得长约 {ea} {L}、宽约 {eb} {L}，"
         f"估出面积约 {est} {A}；后来用尺子量得长 {a} {L}、宽 {b} {L}。"
         f"估的和实际的相差（ ）{A}")
    hint = "估的面积和实际面积相减就是相差的数。"
    hint2 = "先算出实际面积，再和估的面积比一比。"
    sol = (f"估的面积＝{ea}×{eb}＝{est}（{A}），"
           f"实际面积＝{a}×{b}＝{act}（{A}），"
           f"相差 {act}－{est}＝{ans}（{A}），说明估测偏小。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "估出面积约"}


def gF43(rng, c):
    """F43 错因分析：周长和面积两个量都写错"""
    L, A = c
    a = rng.randint(6, 15)
    b = rng.randint(4, 12)
    P = 2 * (a + b)
    S = a * b
    correct = (f"面积应该是 {a}×{b}＝{S} {A}，周长应该是（{a}＋{b}）×2＝{P} {L}，"
               f"他把周长和面积弄混了")
    dis = [
        f"面积应该是 {a}×{b}＝{S} {A}，周长是 {a + b} {L}，周长少算了一条边",
        f"面积是 {a + b} {A}，周长应该是 {P} {L}，只有面积算错了",
        f"面积是 {a + b} {A}，周长是 {a + b} {L}，两个量都算对了",
    ]
    q = (f"小明说“一个长 {a} {L}、宽 {b} {L} 的长方形，面积是 {a + b} {A}，"
         f"周长是 {a + b} {L}”。他错在哪里？下面说法正确的是（ ）")
    hint = "面积用长乘宽，周长用长加宽再乘二。"
    hint2 = "先分别算出这两个量，再和小明写的比一比。"
    sol = (f"面积＝{a}×{b}＝{S}（{A}），周长＝（{a}＋{b}）×2＝{P}（{L}）。"
           f"小明把周长和面积都写成了长加宽的结果，还把单位也用混了。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "他错在哪里？下面说法正确的是"}


def gF44(rng, c):
    """F44 拼摆：三种拼法比较周长"""
    L, A = c
    n = 16
    a = rng.choice([2, 3])
    r = n // 2
    side = int(math.isqrt(n))
    S = n * a * a
    p_sq = 4 * side * a
    p_two = 2 * (r + 2) * a
    p_strip = 2 * (n * a + a)
    correct = (f"三种拼法的面积都是 {S} {A}，周长分别是 {p_sq} {L}、{p_two} {L}、"
               f"{p_strip} {L}，拼成正方形周长最短")
    dis = [
        f"三种拼法的面积不一样，越拼得开面积越大",
        f"三种拼法周长相同，都是 {p_sq} {L}",
        f"拼成长条时周长最短，是 {p_strip} {L}",
    ]
    q = (f"用 {n} 个边长 {a} {L} 的小正方形，拼成一个大正方形、两排各 {r} 个的长方形，"
         f"还有一条长条（每排摆一个）。下面说法正确的是（ ）")
    hint = "小正方形一样多，面积就一样；周长看的是外轮廓。"
    hint2 = "分别算出三种拼法的边长，再算周长。"
    sol = (f"拼成正方形：每边 {side} 个，周长 {side * a}×4＝{p_sq} {L}；"
           f"两排各 {r} 个：长 {r * a} {L}、宽 {2 * a} {L}，周长 {p_two} {L}；"
           f"一条长条：长 {n * a} {L}、宽 {a} {L}，周长 {p_strip} {L}。"
           f"三种拼法面积都是 {S}（{A}），拼成正方形时周长最短。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "还有一条长条（每排摆一个）"}


def gF45(rng, c):
    """F45 方案比较择优：周长一定的篱笆围什么形状面积最大"""
    L, A = c
    P = 4 * rng.randint(6, 12)
    half = P // 2
    side = half // 2
    ans = side
    q = (f"用 {P} {L} 的篱笆围一个长方形（长和宽都取整{L}），"
         f"要使围出的面积最大，长应该是（ ）{L}")
    hint = "篱笆的长就是长方形的周长，先想长与宽的和。"
    hint2 = "周长一定时，长和宽越接近面积越大。"
    sol = (f"篱笆的长就是长方形的周长，长＋宽＝{P}÷2＝{half}（{L}）。"
           f"周长一定时，长和宽越接近面积越大，所以长＝宽＝{half}÷2＝{side}（{L}），"
           f"这时围出的面积是 {side * side}（{A}），最大。")
    return {"kind": "input", "q": q, "a": ans, "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "的篱笆围一个长方形"}


def gF46(rng, c):
    """F46 周长最短的拼法：哪种拼法周长最短"""
    L, A = c
    n = 36
    a = rng.choice([2, 3])
    r = n // 2
    side = int(math.isqrt(n))
    p_sq = 4 * side * a
    p_strip = 2 * (n * a + a)
    p_two = 2 * (r + 2) * a
    correct = f"拼成大正方形，周长是 {p_sq} {L}"
    dis = [
        f"拼成一条长条，周长是 {p_strip} {L}",
        f"拼成两排各{r}个的长方形，周长是 {p_two} {L}",
    ]
    q = (f"用 {n} 个边长 {a} {L} 的小正方形拼成图形，下面哪种拼法的周长最短（ ）")
    hint = "同样的面积，形状越接近正方形，外轮廓越短。"
    hint2 = "算出每种拼法外轮廓的长短再比较。"
    sol = (f"拼成正方形：每边 {side} 个，周长 {side * a}×4＝{p_sq} {L}；"
           f"拼成一条长条：周长 {p_strip} {L}；"
           f"拼成两排各{r}个的长方形：周长 {p_two} {L}。"
           f"所以拼成大正方形时周长最短。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "下面哪种拼法的周长最短"}


def gF47(rng, c):
    """F47 剪拼成正方形：周长变短、面积不变"""
    L, A = c
    s = rng.choice([4, 6, 8])
    a = 2 * s
    b = s // 2
    S = a * b
    P = 2 * (a + b)
    p_new = 4 * s
    correct = (f"面积不变，还是 {S} {A}；周长从 {P} {L} 变成 {p_new} {L}，确实变短了")
    dis = [
        f"面积会变小，变成 {S // 4 if S % 4 == 0 else S // 2} {A}",
        f"周长不会变，还是 {P} {L}",
        f"面积会变大，变成 {S * 2} {A}",
    ]
    q = (f"一个长 {a} {L}、宽 {b} {L} 的长方形，剪拼成一个周长更短的正方形"
         f"（剪拼以后面积不变）。下面说法正确的是（ ）")
    hint = "剪拼只改变形状，不改变占的地方有多少。"
    hint2 = "先算原来的周长和面积，再算剪成的正方形的周长。"
    sol = (f"原来的面积＝{a}×{b}＝{S}（{A}），周长＝（{a}＋{b}）×2＝{P}（{L}）。"
           f"剪成的正方形边长是 {s} {L}，周长 {s}×4＝{p_new}（{L}），比 {P} {L} 短；"
           f"面积仍然是 {S}（{A}）。")
    return {"kind": "choice", "q": q, "correct": correct, "distractors": dis,
            "hint": hint, "hint2": hint2, "sol": sol,
            "mark": "剪拼成一个周长更短的正方形"}


FAM = {
    "F1": gF1, "F2": gF2, "F3": gF3, "F4": gF4, "F5": gF5, "F6": gF6, "F7": gF7,
    "F8": gF8, "F9": gF9, "F10": gF10, "F11": gF11, "F12": gF12, "F13": gF13,
    "F14": gF14, "F15": gF15, "F16": gF16, "F17": gF17, "F18": gF18, "F19": gF19,
    "F20": gF20, "F21": gF21, "F22": gF22, "F23": gF23, "F24": gF24, "F25": gF25,
    "F26": gF26, "F27": gF27, "F28": gF28, "F29": gF29, "F30": gF30, "F31": gF31,
    "F32": gF32, "F33": gF33, "F34": gF34, "F35": gF35, "F36": gF36, "F37": gF37,
    "F38": gF38, "F39": gF39, "F40": gF40, "F41": gF41, "F42": gF42, "F43": gF43,
    "F44": gF44, "F45": gF45, "F46": gF46, "F47": gF47,
}


# ======================================================================
# 二、独立复算：只从题干文本重新解析并复算，不复用出题时的变量
# ======================================================================


def _nums(s):
    return [int(x) for x in re.findall(r"\d+", s)]


def _all(q, pat):
    return [int(m.group(1)) for m in re.finditer(pat, q)]


def _first(q, pat):
    m = re.search(pat, q)
    return int(m.group(1)) if m else None


def _lu(q):
    """题干里跟在数字后面的长度单位（只看数字紧跟的那个单位，避免被别的词干扰）"""
    m = re.search(r"\d+\s*(厘米|分米|米)", q)
    return m.group(1) if m else None


def _au(q):
    """题干里跟在数字后面的面积单位"""
    m = re.search(r"\d+\s*平方(厘米|分米|米)", q)
    return ("平方" + m.group(1)) if m else None


def _ok_input(it, val):
    if it.get("type") != "input":
        return False
    a = it.get("a")
    if not isinstance(a, (int, float)) or isinstance(a, bool):
        return False
    if abs(float(a) - float(val)) > 1e-9:
        return False
    # 解析里必须能看到这个答案
    return re.search(r"\d", str(it.get("sol", ""))) is not None and str(int(val)) in it.get("sol", "")


def _tight(p):
    """给模式里的数字加左右边界，避免用小数字命中大数字（如 8 命中 128）。
    花括号里的量词保持原样，免得把 {0,6} 改坏。"""
    parts = re.split(r"(\{[^}]*\})", p)
    out = []
    for i, seg in enumerate(parts):
        if i % 2 == 1:
            out.append(seg)
        else:
            out.append(re.sub(r"\d+",
                              lambda m: r"(?<!\d)" + m.group(0) + r"(?!\d)", seg))
    return "".join(out)


def _ok_choice(it, pats):
    """标记项必须满足全部条件，且只有它满足（保证正确项唯一）"""
    opts = it.get("opts") or []
    a = it.get("a")
    if not opts or not isinstance(a, int) or not (0 <= a < len(opts)):
        return False
    tight = [_tight(p) for p in pats]
    hits = [i for i, o in enumerate(opts)
            if all(re.search(p, o) for p in tight)]
    return hits == [a]


def _rect(q):
    """从题干里取长方形的 长 / 宽"""
    a = _first(q, r"一个长\s*(\d+)")
    if a is None:
        a = _first(q, r"长\s*(\d+)")
    ws = _all(q, r"宽\s*(\d+)")
    return a, (ws[0] if ws else None), ws


def vF1(it):
    q = it["q"]
    a, b, _ = _rect(q)
    L = _lu(q)
    P = 2 * (a + b)
    S = a * b
    return _ok_choice(it, [rf"花边要\s*{P}\s*{re.escape(L)}",
                            rf"铺地要\s*{S}\s*平方(厘米|分米|米)"])


def vF2(it):
    a, b, _ = _rect(it["q"])
    return _ok_input(it, 2 * (a + b))


def vF3(it):
    a, b, _ = _rect(it["q"])
    return _ok_input(it, a * b)


def vF4(it):
    x = _first(it["q"], r"把\s*(\d+)")
    wrong = _first(it["q"], r"得出了\s*(\d+)")
    if x is None or wrong != x * 10:
        return False
    return _ok_input(it, x * 100)


def vF5(it):
    q = it["q"]
    a, b, ws = _rect(q)
    cut = _first(q, r"剪口长\s*(\d+)")
    if cut is None or cut != b:
        return False
    P = 2 * (a + b)
    return _ok_input(it, P + 2 * b)


def vF6(it):
    q = it["q"]
    P = _first(q, r"周长是\s*(\d+)")
    a = _first(q, r"，长是\s*(\d+)")
    if P is None or a is None or P % 2:
        return False
    w = P // 2 - a
    if w <= 0:
        return False
    return _ok_input(it, w * a)


def vF7(it):
    q = it["q"]
    S = _first(q, r"面积是\s*(\d+)")
    a = _first(q, r"，长是\s*(\d+)")
    if S is None or a is None or S % a:
        return False
    return _ok_input(it, 2 * (a + S // a))


def vF8(it):
    P = _first(it["q"], r"周长是\s*(\d+)")
    if P is None or P % 4:
        return False
    s = P // 4
    return _ok_input(it, s * s)


def vF9(it):
    S = _first(it["q"], r"面积是\s*(\d+)")
    if S is None:
        return False
    s = int(math.isqrt(S))
    if s * s != S:
        return False
    return _ok_input(it, 4 * s)


def vF10(it):
    q = it["q"]
    P = _first(q, r"一根长\s*(\d+)")
    L = _lu(q)
    if P is None or P % 2:
        return False
    s = P // 2
    n = s // 2
    ba = (s + 1) // 2
    bb = s // 2
    return _ok_choice(it, [rf"{n}\s*种围法",
                            rf"长\s*{ba}\s*{re.escape(L)}",
                            rf"宽\s*{bb}\s*{re.escape(L)}",
                            "面积最大"])


def vF11(it):
    q = it["q"]
    P = _first(q, r"一根长\s*(\d+)")
    a2 = _first(q, r"长\s*(\d+)\s*\S+?、宽\s*(\d+)")
    a2 = _first(q, r"围成一个长\s*(\d+)")
    b2 = _first(q, r"、宽\s*(\d+)")
    L = _lu(q)
    if P is None or a2 is None or b2 is None or P % 4:
        return False
    sq = P // 4
    if 2 * (a2 + b2) != P:
        return False
    sa = sq * sq
    ra = a2 * b2
    return _ok_choice(it, [rf"周长都是\s*{P}\s*{re.escape(L)}",
                            rf"正方形面积\s*{sa}\s*平方",
                            rf"长方形面积\s*{ra}\s*平方",
                            "正方形的面积大"])


def vF12(it):
    q = it["q"]
    a = _first(q, r"长\s*(\d+)")
    b = _first(q, r"宽\s*(\d+)")
    s1 = _first(q, r"小明用边长\s*(\d+)")
    s2 = _first(q, r"小红用边长\s*(\d+)")
    if None in (a, b, s1, s2) or a % s1 or b % s1 or a % s2 or b % s2:
        return False
    n1 = (a // s1) * (b // s1)
    n2 = (a // s2) * (b // s2)
    return _ok_choice(it, ["小明用得少", rf"{n1}\s*块", rf"小红要用\s*{n2}\s*块"])


def vF13(it):
    q = it["q"]
    P = _first(q, r"量得\s*(\d+)")
    L = _lu(q)
    if P is None:
        return False
    return _ok_choice(it, [rf"都是.{{0,6}}周长", rf"{P}\s*{re.escape(L)}"])


def vF14(it):
    q = it["q"]
    a, b, _ = _rect(q)
    L = _lu(q)
    dP = 2 * a
    dS = a * b
    return _ok_choice(it, [rf"周长多\s*{dP}\s*{re.escape(L)}",
                            rf"面积多\s*{dS}\s*平方"])


def vF15(it):
    q = it["q"]
    a = _first(q, r"边长是\s*(\d+)")
    k = _first(q, r"扩大到原来的\s*(\d+)")
    L = _lu(q)
    if a is None or k is None:
        return False
    p = 4 * a * k
    s = (a * k) ** 2
    return _ok_choice(it, [rf"周长是\s*{p}\s*{re.escape(L)}",
                            rf"面积是\s*{s}\s*平方"])


def vF16(it):
    q = it["q"]
    a = _first(q, r"一个长\s*(\d+)")
    ws = _all(q, r"宽\s*(\d+)")
    c2 = _first(q, r"剪去一个长\s*(\d+)")
    if len(ws) < 2:
        return False
    b, d = ws[0], ws[1]
    L = _lu(q)
    P = 2 * (a + b)
    cut = c2 * d
    return _ok_choice(it, [rf"周长还是\s*{P}\s*{re.escape(L)}",
                            rf"面积减少了\s*{cut}\s*平方"])


def vF17(it):
    q = it["q"]
    a = _first(q, r"一个长\s*(\d+)")
    ws = _all(q, r"宽\s*(\d+)")
    c2 = _first(q, r"剪去一个长\s*(\d+)")
    d = _first(q, r"深\s*(\d+)")
    if len(ws) < 1 or c2 is None or d is None:
        return False
    b = ws[0]
    L = _lu(q)
    P = 2 * (a + b)
    cut = c2 * d
    return _ok_choice(it, [rf"周长是\s*{P + 2 * d}\s*{re.escape(L)}",
                            rf"面积减少了\s*{cut}\s*平方"])


def vF18(it):
    q = it["q"]
    a = _first(q, r"一个长\s*(\d+)")
    a2 = _first(q, r"另一个长\s*(\d+)")
    ws = _all(q, r"宽\s*(\d+)")
    P = _first(q, r"周长都是\s*(\d+)")
    if len(ws) < 2 or None in (a, a2, P):
        return False
    b, b2 = ws[0], ws[1]
    if 2 * (a + b) != P or 2 * (a2 + b2) != P:
        return False
    s1 = a * b
    s2 = a2 * b2
    if s1 == s2:
        return False
    return _ok_choice(it, ["不对", rf"{s1}\s*平方", rf"{s2}\s*平方", "并不相等"])


def vF19(it):
    a, b, _ = _rect(it["q"])
    S = a * b
    return _ok_choice(it, ["面积不变", rf"{S}\s*平方", "周长可能变长也可能变短"])


def vF20(it):
    q = it["q"]
    n = _first(q, r"用\s*(\d+)\s*个边长")
    a = _first(q, r"边长\s*(\d+)")
    L = _lu(q)
    if n is None or a is None:
        return False
    side = int(math.isqrt(n))
    if side * side != n:
        return False
    S = n * a * a
    p_sq = 4 * side * a
    p_strip = 2 * (n * a + a)
    return _ok_choice(it, [rf"面积都是\s*{S}\s*平方",
                            rf"{p_sq}\s*{re.escape(L)}",
                            rf"{p_strip}\s*{re.escape(L)}",
                            "周长却不同"])


def vF21(it):
    q = it["q"]
    ea = _first(q, r"长大约\s*(\d+)")
    eb = _first(q, r"宽大约\s*(\d+)")
    est = _first(q, r"大约是\s*(\d+)")
    a = _first(q, r"量得长是\s*(\d+)")
    b = _first(q, r"宽是\s*(\d+)")
    if None in (ea, eb, est, a, b):
        return False
    act = a * b
    diff = abs(act - est)
    word = "偏小" if est < act else "偏大"
    return _ok_choice(it, [rf"估得{word}", rf"{est}\s*平方",
                            rf"{act}\s*平方", rf"相差\s*{diff}\s*平方"])


def vF22(it):
    q = it["q"]
    n = _first(q, r"长走了\s*(\d+)")
    s = _first(q, r"每步大约\s*(\d+)")
    m = _first(q, r"宽走了\s*(\d+)")
    est = _first(q, r"估的面积是\s*(\d+)")
    a = _first(q, r"量得长\s*(\d+)")
    b = _first(q, r"、宽\s*(\d+)")
    if None in (n, s, m, est, a, b):
        return False
    if n * s * m * s != est:
        return False
    act = a * b
    return _ok_input(it, act - est)


def vF23(it):
    q = it["q"]
    a = _first(q, r"一个长\s*(\d+)")
    ws = _all(q, r"宽\s*(\d+)")
    if len(ws) < 2 or a is None:
        return False
    b, d = ws[0], ws[1]
    return _ok_input(it, 2 * (a + b + d))


def vF24(it):
    q = it["q"]
    a = _first(q, r"一个长\s*(\d+)")
    ws = _all(q, r"宽\s*(\d+)")
    c2 = _first(q, r"剪去一个长\s*(\d+)")
    if len(ws) < 2 or None in (a, c2):
        return False
    b, d = ws[0], ws[1]
    return _ok_input(it, a * b - c2 * d)


def vF25(it):
    x = _first(it["q"], r"把\s*(\d+)")
    if x is None or x % 10000:
        return False
    return _ok_input(it, x // 10000)


def vF26(it):
    q = it["q"]
    a, b, _ = _rect(q)
    L = _lu(q)
    P = 2 * (a + b)
    S = a * b
    return _ok_choice(it, ["周长要用长度单位", rf"{P}\s*{re.escape(L)}",
                            r"面积要用\s*平方", rf"{S}\s*平方"])


def vF27(it):
    q = it["q"]
    n = _first(q, r"把\s*(\d+)\s*个边长")
    a = _first(q, r"边长\s*(\d+)")
    if n is None or a is None:
        return False
    side = int(math.isqrt(n))
    if side * side != n:
        return False
    p_sq = 4 * side * a
    p_strip = 2 * (n * a + a)
    return _ok_input(it, p_strip - p_sq)


def vF28(it):
    q = it["q"]
    n = _first(q, r"用\s*(\d+)\s*个边长")
    a = _first(q, r"边长\s*(\d+)")
    if n is None or a is None:
        return False
    side = int(math.isqrt(n))
    if side * side != n:
        return False
    return _ok_input(it, 4 * side * a)


def vF29(it):
    a, b, _ = _rect(it["q"])
    return _ok_input(it, a * b)


def vF30(it):
    n = _first(it["q"], r"铺了\s*(\d+)")
    if n is None:
        return False
    return _ok_input(it, n)


def vF31(it):
    q = it["q"]
    a = _first(q, r"长\s*(\d+)")
    b = _first(q, r"宽\s*(\d+)")
    k = _first(q, r"每平方米收白菜\s*(\d+)")
    if None in (a, b, k):
        return False
    return _ok_input(it, a * b * k)


def vF32(it):
    q = it["q"]
    a = _first(q, r"长\s*(\d+)")
    b = _first(q, r"宽\s*(\d+)")
    t = _first(q, r"小路的宽是\s*(\d+)")
    if None in (a, b, t) or a - 2 * t <= 0 or b - 2 * t <= 0:
        return False
    return _ok_input(it, (a - 2 * t) * (b - 2 * t))


def vF33(it):
    q = it["q"]
    a = _first(q, r"长\s*(\d+)")
    b = _first(q, r"宽\s*(\d+)")
    d = _first(q, r"拉长\s*(\d+)")
    P = _first(q, r"保持\s*(\d+)")
    if None in (a, b, d, P):
        return False
    if 2 * (a + b) != P or b - d <= 0:
        return False
    return _ok_input(it, (a + d) * (b - d))


def vF34(it):
    q = it["q"]
    p1 = _first(q, r"第一个展开后长\s*(\d+)")
    p2 = _first(q, r"第二个长\s*(\d+)")
    L = _lu(q)
    if p1 is None or p2 is None or p1 == p2:
        return False
    return _ok_choice(it, [rf"第一个图形的周长是\s*{p1}\s*{re.escape(L)}",
                            rf"第二个是\s*{p2}\s*{re.escape(L)}",
                            rf"长\s*{abs(p1 - p2)}\s*{re.escape(L)}"])


def vF35(it):
    q = it["q"]
    P = _first(q, r"是一条长\s*(\d+)")
    x = _first(q, r"其中一条边长\s*(\d+)")
    y = _first(q, r"相对的那条边长\s*(\d+)")
    if None in (P, x, y):
        return False
    if (P - x - y) <= 0 or (P - x - y) % 2:
        return False
    return _ok_input(it, (P - x - y) // 2)


def vF36(it):
    q = it["q"]
    P = _first(q, r"都是\s*(\d+)")
    a = _first(q, r"一个长\s*(\d+)")
    a2 = _first(q, r"另一个长\s*(\d+)")
    ws = _all(q, r"宽\s*(\d+)")
    L = _lu(q)
    if len(ws) < 2 or None in (P, a, a2):
        return False
    b, b2 = ws[0], ws[1]
    if 2 * (a + b) != P or 2 * (a2 + b2) != P:
        return False
    s1 = a * b
    s2 = a2 * b2
    if s1 == s2:
        return False
    return _ok_choice(it, [rf"周长都是\s*{P}\s*{re.escape(L)}",
                            rf"{s1}\s*平方", rf"{s2}\s*平方", "并不相等"])


def vF37(it):
    q = it["q"]
    l1 = _first(q, r"长的一段长\s*(\d+)")
    diff = _first(q, r"相差\s*(\d+)")
    if l1 is None or diff is None or diff >= l1:
        return False
    return _ok_input(it, 2 * l1 - diff)


def vF38(it):
    q = it["q"]
    a = _first(q, r"长\s*(\d+)")
    b = _first(q, r"宽\s*(\d+)")
    S = _first(q, r"面积是\s*(\d+)")
    if None in (a, b, S) or a * b != S:
        return False
    return _ok_input(it, S * 100)


def vF39(it):
    q = it["q"]
    a = _first(q, r"长\s*(\d+)")
    b = _first(q, r"宽\s*(\d+)")
    S = _first(q, r"面积是\s*(\d+)")
    if None in (a, b, S) or a * b != S:
        return False
    return _ok_input(it, S * 100)


def vF40(it):
    q = it["q"]
    ea = _first(q, r"把长看作\s*(\d+)")
    eb = _first(q, r"宽看作\s*(\d+)")
    est = _first(q, r"估出\s*(\d+)")
    a = _first(q, r"量得长\s*(\d+)")
    b = _first(q, r"、宽\s*(\d+)")
    act = _first(q, r"算出\s*(\d+)")
    if None in (ea, eb, est, a, b, act):
        return False
    if a * b != act:
        return False
    diff = abs(act - est)
    return _ok_choice(it, [rf"{est}\s*平方", rf"{act}\s*平方",
                            rf"相差\s*{diff}\s*平方", "更可靠"])


def vF41(it):
    q = it["q"]
    L1 = _first(q, r"长约\s*(\d+)")
    W1 = _first(q, r"宽约\s*(\d+)")
    est = _first(q, r"面积约\s*(\d+)")
    est2 = _first(q, r"说大约\s*(\d+)")
    if None in (L1, W1, est, est2):
        return False
    if L1 * W1 != est:
        return False
    return _ok_choice(it, [rf"估得约\s*{est}\s*平方", "有依据",
                            rf"{est2}\s*平方"])


def vF42(it):
    q = it["q"]
    ea = _first(q, r"长约\s*(\d+)")
    eb = _first(q, r"宽约\s*(\d+)")
    est = _first(q, r"面积约\s*(\d+)")
    a = _first(q, r"量得长\s*(\d+)")
    b = _first(q, r"、宽\s*(\d+)")
    if None in (ea, eb, est, a, b):
        return False
    if ea * eb != est or a * b <= est:
        return False
    return _ok_input(it, a * b - est)


def vF43(it):
    q = it["q"]
    a, b, _ = _rect(q)
    L = _lu(q)
    P = 2 * (a + b)
    S = a * b
    return _ok_choice(it, [rf"{S}\s*平方", rf"{P}\s*{re.escape(L)}", "弄混"])


def vF44(it):
    q = it["q"]
    n = _first(q, r"用\s*(\d+)\s*个边长")
    a = _first(q, r"边长\s*(\d+)")
    r = _first(q, r"两排各\s*(\d+)\s*个")
    L = _lu(q)
    if None in (n, a, r):
        return False
    side = int(math.isqrt(n))
    if side * side != n:
        return False
    S = n * a * a
    p_sq = 4 * side * a
    p_two = 2 * (r + 2) * a
    p_strip = 2 * (n * a + a)
    return _ok_choice(it, [rf"面积都是\s*{S}\s*平方",
                            rf"{p_sq}\s*{re.escape(L)}",
                            rf"{p_two}\s*{re.escape(L)}",
                            rf"{p_strip}\s*{re.escape(L)}",
                            "周长最短"])


def vF45(it):
    P = _first(it["q"], r"用\s*(\d+)")
    if P is None or P % 4:
        return False
    half = P // 2
    return _ok_input(it, half // 2)


def vF46(it):
    q = it["q"]
    n = _first(q, r"用\s*(\d+)\s*个边长")
    a = _first(q, r"边长\s*(\d+)")
    L = _lu(q)
    if n is None or a is None:
        return False
    side = int(math.isqrt(n))
    if side * side != n:
        return False
    p_sq = 4 * side * a
    return _ok_choice(it, ["拼成大正方形", rf"{p_sq}\s*{re.escape(L)}"])


def vF47(it):
    q = it["q"]
    a = _first(q, r"一个长\s*(\d+)")
    b = _first(q, r"宽\s*(\d+)")
    L = _lu(q)
    if a is None or b is None:
        return False
    S = a * b
    P = 2 * (a + b)
    s = int(math.isqrt(S))
    if s * s != S:
        return False
    p_new = 4 * s
    if p_new >= P:
        return False
    return _ok_choice(it, ["面积不变", rf"{S}\s*平方",
                            rf"周长从\s*{P}\s*{re.escape(L)}",
                            rf"变成\s*{p_new}\s*{re.escape(L)}"])


VER = {
    "F1": vF1, "F2": vF2, "F3": vF3, "F4": vF4, "F5": vF5, "F6": vF6, "F7": vF7,
    "F8": vF8, "F9": vF9, "F10": vF10, "F11": vF11, "F12": vF12, "F13": vF13,
    "F14": vF14, "F15": vF15, "F16": vF16, "F17": vF17, "F18": vF18, "F19": vF19,
    "F20": vF20, "F21": vF21, "F22": vF22, "F23": vF23, "F24": vF24, "F25": vF25,
    "F26": vF26, "F27": vF27, "F28": vF28, "F29": vF29, "F30": vF30, "F31": vF31,
    "F32": vF32, "F33": vF33, "F34": vF34, "F35": vF35, "F36": vF36, "F37": vF37,
    "F38": vF38, "F39": vF39, "F40": vF40, "F41": vF41, "F42": vF42, "F43": vF43,
    "F44": vF44, "F45": vF45, "F46": vF46, "F47": vF47,
}


# ======================================================================
# 三、模板标记与各关分配
# ======================================================================


def harvest_marks():
    marks = {}
    for key in sorted(FAM, key=lambda x: (len(x), x)):
        res = FAM[key](random.Random(999), CTX["cm"])
        m = res["mark"]
        if m not in res["q"]:
            raise SystemExit("模板 " + key + " 的标记没写进题干")
        marks[key] = m
    for k1, m1 in marks.items():
        for k2, m2 in marks.items():
            if k1 != k2 and (m1 in m2 or m2 in m1):
                raise SystemExit("模板标记不唯一：" + k1 + " / " + k2)
    return marks


MARKS = harvest_marks()

# 每关 5 道拔高题用哪几类模板（相邻关不重样，全单元共 47 类轮换）
PLAN = {
    "u2-1": [("F1", "cm"), ("F2", "cm"), ("F18", "cm"), ("F6", "cm"), ("F13", "cm")],
    "u2-2": [("F3", "cm"), ("F7", "cm"), ("F19", "cm"), ("F33", "cm"), ("F26", "cm")],
    "u2-3": [("F37", "cm"), ("F14", "cm"), ("F23", "cm"), ("F1", "cm"), ("F8", "cm")],
    "u2-4": [("F36", "cm"), ("F34", "cm"), ("F35", "cm"), ("F13", "cm"), ("F2", "cm")],
    "u2-5": [("F23", "cm"), ("F24", "cm"), ("F16", "cm"), ("F17", "cm"), ("F19", "cm")],
    "u2-6": [("F10", "cm"), ("F6", "cm"), ("F14", "cm"), ("F1", "cm"), ("F7", "cm")],
    "u2-7": [("F8", "cm"), ("F9", "cm"), ("F15", "cm"), ("F11", "cm"), ("F18", "cm")],
    "u2-8": [("F5", "cm"), ("F16", "cm"), ("F17", "cm"), ("F19", "cm"), ("F33", "cm")],
    "u2-9": [("F29", "cm"), ("F24", "cm"), ("F3", "cm"), ("F20", "cm"), ("F9", "cm")],
    "u2-10": [("F26", "cm"), ("F4", "cm"), ("F25", "cm"), ("F12", "cm"), ("F21", "cm")],
    "u2-11": [("F30", "cm"), ("F29", "cm"), ("F24", "cm"), ("F3", "cm"), ("F20", "cm")],
    "u2-12": [("F7", "cm"), ("F6", "cm"), ("F14", "cm"), ("F33", "cm"), ("F32", "cm")],
    "u2-13": [("F8", "cm"), ("F9", "cm"), ("F15", "cm"), ("F28", "cm"), ("F18", "cm")],
    "u2-14": [("F1", "m"), ("F10", "m"), ("F11", "m"), ("F31", "m"), ("F21", "m")],
    "u2-15": [("F38", "cm"), ("F25", "cm"), ("F4", "cm"), ("F26", "cm"), ("F29", "cm")],
    "u2-16": [("F39", "m"), ("F31", "m"), ("F12", "m"), ("F32", "m"), ("F22", "m")],
    "u2-17": [("F25", "cm"), ("F38", "cm"), ("F4", "cm"), ("F26", "cm"), ("F3", "cm")],
    "u2-18": [("F21", "m"), ("F22", "m"), ("F40", "m"), ("F31", "m"), ("F24", "m")],
    "u2-19": [("F41", "m"), ("F42", "m"), ("F29", "m"), ("F23", "m"), ("F12", "m")],
    "u2-20": [("F26", "cm"), ("F4", "cm"), ("F3", "cm"), ("F43", "cm"), ("F14", "cm")],
    "u2-21": [("F31", "m"), ("F30", "m"), ("F32", "m"), ("F1", "m"), ("F39", "m")],
    "u2-22": [("F27", "cm"), ("F20", "cm"), ("F28", "cm"), ("F44", "cm"), ("F33", "cm")],
    "u2-23": [("F45", "cm"), ("F46", "cm"), ("F47", "cm"), ("F9", "cm"), ("F18", "cm")],
}


def check_plan():
    ids = sorted(PLAN, key=lambda x: int(x.split("-")[1]))
    used = set()
    for uid in ids:
        plan = PLAN[uid]
        if len(plan) != 5:
            raise SystemExit(uid + " 不是 5 道拔高题")
        fams = [f for f, _ in plan]
        if len(set(fams)) != 5:
            raise SystemExit(uid + " 同一关模板重复")
        used.update(fams)
    for i in range(len(ids) - 1):
        a = set(f for f, _ in PLAN[ids[i]])
        b = set(f for f, _ in PLAN[ids[i + 1]])
        if a & b:
            raise SystemExit("相邻关撞模板：" + ids[i] + " / " + ids[i + 1])
    if len(used) < 10:
        raise SystemExit("全单元拔高模板不足十类")
    return sorted(used)


USED_TEMPLATES = check_plan()


def load_used_q():
    """收集不能重复的题干：本单元保留的基础/中等题 + 全库其它单元的题。"""
    used = set(bank_questions(exclude_file=UNIT_FILE))
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "questions", UNIT_FILE)
    data = json.load(open(path, encoding="utf-8"))
    for b in data["books"]:
        for u in b["units"]:
            for it in u["items"]:
                if it.get("lv") != 3:
                    used.add(re.sub(r"\s+", "", it.get("q", "")))
    return used


USED_Q = load_used_q()


def build(u, rng):
    uid = u["id"]
    if uid not in PLAN:
        raise SystemExit("没有为 " + uid + " 安排拔高题")
    out = []
    for fam, ctxkey in PLAN[uid]:
        res = None
        for _try in range(60):
            cand = FAM[fam](rng, CTX[ctxkey])
            key = re.sub(r"\s+", "", cand["q"])
            if key not in USED_Q:
                res = cand
                break
        if res is None:
            raise SystemExit(fam + " 反复生成的题干都重复了")
        USED_Q.add(re.sub(r"\s+", "", res["q"]))
        hits = [k for k, m in MARKS.items() if m in res["q"]]
        if hits != [fam]:
            raise SystemExit(fam + " 题干里的模板标记不唯一：" + str(hits))
        if res["kind"] == "choice":
            # mk_choice 会自己补「。正确选项是……」，这里去掉结尾句号避免出现「。。」
            item = mk_choice(res["q"], res["correct"], res["distractors"],
                             res["hint"], res["hint2"], res["sol"].rstrip("。"), rng)
        else:
            item = mk("input", res["q"], res["a"], res["hint"], res["hint2"], res["sol"])
        out.append(item)
    return out


# ======================================================================
# 四、verify_hard：只从题干文本重新解析并独立复算
# ======================================================================


def detect_family(q):
    hit = []
    for key in sorted(MARKS, key=lambda x: (len(x), x)):
        if MARKS[key] in q:
            hit.append(key)
    if len(hit) != 1:
        return None
    return hit[0]


def verify_hard(it):
    """独立复算：只读题干文本，不使用出题时的任何变量。"""
    if it.get("lv") != 3:
        return None
    fam = detect_family(it.get("q", ""))
    if fam is None:
        return False
    try:
        return bool(VER[fam](it))
    except Exception:
        return False


def main():
    print("拔高模板共 " + str(len(FAM)) + " 类，本单元用到 " + str(len(USED_TEMPLATES)) + " 类")
    rewrite_hard(UNIT_FILE, build)
    # 独立复算：对本单元全部拔高题逐题从题干文本重新解析并复算
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "questions", UNIT_FILE)
    data = json.load(open(path, encoding="utf-8"))
    ok = 0
    bad = []
    total = 0
    for b in data["books"]:
        for u in b["units"]:
            for it in u["items"]:
                if it.get("lv") != 3:
                    continue
                total += 1
                r = verify_hard(it)
                if r is True:
                    ok += 1
                else:
                    bad.append(it)
    for it in bad[:20]:
        hits = [k for k, m in MARKS.items() if m in it.get("q", "")]
        detail = ""
        if len(hits) == 1:
            try:
                detail = " 复算结果=" + str(VER[hits[0]](it))
            except Exception as exc:  # 复算本身出错时把原因打出来
                detail = " 复算异常=" + repr(exc)
        else:
            detail = " 模板识别=" + str(hits)
        print("  [复算失败] " + it["id"] + " " + it["q"][:56] + " 答案=" +
              str(it.get("a")) + detail)
        if it.get("opts"):
            for i, o in enumerate(it["opts"]):
                print("      [" + str(i) + "]" + o)
    print("verify_hard 独立复算：" + str(ok) + " / " + str(total) + " 题通过")
    if bad:
        raise SystemExit("verify_hard 复算未全部通过")


if __name__ == "__main__":
    main()

