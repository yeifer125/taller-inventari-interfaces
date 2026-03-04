# 🚀 Quick Start Guide - Inicio Rápido

## En 5 minutos

### 1️⃣ Clonar/Descargar el Proyecto

```bash
cd taller_gil
ls -la
```

### 2️⃣ Instalar PostgreSQL

#### Linux (Ubuntu/Debian)
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
```

#### macOS
```bash
brew install postgresql
brew services start postgresql
```

#### Windows
Descargar de: https://www.postgresql.org/download/windows/

### 3️⃣ Crear Base de Datos

```bash
sudo -u postgres psql
```

Dentro de psql:
```sql
CREATE USER taller_user WITH PASSWORD 'taller_password';
CREATE DATABASE taller_inventario OWNER taller_user;
GRANT ALL PRIVILEGES ON DATABASE taller_inventario TO taller_user;
\q
```

### 4️⃣ Backend - Flask

```bash
cd backend

# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Crear archivo .env
cp .env.example .env
# Editar .env con tus credenciales

# Llenar BD con datos de prueba
python seed.py

# Iniciar servidor
python app.py
```

**Esperado:**
```
✅ Base de datos inicializada
🚀 Servidor iniciando en 0.0.0.0:5000
```

Visita: http://localhost:5000/api/health

### 5️⃣ Desktop - PyQt5

En otra terminal:

```bash
cd desktop

# Entorno virtual
python3 -m venv venv
source venv/bin/activate

# Dependencias
pip install -r requirements.txt

# Ejecutar
python main.py
```

### 6️⃣ Móvil - Flutter (Opcional)

```bash
cd mobile

# Instalar dependencias
flutter pub get

# En emulador
flutter emulators --launch Pixel_4_API_30
flutter run

# En dispositivo físico
flutter run
```

---

## 🧪 Pruebas Rápidas

### API con curl

```bash
# Obtener todos los productos
curl http://localhost:5000/api/productos

# Buscar producto
curl -X POST http://localhost:5000/api/productos/buscar \
  -H "Content-Type: application/json" \
  -d '{"termino": "filtro"}'

# Obtener estadísticas
curl http://localhost:5000/api/estadisticas
```

### En la app Desktop

1. Abre la aplicación
2. Haz clic en "📦 Productos"
3. Verás 8 productos de prueba
4. Prueba buscar: "filtro"
5. Haz clic en "➕ Agregar Producto"

---

## 📄 Estructura de Carpetas

```
taller_gil/
├── backend/           ← Flask API
│   ├── app.py        (Servidor principal)
│   ├── models.py     (Modelos de BD)
│   ├── requirements.txt
│   └── seed.py       (Datos de prueba)
│
├── desktop/          ← App PyQt5
│   ├── main.py       (Interfaz principal)
│   ├── scanner.py    (Escaneo QR)
│   ├── pagos.py      (Sistema de pagos)
│   └── requirements.txt
│
├── mobile/           ← App Flutter
│   ├── lib/
│   │   ├── main.dart
│   │   └── screens/
│   └── pubspec.yaml
│
├── docs/            ← Documentación
│   ├── INSTALACION.md
│   ├── ARQUITECTURA.md
│   ├── APK_GUIA.md
│   └── FUTURO.md
│
└── README.md
```

---

## 🆘 Solución de Problemas Comunes

### "Connection refused" en API

```bash
# Verificar que Flask está corriendo
ps aux | grep python

# Iniciar servidor
cd backend && python app.py
```

### Error de base de datos

```bash
# Verificar PostgreSQL
sudo systemctl status postgresql

# Iniciar si está detenido
sudo systemctl start postgresql

# Verificar conexión
psql -U taller_user -d taller_inventario
```

### Puerto 5000 ocupado

```bash
# Ver quién usa el puerto
lsof -i :5000

# Cambiar puerto en backend/.env
SERVER_PORT=5001
```

### Error en PyQt5

```bash
# Reinstalar PyQt5
pip uninstall PyQt5
pip install PyQt5==5.15.9
```

---

## 📱 Generar APK Android

```bash
cd mobile

# Compilar APK de release
flutter build apk --release

# El APK está en:
# build/app/outputs/apk/release/app-release.apk
```

---

## 📊 Crear Reportes

### Dentro de la app Desktop

1. Ir a base de datos con datos
2. Ejecutar: `python seed.py` para agregar facturas
3. En la app, sección de reportes (próximamente)
4. Descargar PDF/Excel

### Vía código

```python
from backend.reportes import GeneradorReportes
from backend.models import Producto, Factura

# PDF de productos
GeneradorReportes.reporte_inventario(Producto.query.all())

# CSV de facturas
GeneradorReportes.exportar_csv(Factura.query.all(), tipo="facturas")
```

---

## 🔐 Seguridad Básica

Para producción:

1. **Cambiar contraseñas**
   ```bash
   # En backend/.env
   DATABASE_URL=postgresql://user:PASSWORD_NUEVO@localhost/db
   SECRET_KEY=tu_clave_super_secreta_generada_al_azar
   ```

2. **Usar HTTPS**
   ```bash
   # Generar certificados SSL
   certbot certonly --standalone -d tu_dominio.com
   ```

3. **Configurar CORS en app.py**
   ```python
   CORS(app, origins=['https://tu_dominio.com'])
   ```

---

## 📞 Soporte Rápido

| Problema | Solución |
|----------|----------|
| Aplicación lenta | Reinicia servidor, limpia caché |
| Código de barr no funciona | Instala: `pip install python-barcode pyzbar` |
| Móvil no se conecta al API | Cambiar `localhost` por IP: `192.168.x.x:5000` |
| Base de datos corrupta | `python seed.py` recrea datos de prueba |

---

## ✅ Checklist - Todo Funciona

- [ ] PostgreSQL corriendo
- [ ] Backend starting en http://localhost:5000
- [ ] 8 productos de prueba visible
- [ ] Desktop app abre sin errores
- [ ] Puedes buscar productos
- [ ] API responde a `/api/health`
- [ ] Flutter (si instalaste) compila sin errores

---

## 🎓 Próximos Pasos

1. **Agregar usuarios**: Implementar autenticación
2. **Completar facturas**: Agregar UI para crear facturas
3. **Reportes**: Activar generación de PDF
4. **Mobile completamente funcional**: Añadir todas las funciones del desk
5. **Deploy en servidor**: Poner en producción

---

**¡Listo! Tu sistema de inventario está corriendo.** 🎉

Para documentación detallada, revisa: `docs/INSTALACION.md`
