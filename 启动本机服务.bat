@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo [四年级数学学习 App] 正在准备运行环境...
if not exist ".venv\Scripts\python.exe" (
  python -m venv .venv
  .venv\Scripts\python.exe -m pip install --upgrade pip
  .venv\Scripts\python.exe -m pip install -r requirements.txt
)
echo.
echo 本机访问：   http://localhost:8000/
echo 平板/手机：  http://%COMPUTERNAME%:8000/  （需同一 WiFi，或用本机局域网 IP）
echo 按 Ctrl+C 停止服务。
echo.
.venv\Scripts\python.exe -m uvicorn server:app --host 0.0.0.0 --port 8000
pause
