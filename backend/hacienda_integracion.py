"""
Integración de Facturación Electrónica Hacienda CR con el modelo Factura.

Encapsula:
- Construcción de los detalles para Hacienda a partir de una Factura existente.
- Envío en segundo plano (hilo) para no bloquear la respuesta de la venta.
- Actualización del estado de la factura en la BD.

Si Hacienda no está configurado (faltan credenciales/certificado), marca la
factura como 'no_enviado' y no interrumpe el flujo normal de venta.
"""

import threading
import traceback
from datetime import datetime, timezone, timedelta

from hacienda import EmisorHacienda, HaciendaConfig

# Zona horaria de Costa Rica (UTC-6, sin horario de verano).
TZ_CR = timezone(timedelta(hours=-6))


def _ahora_cr() -> datetime:
    """Fecha/hora actual en zona horaria de Costa Rica."""
    return datetime.now(TZ_CR)


def hacienda_disponible() -> bool:
    """True si hay configuración suficiente para emitir a Hacienda."""
    try:
        return HaciendaConfig().esta_configurado()
    except Exception:
        return False


def _detalles_para_hacienda(factura):
    """
    Convierte los DetalleFactura de una factura al formato del emisor e
    incluye la mano de obra (costo_mecanica) como una línea de SERVICIO.

    El precio_unitario guardado es la BASE imponible (sin IVA), coherente
    con app.py que calcula impuesto = subtotal * 0.13 aparte.
    """
    detalles = []
    for d in factura.detalles_factura:
        producto = d.producto
        detalles.append({
            "codigo": producto.codigo_barra if producto else None,
            "cantidad": d.cantidad,
            "unidad": "Unid",
            "detalle": producto.nombre if producto else "Repuesto",
            "precio_unitario": d.precio_unitario,
            "es_servicio": False,
        })

    # Mano de obra del taller -> línea de servicio gravada con IVA.
    costo_mecanica = factura.costo_mecanica or 0
    if costo_mecanica and costo_mecanica > 0:
        detalles.append({
            "codigo": None,
            "cantidad": 1,
            "unidad": "Sp",  # Sp = Servicios profesionales (catálogo Hacienda)
            "detalle": "Mano de obra / servicio de taller",
            "precio_unitario": costo_mecanica,
            "es_servicio": True,
        })

    return detalles


def _receptor_para_hacienda(factura):
    """Arma el dict de receptor desde los campos de la factura."""
    if not factura.receptor_num_id:
        return {}
    return {
        "tipo_identificacion": factura.receptor_tipo_id or "01",
        "numero_identificacion": factura.receptor_num_id,
        "nombre": factura.cliente or "Cliente",
        "correo": factura.receptor_correo,
    }


def emitir_factura_async(app, socketio, factura_id):
    """
    Lanza la emisión a Hacienda en un hilo de fondo.
    Necesita la app Flask para crear un contexto en el hilo.
    """
    hilo = threading.Thread(
        target=_emitir_worker,
        args=(app, socketio, factura_id),
        daemon=True,
    )
    hilo.start()


def _emitir_worker(app, socketio, factura_id):
    """Worker que corre en el hilo: emite y actualiza la factura."""
    with app.app_context():
        from db import db
        from models import Factura, Configuracion

        factura = db.session.get(Factura, factura_id)
        if not factura:
            return

        try:
            emisor = EmisorHacienda()
            detalles = _detalles_para_hacienda(factura)
            receptor = _receptor_para_hacienda(factura)
            tipo = "FE" if receptor else "TE"  # Sin receptor -> Tiquete

            # Fecha real de la factura (no el momento en que corre el hilo),
            # para que la clave y la fecha del comprobante sean coherentes.
            fecha_emision = factura.fecha or _ahora_cr()

            # Reenvío: si ya hay clave/consecutivo emitidos, reutilizarlos en
            # lugar de generar un comprobante nuevo (evita duplicados).
            clave_existente = factura.clave_hacienda
            consecutivo_existente = factura.consecutivo_hacienda

            if clave_existente and consecutivo_existente:
                numero_consecutivo = None
            else:
                # Serie secuencial INDEPENDIENTE por tipo de comprobante.
                numero_consecutivo = Configuracion.siguiente_consecutivo(tipo)
                db.session.commit()

            resultado = emisor.emitir(
                numero_consecutivo=numero_consecutivo,
                detalles=detalles,
                receptor=receptor,
                metodo_pago=factura.metodo_pago or "efectivo",
                condicion_venta="01",
                tipo=tipo,
                fecha=fecha_emision,
                clave_existente=clave_existente,
                consecutivo_existente=consecutivo_existente,
            )

            factura.clave_hacienda = resultado["clave"]
            factura.consecutivo_hacienda = resultado["consecutivo"]
            factura.xml_firmado = resultado["xml_firmado"]
            factura.fecha_envio_hacienda = _ahora_cr()

            envio = resultado["envio"]
            if envio.get("status_code") in (200, 201, 202):
                factura.estado_hacienda = "enviado"
                factura.mensaje_hacienda = "Comprobante enviado, pendiente de aceptación"
            else:
                factura.estado_hacienda = "error"
                factura.mensaje_hacienda = envio.get("error") or envio.get("texto", "Error desconocido")

            db.session.commit()
            socketio.emit("hacienda_actualizada", factura.to_dict())

        except Exception as e:
            db.session.rollback()
            factura = db.session.get(Factura, factura_id)
            if factura:
                factura.estado_hacienda = "error"
                factura.mensaje_hacienda = f"{type(e).__name__}: {e}"
                db.session.commit()
            traceback.print_exc()
