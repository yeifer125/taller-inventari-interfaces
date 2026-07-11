@echo off
REM ============================================================
REM  ACTUALIZAR SERVIDOR CONSERVANDO LA BASE DE DATOS
REM  Uso: copiar los archivos nuevos dentro de ACTUALIZACION\
REM       y ejecutar este archivo como administrador.
REM ============================================================
chcp 65001 >nul
set "DESTINO=%~dp0"
set "NUEVO=%~dp0ACTUALIZACION\ServidorTaller"

if not exist "%NUEVO%\ServidorTaller.exe" (
  echo ERROR: coloque la carpeta nueva en ACTUALIZACION\ServidorTaller\
  pause
  exit /b 1
)

call "%DESTINO%detener-servidor.bat"

echo Creando respaldo antes de actualizar...
if exist "%DESTINO%ServidorTaller.exe" start /wait "" "%DESTINO%ServidorTaller.exe" --backup-only >nul 2>&1

for /D %%D in ("%NUEVO%\*") do if /I not "%%~nxD"=="instance" if /I not "%%~nxD"=="reportes" xcopy "%%D" "%DESTINO%%%~nxD" /E /I /Y >nul
for %%F in ("%NUEVO%\*") do xcopy "%%F" "%DESTINO%" /Y >nul

if not exist "%DESTINO%instance" mkdir "%DESTINO%instance"
call "%DESTINO%iniciar-servidor.bat"
echo Actualizacion completada. La base de datos fue conservada.
pause
