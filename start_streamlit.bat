@echo off
setlocal
cd /d %~dp0
if not exist .venv2\Scripts\python.exe (
    echo Missing .venv2\Scripts\python.exe
    exit /b 1
)
.venv2\Scripts\python.exe -m streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port 8501
