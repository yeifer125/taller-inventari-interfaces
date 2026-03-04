"""
Script para llenar la base de datos con datos de prueba
Ejecutar: python seed.py
"""

from app import app, db, Producto, Factura, DetalleFactura
from datetime import datetime, timedelta

PRODUCTOS_PRUEBA = [
    {
        'codigo_barra': '4016345030008',
        'nombre': 'Filtro de Aire',
        'precio': 150.00,
        'cantidad': 50,
        'pasillo': 'A1',
        'estante': '3',
        'proveedor': 'Bosch',
        'descripcion': 'Filtro de aire de alta calidad'
    },
    {
        'codigo_barra': '4016345030015',
        'nombre': 'Aceite Motor 5W30',
        'precio': 280.00,
        'cantidad': 100,
        'pasillo': 'B2',
        'estante': '1',
        'proveedor': 'Castrol',
        'descripcion': 'Aceite sintético premium de 1 litro'
    },
    {
        'codigo_barra': '4016345030022',
        'nombre': 'Baterías 12V',
        'precio': 1200.00,
        'cantidad': 15,
        'pasillo': 'C3',
        'estante': '2',
        'proveedor': 'Optima',
        'descripcion': 'Batería automotriz de larga duración'
    },
    {
        'codigo_barra': '4016345030029',
        'nombre': 'Pastillas de Freno',
        'precio': 450.00,
        'cantidad': 40,
        'pasillo': 'D1',
        'estante': '1',
        'proveedor': 'Brembo',
        'descripcion': 'Juego de pastillas delanteras'
    },
    {
        'codigo_barra': '4016345030036',
        'nombre': 'Correa de Distribución',
        'precio': 350.00,
        'cantidad': 8,
        'pasillo': 'A3',
        'estante': '2',
        'proveedor': 'Gates',
        'descripcion': 'Correa de distribución reforzada'
    },
    {
        'codigo_barra': '4016345030043',
        'nombre': 'Amortiguadores',
        'precio': 800.00,
        'cantidad': 20,
        'pasillo': 'E2',
        'estante': '3',
        'proveedor': 'Monroe',
        'descripcion': 'Amortiguadores de suspension variable'
    },
    {
        'codigo_barra': '4016345030050',
        'nombre': 'Agua Destilada',
        'precio': 45.00,
        'cantidad': 200,
        'pasillo': 'B1',
        'estante': '1',
        'proveedor': 'Quivocorp',
        'descripcion': 'Agua destilada de 1 litro'
    },
    {
        'codigo_barra': '4016345030067',
        'nombre': 'Bujías',
        'precio': 120.00,
        'cantidad': 3,
        'pasillo': 'A2',
        'estante': '1',
        'proveedor': 'NGK',
        'descripcion': 'Juego de 4 bujías de iridio'
    },
    {
        'codigo_barra': '4016345030074',
        'nombre': 'Radiador',
        'precio': 950.00,
        'cantidad': 10,
        'pasillo': 'F1',
        'estante': '2',
        'proveedor': 'Valeo',
        'descripcion': 'Radiador de aluminio universal'
    },
    {
        'codigo_barra': '4016345030081',
        'nombre': 'Termostato',
        'precio': 180.00,
        'cantidad': 25,
        'pasillo': 'F2',
        'estante': '1',
        'proveedor': 'Mahle',
        'descripcion': 'Termostato para motor estándar'
    },
    {
        'codigo_barra': '4016345030098',
        'nombre': 'Sensor de Oxígeno',
        'precio': 320.00,
        'cantidad': 18,
        'pasillo': 'G1',
        'estante': '3',
        'proveedor': 'Denso',
        'descripcion': 'Sensor de oxígeno universal'
    },
    {
        'codigo_barra': '4016345030104',
        'nombre': 'Bobina de Encendido',
        'precio': 600.00,
        'cantidad': 12,
        'pasillo': 'G2',
        'estante': '2',
        'proveedor': 'Bosch',
        'descripcion': 'Bobina de encendido para motor 4 cilindros'
    },
    {
        'codigo_barra': '4016345030111',
        'nombre': 'Filtro de Aceite',
        'precio': 90.00,
        'cantidad': 60,
        'pasillo': 'H1',
        'estante': '1',
        'proveedor': 'Mann',
        'descripcion': 'Filtro de aceite sintético'
    },
    {
        'codigo_barra': '4016345030128',
        'nombre': 'Limpiaparabrisas',
        'precio': 75.00,
        'cantidad': 80,
        'pasillo': 'H2',
        'estante': '2',
        'proveedor': 'Michelin',
        'descripcion': 'Limpiaparabrisas universal'
    },
]

def crear_datos_prueba():
    """Crear productos de prueba"""
    with app.app_context():
        print("🔨 Creando tablas de base de datos...")
        db.create_all()
        # Limpiar existentes en orden correcto
        DetalleFactura.query.delete()
        Factura.query.delete()
        Producto.query.delete()
        db.session.commit()
        print("📦 Creando productos de prueba...")
        for producto_data in PRODUCTOS_PRUEBA:
            producto = Producto(**producto_data)
            db.session.add(producto)
        db.session.commit()
        print(f"✅ {len(PRODUCTOS_PRUEBA)} productos creados")

if __name__ == '__main__':
    crear_datos_prueba()
