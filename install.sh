#!/bin/bash
# Script de instalación completa para Linux

echo "🔧 INSTALADOR - Sistema de Gestión de Inventario"
echo "=================================================="
echo ""

# Verificar si es root
if [ "$EUID" -ne 0 ]; then 
   echo "❌ Este script debe ejecutarse con sudo"
   exit
fi

echo "📦 Instalando dependencias del sistema..."

# Actualizar
apt update && apt upgrade -y

# Instalar Python
apt install python3 python3-pip python3-venv -y

# Instalar PostgreSQL
apt install postgresql postgresql-contrib -y

# Instalar otras dependencias
apt install git curl build-essential libpq-dev -y

# Instalar Flutter (opcional)
read -p "¿Instalar Flutter? (s/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Ss]$ ]]; then
    apt install curl git unzip xz-utils zip libgconf-2-4 libglu1-mesa -y
    cd /opt
    wget https://storage.googleapis.com/flutter_infra_release/releases/stable/linux/flutter_linux_3.13.0-stable.tar.xz
    tar xf flutter_linux_3.13.0-stable.tar.xz
    echo 'export PATH=$PATH:/opt/flutter/bin' >> ~/.bashrc
fi

echo ""
echo "🗄️ Configurando PostgreSQL..."

# Crear usuario y BD
sudo -u postgres psql <<EOF
CREATE USER taller_user WITH PASSWORD 'taller_password';
CREATE DATABASE taller_inventario OWNER taller_user;
GRANT ALL PRIVILEGES ON DATABASE taller_inventario TO taller_user;
\q
EOF

echo ""
echo "🚀 Configurando Backend..."

cd /opt/taller_gil/backend

# Crear .env
cat > .env <<EOF
DATABASE_URL=postgresql://taller_user:taller_password@localhost:5432/taller_inventario
FLASK_ENV=development
FLASK_APP=app.py
SECRET_KEY=tu_clave_secreta_aqui
SERVER_HOST=0.0.0.0
SERVER_PORT=5000
CURRENCY=MXN
EOF

# Entorno virtual
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

echo ""
echo "💻 Configurando Desktop..."

cd /opt/taller_gil/desktop
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

echo ""
echo "✅ Instalación completada!"
echo ""
echo "Para iniciar:"
echo "  Backend:  cd /opt/taller_gil/backend && source venv/bin/activate && python app.py"
echo "  Desktop:  cd /opt/taller_gil/desktop && source venv/bin/activate && python main.py"
echo ""
echo "🎉 Sistema listo para usar!"
