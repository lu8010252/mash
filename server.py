# -*- coding: utf-8 -*-
"""
苏教版四年级数学学习 App · 后端
FastAPI + Python 内置 sqlite3，零前端构建工具。

接口：
  GET  /                 -> web/index.html
  GET  /pages/*          -> 课本页图（静态）
  GET  /api/auth         -> 是否需要口令、当前是否已通过
  POST /api/login        -> 校验 APP_PASSCODE，成功下发会话 Cookie
  GET  /api/questions    -> 合并 questions/ 下所有题库 JSON
  GET  /api/state        -> 读取学习进度 / 星级 / 错题本
  POST /api/state        -> 合并写入（多设备实时同步）
"""
import hashlib
import hmac
import json
import os
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

BASE = Path(__file__).resolve().parent
WEB_DIR = BASE / "web"
PAGES_DIR = BASE / "pages"
QUESTIONS_DIR = BASE / "questions"
DATA_DIR = Path(os.environ.get("APP_DATA_DIR", str(BASE / "data")))
DB_PATH = DATA_DIR / "math.db"
USER_DEFAULT = "default"

PASSCODE = os.environ.get("APP_PASSCODE", "").strip()
TOKEN = hashlib.sha256(("sishu-math-v1::" + PASSCODE).encode("utf-8")).hexdigest() if PASSCODE else ""

app = FastAPI(title="苏教版四年级数学学习 App", version="unit01-v1")


# ------------------------------------------------------------------ 数据库
@contextmanager
def db():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS state ("
            " user TEXT PRIMARY KEY, payload TEXT NOT NULL, updated_at REAL NOT NULL)"
        )
        conn.commit()
        yield conn
    finally:
        conn.close()


def empty_state():
    return {"units": {}, "wrong": {}, "ts": 0}


def read_state(user):
    with db() as conn:
        row = conn.execute(
            "SELECT payload, updated_at FROM state WHERE user = ?", (user,)
        ).fetchone()
    if not row:
        return empty_state(), 0.0
    try:
        data = json.loads(row[0])
    except Exception:
        data = empty_state()
    return data, row[1]


def merge_state(old, new):
    """多设备合并：按条目的 ts 后写覆盖，星级与错误次数取较大值。"""
    out = empty_state()
    out["units"] = {}
    out["wrong"] = {}

    for key in set(old.get("units", {})) | set(new.get("units", {})):
        o = old.get("units", {}).get(key, {}) or {}
        n = new.get("units", {}).get(key, {}) or {}
        pick = n if float(n.get("ts", 0)) >= float(o.get("ts", 0)) else o
        merged = dict(pick)
        merged["stars"] = max(int(o.get("stars", 0) or 0), int(n.get("stars", 0) or 0))
        merged["firstOk"] = max(int(o.get("firstOk", 0) or 0), int(n.get("firstOk", 0) or 0))
        merged["total"] = max(int(o.get("total", 0) or 0), int(n.get("total", 0) or 0))
        out["units"][key] = merged

    for key in set(old.get("wrong", {})) | set(new.get("wrong", {})):
        o = old.get("wrong", {}).get(key, {}) or {}
        n = new.get("wrong", {}).get(key, {}) or {}
        pick = n if float(n.get("ts", 0)) >= float(o.get("ts", 0)) else o
        merged = dict(pick)
        merged["times"] = max(int(o.get("times", 0) or 0), int(n.get("times", 0) or 0))
        out["wrong"][key] = merged

    out["ts"] = max(float(old.get("ts", 0) or 0), float(new.get("ts", 0) or 0))
    return out


def write_state(user, state):
    ts = time.time()
    with db() as conn:
        conn.execute(
            "INSERT INTO state (user, payload, updated_at) VALUES (?, ?, ?) "
            "ON CONFLICT(user) DO UPDATE SET payload=excluded.payload, "
            "updated_at=excluded.updated_at",
            (user, json.dumps(state, ensure_ascii=False), ts),
        )
        conn.commit()
    return ts


# ------------------------------------------------------------------ 题库
def load_questions():
    books = []
    kp_names = {}
    total = 0
    if QUESTIONS_DIR.is_dir():
        for f in sorted(QUESTIONS_DIR.glob("*.json")):
            try:
                with open(f, encoding="utf-8") as fh:
                    db = json.load(fh)
            except Exception:
                continue
            for b in db.get("books", []):
                target = next((x for x in books if x.get("id") == b.get("id")), None)
                if target is None:
                    target = {"id": b.get("id"), "name": b.get("name"), "units": []}
                    books.append(target)
                have = {u.get("id") for u in target["units"]}
                for u in b.get("units", []):
                    if u.get("id") not in have:
                        target["units"].append(u)
                        total += len(u.get("items", []))
            kp_names.update(db.get("kp_names", {}) or {})
    return {
        "meta": {
            "title": "苏教版四年级数学 · 上册第 1 单元",
            "textbook": "苏教版 义务教育教科书 数学 四年级上册（2022 年版课程标准修订）",
            "version": "unit01-v1",
            "total_items": total,
        },
        "books": books,
        "kp_names": kp_names,
    }


# ------------------------------------------------------------------ 口令
def authorized(request):
    if not PASSCODE:
        return True
    ck = request.cookies.get("sma_token", "")
    return hmac.compare_digest(ck, TOKEN)


@app.get("/api/auth")
def api_auth(request: Request):
    return {"need": bool(PASSCODE), "ok": authorized(request)}


@app.post("/api/login")
async def api_login(request: Request):
    if not PASSCODE:
        return JSONResponse({"ok": True, "need": False})
    try:
        body = await request.json()
    except Exception:
        body = {}
    code = str(body.get("passcode", ""))
    if hmac.compare_digest(code, PASSCODE):
        resp = JSONResponse({"ok": True})
        resp.set_cookie(
            "sma_token", TOKEN, httponly=True, samesite="lax", max_age=60 * 60 * 24 * 30, path="/"
        )
        return resp
    return JSONResponse({"ok": False}, status_code=401)


# ------------------------------------------------------------------ 业务接口
@app.get("/api/questions")
def api_questions(request: Request):
    if not authorized(request):
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    return load_questions()


@app.get("/api/state")
def api_state(request: Request, user: str = USER_DEFAULT):
    if not authorized(request):
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    state, updated = read_state(user)
    return {"user": user, "state": state, "updated_at": updated}


@app.post("/api/state")
async def api_state_post(request: Request):
    if not authorized(request):
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        body = {}
    user = str(body.get("user") or USER_DEFAULT)
    incoming = body.get("state") or empty_state()
    old, _ = read_state(user)
    merged = merge_state(old, incoming)
    merged["ts"] = time.time()
    updated = write_state(user, merged)
    return {"user": user, "state": merged, "updated_at": updated}


@app.get("/api/health")
def api_health():
    return {"ok": True, "questions_dir": str(QUESTIONS_DIR), "db": str(DB_PATH)}


# ------------------------------------------------------------------ 静态资源
if WEB_DIR.is_dir():
    app.mount("/web", StaticFiles(directory=str(WEB_DIR)), name="web")
if PAGES_DIR.is_dir():
    app.mount("/pages", StaticFiles(directory=str(PAGES_DIR)), name="pages")


@app.get("/")
def index():
    idx = WEB_DIR / "index.html"
    if idx.is_file():
        return FileResponse(str(idx))
    return JSONResponse({"error": "web/index.html 未找到"}, status_code=404)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
