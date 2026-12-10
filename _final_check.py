# -*- coding: utf-8 -*-
"""上册拔高档重做 —— 全库终检。"""
import json, os, re, collections
ROOT = r"E:\ai work\四年级数学"
QDIR = os.path.join(ROOT, "questions")
UP = ["questions_unit0%d.json" % i for i in range(1, 7)]
DN = sorted(f for f in os.listdir(QDIR) if f.startswith("questions_dn_unit"))

def load(fn):
    return json.load(open(os.path.join(QDIR, fn), encoding="utf-8"))

def items(d):
    for b in d.get("books", []):
        for u in b.get("units", []):
            for it in u.get("items", []):
                yield u, it

issues = collections.defaultdict(list)
stems = {}
hard_all = []
lvcount = collections.Counter()
unit_stats = []

def add(tag, u, it, msg):
    issues[tag].append("%s %s | %s | %s" % (tag, u.get("id"), it.get("id"), msg))

for fn in UP + DN:
    d = load(fn)
    nu = 0; nq = 0; lv = collections.Counter()
    for u, it in items(d):
        nu += 1; nq += 1
        lv[it.get("lv")] += 1
        lvcount[it.get("lv")] += 1
        q = it.get("q", "")
        sol = (it.get("sol") or "").strip()
        if not sol:
            add("缺解析", u, it, q[:30])
        if "。。" in sol or "。。" in q:
            add("连续句号", u, it, sol[:40])
        if re.search(r"[0-9]", (it.get("hint") or "") + (it.get("hint2") or "")):
            add("提示泄题", u, it, q[:30])
        if it.get("type") == "choice":
            opts = it.get("opts") or []
            a = it.get("a")
            if not isinstance(a, int) or not (0 <= a < len(opts)):
                add("选项下标异常", u, it, str(a))
            else:
                if opts[a] and opts[a] not in sol:
                    add("解析未含正确选项", u, it, opts[a])
        else:
            a = str(it.get("a", "")).strip()
            if a and a not in sol:
                add("解析未含答案", u, it, a + " | " + sol[:40])
        key = re.sub(r"\s+", "", q)
        if key in stems:
            add("题干重复", u, it, "与 " + stems[key])
        else:
            stems[key] = fn + " " + it.get("id", "")
        if fn in UP and it.get("lv") == 3:
            hard_all.append((fn, u.get("id"), it))
    unit_stats.append((fn, nu, nq, dict(sorted(lv.items()))))

print("=== 各文件 关/题/难度分布 ===")
for fn, nu, nq, lv in unit_stats:
    print("  %-26s 关=%-3d 题=%-4d %s" % (fn, nu, nq, lv))
print("全库难度分布:", dict(sorted(lvcount.items())))
print("上册拔高题合计:", len(hard_all))
print()
print("=== 问题汇总 ===")
total = 0
for k in sorted(issues):
    print("  [%s] %d 处" % (k, len(issues[k])))
    for x in issues[k][:12]:
        print("      ", x)
    total += len(issues[k])
print("总计问题：", total)

print("=== 拔高档「纯识记/一步套模板」粗筛 ===")
RECITE = re.compile(r"个万是|个千是|个百是|个十万是|个万$|读作（|写作（|改写成用")
weak = []
for fn, uid, it in hard_all:
    q = it.get("q", "")
    if RECITE.search(q):
        weak.append((fn, uid, it.get("id"), q, it.get("a")))
print("命中粗筛规则：", len(weak))
for w in weak:
    print("   ", w[0], w[1], w[2], w[3], "答案=", w[4])
