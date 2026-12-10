# -*- coding: utf-8 -*-
"""下册第 3 单元《用计算器计算》题库生成器

输入：知识点地图.md（B3-1 … B3-6）
输出：questions/questions_dn_unit03.json

结构：每关 13 题 ＝ 基础 4 题（lv=1）＋ 中等 4 题（lv=2）＋ 拔高 5 题（lv=3）。
纪律：
  * 每题答案一律由 Python 计算后写入 JSON，不手写答案、不写表达式。
  * 每题都带 hint / hint2 / sol；提示语里不出现任何阿拉伯数字（防泄题）。
  * verify_item 只从题干重新解析并复算，不复用出题时的变量。
"""
import ast
import json
import os
import re
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gen_common import mk, mk_choice, build, rng, TARGET_LV

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_FILE = os.path.join(ROOT, "questions", "questions_dn_unit03.json")

YI = 100000000                # 一亿
MIN_PER_DAY = 24 * 60         # 一天有多少分钟
MIN_PER_HOUR = 60             # 一小时有多少分钟
MM_PER_KM = 1000000           # 一千米有多少毫米
CM_PER_KM = 100000            # 一千米有多少厘米
M_PER_KM = 1000               # 一千米有多少米
CM_PER_M = 100                # 一米有多少厘米
G_PER_T = 1000000             # 一吨有多少克
G_PER_KG = 1000               # 一千克有多少克
M2_PER_KM2 = 1000000          # 一平方千米有多少平方米


# ---------------------------------------------------------------- 通用提示语
H_KEY = "计算器上的键各管各的事，要看清题目问的是哪一个键。"
H_ORDER = "混合运算要先算乘除，再算加减。"
H_CALC = "把算式按运算顺序一个一个输入进去，最后按等号键。"
H_RULE = "先算几组数据，把结果写下来比一比。"
H_PUSH = "先量清楚一小份，再按倍数推算整体。"
H_UNIT = "时间、长度、质量要换算成同一个单位再比较。"
H_VERIFY = "按规律写出得数后，还要回头检验一下对不对。"


# ---------------------------------------------------------------- 小工具
def _round_half_up(fr):
    """四舍五入取整（只用于正数）"""
    v = Fraction(fr) + Fraction(1, 2)
    return v.numerator // v.denominator


def _norm(s):
    """去掉全部空白，便于比较选项文字"""
    return re.sub(r"\s+", "", str(s))


def _eval_expr(text):
    """把题面里的算式用 Fraction 精确算出来（只认四则运算与括号）"""
    t = (text.replace("×", "*").replace("÷", "/").replace("＋", "+")
             .replace("－", "-").replace("（", "(").replace("）", ")")
             .replace(" ", ""))
    if not re.fullmatch(r"[0-9+\-*/()]+", t):
        return None
    try:
        node = ast.parse(t, mode="eval")
    except SyntaxError:
        return None

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant):
            return Fraction(int(n.value))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return -ev(n.operand)
        if isinstance(n, ast.BinOp):
            l, r = ev(n.left), ev(n.right)
            if l is None or r is None:
                return None
            if isinstance(n.op, ast.Add):
                return l + r
            if isinstance(n.op, ast.Sub):
                return l - r
            if isinstance(n.op, ast.Mult):
                return l * r
            if isinstance(n.op, ast.Div):
                return l / r if r != 0 else None
        return None

    try:
        return ev(node)
    except ZeroDivisionError:
        return None


def _divs(text):
    """从一段文字里抽出若干「被除数÷除数」"""
    return [(int(x), int(y)) for x, y in re.findall(r"(\d+)÷(\d+)", text)]


# ================================================================ 各关出题
def gen_b3_1():
    """计算器的功能与用法"""
    out = []
    # ---- 基础（lv=1）
    out.append(mk("input",
                  "用计算器算 236 ＋ 487，结果是（ ）", 236 + 487,
                  H_CALC,
                  "两个数输进去以后，要按运算键和等号键。",
                  "输入 236，按加号键，再输入 487，按等号键，236 ＋ 487＝723",
                  lv=1))
    out.append(mk("input",
                  "用计算器算 720 ÷ 8，结果是（ ）", 720 // 8,
                  H_CALC,
                  "被除数写在前面，除数写在后面。",
                  "输入 720，按除号键，再输入 8，按等号键，720 ÷ 8＝90",
                  lv=1))
    out.append(mk_choice(
        "计算器上用来显示计算结果的部件是（ ）",
        "显示屏",
        ["数字键", "运算键", "清除键"],
        "算出来的数要能看见，得靠一个专门的部件。",
        "想一想计算器上哪一部分专门用来显示结果。",
        "计算器上用来显示计算结果的是显示屏", lv=1))
    out.append(mk_choice(
        "在计算器上，刚输入的一个数字发现按错了，想把它清除掉，应该按（ ）键",
        "CE 键",
        ["ON/C 键", "M＋ 键", "等号键"],
        "这个键专门清除刚刚输入的那个数。",
        "清除刚输入的数，和开关计算器、存数取数都不是同一个键。",
        "刚输入的数按错了，用清除键里的 CE 键把它去掉", lv=1))
    # ---- 中等（lv=2）
    out.append(mk_choice(
        "用计算器计算 45 × 6 时，按键的先后顺序是（ ）",
        "先按数字键 45、乘号键、数字键 6，最后按等号键",
        ["先按乘号键，再按数字键，最后按等号键",
         "先按等号键，再按数字键和乘号键",
         "只按数字键，不用按运算键和等号键"],
        "算式里先出现哪个数，就先输入哪个数。",
        "把整个算式输入完，还要按等号键才会显示结果。",
        "先按数字键 45，按乘号键，再按数字键 6，最后按等号键", lv=2))
    out.append(mk_choice(
        "计算器上的 ON/C 键的作用是（ ）",
        "打开或关闭计算器，并把显示屏上已有的内容全部清除",
        ["只清除刚刚输入的那一个数", "把算出的结果存进计算器里", "把存在计算器里的数取出来用"],
        "它既是开关机键，也能把计算器上已有的内容都清掉。",
        "想一想开机键除了开关机，还能做哪件事。",
        "ON/C 键既是开关机键，按它还能把显示屏上已有的内容全部清除", lv=2))
    out.append(mk("input",
                  "用计算器算 1250 － 638，结果是（ ）", 1250 - 638,
                  H_CALC,
                  "被减数写在前面，减数写在后面。",
                  "输入 1250，按减号键，再输入 638，按等号键，1250 － 638＝612",
                  lv=2))
    out.append(mk_choice(
        "用计算器算完后，想把算出的结果存进计算器里，以后再取出来用，应该按（ ）键",
        "M＋ 键",
        ["MR 键", "MC 键", "CE 键"],
        "计算器上有一组带字母的键，分别管存取和清除。",
        "存进去和取出来、清除存储，用的是三个不同的键。",
        "要把算出的结果存起来，用存储键里的 M＋ 键", lv=2))
    # ---- 拔高（lv=3）
    out.append(mk_choice(
        "用计算器时，按 CE 键和按 ON/C 键的区别是（ ）",
        "CE 键只清除刚输入的数，ON/C 键把已经算出的内容也全部清除",
        ["两个键的作用完全一样",
         "CE 键把计算器关掉，ON/C 键只清除一个数",
         "ON/C 键用来把存起来的数取出来"],
        "一个只管刚输入的部分，一个管全部。",
        "清除的范围不一样，起到的作用就不一样。",
        "CE 键只清除刚输入的数，ON/C 键能把已经算出的内容也全部清除", lv=3))
    out.append(mk("input",
                  "用计算器算 24 × 15 ＋ 36，结果是（ ）", 24 * 15 + 36,
                  H_ORDER,
                  "先把乘的部分算出来，再把加数加上去。" "同一个算式里，乘法比加法先算。",                  "先算 24 × 15＝360，再算 360 ＋ 36＝396", lv=3))
    out.append(mk_choice(
        "在计算器上按过清除键以后，显示屏上显示的是（ ）",
        "0",
        ["刚才算出的结果", "刚才输入的算式", "算式里的运算符号"],
        "清除以后，计算器要回到最干净的状态。",
        "清除就是让计算器忘掉前面的一切。",
        "按过清除键，显示屏上显示 0，计算器回到了最干净的状态", lv=3))
    out.append(mk("input",
                  "用计算器算 3600 ÷ 45，结果是（ ）", 3600 // 45,
                  H_CALC,
                  "除法运算要按两次数字键。" "先输被除数，再输除数。",                  "输入 3600，按除号键，再输入 45，按等号键，3600 ÷ 45＝80", lv=3))
    out.append(mk_choice(
        "用计算器计算 45 × 6 时，刚按下乘号键，显示屏上显示的是（ ）",
        "45",
        ["270", "6", "0"],
        "按下运算键的时候，两个数还没开始算。",
        "乘号键只是把两个数分开，显示屏上还是刚才输入的那个数。",
        "刚输入 45，按下乘号键时显示屏上显示的就是 45", lv=3))
    return out


def gen_b3_2():
    """用计算器四则计算"""
    out = []
    # ---- 基础（lv=1）
    out.append(mk("input",
                  "用计算器算 348 ＋ 275，结果是（ ）", 348 + 275,
                  H_CALC,
                  "两个数输进去以后，要按运算键和等号键。" "加法只要把两个数加起来。",                  "348 ＋ 275＝623", lv=1))
    out.append(mk("input",
                  "用计算器算 96 × 7，结果是（ ）", 96 * 7,
                  H_CALC,
                  "先输入第一个乘数，再按乘号键。" "乘法就是求几个相同加数的和。",                  "96 × 7＝672", lv=1))
    out.append(mk_choice(
        "用计算器计算 300 ＋ 40 × 5 时，运算顺序是（ ）",
        "先算乘法，再算加法",
        ["从左往右依次算", "先算加法，再算乘法", "先算加法，再算乘法，最后把乘法再算一遍"],
        H_ORDER,
        "同一个算式里，哪种运算先算是有规则的。",
        "300 ＋ 40 × 5 要先算 40 × 5＝200，再算 300 ＋ 200＝500", lv=1))
    out.append(mk_choice(
        "用计算器计算 240 ÷（6 ＋ 4）时，要先算（ ）",
        "括号里的加法",
        ["除法", "从左往右依次算", "整个算式一起算"],
        "算式里有括号时，括号里的先算。",
        "想一想带括号的算式应该先算哪一部分。",
        "240 ÷（6 ＋ 4）要先算括号里的 6 ＋ 4＝10，再算 240 ÷ 10＝24", lv=1))
    # ---- 中等（lv=2）
    out.append(mk("input",
                  "用计算器算 125 × 8 － 350，结果是（ ）", 125 * 8 - 350,
                  H_ORDER,
                  "先算乘法，再算减法。" "把乘的部分先算出来，再去减。",                  "先算 125 × 8＝1000，再算 1000 － 350＝650", lv=2))
    out.append(mk("input",
                  "用计算器算（360 － 180）÷ 4，结果是（ ）", (360 - 180) // 4,
                  "有括号时，括号里的先算。",
                  "先把两个数的差求出来，再去除数。",
                  "先算 360 － 180＝180，再算 180 ÷ 4＝45", lv=2))
    out.append(mk_choice(
        "用计算器计算 24 × 15 ＋ 36 后，按下等号键，显示屏上显示的数是（ ）",
        "396",
        ["624", "360", "564"],
        H_ORDER,
        "混合运算的顺序和算式里写的一样。",
        "24 × 15＝360，360 ＋ 36＝396，所以显示屏上显示 396", lv=2))
    out.append(mk_choice(
        "用计算器算出的结果和估算相差很多，应该（ ）",
        "重新检查一遍按键过程，再算一次",
        ["把估算的结果直接当作答案", "把算出的结果再乘以二", "结果差不多，不用管它"],
        "结果不合常理时，要回头找一找错在哪里。",
        "先看看数字有没有按错，再重新算一遍。",
        "应该重新检查一遍按键过程，再算一次，确认结果正确", lv=2))
    # ---- 拔高（lv=3）
    out.append(mk("input",
                  "用计算器算 630 ÷ 15 ＋ 70 × 3，结果是（ ）", 630 // 15 + 70 * 3,
                  H_ORDER,
                  "两个乘法、一个除法都比加法先算。" "先把三个乘除算出来，再加在一起。",                  "630 ÷ 15＝42，70 × 3＝210，42 ＋ 210＝252", lv=3))
    out.append(mk("input",
                  "用计算器算 480 ÷（25 － 5）＋ 100，结果是（ ）",
                  480 // (25 - 5) + 100,
                  "先算括号里的减法，再算除法，最后算加法。",
                  "括号里的先算，括号外面的再照常算。",
                  "先算 25 － 5＝20，再算 480 ÷ 20＝24，最后算 24 ＋ 100＝124", lv=3))
    out.append(mk_choice(
        "用计算器计算 2 × 3 ＋ 4 × 5，正确的算法是（ ）",
        "先算两个乘法，再把两个积加起来",
        ["从左往右算：先算 2 × 3 ＋ 4，再乘以 5",
         "先算加法，把 2 和 4 加起来，再和 3 × 5 的积相加",
         "先算 3 ＋ 5，再把 2 × 4 的积和这个和相乘"],
        H_ORDER,
        "算式里有两处乘法，要先把它们都算出来。",
        "2 × 3 ＋ 4 × 5 要先算 2 × 3＝6 和 4 × 5＝20，再算 6 ＋ 20＝26", lv=3))
    out.append(mk("input",
                  "用计算器算 480 ÷ 16 × 3 － 25，结果是（ ）",
                  480 // 16 * 3 - 25,
                  "乘除同级，从左往右依次算，最后再算减法。",
                  "同级运算按从左到右的顺序做。",
                  "480 ÷ 16＝30，30 × 3＝90，90 － 25＝65", lv=3))
    out.append(mk("input",
                  "食堂有 1200 千克大米，每袋装 25 千克，用计算器算，要（ ）袋才能装完",
                  1200 // 25,
                  "总数除以每袋的重量，就是袋数。",
                  "求能装几袋，用除法。",
                  "1200 ÷ 25＝48（袋），所以要 48 袋才能装完", lv=3))
    return out


def gen_b3_3():
    """用计算器探索规律"""
    out = []
    # ---- 基础（lv=1）
    out.append(mk("input",
                  "用计算器算 240 ÷ 48，商是（ ）", 240 // 48,
                  H_CALC,
                  "先输被除数，再输除数。",
                  "240 ÷ 48＝5", lv=1))
    out.append(mk("input",
                  "用计算器算 25 × 12，积是（ ）", 25 * 12,
                  H_CALC,
                  "两个乘数都要输入。",
                  "25 × 12＝300", lv=1))
    out.append(mk_choice(
        "用计算器算 240 ÷ 48、480 ÷ 96、720 ÷ 144，这三个算式的商（ ）",
        "都相等",
        ["都不相等", "依次增大", "依次减小"],
        H_RULE,
        "被除数和除数都变大了，商却没有跟着变。",
        "240 ÷ 48＝5，480 ÷ 96＝5，720 ÷ 144＝5，三个算式的商都相等", lv=1))
    out.append(mk_choice(
        "用计算器算 12 × 5、24 × 5、36 × 5，这三个算式的积（ ）",
        "依次增大",
        ["都相等", "依次减小", "都不相等"],
        H_RULE,
        "一个乘数变大，积就跟着变大。",
        "12 × 5＝60，24 × 5＝120，36 × 5＝180，三个算式的积依次增大", lv=1))
    # ---- 中等（lv=2）
    out.append(mk_choice(
        "用计算器算 150 ÷ 25、300 ÷ 50、450 ÷ 75，可以发现（ ）",
        "被除数和除数同时扩大到原来的相同倍数，商不变",
        ["被除数和除数同时扩大到原来的相同倍数，积也扩大相同的倍数",
         "被除数扩大到原来的相同倍数，除数不变，商也扩大相同的倍数",
         "被除数和除数同时扩大到原来的相同倍数，商也扩大相同的倍数"],
        H_RULE,
        "被除数和除数一起变大了，商却还是那么大。",
        "150 ÷ 25＝6，300 ÷ 50＝6，450 ÷ 75＝6，"
        "被除数和除数同时扩大到原来的相同倍数，商不变", lv=2))
    out.append(mk_choice(
        "用计算器算 20 × 6、40 × 6、60 × 6，可以发现（ ）",
        "一个因数不变，另一个因数扩大到原来的相同倍数，积也扩大相同的倍数",
        ["一个因数不变，另一个因数扩大到原来的相同倍数，积不变",
         "两个因数同时扩大到原来的相同倍数，积不变",
         "两个因数同时扩大到原来的相同倍数，积也扩大到原来的相同倍数"],
        H_RULE,
        "每个算式里都有一个因数没有变，另一个因数变了。",
        "20 × 6＝120，40 × 6＝240，60 × 6＝360，"
        "一个因数不变，另一个因数扩大到原来的相同倍数，积也扩大相同的倍数", lv=2))
    out.append(mk("input",
                  "用计算器算 3600 ÷ 120，商是（ ）", 3600 // 120,
                  H_CALC,
                  "商不变规律用在大数上更好算。",
                  "3600 ÷ 120＝30", lv=2))
    out.append(mk_choice(
        "根据商不变的规律，把 2400 ÷ 60 改写成简便算式后，商是（ ）",
        "40",
        ["24", "240", "60"],
        "被除数和除数同时去掉一个零，商不会变。",
        H_UNIT,
        "2400 ÷ 60＝240 ÷ 6＝40", lv=2))
    # ---- 拔高（lv=3）
    out.append(mk_choice(
        "用计算器算 18 ÷ 6、36 ÷ 12、72 ÷ 24、144 ÷ 48，"
        "从相邻两组算式可以看出，被除数和除数都（ ）",
        "扩大到原来的 2 倍",
        ["扩大到原来的 3 倍", "缩小到原来的一半", "都保持不变"],
        H_RULE,
        "把相邻两组的被除数比一比、除数也比一比。",
        "18 ÷ 6＝3，36 ÷ 12＝3，72 ÷ 24＝3，144 ÷ 48＝3，"
        "相邻两组里被除数和除数都扩大到原来的 2 倍", lv=3))
    out.append(mk("input",
                  "照规律推算，240 ÷ 48 ＝ 5，那么 2400 ÷ 480 ＝（ ）",
                  2400 // 480,
                  "被除数和除数同时扩大相同的倍数，商不变。",
                  "不用真的算，看商会不会变。",
                  "被除数和除数同时扩大到原来的 10 倍，商不变，2400 ÷ 480＝5", lv=3))
    out.append(mk("input",
                  "用计算器算 240 ÷ 48，把被除数扩大到原来的 3 倍、除数不变，商是（ ）",
                  (240 * 3) // 48,
                  "除数不变，被除数变大，商跟着变大。",
                  "商随着被除数一起扩大相同的倍数。",
                  "被除数扩大到原来的 3 倍，240 × 3＝720，720 ÷ 48＝15", lv=3))
    out.append(mk("input",
                  "照规律推算，25 × 4 ＝ 100，50 × 4 ＝ 200，那么 100 × 4 ＝（ ）",
                  100 * 4,
                  "一个因数不变，另一个因数扩大几倍，积就扩大几倍。",
                  "积每次多出的数是一样的。",
                  "25 × 4＝100，50 × 4＝200，第一个因数每增加 25，积增加 100，"
                  "所以 100 × 4＝400", lv=3))
    out.append(mk("input",
                  "照规律推算：12 ÷ 4 ＝ 3，24 ÷ 8 ＝ 3，48 ÷ 16 ＝ 3，那么 96 ÷ 32 ＝（ ）",
                  96 // 32,
                  "被除数和除数同时扩大相同的倍数，商不变。",
                  "三组算式的商都是一样的。",
                  "被除数和除数同时扩大到原来的 2 倍，商不变，96 ÷ 32＝3", lv=3))
    return out


def gen_b3_4():
    """用规律推算结果"""
    out = []
    # ---- 基础（lv=1）
    out.append(mk("input",
                  "根据规律直接写得数：2 × 5 ＝ 10，4 × 5 ＝ 20，那么 8 × 5 ＝（ ）",
                  8 * 5,
                  "积每次多出的数是一样的。",
                  "把多出来的部分补上去。",
                  "积每次多 10，2 × 5＝10，4 × 5＝20，8 × 5＝40；"
                  "再用计算器算 8 × 5＝40，两者一致", lv=1))
    out.append(mk("input",
                  "根据规律直接写得数：1 × 9 ＝ 9，2 × 9 ＝ 18，那么 5 × 9 ＝（ ）",
                  5 * 9,
                  "积每次多出的数是一样的。",
                  "不用真的乘，按每次多多少来算。",
                  "积每次多 9，1 × 9＝9，2 × 9＝18，5 × 9＝45；"
                  "再用计算器算 5 × 9＝45，两者一致", lv=1))
    out.append(mk_choice(
        "根据规律直接写得数：12 ÷ 4 ＝ 3，24 ÷ 8 ＝ 3，那么 48 ÷ 16 ＝（ ）",
        "3",
        ["6", "12", "4"],
        "被除数和除数同时扩大相同的倍数，商不变。",
        "三组算式的商都是一样的。",
        "12 ÷ 4＝3，24 ÷ 8＝3，48 ÷ 16＝3；再用计算器算 48 ÷ 16＝3，两者一致", lv=1))
    out.append(mk_choice(
        "用计算器探索规律时，下面哪种做法更有说服力（ ）",
        "多算几组数据，把结果填在表格里比较",
        ["只算一组数据就下结论", "凭想象猜一个规律", "只挑看起来整齐的一组数据算"],
        H_RULE,
        "数据越多，规律才越可靠。",
        "多算几组数据并填在表格里比较，才能更可靠地看出规律", lv=1))
    # ---- 中等（lv=2）
    out.append(mk("input",
                  "根据规律直接写得数：3 × 8 ＝ 24，6 × 8 ＝ 48，9 × 8 ＝ 72，那么 12 × 8 ＝（ ）",
                  12 * 8,
                  "积每次多出的数是一样的。",
                  "先把前面几组的差找出来。",
                  "积每次多 24，12 × 8＝96；再用计算器算 12 × 8＝96，两者一致", lv=2))
    out.append(mk("input",
                  "根据规律直接写得数：30 × 2 ＝ 60，40 × 2 ＝ 80，50 × 2 ＝ 100，那么 60 × 2 ＝（ ）",
                  60 * 2,
                  "积每次多出的数是一样的。",
                  "找出每次多出来多少。",
                  "积每次多 20，60 × 2＝120；再用计算器算 60 × 2＝120，两者一致", lv=2))
    out.append(mk("input",
                  "根据规律直接写得数：20 × 5 ＝ 100，40 × 5 ＝ 200，60 × 5 ＝ 300，那么 80 × 5 ＝（ ）",
                  80 * 5,
                  "积每次多出的数是一样的。",
                  "被乘数每次增加多少，积每次就多多少。",
                  "积每次多 100，80 × 5＝400；再用计算器算 80 × 5＝400，两者一致", lv=2))
    out.append(mk_choice(
        "根据规律直接写得数：6 ÷ 2 ＝ 3，12 ÷ 4 ＝ 3，24 ÷ 8 ＝ 3，那么 48 ÷ 16 ＝（ ）",
        "3",
        ["6", "12", "2"],
        "被除数和除数一起变大了几倍。",
        "三组算式的商都是一样的。",
        "被除数和除数同时扩大到原来的 2 倍，商不变，48 ÷ 16＝3；"
        "再用计算器算 48 ÷ 16＝3，两者一致", lv=2))
    # ---- 拔高（lv=3）
    out.append(mk("input",
                  "根据规律直接写得数：2 × 99 ＝ 198，3 × 99 ＝ 297，4 × 99 ＝ 396，那么 8 × 99 ＝（ ）",
                  8 * 99,
                  "积每次多出的数是一样的。",
                  "先算出要往后推几个相同的数。",
                  "积每次多 99，从 4 到 8 多 4 个 1，396 ＋ 99 × 4＝792；"
                  "再用计算器算 8 × 99＝792，两者一致", lv=3))
    out.append(mk("input",
                  "根据规律直接写得数：25 × 4 ＝ 100，50 × 4 ＝ 200，75 × 4 ＝ 300，那么 150 × 4 ＝（ ）",
                  150 * 4,
                  "积每次多出的数是一样的。",
                  "被乘数每次增加多少，积每次就多多少。",
                  "积每次多 100，150 × 4＝600；再用计算器算 150 × 4＝600，两者一致", lv=3))
    out.append(mk("input",
                  "根据规律直接写得数：2 × 5 ＝ 10，4 × 5 ＝ 20，6 × 5 ＝ 30，8 × 5 ＝ 40，"
                  "那么 20 × 5 ＝（ ）",
                  20 * 5,
                  "积每次多出的数是一样的。",
                  "先算从最后一组往后推，要多几个相同的数。",
                  "积每次多 10，从 8 到 20 多 6 个 2，40 ＋ 10 × 6＝100；"
                  "再用计算器算 20 × 5＝100，两者一致", lv=3))
    out.append(mk("input",
                  "根据规律直接写得数：20 ÷ 5 ＝ 4，40 ÷ 10 ＝ 4，80 ÷ 20 ＝ 4，那么 160 ÷ 40 ＝（ ）",
                  160 // 40,
                  "被除数和除数同时扩大相同的倍数，商不变。",
                  "每一组的商都是一样的。",
                  "被除数和除数同时扩大到原来的 2 倍，商不变，160 ÷ 40＝4；"
                  "再用计算器算 160 ÷ 40＝4，两者一致", lv=3))
    out.append(mk_choice(
        "用规律推算出结果后，用计算器验算的做法是（ ）",
        "把算式代回计算器算一算，看结果和推算的是否一致",
        ["把推算的结果再乘以二再比较", "把原来的算式删掉，只看推算结果",
         "只看推算出来的结果是不是整数"],
        H_VERIFY,
        "算一遍才能知道推得对不对。",
        "把算式代回计算器算一算，结果和推算的一致，说明推算正确", lv=3))
    return out


def gen_b3_5():
    """感受 1 亿的大小"""
    out = []
    # ---- 基础（lv=1）
    out.append(mk("input",
                  "数 100 本练习本大约要 6 分钟，照这样计算，数 1 亿本练习本大约要（ ）分钟",
                  6 * (YI // 100),
                  H_PUSH,
                  "一亿本里有多少个一百本，要先算清楚。",
                  "一亿本里有 1000000 个一百本，1000000 × 6＝6000000（分钟）", lv=1))
    out.append(mk("input",
                  "数 100 本练习本大约要 4 分钟，照这样计算，数 1 亿本练习本大约要（ ）天",
                  _round_half_up(Fraction(4 * (YI // 100), MIN_PER_DAY)),
                  H_UNIT,
                  "分钟要换算成天，才好比较。",
                  "1000000 × 4＝4000000（分钟），4000000 ÷ 1440≈2778（天）", lv=1))
    out.append(mk_choice(
        "要感受 1 亿这个数有多大，下面哪种做法比较可行（ ）",
        "先量出一小份，再按倍数推算整体",
        ["把 1 亿一个一个地写出来", "只看 1 亿一共有几个数字", "把 1 亿四舍五入成一个整数"],
        H_PUSH,
        "光看数字没有感觉，要和具体的量联系起来。",
        "先量出一小份的实际大小，再按倍数推算整体，才能具体感受到这个数有多大", lv=1))
    out.append(mk("input",
                  "一亿分钟大约是（ ）天", _round_half_up(Fraction(YI, MIN_PER_DAY)),
                  H_UNIT,
                  "一天有多少分钟，要先记牢。" "用一亿的分钟数除以一天的分钟数。",                  "一天 24 × 60＝1440（分钟），100000000 ÷ 1440≈69444（天）", lv=1))
    # ---- 中等（lv=2）
    out.append(mk("input",
                  "一个人的心跳每分钟大约 80 次，照这样计算，一亿次心跳大约要（ ）分钟",
                  YI // 80,
                  H_PUSH,
                  "总次数除以每分钟的次数。" "一亿次心跳要用多少分钟，用除法推算。",                  "100000000 ÷ 80＝1250000（分钟）", lv=2))
    out.append(mk("input",
                  "数 100 本练习本大约要 5 分钟，照这样计算，数 1 亿本练习本大约要（ ）天",
                  _round_half_up(Fraction(5 * (YI // 100), MIN_PER_DAY)),
                  H_UNIT,
                  "先把分钟算出来，再换算成天。" "一天有多少分钟，先换算再比较。",                  "1000000 × 5＝5000000（分钟），5000000 ÷ 1440≈3472（天）", lv=2))
    out.append(mk("input",
                  "一张 A4 纸大约厚 0.1 毫米，照这样计算，一亿张纸摞起来大约高（ ）千米",
                  int(Fraction("0.1") * YI / MM_PER_KM),
                  H_UNIT,
                  "毫米换成千米要除以很大的数。" "先算出总厚度是多少毫米，再换算成千米。",                  "0.1 × 100000000＝10000000（毫米），10000000 ÷ 1000000＝10（千米）", lv=2))
    out.append(mk_choice(
        "下面哪种说法能说明 1 亿有多大（ ）",
        "数 100 本练习本大约要 6 分钟，照这样数 1 亿本要很多天",
        ["1 亿就是 100 个 100 万而已", "1 亿只比 1000 万大一点", "1 亿有九位数字，所以很大"],
        H_PUSH,
        "拿具体的数量和时间，才说得清它有多大。",
        "数 100 本练习本大约要 6 分钟，照这样数 1 亿本要 4167 天左右，"
        "这样才能说明 1 亿有多大", lv=2))
    # ---- 拔高（lv=3）
    out.append(mk("input",
                  "一亿秒大约是（ ）小时", _round_half_up(Fraction(YI, 3600)),
                  H_UNIT,
                  "一小时有多少秒，要先记牢。" "用一亿的秒数除以一小时有多少秒。",                  "一小时 60 × 60＝3600（秒），100000000 ÷ 3600≈27778（小时）", lv=3))
    out.append(mk("input",
                  "每 1000 粒大米约重 20 克，一亿粒大米大约重（ ）千克",
                  20 * (YI // 1000) // G_PER_KG,
                  H_PUSH,
                  "先算出一亿粒里有多少个一千粒。" "先算总重量，再把克换算成千克。",                  "一亿粒里有 100000 个一千粒，100000 × 20＝2000000（克），"
                  "2000000 ÷ 1000＝2000（千克）", lv=3))
    out.append(mk("input",
                  "数 100 本练习本大约要 3 分钟，照这样计算，数 1 亿本练习本大约要（ ）天",
                  _round_half_up(Fraction(3 * (YI // 100), MIN_PER_DAY)),
                  H_UNIT,
                  "先按倍数算出总分钟数，再换算成天。" "一天有多少小时、一小时有多少分钟，要换算两次。",                  "1000000 × 3＝3000000（分钟），3000000 ÷ 60＝50000（小时），"
                  "50000 ÷ 24≈2083（天）", lv=3))
    out.append(mk_choice(
        "用计算器推算「数 1 亿本练习本大约要多少天」时，下面哪种做法比较合理（ ）",
        "先测出数一小段练习本要多少时间，再按倍数推算",
        ["直接用计算器算出 1 亿除以天数", "先把 1 亿四舍五入成整千万再算",
         "先假设一天能数完，再回头调整"],
        H_PUSH,
        "推算要有真实的一小份作依据。",
        "先测出数一小段练习本要多少时间，再按倍数推算，才能得到可靠的结果", lv=3))
    out.append(mk("input",
                  "一本练习本大约厚 1 厘米，照这样计算，一亿本练习本摞起来大约高（ ）千米",
                  int(Fraction(1 * YI, CM_PER_KM)),
                  H_UNIT,
                  "厘米换成千米要换算一下。" "先算总厚度是多少厘米，再换算成千米。",                  "1 × 100000000＝100000000（厘米），100000000 ÷ 100000＝1000（千米）", lv=3))
    return out


def gen_b3_6():
    """用测量推算大数"""
    out = []
    # ---- 基础（lv=1）
    out.append(mk("input",
                  "量得 100 枚一元硬币叠起来大约高 20 厘米，照这样推算，"
                  "一亿枚一元硬币大约高（ ）千米",
                  int(Fraction(20 * (YI // 100), CM_PER_KM)),
                  H_PUSH,
                  "先算出一亿枚里有多少个一百枚。" "先算总高度是多少厘米，再换算成千米。",                  "一亿枚里有 1000000 个一百枚，1000000 × 20＝20000000（厘米），"
                  "20000000 ÷ 100000＝200（千米）", lv=1))
    out.append(mk("input",
                  "量得 1000 枚一元硬币叠起来大约高 20 厘米，照这样推算，"
                  "一亿枚一元硬币大约高（ ）千米",
                  int(Fraction(20 * (YI // 1000), CM_PER_KM)),
                  H_PUSH,
                  "先算出一亿枚里有多少个一千枚。" "先算总高度是多少厘米，再换算成千米。",                  "一亿枚里有 100000 个一千枚，100000 × 20＝2000000（厘米），"
                  "2000000 ÷ 100000＝20（千米）", lv=1))
    out.append(mk_choice(
        "用测量推算大数时，下面做法正确的是（ ）",
        "先量出一小份的实际大小，再按倍数推算整体",
        ["凭眼睛估计一下一亿有多大", "把数字写得大一点就行", "量一次就好，不用重复测量"],
        H_PUSH,
        "推算要建立在真实测到的数据上。",
        "先量出一小份的实际大小，再按倍数推算整体，结论才站得住", lv=1))
    out.append(mk("input",
                  "量得 100 枚一元硬币叠起来大约重 160 克，照这样推算，"
                  "一亿枚一元硬币大约重（ ）吨",
                  160 * (YI // 100) // G_PER_T,
                  H_PUSH,
                  "先算总重量，再把克换算成吨。" "一吨有多少克，要先换算。",                  "1000000 × 160＝160000000（克），160000000 ÷ 1000000＝160（吨）", lv=1))
    # ---- 中等（lv=2）
    out.append(mk("input",
                  "量得 100 枚一元硬币叠起来大约高 18 毫米，照这样推算，"
                  "一亿枚一元硬币大约高（ ）千米",
                  int(Fraction(18 * (YI // 100), MM_PER_KM)),
                  H_PUSH,
                  "毫米和千米之间要换算。" "先算总高度是多少毫米，再换算成千米。",                  "1000000 × 18＝18000000（毫米），18000000 ÷ 1000000＝18（千米）", lv=2))
    out.append(mk("input",
                  "量得 100 枚五角硬币叠起来大约重 150 克，照这样推算，"
                  "一亿枚五角硬币大约重（ ）吨",
                  150 * (YI // 100) // G_PER_T,
                  H_PUSH,
                  "先算总重量，再把克换算成吨。" "一枚硬币的重量乘上枚数就是总重量。",                  "1000000 × 150＝150000000（克），150000000 ÷ 1000000＝150（吨）", lv=2))
    out.append(mk_choice(
        "用尺量硬币的高度时，下面哪种做法测出的结果比较可靠（ ）",
        "把硬币平放在桌面上叠整齐，量出多枚的总高度再除以枚数",
        ["每次只量一枚，取最后一次的读数", "用手捏着硬币量它的厚度", "把硬币斜着放再量"],
        H_PUSH,
        "一次量很多枚再平均，误差会小得多。",
        "把硬币平放在桌面上叠整齐，量出多枚的总高度再除以枚数，测出的结果更可靠", lv=2))
    out.append(mk("input",
                  "一块橡皮大约长 3 厘米，一亿块橡皮接起来大约长（ ）千米",
                  int(Fraction(3 * YI, CM_PER_KM)),
                  H_UNIT,
                  "厘米换成千米要换算一下。" "先算总长度是多少厘米，再换算成千米。",                  "3 × 100000000＝300000000（厘米），300000000 ÷ 100000＝3000（千米）", lv=2))
    # ---- 拔高（lv=3）
    out.append(mk("input",
                  "量得 10 万枚一元硬币叠起来大约高 20 米，照这样推算，"
                  "一亿枚一元硬币大约高（ ）米",
                  20 * (YI // 100000),
                  H_PUSH,
                  "先算出一亿枚里有多少个十万枚。" "先算总高度是多少米。",                  "一亿枚里有 1000 个十万枚，1000 × 20＝20000（米）", lv=3))
    out.append(mk("input",
                  "量得 100 张 A4 纸叠起来大约厚 10 毫米，照这样推算，"
                  "一亿张 A4 纸大约厚（ ）千米",
                  int(Fraction(10 * (YI // 100), MM_PER_KM)),
                  H_PUSH,
                  "毫米换成千米要换算。" "先算总厚度是多少毫米，再换算成千米。",                  "1000000 × 10＝10000000（毫米），10000000 ÷ 1000000＝10（千米）", lv=3))
    out.append(mk("input",
                  "一亿枚一元硬币大约重 160 吨，一辆载重 8 吨的货车至少要运（ ）次才能运完",
                  -(-160 // 8),
                  H_UNIT,
                  "总重量除以一次能运的重量。" "要运完，最后一次可能不满载，也要算一次。",                  "160 ÷ 8＝20（次），所以至少要运 20 次才能运完", lv=3))
    out.append(mk_choice(
        "用测量推算 1 亿枚硬币的高度时，下面哪种做法能减小误差（ ）",
        "多量几次取平均值，并且把硬币叠整齐",
        ["只量一次，把读数取整", "用眼睛估一估硬币的厚度", "把硬币叠得松一些再量"],
        H_PUSH,
        "多次测量再取平均，结果更接近真值。",
        "多量几次取平均值，并且把硬币叠整齐，能减小误差", lv=3))
    out.append(mk("input",
                  "一块地砖的面积是 0.5 平方米，照这样计算，"
                  "一亿块这样的地砖的总面积是（ ）平方千米",
                  int(Fraction("0.5") * YI / M2_PER_KM2),
                  H_UNIT,
                  "平方米换成平方千米要换算。" "先算总面积有多少平方米，再换算成平方千米。",                  "0.5 × 100000000＝50000000（平方米），"
                  "50000000 ÷ 1000000＝50（平方千米）", lv=3))
    return out


def _no_dup_stems(fn):
    """同一关里题干不得重复"""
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
    "B3-1": _no_dup_stems(gen_b3_1),
    "B3-2": _no_dup_stems(gen_b3_2),
    "B3-3": _no_dup_stems(gen_b3_3),
    "B3-4": _no_dup_stems(gen_b3_4),
    "B3-5": _no_dup_stems(gen_b3_5),
    "B3-6": _no_dup_stems(gen_b3_6),
}


# ---------------------------------------------------------------- 补齐用的备用题
def fill_lv1():
    a, b = rng.randint(112, 489), rng.randint(13, 47)
    return mk("input",
              f"用计算器算 {a} × {b}，结果是（ ）", a * b,
              H_CALC,
              "两个乘数都要输入，最后按等号键。",
              f"{a} × {b}＝{a * b}", lv=1)


def fill_lv2():
    a, b, c = rng.randint(13, 88), rng.randint(3, 9), rng.randint(120, 860)
    return mk("input",
              f"用计算器算 {a} × {b} ＋ {c}，结果是（ ）", a * b + c,
              H_ORDER,
              "先算乘法，再算加法。",
              f"先算 {a} × {b}＝{a * b}，再算 {a * b} ＋ {c}＝{a * b + c}", lv=2)


def fill_lv3():
    a = rng.randint(12, 48)
    return mk("input",
              f"照规律推算：{a * 2} ÷ {a} ＝ 2，{a * 4} ÷ {a * 2} ＝ 2，"
              f"那么 {a * 8} ÷ {a * 4} ＝（ ）", 2,
              "被除数和除数同时扩大相同的倍数，商不变。",
              "每一组的商都是一样的。",
              f"被除数和除数同时扩大到原来的 2 倍，商不变，{a * 8} ÷ {a * 4}＝2", lv=3)


FILLERS = {1: [fill_lv1], 2: [fill_lv2], 3: [fill_lv3]}


# ================================================================ 独立复算
# 只从题干重新解析并复算，不复用出题时的变量。
# 返回 True=复算一致 / False=复算不一致 / None=该题型尚未覆盖。


# ---------------------------------------------------------------- 填空题复算
def _rule_calc(m, a):
    val = _eval_expr(m.group(1))
    if val is None or val.denominator != 1:
        return None
    return a == val.numerator


def _rule_list(m, a):
    """根据规律直接写得数：几组算式 → 最后一个算式"""
    head, tail = m.group(1), m.group(2)
    tris = re.findall(r"(\d+)×(\d+)＝(\d+)", head)
    if tris:
        if len({t[1] for t in tris}) != 1:
            return False
        b = int(tris[0][1])
        prev_x = prev_p = None
        for x, y, p in tris:
            x, p = int(x), int(p)
            if x * b != p:
                return False
            if prev_p is not None and (p - prev_p) != (x - prev_x) * b:
                return False
            prev_x, prev_p = x, p
        mm = re.fullmatch(r"(\d+)×(\d+)", tail)
        if not mm:
            return None
        return a == int(mm.group(1)) * int(mm.group(2))
    dtris = re.findall(r"(\d+)÷(\d+)＝(\d+)", head)
    if dtris:
        qs = []
        for x, y, p in dtris:
            x, y, p = int(x), int(y), int(p)
            if y == 0 or x % y or x // y != p:
                return False
            qs.append(p)
        if len(set(qs)) != 1:
            return False
        mm = re.fullmatch(r"(\d+)÷(\d+)", tail)
        if not mm:
            return None
        y = int(mm.group(2))
        if y == 0 or int(mm.group(1)) % y:
            return False
        return a == int(mm.group(1)) // y == qs[0]
    return None


def _rule_predict_div(m, a):
    a1, b1, c = int(m.group(1)), int(m.group(2)), int(m.group(3))
    a2, b2 = int(m.group(4)), int(m.group(5))
    if b1 == 0 or b2 == 0 or a1 % b1 or a2 % b2:
        return False
    if a1 // b1 != c:
        return False
    return a == a2 // b2 == c


def _rule_predict_mul(m, a):
    a1, b1, p1, a2, b2, p2, a3, b3 = (int(g) for g in m.groups())
    if a1 * b1 != p1 or a2 * b2 != p2 or b1 != b2 or a1 == 0:
        return False
    if a2 % a1 or p1 * (a2 // a1) != p2:
        return False
    if a3 % a1:
        return False
    return a == a3 * b3 == p1 * (a3 // a1)


def _rule_simplify(m, a):
    x, y = int(m.group(1)), int(m.group(2))
    if y == 0 or x % y:
        return False
    xs, ys = x, y
    while xs % 10 == 0 and ys % 10 == 0:
        xs //= 10
        ys //= 10
    if ys == 0 or xs % ys:
        return False
    return a == x // y == xs // ys


def _rule_yi_minutes(m, a):
    n, t = int(m.group(1)), int(m.group(2))
    if n == 0 or YI % n:
        return False
    return a == t * (YI // n)


def _rule_yi_days(m, a):
    n, t = int(m.group(1)), int(m.group(2))
    if n == 0 or YI % n:
        return False
    return a == _round_half_up(Fraction(t * (YI // n), MIN_PER_DAY))


def _rule_heartbeat(m, a):
    t = int(m.group(1))
    if t == 0 or YI % t:
        return False
    return a == YI // t


def _rule_yi_min_to_day(m, a):
    return a == _round_half_up(Fraction(YI, MIN_PER_DAY))


def _rule_yi_sec_to_hour(m, a):
    return a == _round_half_up(Fraction(YI, 3600))


def _rule_paper_mm(m, a):
    v = Fraction(m.group(1)) * YI
    if (v / MM_PER_KM).denominator != 1:
        return False
    return a == int(v / MM_PER_KM)


def _rule_paper_cm(m, a):
    v = Fraction(int(m.group(1))) * YI
    if (v / CM_PER_KM).denominator != 1:
        return False
    return a == int(v / CM_PER_KM)


def _rule_eraser(m, a):
    v = Fraction(int(m.group(1))) * YI
    if (v / CM_PER_KM).denominator != 1:
        return False
    return a == int(v / CM_PER_KM)


def _rule_rice(m, a):
    per = int(m.group(1))
    v = Fraction(per * (YI // 1000), G_PER_KG)
    if v.denominator != 1:
        return False
    return a == int(v)


def _rule_coin_height(m, a):
    n = int(m.group(1))
    h = int(m.group(3))
    unit = m.group(4)
    if n == 0 or YI % n:
        return False
    groups = YI // n
    mm = {"毫米": 1, "厘米": 10, "米": 1000}[unit]
    v = Fraction(h * groups * mm, MM_PER_KM)
    if v.denominator != 1:
        return False
    return a == int(v)


def _rule_coin_weight(m, a):
    n = int(m.group(1))
    per = int(m.group(3))
    if n == 0 or YI % n:
        return False
    v = Fraction(per * (YI // n), G_PER_T)
    if v.denominator != 1:
        return False
    return a == int(v)


def _rule_coin_wan(m, a):
    n, h = int(m.group(1)) * 10000, int(m.group(2))
    if n == 0 or YI % n:
        return False
    return a == h * (YI // n)


def _rule_scale_div(m, a):
    x, y, k = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if y == 0 or (x * k) % y:
        return False
    return a == (x * k) // y


def _rule_paper_stack(m, a):
    n, h = int(m.group(1)), int(m.group(2))
    if n == 0 or YI % n:
        return False
    v = Fraction(h * (YI // n), MM_PER_KM)
    if v.denominator != 1:
        return False
    return a == int(v)


def _rule_truck(m, a):
    total, cap = int(m.group(1)), int(m.group(2))
    if cap <= 0 or a <= 0:
        return False
    return a * cap >= total and (a - 1) * cap < total


def _rule_tile(m, a):
    v = Fraction(m.group(1)) * YI
    if (v / M2_PER_KM2).denominator != 1:
        return False
    return a == int(v / M2_PER_KM2)


def _rule_bags(m, a):
    total, per = int(m.group(1)), int(m.group(2))
    if per == 0 or total % per:
        return False
    return a == total // per


_INPUT_RULES = [
    (r"^用计算器算([0-9＋－×÷（）() .]+)，(?:结果|商|积|得数)是（）$", _rule_calc),
    (r"^用计算器计算([0-9＋－×÷（）() .]+)，结果是（）$", _rule_calc),
    (r"^食堂有(\d+)千克大米，每袋装(\d+)千克，用计算器算，要（）袋才能装完$",
     _rule_bags),
    (r"^数(\d+)本练习本大约要(\d+)分钟，照这样计算，数1亿本练习本大约要（）分钟$",
     _rule_yi_minutes),
    (r"^数(\d+)本练习本大约要(\d+)分钟，照这样计算，数1亿本练习本大约要（）天$",
     _rule_yi_days),
    (r"^一个人的心跳每分钟大约(\d+)次，照这样计算，一亿次心跳大约要（）分钟$",
     _rule_heartbeat),
    (r"^一亿分钟大约是（）天$", _rule_yi_min_to_day),
    (r"^一亿秒大约是（）小时$", _rule_yi_sec_to_hour),
    (r"^一张A4纸大约厚([\d.]+)毫米，照这样计算，一亿张纸摞起来大约高（）千米$",
     _rule_paper_mm),
    (r"^一本练习本大约厚(\d+)厘米，照这样计算，一亿本练习本摞起来大约高（）千米$",
     _rule_paper_cm),
    (r"^一块橡皮大约长(\d+)厘米，一亿块橡皮接起来大约长（）千米$", _rule_eraser),
    (r"^每1000粒大米约重(\d+)克，一亿粒大米大约重（）千克$", _rule_rice),
    (r"^量得(\d+)枚(.+?)硬币叠起来大约高(\d+)(厘米|毫米|米)，照这样推算，"
     r"一亿枚.+?硬币大约高（）千米$", _rule_coin_height),
    (r"^量得(\d+)枚(.+?)硬币叠起来大约重(\d+)克，照这样推算，"
     r"一亿枚.+?硬币大约重（）吨$", _rule_coin_weight),
    (r"^量得(\d+)万枚一元硬币叠起来大约高(\d+)米，照这样推算，"
     r"一亿枚一元硬币大约高（）米$", _rule_coin_wan),
    (r"^量得(\d+)张A4纸叠起来大约厚(\d+)毫米，照这样推算，"
     r"一亿张A4纸大约厚（）千米$", _rule_paper_stack),
    (r"^一亿枚一元硬币大约重(\d+)吨，一辆载重(\d+)吨的货车至少要运（）次才能运完$",
     _rule_truck),
    (r"^一块地砖的面积是([\d.]+)平方米，照这样计算，"
     r"一亿块这样的地砖的总面积是（）平方千米$", _rule_tile),
    (r"^根据规律直接写得数：(.+)，那么(.+)＝（）$", _rule_list),
    (r"^照规律推算：(.+)，那么(.+)＝（）$", _rule_list),
    (r"^照规律推算，(\d+)÷(\d+)＝(\d+)，那么(\d+)÷(\d+)＝（）$",
     _rule_predict_div),
    (r"^照规律推算，(\d+)×(\d+)＝(\d+)，(\d+)×(\d+)＝(\d+)，那么(\d+)×(\d+)＝（）$",
     _rule_predict_mul),
    (r"^根据商不变的规律，把(\d+)÷(\d+)改写成简便算式后，商是（）$",
     _rule_simplify),
    (r"^用计算器算(\d+)÷(\d+)，把被除数扩大到原来的(\d+)倍、除数不变，商是（）$",
     _rule_scale_div),
]


# ---------------------------------------------------------------- 选择题复算
def _only(correct, opts, ok):
    """正确项满足 ok，且其它选项都不满足 ok"""
    return bool(ok(correct)) and not any(ok(o) for o in opts if o != correct)


def _c_display(m, correct, opts):
    return _only(correct, opts, lambda s: "显示屏" in s)


def _c_ce(m, correct, opts):
    return _only(correct, opts, lambda s: "CE" in s)


def _c_key_order(m, correct, opts):
    def ok(s):
        i, j, k = s.find("数字键"), s.find("乘号键"), s.find("等号键")
        return -1 < i < j < k
    return _only(correct, opts, ok)


def _c_onc(m, correct, opts):
    def ok(s):
        return (("开关" in s or "打开" in s or "关闭" in s)
                and "清除" in s and "只清除" not in s)
    return _only(correct, opts, ok)


def _c_mstore(m, correct, opts):
    return _only(correct, opts, lambda s: ("M＋" in s or "M+" in s))


def _c_ce_onc(m, correct, opts):
    def ok(s):
        return ("CE" in s and "ON/C" in s and "只清除" in s and "全部" in s)
    return _only(correct, opts, ok)


def _c_zero(m, correct, opts):
    return correct == "0" and all(o != "0" for o in opts if o != correct)


def _c_display_num(m, correct, opts):
    x = int(m.group(1))
    return correct == str(x) and all(o != str(x) for o in opts if o != correct)


def _c_order_mul_add(m, correct, opts):
    def ok(s):
        i, j = s.find("乘法"), s.find("加法")
        return s.startswith("先") and -1 < i < j
    return _only(correct, opts, ok)


def _c_bracket(m, correct, opts):
    return _only(correct, opts, lambda s: "括号" in s)


def _c_display_value(m, correct, opts):
    val = _eval_expr(m.group(1))
    if val is None or val.denominator != 1:
        return None
    v = str(val.numerator)
    return correct == v and all(o != v for o in opts if o != correct)


def _c_check(m, correct, opts):
    return _only(correct, opts, lambda s: "检查" in s or "重新" in s)


def _c_two_mul(m, correct, opts):
    return _only(correct, opts, lambda s: "两个乘法" in s)


def _c_quot_same(m, correct, opts):
    ds = _divs(m.group(1))
    if len(ds) != 3:
        return None
    qs = []
    for x, y in ds:
        if y == 0 or x % y:
            return False
        qs.append(x // y)
    if len(set(qs)) != 1:
        return False
    return _only(correct, opts,
                 lambda s: "相等" in s and "不相等" not in s)


def _c_prod_inc(m, correct, opts):
    ps = [(int(x), int(y)) for x, y in re.findall(r"(\d+)×(\d+)", m.group(1))]
    if len(ps) != 3:
        return None
    vals = [x * y for x, y in ps]
    if not (vals[0] < vals[1] < vals[2]):
        return False
    return _only(correct, opts,
                 lambda s: "增大" in s and "减小" not in s)


def _c_discover(m, correct, opts):
    head = m.group(1)
    ds = _divs(head)
    ps = [(int(x), int(y)) for x, y in re.findall(r"(\d+)×(\d+)", head)]
    if len(ds) == 3:
        qs = []
        for x, y in ds:
            if y == 0 or x % y:
                return False
            qs.append(x // y)
        if len(set(qs)) != 1:
            return False
        def ok(s):
            return ("不变" in s and "同时" in s and "积" not in s
                    and "也扩大" not in s)
        return _only(correct, opts, ok)
    if len(ps) == 3:
        if len({p[0] for p in ps}) != 1 and len({p[1] for p in ps}) != 1:
            return False
        vals = [x * y for x, y in ps]
        if not (vals[0] < vals[1] < vals[2]):
            return False
        def ok2(s):
            return ("积也扩大" in s and "一个因数不变" in s and "商" not in s)
        return _only(correct, opts, ok2)
    return None


def _c_simplify(m, correct, opts):
    x, y = int(m.group(1)), int(m.group(2))
    if y == 0 or x % y:
        return False
    v = str(x // y)
    return correct == v and all(o != v for o in opts if o != correct)


def _c_mult_factor(m, correct, opts):
    ds = _divs(m.group(1))
    if len(ds) != 4:
        return None
    for i in range(3):
        if ds[i + 1][0] % ds[i][0] or ds[i + 1][1] % ds[i][1]:
            return False
    mult = ds[1][0] // ds[0][0]
    if mult < 1 or ds[1][1] // ds[0][1] != mult:
        return False
    qs = []
    for x, y in ds:
        if y == 0 or x % y:
            return False
        qs.append(x // y)
    if len(set(qs)) != 1:
        return False
    return _only(correct, opts, lambda s: f"{mult}倍" in _norm(s))


def _c_list_quot(m, correct, opts):
    head = m.group(1)
    tris = re.findall(r"(\d+)÷(\d+)＝(\d+)", head)
    if not tris:
        return None
    qs = []
    for x, y, p in tris:
        x, y, p = int(x), int(y), int(p)
        if y == 0 or x % y or x // y != p:
            return False
        qs.append(p)
    if len(set(qs)) != 1:
        return False
    tail = re.fullmatch(r"(\d+)÷(\d+)", m.group(2))
    if not tail:
        return None
    y = int(tail.group(2))
    if y == 0 or int(tail.group(1)) % y:
        return False
    v = str(int(tail.group(1)) // y)
    return correct == v and all(o != v for o in opts if o != correct)


def _c_data_more(m, correct, opts):
    return _only(correct, opts, lambda s: "几组" in s or "多算" in s)


def _c_verify(m, correct, opts):
    def ok(s):
        return "计算器" in s and ("验算" in s or "一致" in s or "算一算" in s)
    return _only(correct, opts, ok)


def _c_feel(m, correct, opts):
    def ok(s):
        return "推算" in s and ("量" in s or "一小份" in s)
    return _only(correct, opts, ok)


def _c_concrete(m, correct, opts):
    units = ("天", "小时", "分钟", "千米", "千克", "吨", "页")
    return _only(correct, opts, lambda s: any(u in s for u in units))


def _c_method(m, correct, opts):
    def ok(s):
        return "推算" in s and ("先" in s or "测" in s or "量" in s)
    return _only(correct, opts, ok)


def _c_measure(m, correct, opts):
    return _only(correct, opts, lambda s: "量" in s and "推算" in s)


def _c_measure_rel(m, correct, opts):
    def ok(s):
        return "多枚" in s and ("叠" in s or "平放" in s)
    return _only(correct, opts, ok)


def _c_error(m, correct, opts):
    def ok(s):
        return "平均" in s or "多次" in s or "多量" in s
    return _only(correct, opts, ok)


_CHOICE_RULES = [
    (r"^计算器上用来显示计算结果的部件是（）$", _c_display),
    (r"^在计算器上，刚输入的一个数字发现按错了，想把它清除掉，应该按（）键$", _c_ce),
    (r"^用计算器计算(\d+)×(\d+)时，按键的先后顺序是（）$", _c_key_order),
    (r"^计算器上的ON/C键的作用是（）$", _c_onc),
    (r"^用计算器算完后，想把算出的结果存进计算器里，以后再取出来用，应该按（）键$",
     _c_mstore),
    (r"^用计算器时，按CE键和按ON/C键的区别是（）$", _c_ce_onc),
    (r"^在计算器上按过清除键以后，显示屏上显示的是（）$", _c_zero),
    (r"^用计算器计算(\d+)×(\d+)时，刚按下乘号键，显示屏上显示的是（）$",
     _c_display_num),
    (r"^用计算器计算(\d+)＋(\d+)×(\d+)时，运算顺序是（）$", _c_order_mul_add),
    (r"^用计算器计算\d+÷（\d+＋\d+）时，要先算（）$", _c_bracket),
    (r"^用计算器计算([\d＋－×÷]+)后，按下等号键，显示屏上显示的数是（）$",
     _c_display_value),
    (r"^用计算器算出的结果和估算相差很多，应该（）$", _c_check),
    (r"^用计算器计算2×3＋4×5，正确的算法是（）$", _c_two_mul),
    (r"^用计算器算(.+)，这三个算式的商（）$", _c_quot_same),
    (r"^用计算器算(.+)，这三个算式的积（）$", _c_prod_inc),
    (r"^用计算器算(.+)，可以发现（）$", _c_discover),
    (r"^根据商不变的规律，把(\d+)÷(\d+)改写成简便算式后，商是（）$", _c_simplify),
    (r"^用计算器算(.+)，从相邻两组算式可以看出，被除数和除数都（）$", _c_mult_factor),
    (r"^根据规律直接写得数：(.+)，那么(.+)＝（）$", _c_list_quot),
    (r"^用计算器探索规律时，下面哪种做法更有说服力（）$", _c_data_more),
    (r"^用规律推算出结果后，用计算器验算的做法是（）$", _c_verify),
    (r"^要感受1亿这个数有多大，下面哪种做法比较可行（）$", _c_feel),
    (r"^下面哪种说法能说明1亿有多大（）$", _c_concrete),
    (r"^用计算器推算「数1亿本练习本大约要多少天」时，下面哪种做法比较合理（）$",
     _c_method),
    (r"^用测量推算大数时，下面做法正确的是（）$", _c_measure),
    (r"^用尺量硬币的高度时，下面哪种做法测出的结果比较可靠（）$", _c_measure_rel),
    (r"^用测量推算1亿枚硬币的高度时，下面哪种做法能减小误差（）$", _c_error),
]


def verify_item(it):
    """独立复算：只从题干重新解析，不复用出题时的变量。
    返回 True=一致 / False=不一致 / None=不覆盖该题型。"""
    q = re.sub(r"\s+", "", it.get("q", ""))
    a = it.get("a")
    if it.get("type") == "choice":
        opts = [str(o) for o in (it.get("opts") or [])]
        if not isinstance(a, int) or not (0 <= a < len(opts)):
            return False
        correct = opts[a]
        for pat, fn in _CHOICE_RULES:
            m = re.match(pat, q)
            if m:
                try:
                    res = fn(m, correct, opts)
                except Exception:
                    return False
                if res is None:
                    continue
                return bool(res)
        return None
    if it.get("type") != "input":
        return None
    for pat, fn in _INPUT_RULES:
        m = re.match(pat, q)
        if m:
            try:
                res = fn(m, a)
            except Exception:
                return False
            if res is None:
                continue
            return bool(res)
    return None


# ---------------------------------------------------------------- 输出自检
def check_output(path):
    """检查每关题量、难度分布、题干与选项重复"""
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
    build("B3", 6, "三 用计算器计算", "P33–P39", "questions_dn_unit03.json",
          GENS, seed=20260703, title="苏教版四年级数学 · 下册第 3 单元",
          fillers=FILLERS, verifier=verify_item,
          book_id="dn", book_name="四年级下册", id_prefix="b3")
    check_output(OUT_FILE)
