#!/usr/bin/env python3
"""
🔧 SETUP MULTIPLATAFORMA - Taller de Repuestos
Funciona en Windows, Linux (Kali) y macOS
"""

import os
import sys
import platform
import subprocess
import shutil
from pathlib import Path

# ════════════════════════════════════════════════════════════════
# COLORES Y UTILIDADES
# ════════════════════════════════════════════════════════════════

class Colors:
    BLUE = '\033[0;34m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    RED = '\033[0;31m'
    NC = '\033[0m'

def log_info(msg):
    print(f"{Colors.BLUE}ℹ️  {msg}{Colors.NC}")

def log_success(msg):
    print(f"{Colors.GREEN}✅ {msg}{Colors.NC}")

def log_warn(msg):
    print(f"{Colors.YELLOW}⚠️  {msg}{Colors.NC}")

def log_error(msg):
    print(f"{Colors.RED}❌ {msg}{Colors.NC}")

# ════════════════════════════════════════════════════════════════
# DETECTAR SISTEMA OPERATIVO
# ════════════════════════════════════════════════════════════════

def detect_os():
    """Detecta el sistema operativo"""
    system = platform.system()
    
    if system == "Windows":
        return "windows"
    elif system == "Linux":
        return "linux"
    elif system == "Darwin":
        return "macos"
    else:
        return "unknown"

def print_header(os_name):
    """Imprime encabezado con el SO detectado"""
    os_display = {
        "windows": "Windows 🪟",
        "linux": "Linux 🐧",
        "macos": "macOS 🍎"
    }
    
    print("\n" + Colors.BLUE + "╔════════════════════════════════════════════════════════════════╗" + Colors.NC)
    print(Colors.BLUE + "║                                                                  ║" + Colors.NC)
    print(Colors.BLUE + f"║  🔧 SETUP MULTIPLATAFORMA - {os_display.get(os_name, 'Desconocido')}{'':28}║" + Colors.NC)
    print(Colors.BLUE + "║                                                                  ║" + Colors.NC)
    print(Colors.BLUE + "║  Configurando: Backend + Desktop + Base de Datos                ║" + Colors.NC)
    print(Colors.BLUE + "║                                                                  ║" + Colors.NC)
    print(Colors.BLUE + "╚════════════════════════════════════════════════════════════════╝" + Colors.NC + "\n")

# ════════════════════════════════════════════════════════════════
# FUNCIONES GENÉRICAS
# ════════════════════════════════════════════════════════════════

def create_venv(path, name):
    """Crea un virtual environment"""
    log_info(f"Creando venv: {name}...")
    
    if Path(path).exists():
        log_success(f"{name} ya existe")
        return
    
    try:
        subprocess.run([sys.executable, "-m", "venv", path], check=True)
        log_success(f"{name} creado")
    except subprocess.CalledProcessError as e:
        log_error(f"Error creando {name}: {e}")
        sys.exit(1)

def get_pip_command(venv_path):
    """Retorna el comando pip según el SO"""
    if sys.platform == "win32":
        return os.path.join(venv_path, "Scripts", "pip.exe")
    else:
        return os.path.join(venv_path, "bin", "pip")

def get_python_command(venv_path):
    """Retorna el comando python según el SO"""
    if sys.platform == "win32":
        return os.path.join(venv_path, "Scripts", "python.exe")
    else:
        return os.path.join(venv_path, "bin", "python")

def install_requirements(venv_path, requirements_file, name):
    """Instala requirements.txt en un venv"""
    log_info(f"Instalando dependencias de {name}...")
    
    pip_cmd = get_pip_command(venv_path)
    
    try:
        subprocess.run([pip_cmd, "install", "--upgrade", "pip"], check=True)
        subprocess.run([pip_cmd, "install", "-r", requirements_file], check=True)
        log_success(f"Dependencias de {name} instaladas")
    except subprocess.CalledProcessError as e:
        log_error(f"Error instalando dependencias de {name}: {e}")
        sys.exit(1)

# ════════════════════════════════════════════════════════════════
# CONFIGURACIÓN ESPECÍFICA POR SO
# ════════════════════════════════════════════════════════════════

def setup_postgres_linux():
    """Configura PostgreSQL en Linux"""
    log_info("Configurando PostgreSQL (Linux)...")
    
    try:
        # Iniciar PostgreSQL
        os.system("sudo systemctl start postgresql 2>/dev/null || sudo service postgresql start 2>/dev/null")
        
        # Verificar si el usuario existe
        result = os.system("sudo -u postgres psql -tAc \"SELECT 1 FROM pg_user WHERE usename = 'taller_user';\" 2>/dev/null | grep -q 1")
        
        if result != 0:
            log_info("Creando usuario de base de datos...")
            os.system("""
sudo -u postgres psql << SQL
CREATE USER taller_user WITH PASSWORD 'taller_password';
ALTER ROLE taller_user CREATEDB;
CREATE DATABASE taller_inventario OWNER taller_user;
GRANT ALL PRIVILEGES ON DATABASE taller_inventario TO taller_user;
SQL
            """)
            log_success("Usuario y base de datos de PostgreSQL creados")
        else:
            log_success("PostgreSQL ya está configurado")
    except Exception as e:
        log_warn(f"Error configurando PostgreSQL: {e}")

def setup_postgres_windows():
    """Instrucciones para PostgreSQL en Windows"""
    log_info("PostgreSQL en Windows")
    print("""
    ⚠️  Por favor, configura PostgreSQL manualmente:
    
    1. Descarga desde: https://www.postgresql.org/download/windows/
    2. Instala con usuario 'postgres' y contraseña 'postgres'
    3. Durante la instalación, selecciona puerto 5432
    4. Después, ejecuta estas líneas en pgAdmin:
    
    CREATE USER taller_user WITH PASSWORD 'taller_password';
    ALTER ROLE taller_user CREATEDB;
    CREATE DATABASE taller_inventario OWNER taller_user;
    GRANT ALL PRIVILEGES ON DATABASE taller_inventario TO taller_user;
    """)

def setup_postgres_macos():
    """Instrucciones para PostgreSQL en macOS"""
    log_info("PostgreSQL en macOS")
    print("""
    ℹ️  Instala PostgreSQL con Homebrew:
    
    brew install postgresql
    brew services start postgresql
    
    Luego crea el usuario y BD:
    
    createuser taller_user -P
    createdb -O taller_user taller_inventario
    """)

# ════════════════════════════════════════════════════════════════
# SETUP BACKEND
# ════════════════════════════════════════════════════════════════

def setup_backend(principal_dir):
    """Configura el backend"""
    log_info("PASO 1: Configurando Backend...")
    
    backend_dir = os.path.join(principal_dir, "backend")
    venv_path = os.path.join(backend_dir, "venv")
    
    # Crear venv
    create_venv(venv_path, "Backend venv")
    
    # Crear .env si no existe
    env_file = os.path.join(backend_dir, ".env")
    if not os.path.exists(env_file):
        log_info("Creando .env del backend...")
        with open(env_file, "w") as f:
            f.write("""# Base de Datos
DATABASE_URL=postgresql://taller_user:taller_password@localhost:5432/taller_inventario

# Flask
FLASK_ENV=development
FLASK_APP=app.py
SECRET_KEY=taller-api-key-2024-dev

# Server
SERVER_HOST=0.0.0.0
SERVER_PORT=5000

# Moneda
CURRENCY=MXN
""")
        log_success(".env del backend creado")
    else:
        log_success(".env del backend ya existe")
    
    # Instalar dependencias
    requirements_file = os.path.join(backend_dir, "requirements.txt")
    install_requirements(venv_path, requirements_file, "Backend")

# ════════════════════════════════════════════════════════════════
# SETUP DESKTOP
# ════════════════════════════════════════════════════════════════

def setup_desktop(principal_dir):
    """Configura el desktop"""
    log_info("PASO 2: Configurando Desktop...")
    
    desktop_dir = os.path.join(principal_dir, "desktop")
    venv_path = os.path.join(desktop_dir, "venv_desktop")
    
    # Crear venv
    create_venv(venv_path, "Desktop venv")
    
    # Crear .env si no existe
    env_file = os.path.join(desktop_dir, ".env")
    if not os.path.exists(env_file):
        log_info("Creando .env del desktop...")
        with open(env_file, "w") as f:
            f.write("""# Configuración de la Aplicación Desktop
API_URL=http://localhost:5000
API_TIMEOUT=10
DEBUG=True

# WebSocket
WEBSOCKET_URL=http://localhost:5000
""")
        log_success(".env del desktop creado")
    else:
        log_success(".env del desktop ya existe")
    
    # Instalar dependencias
    requirements_file = os.path.join(desktop_dir, "requirements.txt")
    install_requirements(venv_path, requirements_file, "Desktop")

# ════════════════════════════════════════════════════════════════
# SETUP BASE DE DATOS
# ════════════════════════════════════════════════════════════════

def setup_database(os_type):
    """Configura la base de datos según el SO"""
    log_info("PASO 3: Configurando Base de Datos...")
    
    if os_type == "linux":
        setup_postgres_linux()
    elif os_type == "windows":
        setup_postgres_windows()
    elif os_type == "macos":
        setup_postgres_macos()

# ════════════════════════════════════════════════════════════════
# MAIN
# ════════════════════════════════════════════════════════════════

def main():
    # Detectar SO
    os_type = detect_os()
    
    if os_type == "unknown":
        log_error("Sistema Operativo no soportado")
        sys.exit(1)
    
    print_header(os_type)
    
    # Obtener directorio principal
    principal_dir = os.path.dirname(os.path.abspath(__file__))
    
    try:
        # Configurar Backend
        setup_backend(principal_dir)
        
        # Configurar Desktop
        setup_desktop(principal_dir)
        
        # Configurar Base de Datos
        setup_database(os_type)
        
        # Resumen final
        print("\n" + Colors.GREEN + "╔════════════════════════════════════════════════════════════════╗" + Colors.NC)
        print(Colors.GREEN + "║                                                                  ║" + Colors.NC)
        print(Colors.GREEN + "║              ✅ SETUP COMPLETADO EXITOSAMENTE                   ║" + Colors.NC)
        print(Colors.GREEN + "║                                                                  ║" + Colors.NC)
        print(Colors.GREEN + "╚════════════════════════════════════════════════════════════════╝" + Colors.NC + "\n")
        
        log_success("Backend venv: Listo")
        log_success("Desktop venv: Listo")
        log_success("Base de datos: Configurada")
        
        print("\n" + Colors.BLUE + "════════════════════════════════════════════════════════════════" + Colors.NC)
        print(Colors.BLUE + "PRÓXIMOS PASOS:" + Colors.NC)
        print("")
        print(Colors.YELLOW + "1️⃣  Para ejecutar SOLO Backend:" + Colors.NC)
        
        if os_type == "windows":
            print("   cd backend")
            print("   venv\\Scripts\\activate")
        else:
            print("   cd backend")
            print("   source venv/bin/activate")
        
        print("   python app.py")
        print("")
        print(Colors.YELLOW + "2️⃣  Para ejecutar SOLO Desktop:" + Colors.NC)
        
        if os_type == "windows":
            print("   cd desktop")
            print("   venv_desktop\\Scripts\\activate")
        else:
            print("   cd desktop")
            print("   source venv_desktop/bin/activate")
        
        print("   python main.py")
        print("")
        print(Colors.BLUE + "════════════════════════════════════════════════════════════════" + Colors.NC + "\n")
        
    except Exception as e:
        log_error(f"Error en el setup: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
