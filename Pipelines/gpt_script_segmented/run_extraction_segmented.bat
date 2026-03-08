@echo off
REM Go to the folder where this .bat file is located
cd /d "%~dp0"

REM Run the Python script
python PhytonScript_Segmented.py

REM Keep window open so you can see messages
pause
