"""
Migración para agregar módulo de empleados al sistema
"""

from app import app, db
from models import Empleado, Factura

def migrar_empleados():
    """Crear tabla de empleados y agregar campo empleado_id a facturas"""
    with app.app_context():
        print("🔄 Iniciando migración de empleados...")
        
        try:
            # Crear tabla de empleados
            Empleado.__table__.create(db.engine, checkfirst=True)
            print("✅ Tabla 'empleados' creada exitosamente")
            
            # Agregar columna empleado_id a facturas si no existe
            from sqlalchemy import text
            try:
                # Verificar si la columna ya existe
                result = db.session.execute(text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name = 'facturas' AND column_name = 'empleado_id'
                """))
                
                if not result.fetchone():
                    # Agregar la columna
                    db.session.execute(text("""
                        ALTER TABLE facturas 
                        ADD COLUMN empleado_id INTEGER REFERENCES empleados(id)
                    """))
                    print("✅ Columna 'empleado_id' agregada a tabla 'facturas'")
                else:
                    print("ℹ️  Columna 'empleado_id' ya existe en tabla 'facturas'")
                    
            except Exception as e:
                print(f"⚠️  Error verificando/agregando columna empleado_id: {e}")
            
            db.session.commit()
            print("✅ Migración completada exitosamente")
            
        except Exception as e:
            print(f"❌ Error en migración: {e}")
            db.session.rollback()

def crear_empleado_prueba():
    """Crear un empleado de prueba"""
    with app.app_context():
        try:
            # Verificar si ya existen empleados
            if Empleado.query.filter_by(activo=True).first():
                print("ℹ️  Ya existen empleados en la base de datos")
                return
            
            # Crear mecánico de prueba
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
            
            db.session.add(mecanico)
            
            # Crear otro mecánico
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
            
            db.session.add(ayudante)
            db.session.commit()
            
            print("✅ Empleados de prueba creados:")
            print(f"   - {mecanico.nombre_completo} - {mecanico.cargo}")
            print(f"   - {ayudante.nombre_completo} - {ayudante.cargo}")
            
        except Exception as e:
            print(f"❌ Error creando empleados de prueba: {e}")
            db.session.rollback()

if __name__ == "__main__":
    print("🚀 Migración del módulo de empleados")
    print("=" * 50)
    
    migrar_empleados()
    print()
    crear_empleado_prueba()
    
    print("\n🎉 Migración finalizada")
    print("\n📋 Nuevas rutas API disponibles:")
    print("   GET  /api/empleados - Listar empleados")
    print("   GET  /api/empleados/:id - Obtener empleado")
    print("   POST /api/empleados - Crear empleado")
    print("   PUT  /api/empleados/:id - Actualizar empleado")
    print("   DELETE /api/empleados/:id - Eliminar empleado")
    print("   GET  /api/empleados/mecanicos - Listar mecánicos")
    print("   GET  /api/facturas/trabajos-pendientes - Trabajos pendientes")
    print("   GET  /api/facturas/trabajos-pendientes/:empleado_id - Trabajos por empleado")
