"""
Catálogos oficiales del Ministerio de Hacienda CR (v4.4).
Mapeos y validaciones para los códigos usados en los comprobantes.
"""

# Tipo de identificación
TIPO_IDENTIFICACION = {
    "01": "Cédula Física",
    "02": "Cédula Jurídica",
    "03": "DIMEX",
    "04": "NITE",
    "05": "Extranjero No Domiciliado",
    "06": "No Contribuyente",
}

# Condición de venta
CONDICION_VENTA = {
    "01": "Contado",
    "02": "Crédito",
    "03": "Consignación",
    "04": "Apartado",
    "05": "Arrendamiento con opción de compra",
    "06": "Arrendamiento en función financiera",
    "07": "Cobro a favor de un tercero",
    "08": "Servicios prestados al Estado a crédito",
    "09": "Pago de servicios prestado al Estado",
    "99": "Otros",
}

# Medio de pago
MEDIO_PAGO = {
    "01": "Efectivo",
    "02": "Tarjeta",
    "03": "Cheque",
    "04": "Transferencia - depósito bancario",
    "05": "Recaudado por terceros",
    "99": "Otros",
}

# Mapeo de métodos de pago internos de la app -> código Hacienda
MAPEO_METODO_PAGO = {
    "efectivo": "01",
    "tarjeta": "02",
    "tarjeta_credito": "02",
    "tarjeta_debito": "02",
    "cheque": "03",
    "transferencia": "04",
    "sinpe": "04",
    "otro": "99",
}

# Tipo de comprobante (para la clave numérica)
TIPO_COMPROBANTE = {
    "FE": "01",   # Factura Electrónica
    "ND": "02",   # Nota de Débito Electrónica
    "NC": "03",   # Nota de Crédito Electrónica
    "TE": "04",   # Tiquete Electrónico
    "FEE": "08",  # Factura Electrónica de Exportación
    "FEC": "09",  # Factura Electrónica de Compra
}

# Unidad de medida (las más comunes; "Unid" para repuestos, "Sp" para servicios)
UNIDAD_MEDIDA = {
    "Unid": "Unidad",
    "Sp": "Servicios Profesionales",
    "Os": "Otro tipo de servicios",
}

# Código de tarifa de impuesto IVA
CODIGO_TARIFA_IVA = {
    "01": ("Tarifa 0% (exento)", 0.0),
    "02": ("Tarifa reducida 1%", 0.01),
    "03": ("Tarifa reducida 2%", 0.02),
    "04": ("Tarifa reducida 4%", 0.04),
    "05": ("Transitorio 0%", 0.0),
    "06": ("Transitorio 4%", 0.04),
    "07": ("Transitorio 8%", 0.08),
    "08": ("Tarifa general 13%", 0.13),
}

# Tarifa general por defecto (13%)
TARIFA_IVA_GENERAL = "08"
PORCENTAJE_IVA_GENERAL = 13.0


def metodo_pago_a_codigo(metodo: str) -> str:
    """Convierte el método de pago interno a código de Hacienda."""
    if not metodo:
        return "01"
    return MAPEO_METODO_PAGO.get(str(metodo).strip().lower(), "99")
