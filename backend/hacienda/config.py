"""
Configuración de Facturación Electrónica Hacienda CR.
Lee credenciales y rutas desde variables de entorno (.env).
"""

import os


class HaciendaConfig:
    """Configuración del emisor de comprobantes electrónicos."""

    # Ambientes oficiales de Hacienda
    AMBIENTES = {
        "stag": {
            "auth": "https://idp.comprobanteselectronicos.go.cr/auth/realms/rut-stag/protocol/openid-connect/token",
            "api": "https://api-sandbox.comprobanteselectronicos.go.cr/recepcion/v1",
            "client_id": "api-stag",
        },
        "prod": {
            "auth": "https://idp.comprobanteselectronicos.go.cr/auth/realms/rut/protocol/openid-connect/token",
            "api": "https://api.comprobanteselectronicos.go.cr/recepcion/v1",
            "client_id": "api-prod",
        },
    }

    def __init__(self):
        # Ambiente: 'stag' (pruebas) o 'prod' (producción)
        self.ambiente = os.getenv("HACIENDA_AMBIENTE", "stag").lower()
        if self.ambiente not in self.AMBIENTES:
            self.ambiente = "stag"

        amb = self.AMBIENTES[self.ambiente]
        self.url_auth = amb["auth"]
        self.url_api = amb["api"]
        self.client_id = amb["client_id"]

        # Credenciales del API de Hacienda (usuario/clave del ATV)
        self.usuario_mh = os.getenv("HACIENDA_USUARIO", "")
        self.clave_mh = os.getenv("HACIENDA_CLAVE", "")

        # Certificado de firma digital (.p12) y su PIN
        self.cert_path = os.getenv("HACIENDA_CERT_PATH", "")
        self.cert_pin = os.getenv("HACIENDA_CERT_PIN", "")

        # ===== Datos del EMISOR (el taller) =====
        # Tipo de identificación: 01=Física, 02=Jurídica, 03=DIMEX, 04=NITE
        self.emisor_tipo_id = os.getenv("EMISOR_TIPO_ID", "02")
        self.emisor_num_id = os.getenv("EMISOR_NUM_ID", "")  # cédula sin guiones
        self.emisor_nombre = os.getenv("EMISOR_NOMBRE", "Taller Hermanos Ugalde")
        self.emisor_nombre_comercial = os.getenv("EMISOR_NOMBRE_COMERCIAL", "")
        self.emisor_correo = os.getenv("EMISOR_CORREO", "")
        self.emisor_telefono = os.getenv("EMISOR_TELEFONO", "")
        self.emisor_cod_pais_tel = os.getenv("EMISOR_COD_PAIS_TEL", "506")

        # Ubicación del emisor (códigos de la división territorial administrativa)
        self.emisor_provincia = os.getenv("EMISOR_PROVINCIA", "1")
        self.emisor_canton = os.getenv("EMISOR_CANTON", "01")
        self.emisor_distrito = os.getenv("EMISOR_DISTRITO", "01")
        self.emisor_otras_senas = os.getenv("EMISOR_OTRAS_SENAS", "San José, Costa Rica")

        # Actividad económica del emisor (código CAEC registrado en Hacienda)
        self.emisor_actividad = os.getenv("EMISOR_ACTIVIDAD", "")

        # Código de país para la clave (Costa Rica = 506)
        self.codigo_pais = "506"

        # ===== Normativa / Resolución vigente (nodo obligatorio del XSD) =====
        # IMPORTANTE: confirmar con el dato oficial vigente de Hacienda y
        # fijarlo en el .env. Los valores por defecto son de la resolución
        # histórica y DEBEN actualizarse para producción.
        self.resolucion_numero = os.getenv(
            "HACIENDA_RESOLUCION_NUMERO", "DGT-R-48-2016"
        )
        self.resolucion_fecha = os.getenv(
            "HACIENDA_RESOLUCION_FECHA", "2016-10-07T08:00:00-06:00"
        )

        # ===== Política de firma XAdES (SignaturePolicyIdentifier) =====
        # La URL y el hash DEBEN corresponder a la misma versión de la política
        # publicada por Hacienda. Configurables por env para no tocar código
        # cuando Hacienda publique una nueva resolución.
        self.politica_url = os.getenv(
            "HACIENDA_POLITICA_URL",
            "https://www.hacienda.go.cr/ATV/ComprobanteElectronico/docs/"
            "esquemas/2016/v4.3/Resolucion_Comprobantes_Electronicos_"
            "DGT-R-48-2016.pdf",
        )
        # Hash SHA256 (base64) de la política referenciada en politica_url.
        self.politica_hash = os.getenv(
            "HACIENDA_POLITICA_HASH", "V8lVVNGDCPen6VELRD1Ja8HARFk="
        )

    def esta_configurado(self):
        """True si hay credenciales mínimas y bien formadas para emitir."""
        return (
            all([
                self.usuario_mh,
                self.clave_mh,
                self.cert_path,
                self.cert_pin,
                self.emisor_num_id,
                self.emisor_actividad,
            ])
            and not self.errores_formato()
        )

    def errores_formato(self):
        """
        Lista de errores de FORMATO en los datos del emisor (no de ausencia).
        El código de actividad económica (CAEC) de Hacienda es de 6 dígitos
        y la cédula del emisor debe ser numérica.
        """
        errores = []
        act = (self.emisor_actividad or "").strip()
        if act and (not act.isdigit() or len(act) != 6):
            errores.append(
                "EMISOR_ACTIVIDAD debe ser un código numérico de 6 dígitos"
            )
        num = (self.emisor_num_id or "").strip()
        if num and not num.isdigit():
            errores.append("EMISOR_NUM_ID debe contener solo dígitos (sin guiones)")
        return errores

    def faltantes(self):
        """Lista de variables de entorno faltantes o mal formadas para emitir."""
        checks = {
            "HACIENDA_USUARIO": self.usuario_mh,
            "HACIENDA_CLAVE": self.clave_mh,
            "HACIENDA_CERT_PATH": self.cert_path,
            "HACIENDA_CERT_PIN": self.cert_pin,
            "EMISOR_NUM_ID": self.emisor_num_id,
            "EMISOR_ACTIVIDAD": self.emisor_actividad,
        }
        faltan = [k for k, v in checks.items() if not v]
        return faltan + self.errores_formato()
