# -*- coding: utf-8 -*-
"""_gen_common.py 关键函数冒烟测试：读法、四舍五入、身份证编码。

用法：python _smoke_common.py
"""
import math
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import _gen_common as G  # noqa: E402

CN = "零一二三四五六七八九"
fail = 0
shown = 0


def bad(msg):
    global fail, shown
    fail += 1
    if shown < 15:
        shown += 1
        print("  [FAIL] " + msg)


def ref_read4(x):
    """0-9999 的标准读法（四位一级，跳零补零）"""
    digits = str(x)
    units = ["", "十", "百", "千"]
    out = ""
    pending = False
    started = False
    for i, ch in enumerate(digits):
        pos = len(digits) - 1 - i
        v = int(ch)
        if v == 0:
            pending = True
            continue
        if pending and started:
            out += "零"
        pending = False
        out += CN[v] + units[pos]
        started = True
    return out


def ref_read(n):
    """n 的标准读法（万/亿分级）"""
    groups = []
    x = n
    while x > 0:
        groups.append(x % 10000)
        x //= 10000
    names = ["", "万", "亿"]
    out = ""
    for i in range(len(groups) - 1, -1, -1):
        g = groups[i]
        if g == 0:
            continue
        s = ref_read4(g)
        if i == len(groups) - 1 and s.startswith("一十"):
            s = s[1:]
        if out and g < 1000:
            out += "零"
        out += s + names[i]
    return out


# ---------- 1) cn4：全汉字，无阿拉伯数字 ----------
for x in [0, 1, 10, 11, 20, 100, 101, 110, 1000, 1001, 1010, 1100, 4097, 9999]:
    s = G.cn4(x)
    if re.search(r"\d", s):
        bad("cn4(%d) 混入阿拉伯数字：%s" % (x, s))
    if s != ref_read4(x):
        bad("cn4(%d)=%s，参考实现=%s" % (x, s, ref_read4(x)))
print("[1] cn4 全汉字且与标准读法一致")

# ---------- 2) g_read_big ----------
G.rng.seed(7)
for _ in range(800):
    it = G.g_read_big()
    n = int(re.search(r"(\d+)", it["q"]).group(1))
    opts = it["opts"]
    right = str(opts[it["a"]])
    if right != ref_read(n):
        bad("读法错误 %d -> %s（应为 %s）" % (n, right, ref_read(n)))
    for o in opts:
        if re.search(r"\d", str(o)):
            bad("选项混入阿拉伯数字：" + str(o))
    if len(set(map(str, opts))) != len(opts):
        bad("选项重复：" + str(opts))
print("[2] g_read_big 读法与独立参考实现一致")

# ---------- 3) g_approx_num 四舍五入 ----------
G.rng.seed(11)
for _ in range(800):
    it = G.g_approx_num()
    m = re.search(r"(\d+) 省略(万|亿)后面的尾数", it["q"])
    n, to = int(m.group(1)), m.group(2)
    base = 10000 if to == "万" else 100000000
    v = math.floor(n / base + 0.5)
    right = str(it["opts"][it["a"]])
    if right != "%d %s" % (v, to):
        bad("四舍五入错误 %d -> %s（应为 %d %s）" % (n, right, v, to))
    if n % base == base // 2:
        bad("疑似银行家舍入：" + it["q"])
print("[3] g_approx_num 四舍五入正确")

# ---------- 4) g_encode_code ----------
G.rng.seed(13)
for _ in range(500):
    it = G.g_encode_code()
    code = re.search(r"身份证号 (\d+)", it["q"]).group(1)
    if len(code) != 18:
        bad("身份证号不是 18 位：" + code)
    right = str(it["opts"][it["a"]])
    mm = re.match(r"(\d{4}) 年 (\d{1,2}) 月 (\d{1,2}) 日", right)
    if not mm:
        bad("出生日期选项格式异常：" + right)
    else:
        y, mo, d = int(mm.group(1)), int(mm.group(2)), int(mm.group(3))
        if "%04d%02d%02d" % (y, mo, d) != code[6:14]:
            bad("出生日期与码段不符：%s vs %s" % (code[6:14], right))
    if "第 7 位到第 14 位" not in it["sol"]:
        bad("解析未说明出生日期码位：" + it["sol"])
print("[4] g_encode_code 位数与出生日期码位正确")

print("冒烟测试：" + ("全部通过" if fail == 0 else str(fail) + " 处失败"))
sys.exit(0 if fail == 0 else 1)
