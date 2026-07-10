"""
Rutas compatibles con ejecución normal (python app.py) y empaquetada (.exe con PyInstaller).

- base_dir():     carpeta donde viven los DATOS (BD, reportes, .env, certificados).
                  * Normal: carpeta del código fuente.
                  * .exe:   carpeta donde está el .exe (datos persistentes junto al ejecutable).
- resource_dir(): carpeta de RECURSOS empaquetados (web_dashboard).
                  * Normal: raíz del proyecto.
                  * .exe:   carpeta temporal _MEIPASS de PyInstaller.
"""

import os
import sys


def esta_congelado():
    """True si corre como ejecutable empaquetado por PyInstaller."""
    return getattr(sys, 'frozen', False)


def base_dir():
    """Carpeta para datos persistentes (BD, reportes, .env)."""
    if esta_congelado():
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def resource_dir():
    """Carpeta de recursos empaquetados (solo lectura)."""
    if esta_congelado():
        return getattr(sys, '_MEIPASS', base_dir())
    # En desarrollo, la raíz del proyecto (un nivel arriba de backend/)
    return os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def ruta_datos(*partes):
    """Ruta absoluta dentro de la carpeta de datos, creando directorios intermedios."""
    ruta = os.path.join(base_dir(), *partes)
    os.makedirs(os.path.dirname(ruta) or ruta, exist_ok=True)
    return ruta


def carpeta_datos(*partes):
    """Crea (si no existe) y devuelve una carpeta dentro de la carpeta de datos."""
    ruta = os.path.join(base_dir(), *partes)
    os.makedirs(ruta, exist_ok=True)
    return ruta


def obtener_ip_local():
    """IP local en la red (para que los celulares se conecten)."""
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"
