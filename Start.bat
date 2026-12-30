@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto deps
py -3 -m venv .venv || python -m venv .venv || goto fail
:deps
if exist ".venv\installed" goto run
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto fail
echo done > .venv\installed
:run
echo Open http://127.0.0.1:8501 in your browser. Keep this window open.
".venv\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless false
if errorlevel 1 goto fail
exit /b
:fail
echo Setup or startup failed. Check Python 3.12 or newer, internet and the errors above.
pause
