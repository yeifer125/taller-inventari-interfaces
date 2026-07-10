
from app import app
from db import db
from sqlalchemy import text

def migrar():
    with app.app_context():
        print("\n=== Iniciando actualización de base de datos ===\n")

        # 1. Agregar columna puntos_acumulados a Empleados
        try:
            db.session.execute(text('ALTER TABLE empleados ADD COLUMN puntos_acumulados INTEGER DEFAULT 0'))
            print("✅ Columna 'puntos_acumulados' agregada a la tabla 'empleados'")
        except Exception as e:
            if "duplicate column" in str(e).lower() or "already exists" in str(e).lower():
                print("ℹ️ La columna 'puntos_acumulados' ya existía en 'empleados'")
            else:
                print(f"❌ Error en empleados: {e}")

        # 2. Agregar columna puntos_ganados_empleado a Facturas
        try:
            db.session.execute(text('ALTER TABLE facturas ADD COLUMN puntos_ganados_empleado INTEGER DEFAULT 0'))
            print("✅ Columna 'puntos_ganados_empleado' agregada a la tabla 'facturas'")
        except Exception as e:
            if "duplicate column" in str(e).lower() or "already exists" in str(e).lower():
                print("ℹ️ La columna 'puntos_ganados_empleado' ya existía en 'facturas'")
            else:
                print(f"❌ Error en facturas: {e}")

        db.session.commit()
        print("\n🚀 Proceso de migración terminado. Ya puedes iniciar app.py\n")

if __name__ == '__main__':
    migrar()
