"""
Firma digital XAdES-EPES para comprobantes electrónicos de Hacienda CR.

Hacienda exige firma XML avanzada XAdES-EPES (enveloped) con:
- Algoritmo de firma RSA-SHA256
- Digest SHA256
- Canonicalización C14N
- Propiedades firmadas (SigningTime, SigningCertificate, SignaturePolicyIdentifier)

El certificado de firma digital es un archivo .p12 (PKCS#12) emitido por
el sistema de Firma Digital de Costa Rica.

Se usa la librería `xades` (https://github.com/etingof/python-xades) o, en su
defecto, una implementación con `signxml` que soporta XAdES-EPES.
Aquí usamos `xmlsig` + `xades` que son las librerías estándar para CR.
"""

from datetime import datetime, timezone
from typing import Optional

from cryptography.hazmat.primitives.serialization import pkcs12
from lxml import etree

import xmlsig
import xades


# Política de firma oficial de Hacienda CR (v4.4)
POLITICA_URL = (
    "https://www.hacienda.go.cr/ATV/ComprobanteElectronico/docs/esquemas/"
    "2016/v4.4/Resolucion_General_sobre_disposiciones_tecnicas_comprobantes_"
    "electronicos_para_efectos_tributarios.pdf"
)
# Hash SHA256 de la política (en base64), publicado por Hacienda
POLITICA_HASH = "V8lVVNGDCPen6VELRD1Ja8HARFk="


def cargar_certificado(p12_path: str, pin: str):
    """
    Carga el certificado .p12 y devuelve (clave_privada, certificado, cadena).
    """
    with open(p12_path, "rb") as f:
        data = f.read()
    clave_privada, certificado, cadena = pkcs12.load_key_and_certificates(
        data, pin.encode("utf-8")
    )
    return clave_privada, certificado, cadena


def firmar_xml(xml_bytes: bytes, p12_path: str, pin: str,
               politica_url: Optional[str] = None,
               politica_hash: Optional[str] = None) -> bytes:
    """
    Firma el XML del comprobante con XAdES-EPES (enveloped).

    politica_url / politica_hash: identifican la política de firma de Hacienda.
    Si se omiten se usan las constantes del módulo (fallback). DEBEN
    corresponder a la misma versión de política para que Hacienda no rechace.

    Retorna el XML firmado en bytes (UTF-8).
    """
    politica_url = politica_url or POLITICA_URL
    politica_hash = politica_hash or POLITICA_HASH

    root = etree.fromstring(xml_bytes)

    # Crear el nodo de firma XAdES-EPES
    firma = xmlsig.template.create(
        c14n_method=xmlsig.constants.TransformInclC14N,
        sign_method=xmlsig.constants.TransformRsaSha256,
        name="Signature",
    )
    root.append(firma)

    # Referencia al documento completo (enveloped)
    ref = xmlsig.template.add_reference(
        firma, xmlsig.constants.TransformSha256, uri=""
    )
    xmlsig.template.add_transform(ref, xmlsig.constants.TransformEnveloped)

    # Referencia a las propiedades firmadas (XAdES)
    xmlsig.template.add_reference(
        firma, xmlsig.constants.TransformSha256,
        uri="#SignedProperties", uri_type="http://uri.etsi.org/01903#SignedProperties",
    )
    # Referencia a la KeyInfo
    xmlsig.template.add_reference(
        firma, xmlsig.constants.TransformSha256, uri="#KeyInfo"
    )

    ki = xmlsig.template.ensure_key_info(firma, name="KeyInfo")
    data_x509 = xmlsig.template.add_x509_data(ki)
    xmlsig.template.x509_data_add_certificate(data_x509)
    xmlsig.template.add_key_value(ki)

    # Propiedades XAdES (objeto firmado con política de firma)
    qualifying = xades.template.create_qualifying_properties(
        firma, etsi="xades"
    )
    props = xades.template.create_signed_properties(
        qualifying, datetime=datetime.now(timezone.utc)
    )
    xades.template.add_claimed_role(props, "Emisor")

    # NOTA: la librería `xades` calcula el DigestValue de la política
    # descargando `politica_url` en tiempo de firma (_resolve_policy). No
    # expone un atributo para inyectar el hash manualmente, por lo que lo
    # crítico es que `politica_url` apunte EXACTAMENTE a la política vigente
    # de Hacienda. `politica_hash` se conserva para validación/diagnóstico.
    policy = xades.policy.GenericPolicyId(
        politica_url,
        "Política de Firma para Facturas Electrónicas de Costa Rica",
        xmlsig.constants.TransformSha256,
    )

    # Contexto de firma con el certificado
    ctx = xades.XAdESContext(policy)
    ctx.load_pkcs12(_pkcs12_obj(p12_path, pin))
    ctx.sign(firma)

    return etree.tostring(root, xml_declaration=True, encoding="UTF-8")


def _pkcs12_obj(p12_path: str, pin: str):
    """
    Devuelve el objeto PKCS12 de la librería `cryptography` que xmlsig/xades
    espera para cargar la clave y el certificado.
    """
    from cryptography.hazmat.primitives.serialization.pkcs12 import (
        load_pkcs12,
    )
    with open(p12_path, "rb") as f:
        return load_pkcs12(f.read(), pin.encode("utf-8"))
