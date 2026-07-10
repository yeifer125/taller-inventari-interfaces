@echo off
REM ============================================================
REM  PASO 1 - Compilar el SERVIDOR como .exe (solo desarrollador)
REM  Ejecutar en Windows, dentro de la carpeta backend\
REM  Requiere: Python 3.11+ instalado (python.org, marcar "Add to PATH")
REM ============================================================
chcp 65001 >nul
cd /d "%~dp0..\backend"

echo.
echo [1/4] Creando entorno virtual...
if not exist venv-win (
    python -m venv venv-win
)
call venv-win\Scripts\activate.bat

echo [2/4] Instalando dependencias...
pip install --upgrade pip >nul
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo ERROR instalando dependencias. Revise su conexion a internet.
    pause
    exit /b 1
)
pip install pyinstaller

echo [3/4] Compilando ServidorTaller.exe ...
pyinstaller servidor_taller.spec --noconfirm
if errorlevel 1 (
    echo.
    echo ERROR al compilar. Revise los mensajes de arriba.
    pause
    exit /b 1
)

echo [4/4] Listo!
echo.
echo ============================================================
echo  El servidor quedo en:  backend\dist\ServidorTaller\
echo  Copie TODA esa carpeta a la PC del taller.
echo  Alli dentro ejecute: ServidorTaller.exe
echo ============================================================
pause
