@echo off
REM ============================================================
REM  DETENER SERVIDOR (PC del taller)
REM ============================================================
chcp 65001 >nul

tasklist /FI "IMAGENAME eq ServidorTaller.exe" 2>nul | find /I "ServidorTaller.exe" >nul
if errorlevel 1 (
    echo El servidor NO estaba corriendo.
) else (
    taskkill /IM ServidorTaller.exe /F >nul
    echo Servidor detenido correctamente.
)
pause
