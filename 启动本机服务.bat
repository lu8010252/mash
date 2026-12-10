@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo [四年级数学学习 App] 正在准备运行环境...
if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv
  .venv\Scripts\python.exe -m pip install --upgrade pip
  .venv\Scripts\python.exe -m pip install -r requirements.txt
)
if not exist "data" mkdir data
if not exist "pages\up" (
  echo.
  echo [提醒] 没有找到 pages\up 目录，课本页图缺失。
  echo 请把四年级数学教材页图解压到 pages\up 和 pages\dn 下。
)
echo.
echo 本机访问：   http://localhost:8000/
echo 手机访问：   http://%COMPUTERNAME%:8000/  （需同一 WiFi）
echo.
echo 首次打开会引导你设置家长口令并创建孩子账号。
echo 按 Ctrl+C 停止服务。
echo.
.venv\Scripts\python.exe -m uvicorn server:app --host 0.0.0.0 --port 8000
pause
