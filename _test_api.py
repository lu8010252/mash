# -*- coding: utf-8 -*-
"""本地接口实测：登录、/api/questions、/api/state 读写、课本页图、数据库落盘。

用法：
    python _test_api.py [BASE] [家长口令]
BASE 默认 http://127.0.0.1:8000；口令默认取环境变量 APP_PASSCODE，再回退到 parent123。
"""
import http.cookiejar
import json
import os
import sqlite3
import sys
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
PASS = sys.argv[2] if len(sys.argv) > 2 else (os.environ.get("APP_PASSCODE") or "parent123")
DATA_DIR = (len(sys.argv) > 3 and sys.argv[3]) or os.environ.get("APP_DATA_DIR") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "data")
ok = True

cj = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))


def show(name, cond, detail=""):
    global ok
    ok = ok and bool(cond)
    print(("[PASS] " if cond else "[FAIL] ") + name + ("  " + detail if detail else ""))


def req(path, method="GET", data=None):
    body = json.dumps(data).encode("utf-8") if data is not None else None
    r = urllib.request.Request(BASE + path, data=body, method=method,
                               headers={"Content-Type": "application/json"})
    with opener.open(r, timeout=15) as resp:
        return resp.status, resp.headers.get("Content-Type", ""), resp.read()


# 0 初始化（首次运行时建立家长账号）再登录
st, ct, body = req("/api/bootstrap")
boot = json.loads(body.decode("utf-8"))
if not boot.get("initialized"):
    st, ct, body = req("/api/init", "POST", {"parent_passcode": PASS, "children": []})
    show("POST /api/init 初始化成功", st == 200, f"status={st}")

st, ct, body = req("/api/login", "POST", {"user": "parent", "passcode": PASS})
me = json.loads(body.decode("utf-8"))
show("POST /api/login 家长登录成功", st == 200 and me.get("user") == "parent", f"user={me.get('user')}")

# 1 首页
st, ct, body = req("/")
show("GET / 返回 200 且是 HTML", st == 200 and "html" in ct.lower(), f"status={st} len={len(body)}")

# 2 题库
st, ct, body = req("/api/questions")
db = json.loads(body.decode("utf-8"))
books = db.get("books") or []
units = [u for b in books for u in (b.get("units") or [])]
items = sum(len(u["items"]) for u in units)
show("GET /api/questions 返回 200", st == 200, f"status={st}")
# 期望值从题库目录动态推导（支持上下册多本），避免每加一个单元就要改断言
QDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "questions")
_book_units = {}
for _fn in sorted(os.listdir(QDIR)):
    if not _fn.endswith(".json"):
        continue
    with open(os.path.join(QDIR, _fn), encoding="utf-8") as _fh:
        _d = json.load(_fh)
    for _b in _d.get("books", []):
        _book_units.setdefault(_b.get("id"), []).extend(_b.get("units") or [])
_order = [x for x in ("up", "dn") if x in _book_units] + [x for x in _book_units if x not in ("up", "dn")]
expect_ids, exp_items = [], 0
for _bid in _order:
    expect_ids += [u["id"] for u in _book_units[_bid]]
    exp_items += sum(len(u["items"]) for u in _book_units[_bid])
first_page = _book_units[_order[0]][0]["pages"] if _order else ""
last_page = _book_units[_order[-1]][-1]["pages"] if _order else ""

show(f"题库含 {len(expect_ids)} 关且总题数 {exp_items}",
     len(units) == len(expect_ids) and items == exp_items,
     f"units={len(units)} items={items} meta={db['meta']['total_items']}")
show("每关 13 题", all(len(u["items"]) == 13 for u in units))
show("关卡 id 顺序与题库文件一致",
     [u["id"] for u in units] == expect_ids,
     f"{expect_ids[0]}…{expect_ids[-1]}（{len(_order)} 册）")
show("首末关卡页码指向课本",
     units[0]["pages"] == first_page and units[-1]["pages"] == last_page,
     f"{units[0]['pages']} {units[-1]['pages']}")

# 3 读状态
st, ct, body = req("/api/state")
j = json.loads(body.decode("utf-8"))
show("GET /api/state 返回 200", st == 200, f"status={st} user={j.get('user')}")
before = json.dumps(j["state"], ensure_ascii=False, sort_keys=True)

# 4 写状态
payload = {
    "user": "default",
    "state": {
        "units": {"u1-1": {"stars": 3, "firstOk": 12, "total": 12, "ts": 1700000000000},
                  "u2-1": {"stars": 2, "firstOk": 8, "total": 13, "ts": 1700000000000}},
        "wrong": {"u1-1-01": {"id": "u1-1-01", "uid": "u1-1", "q": "测试题",
                             "a": 3, "type": "input", "times": 2, "fixed": False,
                             "ts": 1700000000000}},
        "ts": 1700000000000,
    },
}
st, ct, body = req("/api/state", "POST", payload)
j2 = json.loads(body.decode("utf-8"))
show("POST /api/state 返回 200", st == 200, f"status={st}")
show("POST 后回读含已写入的星级与错题",
     j2["state"]["units"]["u1-1"]["stars"] == 3 and "u1-1-01" in j2["state"]["wrong"]
     and j2["state"]["units"]["u2-1"]["stars"] == 2)

# 5 持久化：重新 GET
st, ct, body = req("/api/state")
j3 = json.loads(body.decode("utf-8"))
after = json.dumps(j3["state"], ensure_ascii=False, sort_keys=True)
show("GET /api/state 能读回上次写入的数据（持久化）",
     after != before and j3["state"]["units"]["u1-1"]["stars"] == 3)

# 6 课本页图
st, ct, body = req("/pages/up/P002.jpg")
show("GET /pages/up/P002.jpg 返回 200 且是 JPEG", st == 200 and "jpeg" in ct.lower(),
     f"status={st} ct={ct} bytes={len(body)}")
st, ct, body = req("/pages/dn/P001.jpg")
show("GET /pages/dn/P001.jpg 返回 200", st == 200, f"status={st} bytes={len(body)}")

# 7 数据库落盘
dbp = os.path.join(DATA_DIR, "math.db")
show("math.db 已生成", os.path.isfile(dbp), dbp)
if os.path.isfile(dbp):
    conn = sqlite3.connect(dbp)
    rows = conn.execute("SELECT user FROM state").fetchall()
    show("数据库内含家长账号的进度行", any(r[0] == "parent" for r in rows), f"rows={len(rows)}")
    conn.close()

print("ALL PASS" if ok else "HAS FAILURE")
