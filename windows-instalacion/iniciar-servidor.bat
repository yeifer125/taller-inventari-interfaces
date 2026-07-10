@echo off
REM ============================================================
REM  INICIAR SERVIDOR en segundo plano (PC del taller)
REM  Doble clic y listo. La ventana queda minimizada en la barra.
REM ============================================================
chcp 65001 >nul
cd /d "%~dp0"

if not exist "ServidorTaller.exe" (
    echo ERROR: No se encuentra ServidorTaller.exe en esta carpeta.
    pause
    exit /b 1
)

REM Evitar arrancarlo dos veces
tasklist /FI "IMAGENAME eq ServidorTaller.exe" 2>nul | find /I "ServidorTaller.exe" >nul
if not errorlevel 1 (
    echo El servidor YA esta corriendo.
    echo.
    goto :mostrar_ip
)

echo Iniciando servidor en segundo plano...
start "Servidor Taller" /MIN ServidorTaller.exe
timeout /t 3 /nobreak >nul

:mostrar_ip
echo ============================================================
echo  SERVIDOR DEL TALLER ACTIVO
echo ============================================================
echo  Direcciones IP de esta PC (use una de estas en la app movil,
echo  agregando :5000 al final. Ejemplo: 192.168.1.10:5000):
echo.
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /C:"IPv4"') do echo    %%a:5000
echo.
echo  Panel web en esta PC:  http://127.0.0.1:5000/dashboard
echo ============================================================
pause
