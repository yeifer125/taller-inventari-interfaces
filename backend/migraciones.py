"""Migraciones pequeñas y seguras para instalaciones SQLite existentes."""
from sqlalchemy import inspect, text


def migrar_ventas(db):
    """Agrega columnas nuevas de ventas sin borrar datos existentes."""
    inspector = inspect(db.engine)
    tablas = inspector.get_table_names()
    if 'facturas' in tablas:
        columnas = {c['name'] for c in inspector.get_columns('facturas')}
        nuevas = {
            'subtotal': 'FLOAT DEFAULT 0',
            'descuento': 'FLOAT DEFAULT 0',
            'efectivo_recibido': 'FLOAT DEFAULT 0',
            'cambio': 'FLOAT DEFAULT 0',
        }
        for nombre, tipo in nuevas.items():
            if nombre not in columnas:
                db.session.execute(text(f'ALTER TABLE facturas ADD COLUMN {nombre} {tipo}'))

    if 'detalles_factura' in tablas:
        columnas = {c['name'] for c in inspector.get_columns('detalles_factura')}
        if 'descuento' not in columnas:
            db.session.execute(text(
                'ALTER TABLE detalles_factura ADD COLUMN descuento FLOAT DEFAULT 0'
            ))
    db.session.commit()
