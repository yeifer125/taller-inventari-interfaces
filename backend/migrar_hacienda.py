"""
Migración: agrega los campos de Facturación Electrónica Hacienda CR
a la tabla 'facturas' (idempotente, seguro de correr varias veces).

Uso:
    cd backend
    python migrar_hacienda.py
"""

import os
import sys

# Asegura que el directorio del backend esté en el path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import inspect, text
from app import app, db


COLUMNAS_NUEVAS = {
    "clave_hacienda": "VARCHAR(50)",
    "consecutivo_hacienda": "VARCHAR(20)",
    "estado_hacienda": "VARCHAR(20)",
    "mensaje_hacienda": "TEXT",
    "xml_firmado": "TEXT",
    "fecha_envio_hacienda": "DATETIME",
    "receptor_tipo_id": "VARCHAR(2)",
    "receptor_num_id": "VARCHAR(20)",
    "receptor_correo": "VARCHAR(255)",
}


def migrar():
    with app.app_context():
        inspector = inspect(db.engine)
        columnas_existentes = {c["name"] for c in inspector.get_columns("facturas")}

        agregadas = []
        for nombre, tipo in COLUMNAS_NUEVAS.items():
            if nombre not in columnas_existentes:
                sql = f"ALTER TABLE facturas ADD COLUMN {nombre} {tipo}"
                db.session.execute(text(sql))
                agregadas.append(nombre)

        if agregadas:
            db.session.commit()
            print(f"✅ Columnas agregadas: {', '.join(agregadas)}")
        else:
            print("✅ La tabla 'facturas' ya tiene todos los campos de Hacienda. Nada que hacer.")


if __name__ == "__main__":
    migrar()
