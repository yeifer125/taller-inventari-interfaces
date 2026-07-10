"""
Generador del XML del comprobante electrónico - Factura Electrónica v4.4
Namespace oficial DGT v4.4.

Construye el XML conforme al esquema FacturaElectronica_V4.4.xsd.
Maneja redondeo a 5 decimales y cálculo de impuestos (IVA).
"""

from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
from lxml import etree

from . import catalogos

# Namespace de la Factura Electrónica v4.4
NS_FE = "https://cdn.comprobanteselectronicos.go.cr/xml-schemas/v4.4/facturaElectronica"
# Tiquete electrónico v4.4
NS_TE = "https://cdn.comprobanteselectronicos.go.cr/xml-schemas/v4.4/tiqueteElectronico"

XSI = "http://www.w3.org/2001/XMLSchema-instance"


def _d(valor) -> Decimal:
    """Convierte a Decimal de forma segura."""
    return Decimal(str(valor or 0))


def _num(valor, decimales: int = 5) -> str:
    """Formatea un número con la cantidad de decimales requerida (string)."""
    q = Decimal(10) ** -decimales
    return str(_d(valor).quantize(q, rounding=ROUND_HALF_UP))


def _fecha_iso(fecha: datetime) -> str:
    """Fecha en formato ISO 8601 con offset de Costa Rica (-06:00)."""
    return fecha.strftime("%Y-%m-%dT%H:%M:%S-06:00")


def construir_factura(datos: dict, tipo: str = "FE") -> bytes:
    """
    Construye el XML de la Factura Electrónica (o Tiquete).

    datos esperado:
    {
      "clave": "506...50digitos",
      "consecutivo": "00100001010000000001",
      "fecha": datetime,
      "condicion_venta": "01",
      "medio_pago": "01",
      "emisor": { tipo_id, num_id, nombre, nombre_comercial, correo,
                  telefono, cod_pais_tel, provincia, canton, distrito,
                  otras_senas, actividad },
      "receptor": { tipo_id, num_id, nombre, correo, telefono,
                    cod_pais_tel, provincia, canton, distrito, otras_senas }
                  (opcional; en Tiquete puede omitirse),
      "lineas": [
        { "numero": 1, "codigo": "REF001", "cantidad": 2,
          "unidad": "Unid", "detalle": "Filtro de aire",
          "precio_unitario": 5000, "codigo_tarifa": "08" }
      ]
    }

    Retorna el XML serializado en bytes (UTF-8).
    """
    ns = NS_TE if tipo == "TE" else NS_FE
    raiz_tag = "TiqueteElectronico" if tipo == "TE" else "FacturaElectronica"

    nsmap = {None: ns, "xsi": XSI}
    root = etree.Element(f"{{{ns}}}{raiz_tag}", nsmap=nsmap)

    fecha = datos.get("fecha") or datetime.now()

    def sub(parent, tag, texto=None):
        el = etree.SubElement(parent, f"{{{ns}}}{tag}")
        if texto is not None:
            el.text = str(texto)
        return el

    # ===== Encabezado =====
    sub(root, "Clave", datos["clave"])
    sub(root, "ProveedorSistemas", datos.get("proveedor_sistemas", "TallerGil"))
    sub(root, "CodigoActividadEmisor", datos["emisor"]["actividad"])
    sub(root, "NumeroConsecutivo", datos["consecutivo"])
    sub(root, "FechaEmision", _fecha_iso(fecha))

    # ===== Emisor =====
    emisor = datos["emisor"]
    em = sub(root, "Emisor")
    sub(em, "Nombre", emisor["nombre"])
    ident = sub(em, "Identificacion")
    sub(ident, "Tipo", emisor["tipo_id"])
    sub(ident, "Numero", emisor["num_id"])
    if emisor.get("nombre_comercial"):
        sub(em, "NombreComercial", emisor["nombre_comercial"])
    ubic = sub(em, "Ubicacion")
    sub(ubic, "Provincia", emisor["provincia"])
    sub(ubic, "Canton", emisor["canton"])
    sub(ubic, "Distrito", emisor["distrito"])
    sub(ubic, "OtrasSenas", emisor.get("otras_senas", "Sin detalle"))
    if emisor.get("telefono"):
        tel = sub(em, "Telefono")
        sub(tel, "CodigoPais", emisor.get("cod_pais_tel", "506"))
        sub(tel, "NumTelefono", emisor["telefono"])
    sub(em, "CorreoElectronico", emisor.get("correo", "sincorreo@example.com"))

    # ===== Receptor (opcional para tiquete) =====
    receptor = datos.get("receptor")
    if receptor and receptor.get("num_id"):
        rec = sub(root, "Receptor")
        sub(rec, "Nombre", receptor.get("nombre", "Cliente"))
        rid, = (sub(rec, "Identificacion"),)
        sub(rid, "Tipo", receptor.get("tipo_id", "01"))
        sub(rid, "Numero", "".join(c for c in str(receptor["num_id"]) if c.isdigit()))
        if receptor.get("provincia"):
            rubic = sub(rec, "Ubicacion")
            sub(rubic, "Provincia", receptor["provincia"])
            sub(rubic, "Canton", receptor.get("canton", "01"))
            sub(rubic, "Distrito", receptor.get("distrito", "01"))
            sub(rubic, "OtrasSenas", receptor.get("otras_senas", "Sin detalle"))
        if receptor.get("telefono"):
            rtel = sub(rec, "Telefono")
            sub(rtel, "CodigoPais", receptor.get("cod_pais_tel", "506"))
            sub(rtel, "NumTelefono", receptor["telefono"])
        if receptor.get("correo"):
            sub(rec, "CorreoElectronico", receptor["correo"])

    # ===== Condición venta y medio de pago =====
    sub(root, "CondicionVenta", datos.get("condicion_venta", "01"))

    # ===== Detalle de líneas =====
    detalle_servicio = sub(root, "DetalleServicio")

    total_serv_gravado = Decimal(0)
    total_serv_exento = Decimal(0)
    total_merc_gravado = Decimal(0)
    total_merc_exento = Decimal(0)
    total_impuesto = Decimal(0)
    total_venta = Decimal(0)
    total_descuentos = Decimal(0)

    # Unidades de medida que representan SERVICIOS según el catálogo de
    # Hacienda CR (no mercancías): Sp=servicios profesionales, Spe=servicios
    # personales, Os=otros servicios, Alc=alquiler. Las unidades de tiempo
    # (h, min, d) también suelen facturarse como servicio.
    unidades_servicio = {"Sp", "Spe", "Os", "Alc", "h", "min", "d"}

    for linea in datos["lineas"]:
        cantidad = _d(linea["cantidad"])
        precio = _d(linea["precio_unitario"])
        monto_total = cantidad * precio
        descuento = _d(linea.get("descuento", 0))
        subtotal = monto_total - descuento

        unidad = linea.get("unidad", "Unid")
        es_servicio = bool(linea.get("es_servicio")) or unidad in unidades_servicio

        cod_tarifa = linea.get("codigo_tarifa", catalogos.TARIFA_IVA_GENERAL)
        _, factor_iva = catalogos.CODIGO_TARIFA_IVA.get(cod_tarifa, ("", 0.0))
        factor_iva = _d(factor_iva)
        monto_iva = (subtotal * factor_iva).quantize(Decimal("0.00001"), rounding=ROUND_HALF_UP)

        ld = sub(detalle_servicio, "LineaDetalle")
        sub(ld, "NumeroLinea", linea.get("numero", 1))
        if linea.get("codigo"):
            cc = sub(ld, "CodigoComercial")
            sub(cc, "Tipo", "04")  # 04 = código interno del vendedor
            sub(cc, "Codigo", linea["codigo"])
        sub(ld, "Cantidad", _num(cantidad, 3))
        sub(ld, "UnidadMedida", unidad)
        sub(ld, "Detalle", linea.get("detalle", "Producto"))
        sub(ld, "PrecioUnitario", _num(precio))
        sub(ld, "MontoTotal", _num(monto_total))
        if descuento > 0:
            dsc = sub(ld, "Descuento")
            sub(dsc, "MontoDescuento", _num(descuento))
            sub(dsc, "NaturalezaDescuento", "Descuento comercial")
        sub(ld, "SubTotal", _num(subtotal))
        sub(ld, "BaseImponible", _num(subtotal))

        if factor_iva > 0:
            imp = sub(ld, "Impuesto")
            sub(imp, "Codigo", "01")  # 01 = IVA
            sub(imp, "CodigoTarifaIVA", cod_tarifa)
            sub(imp, "Tarifa", _num(factor_iva * 100, 2))
            sub(imp, "Monto", _num(monto_iva))
            total_impuesto += monto_iva
            if es_servicio:
                total_serv_gravado += subtotal
            else:
                total_merc_gravado += subtotal
        else:
            if es_servicio:
                total_serv_exento += subtotal
            else:
                total_merc_exento += subtotal

        sub(ld, "ImpuestoNeto", _num(monto_iva))
        sub(ld, "MontoTotalLinea", _num(subtotal + monto_iva))

        total_venta += monto_total
        total_descuentos += descuento

    total_gravado = total_serv_gravado + total_merc_gravado
    total_exento = total_serv_exento + total_merc_exento

    # ===== Resumen de la factura =====
    resumen = sub(root, "ResumenFactura")
    cm = sub(resumen, "CodigoTipoMoneda")
    sub(cm, "CodigoMoneda", datos.get("moneda", "CRC"))
    sub(cm, "TipoCambio", _num(datos.get("tipo_cambio", 1), 5))

    sub(resumen, "TotalServGravados", _num(total_serv_gravado))
    sub(resumen, "TotalServExentos", _num(total_serv_exento))
    sub(resumen, "TotalMercanciasGravadas", _num(total_merc_gravado))
    sub(resumen, "TotalMercanciasExentas", _num(total_merc_exento))
    sub(resumen, "TotalGravado", _num(total_gravado))
    sub(resumen, "TotalExento", _num(total_exento))
    sub(resumen, "TotalVenta", _num(total_venta))
    sub(resumen, "TotalDescuentos", _num(total_descuentos))
    sub(resumen, "TotalVentaNeta", _num(total_venta - total_descuentos))
    sub(resumen, "TotalImpuesto", _num(total_impuesto))

    # MedioPago (v4.4 va en el resumen)
    mp = sub(resumen, "MedioPago")
    sub(mp, "TipoMedioPago", datos.get("medio_pago", "01"))
    sub(mp, "TotalMedioPago", _num(total_venta - total_descuentos + total_impuesto))

    sub(resumen, "TotalComprobante",
        _num(total_venta - total_descuentos + total_impuesto))

    # ===== Normativa (nodo obligatorio del XSD v4.4) =====
    normativa = sub(root, "Normativa")
    sub(normativa, "NumeroResolucion",
        datos.get("resolucion_numero", "DGT-R-48-2016"))
    sub(normativa, "FechaResolucion",
        datos.get("resolucion_fecha", "2016-10-07T08:00:00-06:00"))

    return etree.tostring(root, xml_declaration=True, encoding="UTF-8")
