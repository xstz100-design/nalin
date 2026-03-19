@echo off
REM 一键启动 WhatsApp 系统 (Windows Batch)
REM Quick start WhatsApp system
REM Usage: start.bat [account_name]

setlocal

if "%1"=="" (
    python start_all.py
) else (
    python start_all.py --account %1
)

endlocal
