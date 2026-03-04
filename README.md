# 🔧 Sistema de Gestión de Inventario - Taller de Repuestos

Sistema completo con:
- ✅ Aplicación desktop (Linux/Windows/Mac) - PyQt5
- ✅ API REST (Backend) - Flask + PostgreSQL
- ✅ App Móvil Android - Flutter
- ✅ Códigos de barras
- ✅ Sistema de facturas/pagos
- ✅ Búsqueda por código, precio, ubicación
- ✅ Sincronización en tiempo real

---

## 🚀 Instalación Rápida (Multiplataforma) ⭐

### En Windows, Linux (Kali) o macOS:

```bash
# 1. Clonar el repositorio
git clone <tu-repo>
cd taller_gil

# 2. Ejecutar el setup automático
python setup.py
```

**¡Eso es todo!** El script detectará tu SO y configurará automáticamente todo.

---

## 📦 ¿Qué hace `setup.py`?

### En **Linux (Kali)** ✅
- Crea entornos virtuales
- Instala todas las dependencias
- Configura PostgreSQL automáticamente

### En **Windows** ⚠️
- Crea entornos virtuales
- Instala todas las dependencias
- Instruye sobre PostgreSQL (instalación manual)

### En **macOS** ⚠️
- Crea entornos virtuales
- Instala todas las dependencias
- Instruye sobre PostgreSQL (Homebrew)

---

## 🏃 Ejecutar la Aplicación

### Backend en Terminal 1:
```bash
cd backend

# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

python app.py
```
API disponible en `http://localhost:5000`

### Desktop en Terminal 2:
```bash
cd desktop

# Windows
venv_desktop\Scripts\activate
# Linux/macOS
source venv_desktop/bin/activate

python main.py
```

---

## 📁 Estructura

```
taller_gil/
├── setup.py                   # 🔧 EJECUTAR ESTO PRIMERO
├── backend/
│   ├── venv/                  # Se crea automáticamente
│   ├── requirements.txt
│   └── app.py
├── desktop/
│   ├── venv_desktop/          # Se crea automáticamente
│   ├── requirements.txt
│   └── main.py
├── mobile/                    # App móvil (Flutter)
└── docs/                      # Documentación
```

---

## 📋 Requisitos Previos

- Python 3.11+
- Git (opcional)

---

## 🆘 Solución de Problemas

### PostgreSQL en Windows
Después de ejecutar `setup.py`, instala desde:
https://www.postgresql.org/download/windows/

Luego en pgAdmin ejecuta:
```sql
CREATE USER taller_user WITH PASSWORD 'taller_password';
CREATE DATABASE taller_inventario OWNER taller_user;
GRANT ALL PRIVILEGES ON DATABASE taller_inventario TO taller_user;
```

---

## 📚 Más Información

- [API Reportes](docs/API_REPORTES.md)
- [Arquitectura](docs/ARQUITECTURA.md)
- [Instalación Avanzada](docs/INSTALACION.md)
- Git

## 📖 Documentación

Ver [docs/](docs/) para guías de instalación y desarrollo.
