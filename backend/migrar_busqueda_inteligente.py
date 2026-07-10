#!/usr/bin/env python
"""
Script de migración - Agregar nuevas columnas para búsqueda inteligente
Añade campos: categoria, marca_vehiculo, modelo_vehiculo, año_inicio, año_fin, codigo_oem
"""

import os
from app import db, app
from models import Producto
from dotenv import load_dotenv

load_dotenv()

def migrar():
    """Ejecuta la migración de la base de datos"""
    with app.app_context():
        print("🔄 Iniciando migración...")
        
        try:
            # Crear todas las tablas (SQLAlchemy detecta cambios)
            db.create_all()
            
            print("✅ Base de datos actualizada exitosamente")
            print("\nNuevos campos agregados:")
            print("  • categoria - Tipo de producto (Filtro de aire, Filtro de gasolina, etc.)")
            print("  • marca_vehiculo - Marca del vehículo (Toyota, Nissan, Ford, etc.)")
            print("  • modelo_vehiculo - Modelo del vehículo (Corolla, D21, etc.)")
            print("  • año_inicio - Año de inicio de compatibilidad")
            print("  • año_fin - Año de fin de compatibilidad")
            print("  • codigo_oem - Código original del fabricante")
            
            print("\n✨ Migración completada")
            print("\n💡 Ahora puedes usar búsqueda avanzada en:")
            print("   POST /api/productos/buscar-avanzada")
            
        except Exception as e:
            print(f"❌ Error en migración: {e}")
            return False
    
    return True

if __name__ == '__main__':
    if migrar():
        print("\n🎉 Listo para usar búsqueda inteligente")
    else:
        print("\n⚠️  Hubo un problema en la migración")
