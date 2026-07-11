"""Respaldo seguro de la base SQLite del taller."""
import os
import shutil
from datetime import datetime
from paths import base_dir, carpeta_datos


def crear_respaldo(db_path=None):
    """Copia la BD a reportes/respaldo con marca de tiempo y devuelve la ruta."""
    origen = db_path or os.path.join(base_dir(), 'instance', 'taller_inventario.db')
    if not os.path.exists(origen):
        raise FileNotFoundError(f'No existe la base de datos: {origen}')
    carpeta = carpeta_datos('reportes', 'respaldos')
    nombre = f"taller_inventario_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    destino = os.path.join(carpeta, nombre)
    shutil.copy2(origen, destino)
    return destino


def limpiar_respaldos(maximo=30):
    carpeta = carpeta_datos('reportes', 'respaldos')
    archivos = sorted(
        (os.path.join(carpeta, n) for n in os.listdir(carpeta) if n.endswith('.db')),
        key=os.path.getmtime,
        reverse=True,
    )
    for archivo in archivos[maximo:]:
        try:
            os.remove(archivo)
        except OSError:
            pass
    return len(archivos[:maximo])
