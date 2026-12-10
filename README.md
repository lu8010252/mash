# 四年级数学学习 App（苏教版）

给小学孩子做的数学练习 App：课本页图 + 分层题库 + 错题本 + **多用户账号** + 多设备进度同步。
零前端构建工具（原生单文件 HTML），后端是极简 FastAPI + SQLite，用 Docker 一键部署。
手机与平板同一套页面，答题、翻课本都按手指操作优化。

---

## 目录结构

```
server.py                  FastAPI 后端：账号 / 会话 / 题库 / 进度，多用户隔离
web/index.html             前端单文件（原生 HTML/CSS/JS，零构建）
questions/                 题库 JSON（由生成脚本产出，容器内只读挂载）
pages/up/P001-P114.jpg     上册课本页图（印刷页码 1:1 对应）
pages/dn/P001-P120.jpg     下册课本页图
data/math.db               账号 / 学习进度 / 星级 / 错题本（SQLite，多设备共享）
_gen_up_unit01.py          题库生成器：读知识点地图，答案全部由 Python 计算
_validate.py               题库校验脚本（结构/答案/字段/hint 泄题/算术复核）
_test_multi.py             多用户接口自测脚本（登录/隔离/越权/清理/家长管理）
知识点地图.md              194 个知识点清单（A1-1…A6-12 / B1-1…B8-7）
```

## 本机运行

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/python -m uvicorn server:app --host 0.0.0.0 --port 8000
```

Windows 也可以直接双击 `启动本机服务.bat`。
浏览器访问 http://localhost:8000/ ；同一 WiFi 下的手机/平板访问 http://<电脑局域网IP>:8000/ 。

## Docker 运行（推荐）

```bash
docker compose up -d --build
```

Compose 会把 `pages/`、`data/`、`questions/` 挂载进容器：

- `./pages:/app/pages:ro` —— 课本页图
- `./data:/app/data` —— 数据库（账号、进度、错题本都在这里，升级容器不会丢，务必备份）
- `./questions:/app/questions:ro` —— 题库

### ⚠️ 课本页图必须单独放

`pages/` 有几百 MB，按规范**不进 Git**（见 `.gitignore`）。镜像里也不含课本页图，
部署时需要把页图目录放到 `docker-compose.yml` 同级目录：

```bash
# 把页图解压到项目目录下的 pages/（上册 pages/up，下册 pages/dn）
unzip 四年级数学教材页图.zip -d pages/
docker compose up -d --build
```

缺页图时 App 仍可答题，只是课本查看器打不开图片。

## 账号体系（多用户）

第一次打开网页会进入引导页：设置**家长口令** → 给每个孩子建账号（名字 + 年级 + 登录口令）。

- **家长账号**：能进「家长中心」，增删孩子账号、改年级、重置孩子口令、清某个孩子的进度。
- **孩子账号**：各自独立的进度、星星、错题本、年级档位，互不影响。

设计要点：

- 会话用服务端 `sessions` 表 + HttpOnly Cookie，**不认请求体里的 `user` 字段**，
  所以任何登录用户都无法读写别人的进度（已实测越权防护）。
- 口令用 PBKDF2-SHA256 加盐存储；同一账号连续错 5 次锁 60 秒。
- `APP_PASSCODE` 环境变量可固定家长口令（留空则由引导页自行设置）。

### 年级决定题目难度

「教材年级 ≠ 孩子年级」——同一个四上第 1 单元，难度档位按账号的年级自动分档：

| 年级 | 每关题量 | 取题规则 |
|---|---|---|
| 三年级 | 6–9 题 | 只出基础 + 中等题（提前学，降一档），基础题不足的关卡才少量补拔高题 |
| 四年级 | 13 题 | 全量，含拔高题，由易到难 |
| 五、六年级 | 13 题 | 全量，先做拔高题 |

孩子可在「我的设置」里自己改年级，家长也可在家长中心改；**改年级会清空该账号的关卡进度**
（题目难度口径变了，旧进度不再可比）。

## 多架构镜像（amd64 + arm64）

仓库内置 GitHub Actions 工作流 `.github/workflows/docker.yml`：
每次 push 到 `main` 自动用 buildx 构建 **linux/amd64 与 linux/arm64** 双架构镜像，
推送到 GHCR（`ghcr.io/lu8010252/mash:latest` 与 `:sha` 两个 tag），
云服务器或家里机顶盒可以直接拉取：

```bash
docker pull ghcr.io/lu8010252/mash:latest
```

## 重新生成题库

```bash
.venv/Scripts/python _gen_up_unit01.py   # 生成 questions/questions_unit01.json
.venv/Scripts/python _validate.py        # 校验：结构/答案/hint 泄题/算术复核
```

生成器从 `知识点地图.md` 读取 A1-1…A1-15，逐关生成 13 题（合计 195 题），
**所有答案由 Python 计算后写入 JSON**，不手写答案。难度按「课本基础 / 课内中等 / 拔高」三层配比，
每道题带 `lv` 标记供按年级分档；拔高题型包括拆分除数、进一法与去尾法、三步应用题、
归一问题、试商调商检验过程、竖式规律（商不变、末尾添 0、余数变化）、判断改错、
估算与精确商比较、方案优劣比较。

## 学习数据同步

前端每次答题后同时写 `localStorage`（键 `sishu_math_v1`，按账号分区，仅本地兜底）
和 `POST /api/state`（云端主库）。服务端按条目时间戳合并多设备数据：
星级取较大值，进度按最后写入覆盖。

清理进度有三级：单关重置（关卡列表里「重置本关」）、清空错题本、重置全部进度，
都在「我的设置」里，且都有二次确认。导出/导入 JSON 备份也放在「我的设置」里，不占首页。

## 技术约束（有意为之）

- 不做电子猫 / 养成 / 积分系统
- 不做 APK / PWA / Capacitor，走 Docker + 局域网/云端在线同步
- 不引入前端构建工具（React/Vite/Tailwind 一律不用）
- 不引入 ORM / 重量级数据库，只用 Python 内置 `sqlite3`
- 路由用页面栈（`stack` 数组），不用 `location.hash`
