"""
Sistema de Pagos y Facturas
"""

from enum import Enum
from datetime import datetime
from dataclasses import dataclass
from typing import List, Optional


class MetodoPago(Enum):
    """Métodos de pago disponibles"""
    EFECTIVO = "efectivo"
    TARJETA_CREDITO = "tarjeta_credito"
    TARJETA_DEBITO = "tarjeta_debito"
    TRANSFERENCIA = "transferencia"
    CHEQUE = "cheque"
    OTRO = "otro"


@dataclass
class DetalleVenta:
    """Detalle de un producto en venta"""
    producto_id: int
    nombre_producto: str
    cantidad: int
    precio_unitario: float
    
    @property
    def subtotal(self) -> float:
        return self.cantidad * self.precio_unitario
    
    def to_dict(self):
        return {
            'producto_id': self.producto_id,
            'nombre_producto': self.nombre_producto,
            'cantidad': self.cantidad,
            'precio_unitario': self.precio_unitario,
            'subtotal': self.subtotal
        }


class CarritoCompras:
    """Carrito de compras para crear facturas"""
    
    def __init__(self):
        self.detalles: List[DetalleVenta] = []
        self.cliente = "Consumidor Final"
        self.metodo_pago = MetodoPago.EFECTIVO
        self.notas = ""
    
    def agregar_producto(self, producto_id: int, nombre: str, 
                        cantidad: int, precio: float):
        """Agregar producto al carrito"""
        # Verificar si el producto ya está en el carrito
        for detalle in self.detalles:
            if detalle.producto_id == producto_id:
                detalle.cantidad += cantidad
                return
        
        # Si no existe, agregarlo
        self.detalles.append(DetalleVenta(
            producto_id=producto_id,
            nombre_producto=nombre,
            cantidad=cantidad,
            precio_unitario=precio
        ))
    
    def eliminar_producto(self, producto_id: int):
        """Eliminar producto del carrito"""
        self.detalles = [
            d for d in self.detalles if d.producto_id != producto_id
        ]
    
    def actualizar_cantidad(self, producto_id: int, nueva_cantidad: int):
        """Actualizar cantidad de un producto"""
        for detalle in self.detalles:
            if detalle.producto_id == producto_id:
                detalle.cantidad = max(1, nueva_cantidad)
                return
    
    def limpiar(self):
        """Limpiar el carrito"""
        self.detalles = []
        self.cliente = "Consumidor Final"
        self.metodo_pago = MetodoPago.EFECTIVO
    
    @property
    def subtotal(self) -> float:
        """Obtener subtotal"""
        return sum(d.subtotal for d in self.detalles)
    
    @property
    def impuesto(self) -> float:
        """Obtener impuesto (IVA 16%)"""
        return self.subtotal * 0.16
    
    @property
    def total(self) -> float:
        """Obtener total a pagar"""
        return self.subtotal + self.impuesto
    
    @property
    def cantidad_items(self) -> int:
        """Obtener cantidad total de items"""
        return sum(d.cantidad for d in self.detalles)
    
    def obtener_resumen(self) -> dict:
        """Obtener resumen del carrito"""
        return {
            'cliente': self.cliente,
            'metodo_pago': self.metodo_pago.value,
            'detalles': [d.to_dict() for d in self.detalles],
            'subtotal': self.subtotal,
            'impuesto': self.impuesto,
            'total': self.total,
            'cantidad_items': self.cantidad_items,
            'notas': self.notas
        }
    
    def __str__(self):
        resumen = f"""
        ╔═══════════════════════════════════════╗
        ║          RESUMEN DEL CARRITO          ║
        ╚═══════════════════════════════════════╝
        
        Cliente: {self.cliente}
        Método de pago: {self.metodo_pago.value}
        
        ─────────────────────────────────────────
        {len(self.detalles)} producto(s):
        ─────────────────────────────────────────
        """
        
        for d in self.detalles:
            resumen += f"\n{d.nombre_producto:<30} x{d.cantidad:>3} = ${d.subtotal:>8.2f}"
        
        resumen += f"""
        
        ─────────────────────────────────────────
        Subtotal:                    ${self.subtotal:>8.2f}
        IVA (16%):                   ${self.impuesto:>8.2f}
        ═════════════════════════════════════════
        TOTAL:                       ${self.total:>8.2f}
        ═════════════════════════════════════════
        """
        
        return resumen


class ProcesadorPagos:
    """Procesador de pagos"""
    
    @staticmethod
    def procesar_pago(carrito: CarritoCompras, 
                      monto_recibido: float = None) -> dict:
        """
        Procesar pago
        
        Args:
            carrito: CarritoCompras con los detalles
            monto_recibido: Monto recibido (para efectivo)
        
        Returns:
            dict con resultado del pago
        """
        total = carrito.total
        
        # Validar monto recibido
        if monto_recibido is not None and monto_recibido < total:
            return {
                'exitoso': False,
                'mensaje': f'Monto insuficiente. Falta: ${total - monto_recibido:.2f}',
                'error': True
            }
        
        # Validar que haya productos
        if not carrito.detalles:
            return {
                'exitoso': False,
                'mensaje': 'El carrito está vacío',
                'error': True
            }
        
        # Procesar según método de pago
        if carrito.metodo_pago == MetodoPago.EFECTIVO:
            cambio = 0
            if monto_recibido is not None:
                cambio = monto_recibido - total
            
            return {
                'exitoso': True,
                'metodo': 'EFECTIVO',
                'total': total,
                'monto_recibido': monto_recibido,
                'cambio': cambio,
                'mensaje': f'Pago recibido. Cambio: ${cambio:.2f}'
            }
        
        elif carrito.metodo_pago == MetodoPago.TARJETA_CREDITO:
            # Simular procesamiento de tarjeta
            return {
                'exitoso': True,
                'metodo': 'TARJETA CRÉDITO',
                'total': total,
                'transaccion_id': f'TRX{datetime.now().timestamp():.0f}',
                'mensaje': 'Pago procesado exitosamente'
            }
        
        elif carrito.metodo_pago == MetodoPago.TRANSFERENCIA:
            return {
                'exitoso': True,
                'metodo': 'TRANSFERENCIA',
                'total': total,
                'estado': 'PENDIENTE',
                'mensaje': 'Pago registrado como pendiente de confirmación'
            }
        
        else:
            return {
                'exitoso': True,
                'metodo': carrito.metodo_pago.value.upper(),
                'total': total,
                'mensaje': 'Pago registrado'
            }
    
    @staticmethod
    def calcular_cambio(total: float, monto_recibido: float) -> dict:
        """Calcular cambio desglosado"""
        cambio = monto_recibido - total
        
        if cambio < 0:
            return {'error': 'Monto insuficiente', 'cambio': 0}
        
        # Desglosar cambio en billetes/monedas
        denominaciones = [500, 200, 100, 50, 20, 10, 5, 1, 0.5, 0.25, 0.10, 0.05]
        resultado = {}
        
        for denom in denominaciones:
            if cambio >= denom:
                cantidad = int(cambio / denom)
                cambio -= cantidad * denom
                cambio = round(cambio, 2)  # Evitar errores de float
                
                if cantidad > 0:
                    if denom >= 1:
                        resultado[f'${int(denom)}'] = cantidad
                    else:
                        resultado[f'${denom:.2f}'] = cantidad
        
        return resultado
