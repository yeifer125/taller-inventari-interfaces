# 🏗️ Arquitectura del Sistema

## Diagrama General

```
┌─────────────────────────────────────────────────────────────────┐
│                     SISTEMA COMPLETO                             │
└─────────────────────────────────────────────────────────────────┘

    ┌────────────────┐       ┌──────────────┐       ┌──────────────┐
    │  DESKTOP APP   │       │ MOBILE APP   │       │ WEB (Futuro) │
    │   (PyQt5)      │       │  (Flutter)   │       │  (React)     │
    └────────┬────────┘       └──────┬───────┘       └──────┬───────┘
             │                       │                       │
             │       HTTPS/HTTP      │                       │
             └───────────┬───────────┴───────────────────────┘
                         │
                    ┌────▼────┐
                    │  FIREWALL│ (Nginx Reverse Proxy)
                    └────┬────┘
                         │
             ┌───────────┴───────────┐
             │                       │
        ┌────▼──────────┐    ┌──────▼────────┐
        │   API REST    │    │  WebSockets   │
        │  (Flask)      │    │   (Socket.IO) │
        │  Puerto 5000  │    │   Puerto 5000 │
        └────┬──────────┘    └──────┬────────┘
             │                       │
             └───────────┬───────────┘
                         │
                    ┌────▼──────────┐
                    │  PostgreSQL   │
                    │  Port 5432    │
                    └───────────────┘
```

## Capas de Arquitectura

### 1. Presentación (Frontend)

#### Desktop (PyQt5)
- ✅ Interfaz gráfica nativa
- ✅ Actualización en tiempo real
- ✅ Escaneo de códigos QR/Barras
- ✅ Generación de reportes
- ✅ Funciona offline (sincroniza al conectar)

#### Móvil (Flutter)
- ✅ Android 6.0+
- ✅ Interfaz touch-optimizada
- ✅ Cámara para escaneo
- ✅ Notificaciones push
- ✅ Sincronización automática

### 2. Lógica de Negocio (Backend)

#### Flask API
- Controladores de recursos
- Validación de datos
- Lógica de negocio
- Manejo de errores

#### Base de Datos
- PostgreSQL
- Relaciones entre entidades
- Consultas optimizadas
- Backups automáticos

### 3. Comunicación

#### HTTP/HTTPS
- Métodos RESTful
- JSON para intercambio de datos
- Códigos de estado HTTP
- Cache inteligente

#### WebSockets
- Sincronización en tiempo real
- Notificaciones bidireccionales
- Conexión persistente
- Eventos globales

## Flujo de Datos

### Creación de Producto

```
Desktop         →  API  →  BD  →  WebSocket  →  Otros Clientes
┌──────────┐      ┌──────────┐   ┌──────┐      ┌──────────┐
│ Usuario  │ ──→ │ Validación│──→│Insert│─┬──→│ Desktop  │
│ ingresa  │      │ y lógica  │   │      │ │   │ Móvil    │
│ datos    │      └──────────┘   └──┬───┘ └──→│ Web      │
└──────────┘                         │          └──────────┘
                                     │
                              200 OK + Data
                                     │
                                     ▼
                            Actualizar UI local
```

### Búsqueda de Producto

```
Móvil        →  API  →  BD  →  JSON  →  Móvil
┌────────┐      ┌────────────────┐    ┌─────────┐
│ Buscar │ ──→ │ SELECT WHERE    │───→│ Mostrar │
│ código │      │ codigo LIKE     │    │ producto│
└────────┘      └────────────────┘    └─────────┘
```

## Base de Datos

### Tablas Principales

```sql
productos
├── id (PK)
├── codigo_barra (UNIQUE)
├── nombre
├── precio
├── cantidad
├── pasillo
├── estante
├── proveedor
└── activo

facturas
├── id (PK)
├── numero_factura (UNIQUE)
├── fecha
├── cliente
├── total
├── impuesto
├── metodo_pago
└── estado

detalles_factura
├── id (PK)
├── factura_id (FK)
├── producto_id (FK)
├── cantidad
├── precio_unitario
└── subtotal
```

## Flujo de Facturas Completo

```
1. Cliente (Móvil/Desktop)
   ↓
2. Selecciona productos
   ↓
3. Crea carrito de compras
   ↓
4. API valida:
   - Stock disponible
   - Precios vigentes
   - Cliente válido
   ↓
5. Procesa pago (si aplica)
   ↓
6. Guarda en BD:
   - Factura
   - Detalles
   - Actualiza stock
   ↓
7. Genera PDF/QR
   ↓
8. Notifica a otros clientes via WebSocket
   ↓
9. Devuelve confirmación
```

## Seguridad

### Niveles de Protección

```
Internet
   │
   ▼
┌─────────────────────┐
│ HTTPS/TLS 1.3       │ Encriptación en tránsito
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Firewall (Nginx)    │ Bloquea acceso no autorizado
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ API Gateway         │ Valida tokens JWT
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Validación entrada  │ SQL Injection prevention
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ PostgreSQL          │ Permisos en BD
└─────────────────────┘
```

## Sincronización en Tiempo Real

### WebSocket Events

```
Cliente A            Servidor           Cliente B
   │                   │                   │
   ├─ crear producto ─→│                   │
   │                   ├─ Evento broadcast→│
   │                   │                   ├─ Actualizar UI
   │                   │                   │
   ├─ editar precio ──→│                   │
   │                   ├─ Evento ────────→│
   │                   │                   ├─ Notificación
   │                   │                   │
```

## Performance

### Optimizaciones

1. **Base de Datos**
   - Índices en código_barra
   - Índices en facturas.fecha
   - Particionamiento por año (futuro)

2. **API**
   - Caché Redis (futuro)
   - Pagaginación de resultados
   - Compresión Gzip

3. **Frontend**
   - Caché local (SQLite móvil, localStorage desktop)
   - Lazy loading
   - Imagen comprimidas

## Escalabilidad

### Fase 1 (Actual)
- 1 servidor
- PostgreSQL local
- Sin caché
- Máx ~100 usuarios concurrentes

### Fase 2 (Próximo)
- Load balancer
- Base de datos réplica
- Redis para caché
- Máx ~1000 usuarios concurrentes

### Fase 3 (Futuro)
- Multi-région
- Microservicios
- Kubernetes
- Máx ~10000+ usuarios concurrentes

---

**Nota**: Esta arquitectura es escalable y preparada para crecer conforme aumenten las necesidades.
