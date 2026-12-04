@echo off
powershell.exe -NoProfile -File "%~dp0Scripts\Build-Game.ps1" -Configuration Editor
pause
