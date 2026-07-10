"""
Script para eliminar completamente las tablas y recrearlas
"""
from app import app, db
from models import Producto, Factura, DetalleFactura

with app.app_context():
    print("🗑️  Eliminando tablas completamente...")
    
    try:
        # Eliminar tablas en orden inverso de dependencias
        db.drop_all()
        print("✅ Todas las tablas eliminadas")
        
        # Recrear con los nuevos campos
        db.create_all()
        print("✅ Tablas recreadas con los nuevos campos")
        
        print("\n✅ Base de datos renovada correctamente")
        print("   - Columnas nuevas: tipo, placa, costo_mecanica")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
