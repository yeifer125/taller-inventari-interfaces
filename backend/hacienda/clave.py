"""
Generación de la Clave Numérica de 50 dígitos del comprobante electrónico.

Estructura oficial (50 dígitos):
  [3]  Código de país          -> 506
  [2]  Día
  [2]  Mes
  [2]  Año (2 dígitos)
  [12] Cédula del emisor (rellena con ceros a la izquierda)
  [20] Número de consecutivo del comprobante
  [1]  Situación del comprobante (1=normal, 2=contingencia, 3=sin internet)
  [8]  Código de seguridad (aleatorio)

El consecutivo (20 dígitos) se compone de:
  [3]  Código de sucursal (ej 001)
  [5]  Código de terminal/punto de venta (ej 00001)
  [2]  Tipo de comprobante (01=FE, 04=TE, ...)
  [10] Número consecutivo secuencial
"""

import secrets
from datetime import datetime
from typing import Optional


def generar_consecutivo(tipo_comprobante: str, numero: int,
                         sucursal: str = "001", terminal: str = "00001") -> str:
    """
    Genera el consecutivo de 20 dígitos.

    tipo_comprobante: código de 2 dígitos (01=FE, 04=TE, etc.)
    numero: número secuencial entero
    """
    sucursal = str(sucursal).zfill(3)[:3]
    terminal = str(terminal).zfill(5)[:5]
    tipo = str(tipo_comprobante).zfill(2)[:2]
    secuencia = str(int(numero)).zfill(10)[:10]
    return f"{sucursal}{terminal}{tipo}{secuencia}"


def generar_codigo_seguridad() -> str:
    """Genera el código de seguridad aleatorio de 8 dígitos (CSPRNG)."""
    return str(secrets.randbelow(100000000)).zfill(8)


def generar_clave(cedula_emisor: str, consecutivo: str,
                  codigo_pais: str = "506", situacion: str = "1",
                  codigo_seguridad: Optional[str] = None,
                  fecha: Optional[datetime] = None) -> dict:
    """
    Genera la clave numérica de 50 dígitos.

    Retorna dict con:
      - clave: los 50 dígitos
      - consecutivo: el consecutivo de 20 dígitos
      - codigo_seguridad: los 8 dígitos usados
    """
    if fecha is None:
        fecha = datetime.now()
    if codigo_seguridad is None:
        codigo_seguridad = generar_codigo_seguridad()

    pais = str(codigo_pais).zfill(3)[:3]
    dia = str(fecha.day).zfill(2)
    mes = str(fecha.month).zfill(2)
    anio = str(fecha.year)[-2:].zfill(2)

    # Cédula del emisor: 12 dígitos rellenos con ceros (sin guiones)
    cedula = "".join(c for c in str(cedula_emisor) if c.isdigit())
    cedula = cedula.zfill(12)[:12]

    consecutivo = str(consecutivo).zfill(20)[:20]
    situacion = str(situacion)[:1]
    codigo_seguridad = str(codigo_seguridad).zfill(8)[:8]

    clave = f"{pais}{dia}{mes}{anio}{cedula}{consecutivo}{situacion}{codigo_seguridad}"

    if len(clave) != 50:
        raise ValueError(f"Clave generada con longitud inválida ({len(clave)}): {clave}")

    return {
        "clave": clave,
        "consecutivo": consecutivo,
        "codigo_seguridad": codigo_seguridad,
    }
