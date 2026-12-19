@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Virtual environment .venv not found. Run: python -m venv .venv ^&^& .venv\Scripts\python.exe -m pip install -r requirements.txt
    pause
    exit /b 1
)
start "JobTrap Trace Server" /min ".venv\Scripts\python.exe" -m streamlit run app.py --server.port 8501 --server.headless true
timeout /t 3 /nobreak >nul
where msedge >nul 2>&1
if %errorlevel%==0 (
    start "" msedge --app=http://localhost:8501
    exit /b 0
)
where chrome >nul 2>&1
if %errorlevel%==0 (
    start "" chrome --app=http://localhost:8501
    exit /b 0
)
start "" http://localhost:8501
