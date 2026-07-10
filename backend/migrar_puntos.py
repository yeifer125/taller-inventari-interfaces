"""
Migración para agregar sistema de puntos y lealtad
"""

from app import app, db
from models import Cliente, Premio, CanjePuntos, Factura

def migrar_sistema_puntos():
    """Crear tablas para sistema de puntos y lealtad"""
    with app.app_context():
        print("🔄 Iniciando migración de sistema de puntos...")
        
        try:
            # Crear tablas
            Cliente.__table__.create(db.engine, checkfirst=True)
            Premio.__table__.create(db.engine, checkfirst=True)
            CanjePuntos.__table__.create(db.engine, checkfirst=True)
            print("✅ Tablas de sistema de puntos creadas exitosamente")
            
            # Agregar columnas a facturas si no existen
            from sqlalchemy import text
            try:
                # Verificar si las columnas ya existen
                result_cliente = db.session.execute(text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name = 'facturas' AND column_name = 'cliente_id'
                """))
                
                result_puntos = db.session.execute(text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name = 'facturas' AND column_name = 'puntos_ganados'
                """))
                
                if not result_cliente.fetchone():
                    # Agregar columna cliente_id
                    db.session.execute(text("""
                        ALTER TABLE facturas 
                        ADD COLUMN cliente_id INTEGER REFERENCES clientes(id)
                    """))
                    print("✅ Columna 'cliente_id' agregada a tabla 'facturas'")
                else:
                    print("ℹ️  Columna 'cliente_id' ya existe en tabla 'facturas'")
                
                if not result_puntos.fetchone():
                    # Agregar columna puntos_ganados
                    db.session.execute(text("""
                        ALTER TABLE facturas 
                        ADD COLUMN puntos_ganados INTEGER DEFAULT 0
                    """))
                    print("✅ Columna 'puntos_ganados' agregada a tabla 'facturas'")
                else:
                    print("ℹ️  Columna 'puntos_ganados' ya existe en tabla 'facturas'")
                    
            except Exception as e:
                print(f"⚠️  Error verificando/agregando columnas: {e}")
            
            db.session.commit()
            print("✅ Migración completada exitosamente")
            
        except Exception as e:
            print(f"❌ Error en migración: {e}")
            db.session.rollback()

def crear_datos_prueba():
    """Crear datos de prueba para el sistema de puntos"""
    with app.app_context():
        try:
            # Crear clientes de prueba
            if Cliente.query.filter_by(activo=True).first():
                print("ℹ️  Ya existen clientes en la base de datos")
            else:
                cliente1 = Cliente(
                    nombre="María González",
                    cedula="123456789",
                    telefono="5555-1234",
                    email="maria.gonzalez@email.com",
                    direccion="San José, Costa Rica"
                )
                
                cliente2 = Cliente(
                    nombre="Carlos Rodríguez",
                    cedula="987654321",
                    telefono="5555-5678",
                    email="carlos.rodriguez@email.com",
                    direccion="Alajuela, Costa Rica"
                )
                
                db.session.add(cliente1)
                db.session.add(cliente2)
                print("✅ Clientes de prueba creados")
            
            # Crear premios de prueba
            if Premio.query.filter_by(activo=True).first():
                print("ℹ️  Ya existen premios en la base de datos")
            else:
                premio1 = Premio(
                    nombre="Cambio de Aceite Gratis",
                    descripcion="Cambio de aceite y filtro para cualquier vehículo",
                    puntos_requeridos=50,
                    valor_estimado=15000,
                    categoria="Servicios",
                    stock_disponible=20,
                    destacado=True
                )
                
                premio2 = Premio(
                    nombre="Descuento 10% en Repuestos",
                    descripcion="10% de descuento en tu próxima compra de repuestos",
                    puntos_requeridos=30,
                    valor_estimado=5000,
                    categoria="Descuentos",
                    stock_disponible=50,
                    destacado=True
                )
                
                premio3 = Premio(
                    nombre="Revisión de Frenos",
                    descripcion="Revisión completa del sistema de frenos",
                    puntos_requeridos=80,
                    valor_estimado=20000,
                    categoria="Servicios",
                    stock_disponible=10
                )
                
                premio4 = Premio(
                    nombre="Llave de Cruz Premium",
                    descripcion="Llave de cruz de alta calidad",
                    puntos_requeridos=100,
                    valor_estimado=25000,
                    categoria="Herramientas",
                    stock_disponible=15
                )
                
                db.session.add(premio1)
                db.session.add(premio2)
                db.session.add(premio3)
                db.session.add(premio4)
                print("✅ Premios de prueba creados")
            
            db.session.commit()
            
            # Mostrar resumen
            clientes = Cliente.query.filter_by(activo=True).all()
            premios = Premio.query.filter_by(activo=True).all()
            
            print(f"\n📊 Resumen de datos creados:")
            print(f"   - Clientes: {len(clientes)}")
            print(f"   - Premios: {len(premios)}")
            
            print(f"\n🎁 Premios disponibles:")
            for premio in premios:
                print(f"   - {premio.nombre}: {premio.puntos_requeridos} puntos")
            
        except Exception as e:
            print(f"❌ Error creando datos de prueba: {e}")
            db.session.rollback()

if __name__ == "__main__":
    print("🚀 Migración del Sistema de Puntos y Lealtad")
    print("=" * 50)
    
    migrar_sistema_puntos()
    print()
    crear_datos_prueba()
    
    print("\n🎉 Migración finalizada")
    print("\n📋 Nuevas rutas API disponibles:")
    print("   GET  /api/clientes - Listar clientes")
    print("   POST /api/clientes - Crear cliente")
    print("   PUT  /api/clientes/:id - Actualizar cliente")
    print("   POST /api/clientes/buscar - Buscar clientes")
    print("   GET  /api/premios - Listar premios")
    print("   POST /api/premios - Crear premio")
    print("   PUT  /api/premios/:id - Actualizar premio")
    print("   POST /api/canjes - Realizar canje")
    print("   GET  /api/canjes/cliente/:id - Historial de canjes")
    print("\n💡 Sistema de puntos:")
    print("   - 1 punto por cada 10,000 colones en compras")
    print("   - Los puntos se generan automáticamente en facturas completadas")
    print("   - Los clientes pueden canjear puntos por premios disponibles")
