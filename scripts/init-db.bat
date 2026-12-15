@echo off
rem Qingchuan Mall - initialize the demo database (destructive reset).
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0init-db.ps1"
pause
