"""
Cliente del API de Recepción de Comprobantes - Hacienda CR.

Flujo:
1. Autenticación OAuth2 (password grant) contra el IDP de Hacienda -> token
2. Envío del comprobante firmado (POST /recepcion) en base64
3. Consulta del estado del comprobante (GET /recepcion/{clave})

El token tiene vigencia limitada; se cachea y se refresca al expirar.
"""

import base64
import time
from datetime import datetime

import requests


class ClienteHacienda:
    """Cliente HTTP para el API de recepción de Hacienda CR."""

    def __init__(self, config):
        self.config = config
        self._token = None
        self._token_expira = 0

    # ---------------------------------------------------------------
    # Autenticación
    # ---------------------------------------------------------------
    def autenticar(self, forzar: bool = False) -> str:
        """Obtiene (o refresca) el token de acceso. Retorna el access_token.

        forzar=True descarta el token cacheado y pide uno nuevo (usado cuando
        Hacienda responde 401 con un token que creíamos vigente).
        """
        ahora = time.time()
        if not forzar and self._token and ahora < self._token_expira - 30:
            return self._token

        payload = {
            "grant_type": "password",
            "client_id": self.config.client_id,
            "username": self.config.usuario_mh,
            "password": self.config.clave_mh,
        }
        resp = requests.post(
            self.config.url_auth,
            data=payload,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        self._token = data["access_token"]
        self._token_expira = ahora + int(data.get("expires_in", 300))
        return self._token

    # ---------------------------------------------------------------
    # Envío de comprobante
    # ---------------------------------------------------------------
    def enviar(self, clave: str, xml_firmado: bytes, datos: dict) -> dict:
        """
        Envía el comprobante firmado a Hacienda.

        datos: incluye fecha, emisor (tipo/num id) y receptor (tipo/num id).
        Retorna dict con 'status_code' y 'location' (URL para consultar estado).
        """
        token = self.autenticar()

        emisor = datos["emisor"]
        receptor = datos.get("receptor") or {}
        fecha = datos.get("fecha") or datetime.now()

        cuerpo = {
            "clave": clave,
            "fecha": fecha.strftime("%Y-%m-%dT%H:%M:%S-06:00"),
            "emisor": {
                "tipoIdentificacion": emisor["tipo_id"],
                "numeroIdentificacion": "".join(
                    c for c in str(emisor["num_id"]) if c.isdigit()
                ),
            },
            "comprobanteXml": base64.b64encode(xml_firmado).decode("utf-8"),
        }
        if receptor.get("num_id"):
            cuerpo["receptor"] = {
                "tipoIdentificacion": receptor.get("tipo_id", "01"),
                "numeroIdentificacion": "".join(
                    c for c in str(receptor["num_id"]) if c.isdigit()
                ),
            }

        resp = requests.post(
            f"{self.config.url_api}/recepcion",
            json=cuerpo,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
            },
            timeout=60,
        )

        # Token rechazado: refrescar y reintentar una sola vez.
        if resp.status_code == 401:
            token = self.autenticar(forzar=True)
            resp = requests.post(
                f"{self.config.url_api}/recepcion",
                json=cuerpo,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                },
                timeout=60,
            )

        resultado = {
            "status_code": resp.status_code,
            "location": resp.headers.get("location") or resp.headers.get("Location"),
            "texto": resp.text,
        }
        # 202 = Aceptado para procesamiento; 4xx = error de validación
        if resp.status_code not in (200, 201, 202):
            resultado["error"] = resp.text
        return resultado

    # ---------------------------------------------------------------
    # Consulta de estado
    # ---------------------------------------------------------------
    def consultar_estado(self, clave: str) -> dict:
        """
        Consulta el estado de un comprobante por su clave.

        Estados posibles: recibido, procesando, aceptado, rechazado, error.
        Retorna dict con 'ind_estado', 'respuesta_xml' (base64) si existe.
        """
        token = self.autenticar()
        resp = requests.get(
            f"{self.config.url_api}/recepcion/{clave}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=30,
        )
        if resp.status_code == 401:
            token = self.autenticar(forzar=True)
            resp = requests.get(
                f"{self.config.url_api}/recepcion/{clave}",
                headers={"Authorization": f"Bearer {token}"},
                timeout=30,
            )
        if resp.status_code == 200:
            data = resp.json()
            return {
                "status_code": 200,
                "ind_estado": data.get("ind-estado"),
                "respuesta_xml": data.get("respuesta-xml"),
                "raw": data,
            }
        return {"status_code": resp.status_code, "texto": resp.text}
