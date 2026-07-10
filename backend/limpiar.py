"""
Script para limpiar la base de datos
Uso: python limpiar.py
"""
from app import app, db
from models import Producto, Factura, DetalleFactura

with app.app_context():
    print("🗑️  Limpiando base de datos...")
    
    try:
        DetalleFactura.query.delete()
        print("✅ Detalles de facturas eliminados")
        
        Factura.query.delete()
        print("✅ Facturas eliminadas")
        
        Producto.query.delete()
        print("✅ Productos eliminados")
        
        db.session.commit()
        print("\n✅ Base de datos vaciada correctamente")
    except Exception as e:
        db.session.rollback()
        print(f"\n❌ Error: {e}")