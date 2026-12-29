@echo off
chcp 65001 >nul
python "%~dp0py_to_txt.py" "%~1"
if errorlevel 1 (
    pause
)