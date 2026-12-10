# -*- coding: utf-8 -*-
"""
苏教版四年级数学学习 App · 后端（多用户版）
FastAPI + Python 内置 sqlite3，零前端构建工具。

账号体系
--------
· 家长账号 role=parent（user 固定为 "parent"），口令来自环境变量 APP_PASSCODE，
  或首次初始化时在网页上设置。
· 孩子账号 role=child，每个账号带年级（3/4/5/6），进度与错题本各自独立。
· 会话用服务端 sessions 表 + HttpOnly Cookie，不接受请求体里的 user 参数，
  杜绝越权读写他人进度。

接口
----
  GET  /                 -> web/index.html
  GET  /pages/*          -> 课本页图（静态）
  GET  /api/bootstrap    -> 是否已初始化、账号列表（登录页用）
  POST /api/init         -> 首次初始化：家长口令 + 孩子账号
  POST /api/login        -> 登录（家长 / 孩子）
  POST /api/logout       -> 退出登录
  GET  /api/me           -> 当前登录用户
  PUT  /api/me           -> 改自己的年级（会清空关卡进度）
  GET  /api/users        -> 家长：账号列表 + 各账号学习概览
  POST /api/users        -> 家长：新增孩子账号
  DELETE /api/users/{u}  -> 家长：删除孩子账号
  POST /api/users/{u}/passcode -> 家长：重置孩子口令
  POST /api/users/{u}/grade     -> 家长：改孩子年级
  POST /api/users/{u}/reset     -> 家长：清空某账号进度
  GET  /api/questions    -> 题库（按当前用户年级分档取题）
  GET  /api/state        -> 读取当前用户进度 / 星级 / 错题本
  POST /api/state        -> 合并写入（多设备实时同步）
  POST /api/state/reset  -> 清理进度（all / wrong / unit）
  GET  /api/health       -> 健康检查
"""
import hashlib
import hmac
import json
import os
import secrets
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

PARENT_USER = "parent"
SESSION_COOKIE = "sma_session"
SESSION_TTL = 60 * 60 * 24 * 30          # 30 天
PBKDF2_ROUNDS = 120000
GRADES = ("3", "4", "5", "6")
GRADE_NAMES = {"3": "三年级", "4": "四年级", "5": "五年级", "6": "六年级"}
CHILD_AVATARS = ("🐯", "🐰", "🐼", "🦊", "🐨", "🐯", "🐹", "🐻", "🐮", "🐸")

ENV_PASSCODE = os.environ.get("APP_PASSCODE", "").strip()

app = FastAPI(title="苏教版四年级数学学习 App", version="unit01-v3-multiuser")

# 登录失败限流（进程内即可，重启清零）
_fail_state = {}


# ------------------------------------------------------------------ 工具
def hash_pw(pw, salt):
    return hashlib.pbkdf2_hmac(
        "sha256", pw.encode("utf-8"), bytes.fromhex(salt), PBKDF2_ROUNDS
    ).hex()


def new_salt():
    return secrets.token_hex(16)


def norm_user(u):
    """账号名规范化：只保留字母数字下划线连字符与中文，限长 16。"""
    u = str(u or "").strip()
    u = "".join(ch for ch in u if ch.isalnum() or ch in "_-").lower()
    return u[:16]


def grade_of(g):
    g = str(g or "4").strip()
    return g if g in GRADES else "4"


def grade_plan(grade):
    """按年级给出（每关题量, 取题方式）。

    三年级用四上教材属于提前学，题干与步骤要降一档：只出基础与中等题，
    基础题不足 6 题的关卡才用最轻的拔高题补齐，避免一关只剩三四道；
    四年级全量 13 题，由易到难；五、六年级全量但先做拔高题。
    """
    grade = grade_of(grade)
    if grade == "3":
        return 9, "easy"
    if grade in ("5", "6"):
        return 13, "hard"
    return 13, "full"


def select_items(items, mode):
    """按难度档位挑选并排序本关题目（保持题库原始顺序做稳定分组）。"""
    lv1, lv2, lv3 = [], [], []
    for it in items:
        lv = int(it.get("lv", 2) or 2)
        if lv <= 1:
            lv1.append(it)
        elif lv == 2:
            lv2.append(it)
        else:
            lv3.append(it)
    if mode == "hard":
        return lv3 + lv2 + lv1
    if mode == "full":
        return lv1 + lv2 + lv3
    sel = lv1 + lv2
    if len(sel) < 6:
        # 基础题太少的关卡，用最轻的拔高题补到 6 题，保证一关不至于只有几道
        sel = sel + lv3[:6 - len(sel)]
    return sel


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
        conn.execute(
            "CREATE TABLE IF NOT EXISTS users ("
            " user TEXT PRIMARY KEY, name TEXT NOT NULL, grade TEXT NOT NULL,"
            " role TEXT NOT NULL, pw_hash TEXT NOT NULL, salt TEXT NOT NULL,"
            " avatar TEXT NOT NULL DEFAULT '', created_at REAL NOT NULL,"
            " last_login REAL NOT NULL DEFAULT 0)"
        )
        conn.execute(
            "CREATE TABLE IF NOT EXISTS sessions ("
            " token TEXT PRIMARY KEY, user TEXT NOT NULL, created_at REAL NOT NULL,"
            " expires_at REAL NOT NULL)"
        )
        conn.commit()
        yield conn
    finally:
        conn.close()


def empty_state():
    return {"units": {}, "wrong": {}, "stats": {"days": {}}, "ts": 0}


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
    if not isinstance(data, dict):
        data = empty_state()
    data.setdefault("units", {})
    data.setdefault("wrong", {})
    data.setdefault("stats", {"days": {}})
    data.setdefault("ts", 0)
    return data, row[1]


def merge_state(old, new):
    """多设备合并：按条目的 ts 后写覆盖，星级与错误次数取较大值。"""
    out = empty_state()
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

    # 每日做题量：按日期取较大值，多设备合并不会互相覆盖
    od = (old.get("stats") or {}).get("days") or {}
    nd = (new.get("stats") or {}).get("days") or {}
    days = {}
    for day in set(od) | set(nd):
        o = od.get(day) or {}
        n = nd.get(day) or {}
        pick = n if float(n.get("ts", 0) or 0) >= float(o.get("ts", 0) or 0) else o
        days[day] = {
            "count": max(int(o.get("count", 0) or 0), int(n.get("count", 0) or 0)),
            "ts": max(float(o.get("ts", 0) or 0), float(n.get("ts", 0) or 0)),
        }
    out["stats"] = {"days": days}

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
def load_questions(grade="4"):
    books = []
    kp_names = {}
    total = 0
    limit, mode = grade_plan(grade)
    if QUESTIONS_DIR.is_dir():
        for f in sorted(QUESTIONS_DIR.glob("*.json")):
            try:
                with open(f, encoding="utf-8") as fh:
                    data = json.load(fh)
            except Exception:
                continue
            for b in data.get("books", []):
                target = next((x for x in books if x.get("id") == b.get("id")), None)
                if target is None:
                    target = {"id": b.get("id"), "name": b.get("name"), "units": []}
                    books.append(target)
                have = {u.get("id") for u in target["units"]}
                for u in b.get("units", []):
                    if u.get("id") in have:
                        continue
                    # 按年级分档出题：难度分层后取本档题目
                    items = select_items(list(u.get("items", [])), mode)[:limit]
                    target["units"].append({
                        "id": u.get("id"), "name": u.get("name"),
                        "chapter": u.get("chapter"), "chapter_pages": u.get("chapter_pages"),
                        "pages": u.get("pages"), "points": u.get("points"),
                        "kp_names": u.get("kp_names"), "items": items,
                    })
                    total += len(items)
            kp_names.update(data.get("kp_names", {}) or {})
    return {
        "meta": {
            "title": "苏教版四年级数学 · 上册第 1 单元",
            "textbook": "苏教版 义务教育教科书 数学 四年级上册（2022 年版课程标准修订）",
            "version": "unit01-v3-multiuser",
            "total_items": total,
            "grade": grade_of(grade),
            "grade_name": GRADE_NAMES[grade_of(grade)],
            "per_unit": limit,
        },
        "books": books,
        "kp_names": kp_names,
    }


def all_items():
    """全库题目（错题重做时按 id 找题用，不受年级分档限制）。"""
    out = []
    if not QUESTIONS_DIR.is_dir():
        return out
    for f in sorted(QUESTIONS_DIR.glob("*.json")):
        try:
            with open(f, encoding="utf-8") as fh:
                data = json.load(fh)
        except Exception:
            continue
        for b in data.get("books", []):
            for u in b.get("units", []):
                for it in u.get("items", []):
                    out.append(it)
    return out


# ------------------------------------------------------------------ 会话
def token_of(request):
    return request.cookies.get(SESSION_COOKIE, "") or ""


def current_user(request):
    """返回当前登录用户行；未登录或过期返回 None。"""
    tok = token_of(request)
    if not tok:
        return None
    now = time.time()
    with db() as conn:
        row = conn.execute(
            "SELECT s.user, s.expires_at, u.name, u.grade, u.role, u.avatar"
            " FROM sessions s LEFT JOIN users u ON u.user = s.user"
            " WHERE s.token = ?", (tok,)
        ).fetchone()
        if not row:
            return None
        if float(row[1]) < now:
            conn.execute("DELETE FROM sessions WHERE token = ?", (tok,))
            conn.commit()
            return None
    if not row[0]:
        return None
    return {
        "user": row[0], "name": row[2] or row[0], "grade": grade_of(row[3]),
        "role": row[4] or "child", "avatar": row[5] or "",
    }


def is_parent(user):
    return bool(user) and user.get("role") == "parent"


def parent_passcode():
    """家长口令：优先环境变量，否则取数据库里的。"""
    if ENV_PASSCODE:
        return ENV_PASSCODE
    with db() as conn:
        row = conn.execute(
            "SELECT pw_hash, salt FROM users WHERE user = ?", (PARENT_USER,)
        ).fetchone()
    if not row:
        return ""
    return row[0] + ":" + row[1]


def check_parent_passcode(code):
    """校验家长口令，返回 True/False。"""
    if not code:
        return False
    if ENV_PASSCODE:
        return hmac.compare_digest(str(code), ENV_PASSCODE)
    with db() as conn:
        row = conn.execute(
            "SELECT pw_hash, salt FROM users WHERE user = ?", (PARENT_USER,)
        ).fetchone()
    if not row:
        return False
    return hmac.compare_digest(hash_pw(str(code), row[1]), row[0])


def parent_hint():
    return "家长口令由环境变量 APP_PASSCODE 指定" if ENV_PASSCODE else "家长口令在首次初始化时设置"


def rate_limit(user):
    """登录失败限流：同一账号连续失败 5 次锁 60 秒。"""
    now = time.time()
    fails, until = _fail_state.get(user, (0, 0.0))
    if until > now:
        return False
    if until and until <= now:
        _fail_state[user] = (0, 0.0)
    return True


def note_fail(user):
    now = time.time()
    fails, until = _fail_state.get(user, (0, 0.0))
    fails += 1
    if fails >= 5:
        _fail_state[user] = (fails, now + 60)
    else:
        _fail_state[user] = (fails, 0.0)


def clear_fail(user):
    _fail_state.pop(user, None)


def new_session(user):
    tok = secrets.token_urlsafe(32)
    now = time.time()
    with db() as conn:
        conn.execute("DELETE FROM sessions WHERE expires_at < ?", (now,))
        conn.execute(
            "INSERT INTO sessions (token, user, created_at, expires_at) VALUES (?, ?, ?, ?)",
            (tok, user, now, now + SESSION_TTL),
        )
        conn.execute("UPDATE users SET last_login = ? WHERE user = ?", (now, user))
        conn.commit()
    return tok


def drop_session(request):
    tok = token_of(request)
    if not tok:
        return
    with db() as conn:
        conn.execute("DELETE FROM sessions WHERE token = ?", (tok,))
        conn.commit()


# ------------------------------------------------------------------ 账号
def list_users():
    with db() as conn:
        rows = conn.execute(
            "SELECT user, name, grade, role, avatar, created_at, last_login FROM users"
            " ORDER BY role DESC, created_at ASC"
        ).fetchall()
    return [
        {
            "user": r[0], "name": r[1], "grade": grade_of(r[2]),
            "grade_name": GRADE_NAMES[grade_of(r[2])], "role": r[3],
            "avatar": r[4], "created_at": r[5], "last_login": r[6],
        }
        for r in rows
    ]


def create_user(name, grade, passcode, role="child"):
    user = norm_user(name)
    if not user:
        return None, "账号名只能用字母、数字、下划线或短横线"
    if len(str(passcode or "")) < 4:
        return None, "口令至少 4 位"
    salt = new_salt()
    avatar = ""
    if role == "child":
        with db() as conn:
            used = {r[0] for r in conn.execute("SELECT avatar FROM users").fetchall()}
        avatar = next((a for a in CHILD_AVATARS if a not in used), CHILD_AVATARS[0])
    now = time.time()
    with db() as conn:
        if conn.execute("SELECT 1 FROM users WHERE user = ?", (user,)).fetchone():
            return None, "账号 " + user + " 已存在"
        conn.execute(
            "INSERT INTO users (user, name, grade, role, pw_hash, salt, avatar,"
            " created_at, last_login) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0)",
            (user, str(name).strip()[:16], grade_of(grade), role,
             hash_pw(str(passcode), salt), salt, avatar, now),
        )
        conn.commit()
    return user, None


def child_stats(user):
    state, updated = read_state(user)
    units = state.get("units", {})
    done = sum(1 for v in units.values() if int(v.get("firstOk", 0) or 0) > 0)
    stars = sum(int(v.get("stars", 0) or 0) for v in units.values())
    wrong = sum(1 for w in state.get("wrong", {}).values() if not w.get("fixed"))
    return {
        "units_done": done, "units_total": len(units), "stars": stars,
        "wrong": wrong, "updated_at": updated,
    }


# ------------------------------------------------------------------ 初始化
@app.get("/api/bootstrap")
def api_bootstrap():
    users = list_users()
    return {
        "initialized": bool(users),
        "env_passcode": bool(ENV_PASSCODE),
        "parent_hint": parent_hint(),
        "accounts": [
            {"user": u["user"], "name": u["name"], "grade": u["grade"],
             "grade_name": u["grade_name"], "role": u["role"], "avatar": u["avatar"]}
            for u in users
        ],
    }


@app.post("/api/init")
async def api_init(request: Request):
    if list_users():
        return JSONResponse({"ok": False, "error": "系统已初始化"}, status_code=400)
    try:
        body = await request.json()
    except Exception:
        body = {}
    parent_pw = str(body.get("parent_passcode") or "")
    if ENV_PASSCODE:
        if parent_pw and not hmac.compare_digest(parent_pw, ENV_PASSCODE):
            return JSONResponse({"ok": False, "error": "家长口令与 APP_PASSCODE 不一致"}, status_code=400)
        parent_pw = ENV_PASSCODE
    elif len(parent_pw) < 4:
        return JSONResponse({"ok": False, "error": "家长口令至少 4 位"}, status_code=400)

    salt = new_salt()
    now = time.time()
    with db() as conn:
        conn.execute(
            "INSERT INTO users (user, name, grade, role, pw_hash, salt, avatar,"
            " created_at, last_login) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0)",
            (PARENT_USER, "家长", "4", "parent", hash_pw(parent_pw, salt), salt, "", now),
        )
        conn.commit()

    made = []
    for c in (body.get("children") or []):
        name = str(c.get("name") or "").strip()
        if not name:
            continue
        user, err = create_user(name, c.get("grade", "4"), c.get("passcode", "1234"))
        if user:
            made.append(user)
    return {"ok": True, "parent": PARENT_USER, "children": made}


# ------------------------------------------------------------------ 登录
@app.post("/api/login")
async def api_login(request: Request):
    try:
        body = await request.json()
    except Exception:
        body = {}
    user = norm_user(body.get("user"))
    code = str(body.get("passcode") or "")
    if not user:
        return JSONResponse({"ok": False, "error": "请选择账号"}, status_code=400)
    if not rate_limit(user):
        return JSONResponse({"ok": False, "error": "失败次数过多，请 1 分钟后再试"}, status_code=429)

    with db() as conn:
        row = conn.execute(
            "SELECT name, grade, role, pw_hash, salt FROM users WHERE user = ?", (user,)
        ).fetchone()
    if not row:
        note_fail(user)
        return JSONResponse({"ok": False, "error": "账号或口令不对"}, status_code=401)
    if not hmac.compare_digest(hash_pw(code, row[4]), row[3]):
        note_fail(user)
        return JSONResponse({"ok": False, "error": "账号或口令不对"}, status_code=401)

    clear_fail(user)
    tok = new_session(user)
    resp = JSONResponse({
        "ok": True,
        "user": user, "name": row[0], "grade": grade_of(row[1]),
        "grade_name": GRADE_NAMES[grade_of(row[1])], "role": row[2],
    })
    resp.set_cookie(
        SESSION_COOKIE, tok, httponly=True, samesite="lax",
        max_age=SESSION_TTL, path="/",
    )
    return resp


@app.post("/api/logout")
def api_logout(request: Request):
    drop_session(request)
    resp = JSONResponse({"ok": True})
    resp.delete_cookie(SESSION_COOKIE, path="/")
    return resp


@app.get("/api/me")
def api_me(request: Request):
    u = current_user(request)
    if not u:
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    u["grade_name"] = GRADE_NAMES[u["grade"]]
    return u


@app.put("/api/me")
async def api_me_put(request: Request):
    u = current_user(request)
    if not u:
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        body = {}
    g = grade_of(body.get("grade"))
    if g == u["grade"]:
        return {"ok": True, "grade": g}
    with db() as conn:
        conn.execute("UPDATE users SET grade = ? WHERE user = ?", (g, u["user"]))
        conn.commit()
    # 年级变了，题目分档也变：关卡进度按新口径重算，清掉旧口径的星级
    state, _ = read_state(u["user"])
    state["units"] = {}
    state["ts"] = time.time()
    write_state(u["user"], state)
    return {"ok": True, "grade": g}


# ------------------------------------------------------------------ 家长管理
def require_parent(request):
    u = current_user(request)
    if not is_parent(u):
        return None
    return u


@app.get("/api/users")
def api_users(request: Request):
    if not require_parent(request):
        return JSONResponse({"error": "unauthorized"}, status_code=403)
    out = []
    for u in list_users():
        u["stats"] = child_stats(u["user"]) if u["role"] == "child" else {}
        out.append(u)
    return {"users": out}


@app.post("/api/users")
async def api_users_post(request: Request):
    if not require_parent(request):
        return JSONResponse({"error": "unauthorized"}, status_code=403)
    try:
        body = await request.json()
    except Exception:
        body = {}
    user, err = create_user(
        body.get("name"), body.get("grade", "4"), body.get("passcode", "1234"), "child"
    )
    if not user:
        return JSONResponse({"ok": False, "error": err}, status_code=400)
    return {"ok": True, "user": user}


@app.delete("/api/users/{user}")
def api_users_del(user: str, request: Request):
    if not require_parent(request):
        return JSONResponse({"error": "unauthorized"}, status_code=403)
    if user == PARENT_USER:
        return JSONResponse({"ok": False, "error": "不能删除家长账号"}, status_code=400)
    with db() as conn:
        conn.execute("DELETE FROM users WHERE user = ?", (user,))
        conn.execute("DELETE FROM state WHERE user = ?", (user,))
        conn.execute("DELETE FROM sessions WHERE user = ?", (user,))
        conn.commit()
    return {"ok": True}


@app.post("/api/users/{user}/passcode")
async def api_user_passcode(user: str, request: Request):
    if not require_parent(request):
        return JSONResponse({"error": "unauthorized"}, status_code=403)
    try:
        body = await request.json()
    except Exception:
        body = {}
    code = str(body.get("passcode") or "")
    if len(code) < 4:
        return JSONResponse({"ok": False, "error": "口令至少 4 位"}, status_code=400)
    salt = new_salt()
    with db() as conn:
        row = conn.execute("SELECT 1 FROM users WHERE user = ?", (user,)).fetchone()
        if not row:
            return JSONResponse({"ok": False, "error": "账号不存在"}, status_code=404)
        conn.execute(
            "UPDATE users SET pw_hash = ?, salt = ? WHERE user = ?",
            (hash_pw(code, salt), salt, user),
        )
        conn.execute("DELETE FROM sessions WHERE user = ?", (user,))
        conn.commit()
    return {"ok": True}


@app.post("/api/users/{user}/grade")
async def api_user_grade(user: str, request: Request):
    if not require_parent(request):
        return JSONResponse({"error": "unauthorized"}, status_code=403)
    try:
        body = await request.json()
    except Exception:
        body = {}
    g = grade_of(body.get("grade"))
    with db() as conn:
        if not conn.execute("SELECT 1 FROM users WHERE user = ?", (user,)).fetchone():
            return JSONResponse({"ok": False, "error": "账号不存在"}, status_code=404)
        conn.execute("UPDATE users SET grade = ? WHERE user = ?", (g, user))
        conn.commit()
    state, _ = read_state(user)
    state["units"] = {}
    state["ts"] = time.time()
    write_state(user, state)
    return {"ok": True, "grade": g}


@app.post("/api/users/{user}/reset")
def api_user_reset(user: str, request: Request):
    if not require_parent(request):
        return JSONResponse({"error": "unauthorized"}, status_code=403)
    if user == PARENT_USER:
        return JSONResponse({"ok": False, "error": "不能重置家长账号"}, status_code=400)
    state = empty_state()
    state["ts"] = time.time()
    write_state(user, state)
    return {"ok": True}


# ------------------------------------------------------------------ 业务接口
@app.get("/api/questions")
def api_questions(request: Request):
    u = current_user(request)
    if not u:
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    return load_questions(u["grade"])


@app.get("/api/state")
def api_state(request: Request):
    u = current_user(request)
    if not u:
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    state, updated = read_state(u["user"])
    return {"user": u["user"], "state": state, "updated_at": updated}


@app.post("/api/state")
async def api_state_post(request: Request):
    u = current_user(request)
    if not u:
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        body = {}
    incoming = body.get("state") or empty_state()
    old, _ = read_state(u["user"])
    merged = merge_state(old, incoming)
    merged["ts"] = time.time()
    updated = write_state(u["user"], merged)
    return {"ok": True, "user": u["user"], "state": merged, "updated_at": updated}


@app.post("/api/state/reset")
async def api_state_reset(request: Request):
    u = current_user(request)
    if not u:
        return JSONResponse({"error": "unauthorized"}, status_code=401)
    try:
        body = await request.json()
    except Exception:
        body = {}
    scope = str(body.get("scope") or "all")
    state, _ = read_state(u["user"])
    if scope == "wrong":
        state["wrong"] = {}
    elif scope == "unit":
        unit = str(body.get("unit") or "")
        state["units"].pop(unit, None)
    else:
        state["units"] = {}
        state["wrong"] = {}
    state["ts"] = time.time()
    write_state(u["user"], state)
    return {"ok": True, "scope": scope, "state": state}


@app.get("/api/health")
def api_health():
    return {
        "ok": True, "questions_dir": str(QUESTIONS_DIR), "db": str(DB_PATH),
        "users": len(list_users()),
    }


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
