@echo off
chcp 65001 >nul
title sIC mAGUS tECHNOMANCER // CYBERDECK WEB HUD v26.0
color 0D

cd /d C:\ORACULO

echo [BOOT] Verificando motor local Ollama...
tasklist /FI "IMAGENAME eq ollama.exe" 2>NUL | find /I /N "ollama.exe">NUL
if "%ERRORLEVEL%"=="1" (
    echo [BOOT] Iniciando servidor Ollama em segundo plano...
    start "" /B ollama serve >nul 2>&1
    timeout /t 3 /nobreak >nul
)

echo [BOOT] Abrindo Cyberdeck Web HUD no navegador...
python -m streamlit run app.py
pause
