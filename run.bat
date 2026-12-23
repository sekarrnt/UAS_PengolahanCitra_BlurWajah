@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt
python blur_wajah.py
pause
