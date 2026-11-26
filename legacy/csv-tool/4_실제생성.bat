@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
python meta_csv_setup.py run --live
echo.
pause
