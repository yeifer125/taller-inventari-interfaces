@echo off
REM ============================================================
REM  INSTALAR SERVIDOR (ejecutar UNA VEZ en la PC del taller)
REM  - Click derecho -> "Ejecutar como administrador"
REM  - Abre el puerto 5000 en el Firewall (para los celulares)
REM  - Configura el servidor para que arranque solo al encender la PC
REM ============================================================
chcp 65001 >nul

REM Verificar permisos de administrador
net session >nul 2>&1
if errorlevel 1 (
    echo.
    echo  ERROR: Debe ejecutar este archivo como ADMINISTRADOR.
    echo  Click derecho sobre el archivo -^> "Ejecutar como administrador"
    echo.
    pause
    exit /b 1
)

set "CARPETA=%~dp0"

if not exist "%CARPETA%ServidorTaller.exe" (
    echo.
    echo  ERROR: No se encuentra ServidorTaller.exe en esta carpeta.
    echo  Este archivo debe estar DENTRO de la carpeta ServidorTaller
    echo  junto al ejecutable.
    echo.
    pause
    exit /b 1
)

echo.
echo [1/2] Abriendo puerto 5000 en el Firewall de Windows...
netsh advfirewall firewall delete rule name="Servidor Taller Ugalde" >nul 2>&1
netsh advfirewall firewall add rule name="Servidor Taller Ugalde" dir=in action=allow protocol=TCP localport=5000
if errorlevel 1 (
    echo  ERROR configurando el firewall.
    pause
    exit /b 1
)

echo [2/2] Configurando arranque automatico al encender la PC...
REM Crea un acceso directo silencioso en el inicio de Windows
set "INICIO=%ProgramData%\Microsoft\Windows\Start Menu\Programs\StartUp"
(
echo Set ws = CreateObject^("WScript.Shell"^)
echo ws.CurrentDirectory = "%CARPETA%"
echo ws.Run """%CARPETA%ServidorTaller.exe""", 7, False
) > "%INICIO%\ServidorTaller.vbs"

echo.
echo ============================================================
echo  INSTALACION COMPLETA
echo ============================================================
echo  - Puerto 5000 abierto para los celulares
echo  - El servidor arrancara SOLO cada vez que encienda la PC
echo    (en segundo plano, ventana minimizada)
echo.
echo  Para iniciarlo AHORA sin reiniciar, use:
echo     iniciar-servidor.bat
echo ============================================================
pause
