"""
Módulo de Facturación Electrónica - Ministerio de Hacienda Costa Rica
Versión del comprobante electrónico: 4.4

Componentes:
- config: configuración y credenciales (desde variables de entorno)
- catalogos: catálogos oficiales (tipos de identificación, condición venta, etc.)
- clave: generación de la clave numérica de 50 dígitos
- xml_factura: generación del XML del comprobante (Factura Electrónica)
- firma: firma digital XAdES-EPES con certificado .p12
- cliente_api: autenticación OAuth e interacción con el API de recepción
- emisor: orquesta todo el flujo (generar -> firmar -> enviar)
"""

from .config import HaciendaConfig
from .emisor import EmisorHacienda

__all__ = ["HaciendaConfig", "EmisorHacienda"]
