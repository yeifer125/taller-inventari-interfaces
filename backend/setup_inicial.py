"""
Migración simplificada para SQLite - Sistema completo
"""

from app import app, db
from models import Empleado, Cliente, Premio, CanjePuntos, Factura

def crear_tablas_sqlite():
    """Crear todas las tablas necesarias"""
    with app.app_context():
        print("🔄 Creando tablas en SQLite...")
        
        try:
            # Crear todas las tablas
            db.create_all()
            print("✅ Todas las tablas creadas exitosamente")
            
            # Verificar tablas creadas
            inspector = db.inspect(db.engine)
            tablas = inspector.get_table_names()
            print(f"📋 Tablas creadas: {', '.join(tablas)}")
            
        except Exception as e:
            print(f"❌ Error creando tablas: {e}")
            return False
        
        return True

def crear_datos_prueba():
    """Crear datos de prueba para todo el sistema"""
    with app.app_context():
        try:
            # Crear empleados si no existen
            if Empleado.query.filter_by(activo=True).count() == 0:
                mecanico = Empleado(
                    nombre="Juan",
                    apellido="Pérez",
                    cedula="123456789",
                    telefono="5555-1234",
                    email="juan.perez@taller.com",
                    especialidad="Mecánica General",
                    cargo="Mecánico Principal",
                    salario=15000.00
                )
                
                ayudante = Empleado(
                    nombre="Carlos",
                    apellido="López",
                    cedula="987654321",
                    telefono="5555-5678",
                    email="carlos.lopez@taller.com",
                    especialidad="Electricidad Automotriz",
                    cargo="Mecánico Electricista",
                    salario=12000.00
                )
                
                db.session.add(mecanico)
                db.session.add(ayudante)
                print("✅ Empleados de prueba creados")
            else:
                print("ℹ️  Ya existen empleados en la base de datos")
            
            # Crear clientes si no existen
            if Cliente.query.filter_by(activo=True).count() == 0:
                cliente1 = Cliente(
                    nombre="María González",
                    cedula="111111111",
                    telefono="5555-1111",
                    email="maria.gonzalez@email.com",
                    direccion="San José, Costa Rica"
                )
                
                cliente2 = Cliente(
                    nombre="Carlos Rodríguez",
                    cedula="222222222",
                    telefono="5555-2222",
                    email="carlos.rodriguez@email.com",
                    direccion="Alajuela, Costa Rica"
                )
                
                db.session.add(cliente1)
                db.session.add(cliente2)
                print("✅ Clientes de prueba creados")
            else:
                print("ℹ️  Ya existen clientes en la base de datos")
            
            # Crear premios si no existen
            if Premio.query.filter_by(activo=True).count() == 0:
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
                
                db.session.add(premio1)
                db.session.add(premio2)
                db.session.add(premio3)
                print("✅ Premios de prueba creados")
            else:
                print("ℹ️  Ya existen premios en la base de datos")
            
            db.session.commit()
            
            # Mostrar resumen
            empleados = Empleado.query.filter_by(activo=True).all()
            clientes = Cliente.query.filter_by(activo=True).all()
            premios = Premio.query.filter_by(activo=True).all()
            
            print(f"\n📊 Resumen de datos creados:")
            print(f"   - Empleados: {len(empleados)}")
            print(f"   - Clientes: {len(clientes)}")
            print(f"   - Premios: {len(premios)}")
            
            print(f"\n👨‍🔧 Empleados disponibles:")
            for emp in empleados:
                print(f"   - {emp.nombre} {emp.apellido} - {emp.cargo}")
            
            print(f"\n🎁 Premios disponibles:")
            for premio in premios:
                print(f"   - {premio.nombre}: {premio.puntos_requeridos} puntos")
            
        except Exception as e:
            print(f"❌ Error creando datos de prueba: {e}")
            db.session.rollback()
            return False
        
        return True

if __name__ == "__main__":
    print("🚀 Configuración Inicial del Sistema - SQLite")
    print("=" * 50)
    
    if crear_tablas_sqlite():
        print()
        crear_datos_prueba()
        
        print("\n🎉 Sistema configurado exitosamente")
        print("\n📋 Rutas API disponibles:")
        print("\n👥 Empleados:")
        print("   GET  /api/empleados - Listar empleados")
        print("   POST /api/empleados - Crear empleado")
        print("   GET  /api/empleados/mecanicos - Listar mecánicos")
        
        print("\n👤 Clientes y Puntos:")
        print("   GET  /api/clientes - Listar clientes")
        print("   POST /api/clientes - Crear cliente")
        print("   POST /api/clientes/buscar - Buscar clientes")
        
        print("\n🎁 Premios y Canjes:")
        print("   GET  /api/premios - Listar premios")
        print("   POST /api/premios - Crear premio")
        print("   POST /api/canjes - Realizar canje")
        
        print("\n🔧 Trabajos de Taller:")
        print("   GET  /api/facturas/trabajos-pendientes - Trabajos pendientes")
        print("   POST /api/facturas/nueva - Crear factura/trabajo")
        
        print("\n💡 Sistema de puntos:")
        print("   - 1 punto por cada 10,000 colones en compras")
        print("   - Los puntos se generan automáticamente")
        print("   - Los clientes pueden canjear puntos por premios")
        
        print(f"\n🌐 Para iniciar el servidor:")
        print(f"   cd /media/disco1tb/proyectos-apk/taller_gil/backend")
        print(f"   source venv/bin/activate")
        print(f"   python app.py")
    else:
        print("\n❌ No se pudo configurar el sistema")
