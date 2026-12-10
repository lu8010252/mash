# -*- coding: utf-8 -*-
"""本地接口实测：/api/questions、/api/state、/api/state(POST)、/pages/up/P002.jpg、/ 。"""
import json
import os
import sqlite3
import urllib.request

BASE = "http://127.0.0.1:8000"
ok = True


def show(name, cond, detail=""):
    global ok
    ok = ok and bool(cond)
    print(("[PASS] " if cond else "[FAIL] ") + name + ("  " + detail if detail else ""))


def req(path, method="GET", data=None):
    body = json.dumps(data).encode("utf-8") if data is not None else None
    r = urllib.request.Request(BASE + path, data=body, method=method,
                               headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=15) as resp:
        return resp.status, resp.headers.get("Content-Type", ""), resp.read()


# 1 首页
st, ct, body = req("/")
show("GET / 返回 200 且是 HTML", st == 200 and "html" in ct.lower(), f"status={st} len={len(body)}")

# 2 题库
st, ct, body = req("/api/questions")
db = json.loads(body.decode("utf-8"))
units = db["books"][0]["units"]
items = sum(len(u["items"]) for u in units)
show("GET /api/questions 返回 200", st == 200, f"status={st}")
show("题库含 15 关且总题数在 120-210", len(units) == 15 and 120 <= items <= 210,
     f"units={len(units)} items={items} meta={db['meta']['total_items']}")
show("每关 8-14 题", all(8 <= len(u["items"]) <= 14 for u in units))
show("关卡 id 为 u1-1…u1-15", [u["id"] for u in units] == [f"u1-{i}" for i in range(1, 16)])

# 3 读状态
st, ct, body = req("/api/state")
j = json.loads(body.decode("utf-8"))
show("GET /api/state 返回 200", st == 200, f"status={st} user={j.get('user')}")
before = json.dumps(j["state"], ensure_ascii=False, sort_keys=True)

# 4 写状态
payload = {
    "user": "default",
    "state": {
        "units": {"u1-1": {"stars": 3, "firstOk": 12, "total": 12, "ts": 1700000000000}},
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
     j2["state"]["units"]["u1-1"]["stars"] == 3 and "u1-1-01" in j2["state"]["wrong"])

# 5 持久化：重新 GET
st, ct, body = req("/api/state")
j3 = json.loads(body.decode("utf-8"))
after = json.dumps(j3["state"], ensure_ascii=False, sort_keys=True)
show("GET /api/state 能读回上次写入的数据（持久化）", after != before and j3["state"]["units"]["u1-1"]["stars"] == 3)

# 6 课本页图
st, ct, body = req("/pages/up/P002.jpg")
show("GET /pages/up/P002.jpg 返回 200 且是 JPEG", st == 200 and "jpeg" in ct.lower(),
     f"status={st} ct={ct} bytes={len(body)}")
st, ct, body = req("/pages/dn/P001.jpg")
show("GET /pages/dn/P001.jpg 返回 200", st == 200, f"status={st} bytes={len(body)}")

# 7 数据库落盘
dbp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "math.db")
show("data/math.db 已生成", os.path.isfile(dbp), dbp)
if os.path.isfile(dbp):
    conn = sqlite3.connect(dbp)
    rows = conn.execute("SELECT user, payload FROM state").fetchall()
    show("数据库内含 default 用户进度行", any(r[0] == "default" for r in rows), f"rows={len(rows)}")
    conn.close()

print("ALL PASS" if ok else "HAS FAILURE")
