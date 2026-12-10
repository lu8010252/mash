# 四年级数学学习 App（苏教版）

给四年级孩子做的数学练习 App：课本页图 + 分层题库 + 错题本 + 多设备进度同步。
零前端构建工具（原生单文件 HTML），后端是极简 FastAPI + SQLite，用 Docker 一键部署。

---

## 目录结构

```
server.py                  FastAPI 后端：静态托管 + /api/questions + /api/state + 口令
web/index.html             前端单文件（原生 HTML/CSS/JS，零构建）
questions/                 题库 JSON（由生成脚本产出，容器内只读挂载）
pages/up/P001-P114.jpg     上册课本页图（印刷页码 1:1 对应）
pages/dn/P001-P120.jpg     下册课本页图
data/math.db               学习进度 / 星级 / 错题本（SQLite，多设备共享）
_gen_up_unit01.py          题库生成器：读知识点地图，答案全部由 Python 计算
_validate.py               题库校验脚本（结构/答案/字段/hint 泄题/算术复核）
_test_api.py               接口自测脚本
知识点地图.md              194 个知识点清单（A1-1…A6-12 / B1-1…B8-7）
```

## 本机运行

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/python -m uvicorn server:app --host 0.0.0.0 --port 8000
```

Windows 也可以直接双击 `启动本机服务.bat`。
浏览器访问 http://localhost:8000/ ；同一 WiFi 下的平板/手机访问 http://<电脑局域网IP>:8000/ 。

## Docker 运行（推荐）

```bash
docker compose up -d --build
```

Compose 会把 `pages/`、`data/`、`questions/` 挂载进容器：

- `./pages:/app/pages:ro` —— 课本页图
- `./data:/app/data` —— 进度数据库（升级容器不会丢）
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
拔高题型包括拆分除数、进一法与去尾法、三步应用题、归一问题、试商调商检验过程、
竖式规律（商不变、末尾添 0、余数变化）、判断改错、估算与精确商比较、方案优劣比较。

## 学习数据同步

前端每次答题后同时写 `localStorage`（键 `sishu_math_v1`，仅本地兜底）和 `POST /api/state`（云端主库）。
服务端按条目时间戳合并多设备数据：星级取较大值，进度按最后写入覆盖。
首页另有「导出进度 / 导入进度」JSON 按钮，做手动备份。

## 访问口令

设置环境变量 `APP_PASSCODE` 后，进入前会弹窗校验一次（服务端同时对接口做校验，未带令牌返回 401）。

```bash
APP_PASSCODE=你的口令 docker compose up -d --build
# PowerShell：$env:APP_PASSCODE='你的口令'; docker compose up -d --build
```

## 技术约束（有意为之）

- 不做电子猫 / 养成 / 积分系统
- 不做 APK / PWA / Capacitor，走 Docker + 局域网/云端在线同步
- 不引入前端构建工具（React/Vite/Tailwind 一律不用）
- 不引入 ORM / 重量级数据库，只用 Python 内置 `sqlite3`
- 路由用页面栈（`stack` 数组），不用 `location.hash`
