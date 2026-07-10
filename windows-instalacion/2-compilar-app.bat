@echo off
REM ============================================================
REM  PASO 2 - Compilar la APP Flutter para Windows (solo desarrollador)
REM  Requiere: Flutter SDK + Visual Studio con "Desktop development with C++"
REM  https://docs.flutter.dev/platform-integration/windows/building
REM ============================================================
chcp 65001 >nul
cd /d "%~dp0..\app"

echo [1/2] Descargando dependencias Flutter...
call flutter pub get
if errorlevel 1 (
    echo ERROR: Flutter no esta instalado o no esta en el PATH.
    echo Instale desde: https://docs.flutter.dev/get-started/install/windows
    pause
    exit /b 1
)

echo [2/2] Compilando app para Windows (release)...
call flutter build windows --release
if errorlevel 1 (
    echo.
    echo ERROR al compilar. Verifique que Visual Studio este instalado
    echo con la carga de trabajo "Desarrollo de escritorio con C++".
    pause
    exit /b 1
)

echo.
echo ============================================================
echo  La app quedo en:
echo  app\build\windows\x64\runner\Release\
echo  Copie TODA esa carpeta a la PC del taller.
echo ============================================================
pause
