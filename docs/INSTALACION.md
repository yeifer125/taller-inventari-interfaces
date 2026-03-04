# 🚀 Guía de Instalación y Ejecución

## 📋 Requisitos Previos

### Sistema Operativo: Linux (Ubuntu/Debian)

```bash
# 1. Actualizar el sistema
sudo apt update && sudo apt upgrade -y

# 2. Instalar Python 3.8+
sudo apt install python3 python3-pip python3-venv -y

# 3. Instalar PostgreSQL
sudo apt install postgresql postgresql-contrib -y

# 4. Instalar otras dependencias
sudo apt install git curl -y
```

### Windows/macOS
Las instrucciones son similares, utiliza los instaladores oficiales de:
- [Python](https://www.python.org/)
- [PostgreSQL](https://www.postgresql.org/)

---

## 🗄️ Configuración de Base de Datos

### 1. Crear usuario y base de datos PostgreSQL

```bash
# Acceder a PostgreSQL
sudo -u postgres psql

# En la consola de PostgreSQL:
CREATE USER taller_user WITH PASSWORD 'tu_password_seguro';
CREATE DATABASE taller_inventario OWNER taller_user;

# Otorgar permisos
GRANT ALL PRIVILEGES ON DATABASE taller_inventario TO taller_user;

# Salir
\q
```

### 2. Configurar variables de entorno

```bash
cd backend
cp .env.example .env

# Editar .env con tus datos
nano .env
```

**Contenido de .env:**
```
DATABASE_URL=postgresql://taller_user:tu_password_seguro@localhost:5432/taller_inventario
FLASK_ENV=development
SECRET_KEY=tu_clave_secreta_super_segura
SERVER_HOST=0.0.0.0
SERVER_PORT=5000
CURRENCY=MXN
```

---

## 🔧 Backend - Flask + PostgreSQL

### 1. Crear entorno virtual

```bash
cd backend

# En Linux/macOS
python3 -m venv venv
source venv/bin/activate

# En Windows
python -m venv venv
venv\Scripts\activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Inicializar base de datos

```bash
python app.py
```

La BD se creará automáticamente. Deberías ver:
```
✅ Base de datos inicializada
🚀 Servidor iniciando en 0.0.0.0:5000
```

### 4. Probar API

```bash
# En otra terminal
curl http://localhost:5000/api/health
# Respuesta esperada: {"exito": true, "estado": "servidor activo"}
```

**Documentación de API:**

#### Productos
```
GET    /api/productos                    - Obtener todos
POST   /api/productos                    - Crear
GET    /api/productos/<id>               - Obtener por ID
PUT    /api/productos/<id>               - Actualizar
DELETE /api/productos/<id>               - Eliminar
POST   /api/productos/buscar             - Buscar
```

#### Facturas
```
GET    /api/facturas                     - Obtener todas
POST   /api/facturas/nueva               - Crear
GET    /api/facturas/<id>                - Obtener por ID
```

#### Estadísticas
```
GET    /api/estadisticas                 - Obtener estadísticas
```

---

## 🖥️ Aplicación de Escritorio - PyQt5

### 1. Instalar dependencias

```bash
cd desktop
python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Ejecutar aplicación

```bash
python main.py
```

**Características:**
- ✅ Ver/agregar/editar/eliminar productos
- ✅ Búsqueda avanzada por código, nombre, ubicación
- ✅ Gestión de facturas
- ✅ Códigos de barras
- ✅ Sistema de pagos
- ✅ Sincronización en tiempo real

---

## 📱 App Móvil - Flutter

### 1. Instalar Flutter

```bash
# En Linux
cd ~
wget https://storage.googleapis.com/flutter_infra_release/releases/stable/linux/flutter_linux_3.13.0-stable.tar.xz
tar xf flutter_linux_3.13.0-stable.tar.xz
export PATH=$PATH:~/flutter/bin

# Verificar
flutter --version
```

### 2. Instalar Android SDK

```bash
flutter doctor
# Seguir instrucciones para instalar dependencias faltantes
```

### 3. Ejecutar la app

```bash
cd mobile

# En emulador
flutter emulators --launch <emulator_name>
flutter run

# En dispositivo físico (conecta por USB)
flutter run -d <device_id>

# Para APK
flutter build apk --release
# El APK estará en: build/app/outputs/apk/release/app-release.apk
```

---

## 📊 Sistema Completo - Sincronización en Tiempo Real

La aplicación usa **WebSockets** para sincronización en tiempo real entre:
- Desktop ↔ Backend
- Mobile ↔ Backend
- Backend → Múltiples clientes

**Eventos de Socket:**
```python
# Cliente conectado
'conexion_exitosa'

# Cambios en productos
'producto_creado'
'producto_actualizado'
'producto_eliminado'

# Cambios en facturas
'factura_creada'
```

---

## 🔐 Seguridad

Para producción:
1. Cambiar `SECRET_KEY` en `.env`
2. Usar HTTPS
3. Configurar CORS apropiadamente
4. Agregar autenticación de usuarios
5. Usar gunicorn en lugar de desarrollo

```bash
# Instalar gunicorn
pip install gunicorn

# Ejecutar en producción
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

---

## 🐛 Solución de Problemas

### "Connection refused" al conectar con API
```bash
# Verifica que el servidor está corriendo
ps aux | grep python
# Inicia el servidor si no está activo
cd backend && python app.py
```

### Error de base de datos
```bash
# Verifica PostgreSQL
sudo systemctl status postgresql

# Si no está activo
sudo systemctl start postgresql
```

### Puerto 5000 ya en uso
```bash
# Buscar qué ocupa el puerto
lsof -i :5000

# Cambiar puerto en .env
SERVER_PORT=5001
```

---

## 📞 Soporte

Para reportar bugs o sugerencias, contacta al equipo de desarrollo.

¡La aplicación está lista para usar! 🎉
