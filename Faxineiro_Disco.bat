@echo off
chcp 65001 >nul
mode con: cols=110 lines=42
title ORACULO SYSADMIN // FAXINEIRO DE DISCO 1-CLIQUE (CUSTO $0)
color 0B
cd /d C:\ORACULO
python core\sysadmin_cleaner.py
echo.
pause
