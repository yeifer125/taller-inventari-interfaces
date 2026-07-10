"""
Orquestador de emisión de comprobantes electrónicos - Hacienda CR.

EmisorHacienda une todo el flujo:
  1. Generar clave + consecutivo
  2. Construir XML (v4.4)
  3. Firmar XML (XAdES-EPES)
  4. Enviar a Hacienda
  5. Consultar estado

Convierte un objeto Factura de la app (modelo SQLAlchemy) al formato que
necesita el generador de XML.
"""

from datetime import datetime
from typing import Optional

from .config import HaciendaConfig
from . import catalogos, clave, xml_factura, cliente_api


class EmisorHacienda:
    """Fachada para emitir comprobantes electrónicos."""

    def __init__(self, config: Optional[HaciendaConfig] = None):
        self.config = config or HaciendaConfig()
        self.cliente = cliente_api.ClienteHacienda(self.config)

    # ------------------------------------------------------------------
    def _datos_emisor(self) -> dict:
        c = self.config
        return {
            "tipo_id": c.emisor_tipo_id,
            "num_id": c.emisor_num_id,
            "nombre": c.emisor_nombre,
            "nombre_comercial": c.emisor_nombre_comercial,
            "correo": c.emisor_correo,
            "telefono": c.emisor_telefono,
            "cod_pais_tel": c.emisor_cod_pais_tel,
            "provincia": c.emisor_provincia,
            "canton": c.emisor_canton,
            "distrito": c.emisor_distrito,
            "otras_senas": c.emisor_otras_senas,
            "actividad": c.emisor_actividad,
        }

    def _datos_receptor(self, receptor: dict) -> dict:
        """Normaliza los datos del receptor desde el request de la app."""
        if not receptor or not receptor.get("numero_identificacion"):
            return {}
        return {
            "tipo_id": receptor.get("tipo_identificacion", "01"),
            "num_id": receptor.get("numero_identificacion"),
            "nombre": receptor.get("nombre", "Cliente"),
            "correo": receptor.get("correo"),
            "telefono": receptor.get("telefono"),
            "cod_pais_tel": receptor.get("cod_pais_tel", "506"),
            "provincia": receptor.get("provincia"),
            "canton": receptor.get("canton"),
            "distrito": receptor.get("distrito"),
            "otras_senas": receptor.get("otras_senas"),
        }

    def _construir_lineas(self, detalles: list) -> list:
        """
        Convierte los detalles de la factura (cada uno con producto, cantidad,
        precio_unitario, codigo, detalle) a líneas para el XML.
        El precio_unitario que entra YA incluye o NO el IVA según la app;
        aquí asumimos precio SIN IVA (base imponible) y se le suma el 13%.
        """
        lineas = []
        for i, d in enumerate(detalles, start=1):
            lineas.append({
                "numero": i,
                "codigo": d.get("codigo"),
                "cantidad": d.get("cantidad", 1),
                "unidad": d.get("unidad", "Unid"),
                "detalle": d.get("detalle", "Repuesto"),
                "precio_unitario": d.get("precio_unitario", 0),
                "codigo_tarifa": d.get("codigo_tarifa", catalogos.TARIFA_IVA_GENERAL),
                "es_servicio": d.get("es_servicio", False),
            })
        return lineas

    # ------------------------------------------------------------------
    def emitir(self, numero_consecutivo: Optional[int], detalles: list,
               receptor: Optional[dict] = None, metodo_pago: str = "efectivo",
               condicion_venta: str = "01", tipo: str = "FE",
               sucursal: str = "001", terminal: str = "00001",
               fecha: Optional[datetime] = None,
               clave_existente: Optional[str] = None,
               consecutivo_existente: Optional[str] = None) -> dict:
        """
        Emite un comprobante completo.

        fecha: fecha real de la venta (para que la clave coincida con la
               fecha de la factura, no con el momento del hilo async).
        clave_existente / consecutivo_existente: si se proveen (reenvío de un
               comprobante ya generado), se REUTILIZAN en vez de generar una
               clave nueva. Evita duplicar comprobantes en Hacienda.

        Retorna dict con:
          clave, consecutivo, xml_firmado (bytes), envio (resp Hacienda)
        """
        if not self.config.esta_configurado():
            raise RuntimeError(
                "Hacienda no está configurado. Faltan variables: "
                + ", ".join(self.config.faltantes())
            )

        if fecha is None:
            fecha = datetime.now()
        tipo_cod = catalogos.TIPO_COMPROBANTE.get(tipo, "01")

        if clave_existente and consecutivo_existente:
            # Reenvío: reutilizar la clave/consecutivo ya emitidos.
            clave_final = clave_existente
            consecutivo = consecutivo_existente
        else:
            if numero_consecutivo is None:
                raise ValueError(
                    "Se requiere numero_consecutivo para emitir un comprobante nuevo"
                )
            consecutivo = clave.generar_consecutivo(
                tipo_cod, numero_consecutivo, sucursal, terminal
            )
            info_clave = clave.generar_clave(
                self.config.emisor_num_id, consecutivo,
                codigo_pais=self.config.codigo_pais, fecha=fecha,
            )
            clave_final = info_clave["clave"]

        datos = {
            "clave": clave_final,
            "consecutivo": consecutivo,
            "fecha": fecha,
            "condicion_venta": condicion_venta,
            "medio_pago": catalogos.metodo_pago_a_codigo(metodo_pago),
            "emisor": self._datos_emisor(),
            "receptor": self._datos_receptor(receptor or {}),
            "lineas": self._construir_lineas(detalles),
            "resolucion_numero": self.config.resolucion_numero,
            "resolucion_fecha": self.config.resolucion_fecha,
        }

        # 1. Generar XML
        xml_bytes = xml_factura.construir_factura(datos, tipo=tipo)

        # 2. Firmar (import perezoso para no exigir libs de firma si no se emite)
        from . import firma
        xml_firmado = firma.firmar_xml(
            xml_bytes, self.config.cert_path, self.config.cert_pin,
            politica_url=self.config.politica_url,
            politica_hash=self.config.politica_hash,
        )

        # 3. Enviar
        envio = self.cliente.enviar(clave_final, xml_firmado, datos)

        return {
            "clave": clave_final,
            "consecutivo": consecutivo,
            "xml_firmado": xml_firmado.decode("utf-8"),
            "envio": envio,
        }

    def consultar_estado(self, clave_comprobante: str) -> dict:
        """Consulta el estado de un comprobante ya enviado."""
        return self.cliente.consultar_estado(clave_comprobante)
