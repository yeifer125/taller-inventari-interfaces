"""
Modelos de base de datos - Taller de Repuestos
"""

from app import db
from datetime import datetime


class Producto(db.Model):
    """Modelo para productos del inventario"""
    __tablename__ = 'productos'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo_barra = db.Column(db.String(50), unique=True, nullable=False, index=True)
    nombre = db.Column(db.String(255), nullable=False)
    descripcion = db.Column(db.Text)
    precio = db.Column(db.Float, nullable=False)
    cantidad = db.Column(db.Integer, default=0)
    pasillo = db.Column(db.String(50))
    estante = db.Column(db.String(50))
    imagen = db.Column(db.String(255))
    proveedor = db.Column(db.String(255))
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)


class Factura(db.Model):
    """Modelo para facturas/ventas"""
    __tablename__ = 'facturas'
    
    id = db.Column(db.Integer, primary_key=True)
    numero_factura = db.Column(db.String(50), unique=True, nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    cliente = db.Column(db.String(255))
    total = db.Column(db.Float, default=0)
    impuesto = db.Column(db.Float, default=0)
    metodo_pago = db.Column(db.String(50))
    estado = db.Column(db.String(50), default='completada')
    notas = db.Column(db.Text)


class DetalleFactura(db.Model):
    """Modelo para detalles de facturas"""
    __tablename__ = 'detalles_factura'
    
    id = db.Column(db.Integer, primary_key=True)
    factura_id = db.Column(db.Integer, db.ForeignKey('facturas.id'), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)
    precio_unitario = db.Column(db.Float, nullable=False)
    subtotal = db.Column(db.Float, nullable=False)
