@echo off
chcp 65001 >nul
mode con: cols=120 lines=42
title sIC mAGUS tECHNOMANCER // ORACULO CMD v35.0 OMNI
color 0D

cd /d C:\ORACULO

echo.
echo [BOOT] Inicializando ORACULO // sIC mAGUS tECHNOMANCER v32.0 OMNI...
echo [BOOT] Verificando motor local Ollama...

tasklist /FI "IMAGENAME eq ollama.exe" 2>NUL | find /I /N "ollama.exe">NUL
if "%ERRORLEVEL%"=="1" (
    echo [BOOT] Ollama offline. Iniciando servidor Ollama em segundo plano...
    start "" /B ollama serve >nul 2>&1
    timeout /t 3 /nobreak >nul
) else (
    echo [OK] Motor Ollama ativo.
)

python run_oraculo.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERRO] O Oraculo encerrou com codigo %ERRORLEVEL%.
    pause
)
