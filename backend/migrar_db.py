#!/usr/bin/env python
"""
Script para agregar nuevas columnas a la tabla facturas
sin perder datos existentes
"""
import os
from dotenv import load_dotenv
import psycopg2
from psycopg2 import sql

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost/taller')

# Parsear la URL
import urllib.parse
parsed = urllib.parse.urlparse(DATABASE_URL)

config = {
    'host': parsed.hostname or 'localhost',
    'database': parsed.path.lstrip('/'),
    'user': parsed.username or 'user',
    'password': parsed.password or 'password',
    'port': parsed.port or 5432
}

try:
    conn = psycopg2.connect(**config)
    cursor = conn.cursor()
    
    print("🔧 Agregando nuevas columnas a la tabla 'facturas'...")
    
    # Agregar columnas si no existen
    columnas = [
        ('tipo', "VARCHAR(50) DEFAULT 'venta'"),
        ('placa', "VARCHAR(20)"),
        ('costo_mecanica', "FLOAT DEFAULT 0.0")
    ]
    
    for col_name, col_type in columnas:
        try:
            cursor.execute(f"ALTER TABLE facturas ADD COLUMN {col_name} {col_type};")
            print(f"  ✅ Columna '{col_name}' agregada")
        except psycopg2.errors.DuplicateColumn:
            print(f"  ⏭️  Columna '{col_name}' ya existe")
        except Exception as e:
            print(f"  ❌ Error al agregar '{col_name}': {e}")
    
    conn.commit()
    cursor.close()
    conn.close()
    
    print("\n✅ Migración completada exitosamente")
    
except Exception as e:
    print(f"\n❌ Error de conexión: {e}")
    print("\nVerifica que:")
    print("  1. PostgreSQL esté ejecutándose")
    print("  2. DATABASE_URL sea correcto en .env")
    print(f"  3. Base de datos '{config.get('database')}' exista")
