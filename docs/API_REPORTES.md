# 📊 API de Reportes y Estadísticas

## Descripción General

Este documento describe todos los endpoints disponibles para la generación de reportes, análisis de datos y exportación de información en el sistema de gestión de inventario.

---

## 1. Dashboard Ejecutivo

### Obtener KPIs del Dashboard
```
GET /api/reportes/dashboard
```

**Parámetros:**
- `dias` (int, optional): Período a analizar en días (default: 30)

**Respuesta exitosa:**
```json
{
  "exito": true,
  "datos": {
    "período_días": 30,
    "total_ventas": 15250.50,
    "num_transacciones": 125,
    "ticket_promedio": 122.00,
    "promedio_diario": 508.35,
    "métodos_pago": {
      "Efectivo": 8000.00,
      "Tarjeta": 7250.50
    },
    "productos_mas_vendidos": [
      {
        "nombre": "Pastillas de Freno",
        "cantidad": 45,
        "ingreso": 1350.00
      }
    ],
    "valor_inventario": 50000.00,
    "productos_bajo_stock": 8,
    "variacion_respecto_anterior": 12.50,
    "tendencia": "POSITIVA"
  }
}
```

---

### Descargar PDF del Dashboard
```
GET /api/reportes/dashboard/pdf
```

**Parámetros:**
- `dias` (int, optional): default 30

**Respuesta:** Archivo PDF descargable

---

### Descargar Excel del Dashboard
```
GET /api/reportes/dashboard/excel
```

**Parámetros:**
- `dias` (int, optional): default 30

**Respuesta:** Archivo XLSX descargable

---

## 2. Reportes de Ventas

### Reporte de Ventas por Período
```
GET /api/reportes/ventas/periodo
```

**Parámetros:**
- `dias` (int, optional): default 30

**Respuesta:**
```json
{
  "exito": true,
  "datos": {
    "periodo": {
      "inicio": "2026-02-02T12:00:00",
      "fin": "2026-03-04T12:00:00"
    },
    "resumen": {
      "total_ventas": 15250.50,
      "num_transacciones": 125,
      "num_items_vendidos": 342,
      "ticket_promedio": 122.00
    },
    "ventas_diarias": [
      {
        "fecha": "2026-02-02",
        "total": 425.50,
        "transacciones": 4,
        "items": 12
      }
    ],
    "facturas": [
      {
        "numero_factura": "FAC001",
        "fecha": "2026-02-02T10:30:00",
        "cliente": "Cliente XYZ",
        "total": 425.50,
        "metodo_pago": "Efectivo",
        "items": 3
      }
    ]
  }
}
```

---

### Análisis de Ventas por Método de Pago
```
GET /api/reportes/ventas/metodos-pago
```

**Parámetros:**
- `dias` (int, optional): default 30

**Respuesta:**
```json
{
  "exito": true,
  "datos": {
    "periodo": {
      "inicio": "2026-02-02T12:00:00",
      "fin": "2026-03-04T12:00:00"
    },
    "metodos_pago": [
      {
        "metodo": "Efectivo",
        "total": 8000.00,
        "transacciones": 64,
        "porcentaje": 52.50
      },
      {
        "metodo": "Tarjeta",
        "total": 7250.50,
        "transacciones": 61,
        "porcentaje": 47.50
      }
    ]
  }
}
```

---

## 3. Análisis de Inventario

### Análisis ABC de Inventario
```
GET /api/reportes/inventario/abc
```

**Respuesta:**
```json
{
  "exito": true,
  "datos": {
    "A": [
      {
        "id": 1,
        "nombre": "Motor de Partida",
        "codigo": "MOT001",
        "cantidad": 15,
        "precio": 850.00,
        "valor_total": 12750.00,
        "categoria": "A"
      }
    ],
    "B": [],
    "C": [],
    "resumen": {
      "valor_total": 50000.00,
      "num_productos_a": 5,
      "num_productos_b": 12,
      "num_productos_c": 83,
      "valor_a": 40000.00,
      "valor_b": 7500.00,
      "valor_c": 2500.00
    }
  }
}
```

---

### Descargar PDF de Análisis ABC
```
GET /api/reportes/inventario/abc/pdf
```

**Respuesta:** Archivo PDF descargable

---

### Análisis de Rotación de Inventario
```
GET /api/reportes/inventario/rotacion
```

**Parámetros:**
- `dias` (int, optional): Período de análisis, default 90

**Respuesta:**
```json
{
  "exito": true,
  "datos": {
    "periodo_dias": 90,
    "productos": [
      {
        "producto_id": 1,
        "nombre": "Pastillas de Freno",
        "codigo": "FRENO001",
        "stock_actual": 50,
        "cantidad_vendida": 150,
        "rotacion": 3.00,
        "dias_rotacion": 30,
        "velocidad": "ALTA",
        "ingresos": 4500.00
      }
    ],
    "resumen": {
      "total_productos": 100,
      "productos_alta_rotacion": 15,
      "productos_rotacion_media": 35,
      "productos_baja_rotacion": 45,
      "productos_sin_movimiento": 5
    }
  }
}
```

---

### Productos con Stock Bajo
```
GET /api/reportes/inventario/bajo-stock
```

**Parámetros:**
- `limite` (int, optional): Límite de stock, default 5

**Respuesta:**
```json
{
  "exito": true,
  "datos": {
    "limite_minimo": 5,
    "total_productos_bajo_stock": 8,
    "productos": [
      {
        "id": 1,
        "nombre": "Filtro de Aire",
        "codigo": "AIRE001",
        "stock": 2,
        "precio": 25.00,
        "valor_total": 50.00,
        "proveedor": "Proveedor XYZ",
        "urgencia": "ALTA"
      }
    ]
  }
}
```

---

## 4. Productos Más Vendidos

### Ranking de Productos Más Vendidos
```
GET /api/reportes/productos-vendidos
```

**Parámetros:**
- `dias` (int, optional): Período a analizar, default 30
- `limite` (int, optional): Número de productos a mostrar, default 20

**Respuesta:**
```json
{
  "exito": true,
  "datos": {
    "periodo": {
      "inicio": "2026-02-02T12:00:00",
      "fin": "2026-03-04T12:00:00"
    },
    "limite": 20,
    "total_productos": 15,
    "productos": [
      {
        "producto_id": 1,
        "nombre": "Pastillas de Freno",
        "codigo": "FRENO001",
        "cantidad": 150,
        "ingresos": 4500.00,
        "transacciones": 45,
        "precio_promedio": 30.00
      }
    ],
    "resumen": {
      "total_items_vendidos": 450,
      "ingresos_totales": 15250.50,
      "producto_mas_vendido": "Pastillas de Freno",
      "producto_mayor_ingreso": "Motor de Partida"
    }
  }
}
```

---

### Descargar PDF de Productos Más Vendidos
```
GET /api/reportes/productos-vendidos/pdf
```

**Parámetros:**
- `dias` (int, optional): default 30
- `limite` (int, optional): default 20

**Respuesta:** Archivo PDF descargable

---

### Descargar Excel de Productos Más Vendidos
```
GET /api/reportes/productos-vendidos/excel
```

**Parámetros:**
- `dias` (int, optional): default 30
- `limite` (int, optional): default 20

**Respuesta:** Archivo XLSX descargable

---

## 5. Predicción de Demanda

### Predicción de Demanda para un Producto
```
GET /api/reportes/prediccion-demanda/<producto_id>
```

**Parámetros:**
- `periodos` (int, optional): Días para análisis histórico, default 30
- `dias_proyeccion` (int, optional): Días a proyectar, default 7

**Respuesta:**
```json
{
  "exito": true,
  "datos": {
    "producto": "Pastillas de Freno",
    "codigo": "FRENO001",
    "stock_actual": 50,
    "periodo_analisis_dias": 30,
    "datos_historicos": 28,
    "venta_diaria_promedio": 5.36,
    "venta_reciente_promedio": 5.80,
    "desviacion_estandar": 1.25,
    "prediccion_proximos_dias": [5.8, 5.8, 5.8, 5.8, 5.8, 5.8, 5.8],
    "prediccion_total": 40.60,
    "confianza": "MEDIA",
    "recomendacion": "Stock adecuado"
  }
}
```

---

## 6. Exportación de Datos

### Exportar Productos a CSV
```
GET /api/reportes/exportar/csv/productos
```

**Respuesta:** Archivo CSV descargable

---

### Exportar Facturas a CSV
```
GET /api/reportes/exportar/csv/facturas
```

**Respuesta:** Archivo CSV descargable

---

## Códigos de Estado HTTP

| Código | Significado |
|--------|------------|
| 200 | OK - Éxito |
| 400 | Bad Request - Parámetros inválidos |
| 404 | Not Found - Recurso no encontrado |
| 500 | Server Error - Error interno del servidor |

---

## Autenticación

Actualmente, los endpoints no requieren autenticación. Se recomienda agregar autenticación en producción.

---

## Límites de Solicitudes

- **Sin límite** de solicitud actual
- Se recomienda implementar rate limiting

---

## Ejemplos de Uso

### Kali Linux con venv

#### Setup Inicial
```bash
# Ejecutar setup (solo la primera vez)
bash setup_kali.sh

# O manualmente:
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### Iniciar Backend
```bash
# Terminal 1: Iniciar backend
bash ejecutar_backend.sh

# O manualmente:
cd backend
source venv/bin/activate
python3 app.py
```

#### Testing API
```bash
# Terminal 2: Probar endpoints
# Espera a que el backend esté listo

# Ejemplo 1: Obtener Dashboard
curl -X GET "http://localhost:5000/api/reportes/dashboard?dias=30" | jq

# Ejemplo 2: Descargar PDF del Dashboard
curl -X GET "http://localhost:5000/api/reportes/dashboard/pdf?dias=30" \
  -o dashboard.pdf

# Ejemplo 3: Obtener Productos Más Vendidos
curl -X GET "http://localhost:5000/api/reportes/productos-vendidos?dias=30&limite=20" | jq

# Ejemplo 4: Predicción de Demanda
curl -X GET "http://localhost:5000/api/reportes/prediccion-demanda/1?periodos=30&dias_proyeccion=7" | jq

# Ejemplo 5: Exportar a CSV
curl -X GET "http://localhost:5000/api/reportes/exportar/csv/productos" \
  -o productos.csv

# Ejemplo 6: Health check
curl http://localhost:5000/api/health | jq
```

### Comandos Útiles en Kali

```bash
# Activar venv
source backend/venv/bin/activate

# Ver versión de paquetes
pip list | grep -E "Flask|reportlab|openpyxl"

# Ver qué está en puerto 5000
lsof -i :5000

# Matar proceso en puerto 5000
fuser -k 5000/tcp

# Descargar y guardar respuesta JSON
curl http://localhost:5000/api/reportes/dashboard > reporte.json

# Formatear JSON con jq (instalar si no existe)
sudo apt-get install -y jq
curl http://localhost:5000/api/reportes/dashboard | jq '.datos | keys'
```

---

## Cambios en requirements.txt

Se han agregado las siguientes librerías:

```
openpyxl>=3.0.0  # Para exportar a Excel
reportlab>=4.0.7  # Already present
```

Asegúrate de instalar las dependencias:
```bash
pip install -r requirements.txt
```

---

## Funcionalidades Implementadas

✅ **Dashboard Ejecutivo**: KPIs principales en tiempo real
✅ **Reportes de Ventas**: Por período y método de pago
✅ **Análisis ABC**: Clasificación de productos por valor
✅ **Rotación de Inventario**: Velocidad de movimiento
✅ **Productos Bajo Stock**: Alertas de reaprovisionamiento
✅ **Productos Más Vendidos**: Ranking con análisis
✅ **Predicción de Demanda**: Pronósticos con promedio móvil
✅ **Exportación PDF**: Reportes en PDF profesionales
✅ **Exportación Excel**: Hojas de cálculo con estilos
✅ **Exportación CSV**: Datos en formato CSV

---

## Próximas Mejoras

- [ ] Autenticación JWT
- [ ] Rate limiting
- [ ] Caché de resultados
- [ ] Gráficos interactivos
- [ ] Reportes programados
- [ ] Alertas automáticas
- [ ] Integración con BI tools

---

**Versión**: 1.0  
**Última actualización**: 4 de marzo de 2026
