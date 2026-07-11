"""
Modelos de base de datos - Taller de Repuestos
"""

from db import db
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
    
    # ===== CAMPOS PARA BÚSQUEDA INTELIGENTE =====
    marca = db.Column(db.String(100), index=True)  # Marca del repuesto (Bosch, Brembo, Denso, etc.)
    modelo = db.Column(db.String(100), index=True)  # Modelo del repuesto (BA4800, P85094, etc.)
    categoria = db.Column(db.String(100), index=True)  # Categoría (Filtros, Frenos, Motor, etc.)
    año = db.Column(db.Integer, index=True)  # Año que aplica el repuesto
    
    # ===== CAMPOS HEREDADOS PARA COMPATIBILIDAD =====
    marca_vehiculo = db.Column(db.String(50), index=True)  # "Toyota", "Nissan", "Ford"
    modelo_vehiculo = db.Column(db.String(100), index=True)  # "Corolla", "D21", "Camión"
    año_inicio = db.Column(db.Integer)  # 1980, 1989 (año de inicio del modelo compatible)
    año_fin = db.Column(db.Integer)  # 2000, 2005 (año de fin del modelo compatible)
    codigo_oem = db.Column(db.String(100))  # Código original del fabricante (referencia cruzada)
    
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            'id': self.id,
            'codigo_barra': self.codigo_barra,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'precio': self.precio,
            'cantidad': self.cantidad,
            'pasillo': self.pasillo,
            'estante': self.estante,
            'imagen': self.imagen,
            'proveedor': self.proveedor,
            # Campos de búsqueda inteligente
            'marca': self.marca,
            'modelo': self.modelo,
            'categoria': self.categoria,
            'año': self.año,
            # Campos heredados
            'marca_vehiculo': self.marca_vehiculo,
            'modelo_vehiculo': self.modelo_vehiculo,
            'año_inicio': self.año_inicio,
            'año_fin': self.año_fin,
            'codigo_oem': self.codigo_oem,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_actualizacion': self.fecha_actualizacion.isoformat() if self.fecha_actualizacion else None,
            'activo': self.activo
        }


class Factura(db.Model):
    """Modelo para facturas/ventas y órdenes de taller"""
    __tablename__ = 'facturas'
    
    id = db.Column(db.Integer, primary_key=True)
    numero_factura = db.Column(db.String(50), unique=True, nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    cliente = db.Column(db.String(255))  # Campo legacy para compatibilidad
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=True)  # Nuevo campo para sistema de puntos
    total = db.Column(db.Float, default=0)
    impuesto = db.Column(db.Float, default=0)
    # Totales comerciales de la venta
    subtotal = db.Column(db.Float, default=0)
    descuento = db.Column(db.Float, default=0)
    efectivo_recibido = db.Column(db.Float, default=0)
    cambio = db.Column(db.Float, default=0)
    metodo_pago = db.Column(db.String(50), default='efectivo')
    estado = db.Column(db.String(50), default='completada')
    notas = db.Column(db.Text)
    tipo = db.Column(db.String(50), default='venta', nullable=True)  # 'venta' o 'trabajo'
    placa = db.Column(db.String(20), nullable=True)  # Placa del vehículo (para trabajos de taller)
    costo_mecanica = db.Column(db.Float, default=0, nullable=True)  # Costo de mano de obra
    empleado_id = db.Column(db.Integer, db.ForeignKey('empleados.id'), nullable=True)  # Empleado asignado al trabajo
    puntos_ganados = db.Column(db.Integer, default=0)  # Puntos generados por esta compra
    puntos_ganados_empleado = db.Column(db.Integer, default=0) # Puntos ganados por el empleado en este trabajo

    # ===== CAMPOS FACTURACIÓN ELECTRÓNICA HACIENDA CR (v4.4) =====
    clave_hacienda = db.Column(db.String(50), index=True)   # Clave numérica de 50 dígitos
    consecutivo_hacienda = db.Column(db.String(20))          # Consecutivo de 20 dígitos
    estado_hacienda = db.Column(db.String(20))               # no_enviado, enviado, aceptado, rechazado, error
    mensaje_hacienda = db.Column(db.Text)                    # Mensaje/detalle de respuesta de Hacienda
    xml_firmado = db.Column(db.Text)                         # XML firmado enviado
    fecha_envio_hacienda = db.Column(db.DateTime)            # Fecha de envío a Hacienda
    # Datos del receptor para Hacienda (cuando difiere del cliente de fidelidad)
    receptor_tipo_id = db.Column(db.String(2))               # 01=Física, 02=Jurídica, 03=DIMEX, 04=NITE
    receptor_num_id = db.Column(db.String(20))               # Cédula/identificación del receptor
    receptor_correo = db.Column(db.String(255))              # Correo para envío del comprobante

    def to_dict(self):
        return {
            'id': self.id,
            'numero_factura': self.numero_factura,
            'fecha': self.fecha.isoformat() if self.fecha else None,
            'cliente': self.cliente,  # Campo legacy
            'cliente_id': self.cliente_id,
            'cliente_registro': self.cliente_registro.to_dict() if self.cliente_registro else None,
            'total': self.total,
            'subtotal': self.subtotal,
            'descuento': self.descuento,
            'impuesto': self.impuesto,
            'efectivo_recibido': self.efectivo_recibido,
            'cambio': self.cambio,
            'metodo_pago': self.metodo_pago,
            'estado': self.estado,
            'notas': self.notas,
            'tipo': self.tipo,
            'placa': self.placa,
            'costo_mecanica': self.costo_mecanica,
            'empleado_id': self.empleado_id,
            'empleado': self.empleado_asignado.to_dict() if self.empleado_asignado else None,
            'puntos_ganados': self.puntos_ganados,
            'puntos_ganados_empleado': self.puntos_ganados_empleado,
            # Facturación electrónica Hacienda
            'clave_hacienda': self.clave_hacienda,
            'consecutivo_hacienda': self.consecutivo_hacienda,
            'estado_hacienda': self.estado_hacienda,
            'mensaje_hacienda': self.mensaje_hacienda,
            'fecha_envio_hacienda': self.fecha_envio_hacienda.isoformat() if self.fecha_envio_hacienda else None,
            'receptor_tipo_id': self.receptor_tipo_id,
            'receptor_num_id': self.receptor_num_id,
            'receptor_correo': self.receptor_correo,
            'detalles': [d.to_dict() for d in self.detalles_factura]
        }


class Empleado(db.Model):
    """Modelo para empleados del taller"""
    __tablename__ = 'empleados'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(255), nullable=False)
    apellido = db.Column(db.String(255), nullable=False)
    cedula = db.Column(db.String(20), unique=True, nullable=False, index=True)
    telefono = db.Column(db.String(20))
    email = db.Column(db.String(255))
    especialidad = db.Column(db.String(100))  # Ej: "Mecánico General", "Electricista", "Chapista"
    cargo = db.Column(db.String(100))  # Ej: "Mecánico Principal", "Ayudante", "Jefe de Taller"
    salario = db.Column(db.Float)
    puntos_acumulados = db.Column(db.Integer, default=0) # Puntos ganados por trabajos realizados
    fecha_contratacion = db.Column(db.DateTime, default=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)
    
    # Relación con facturas (trabajos realizados)
    trabajos_realizados = db.relationship('Factura', backref='empleado_asignado', lazy=True)
    
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'apellido': self.apellido,
            'cedula': self.cedula,
            'telefono': self.telefono,
            'email': self.email,
            'especialidad': self.especialidad,
            'cargo': self.cargo,
            'salario': self.salario,
            'puntos_acumulados': self.puntos_acumulados,
            'fecha_contratacion': self.fecha_contratacion.isoformat() if self.fecha_contratacion else None,
            'activo': self.activo,
            'nombre_completo': f"{self.nombre} {self.apellido}",
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_actualizacion': self.fecha_actualizacion.isoformat() if self.fecha_actualizacion else None
        }


class Cliente(db.Model):
    """Modelo para clientes del sistema de lealtad"""
    __tablename__ = 'clientes'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(255), nullable=False)
    cedula = db.Column(db.String(20), unique=True, nullable=False, index=True)
    telefono = db.Column(db.String(20))
    email = db.Column(db.String(255))
    direccion = db.Column(db.Text)
    puntos_acumulados = db.Column(db.Integer, default=0)  # Puntos disponibles
    puntos_canjeados = db.Column(db.Integer, default=0)  # Puntos históricos canjeados
    total_compras = db.Column(db.Float, default=0)  # Total histórico de compras
    fecha_ultima_compra = db.Column(db.DateTime)
    activo = db.Column(db.Boolean, default=True)
    
    # Relaciones
    facturas_cliente = db.relationship('Factura', backref='cliente_registro', lazy=True)
    canjes = db.relationship('CanjePuntos', backref='cliente_canje', lazy=True)
    
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'cedula': self.cedula,
            'telefono': self.telefono,
            'email': self.email,
            'direccion': self.direccion,
            'puntos_acumulados': self.puntos_acumulados,
            'puntos_canjeados': self.puntos_canjeados,
            'total_compras': self.total_compras,
            'fecha_ultima_compra': self.fecha_ultima_compra.isoformat() if self.fecha_ultima_compra else None,
            'activo': self.activo,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_actualizacion': self.fecha_actualizacion.isoformat() if self.fecha_actualizacion else None
        }


class Premio(db.Model):
    """Modelo para premios canjeables con puntos"""
    __tablename__ = 'premios'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(255), nullable=False)
    descripcion = db.Column(db.Text)
    puntos_requeridos = db.Column(db.Integer, nullable=False)  # Puntos necesarios para canjear
    valor_estimado = db.Column(db.Float)  # Valor en colones del premio
    categoria = db.Column(db.String(100))  # Ej: "Repuestos", "Servicios", "Accesorios"
    stock_disponible = db.Column(db.Integer, default=0)  # Cantidad disponible
    imagen = db.Column(db.String(255))  # URL de imagen
    activo = db.Column(db.Boolean, default=True)
    destacado = db.Column(db.Boolean, default=False)  # Premio destacado
    
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'puntos_requeridos': self.puntos_requeridos,
            'valor_estimado': self.valor_estimado,
            'categoria': self.categoria,
            'stock_disponible': self.stock_disponible,
            'imagen': self.imagen,
            'activo': self.activo,
            'destacado': self.destacado,
            'fecha_creacion': self.fecha_creacion.isoformat() if self.fecha_creacion else None,
            'fecha_actualizacion': self.fecha_actualizacion.isoformat() if self.fecha_actualizacion else None
        }


class CanjePuntos(db.Model):
    """Modelo para registrar canjes de puntos"""
    __tablename__ = 'canjes_puntos'
    
    id = db.Column(db.Integer, primary_key=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=False)
    premio_id = db.Column(db.Integer, db.ForeignKey('premios.id'), nullable=False)
    puntos_utilizados = db.Column(db.Integer, nullable=False)
    estado = db.Column(db.String(50), default='entregado')  # 'pendiente', 'entregado', 'cancelado'
    fecha_canje = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_entrega = db.Column(db.DateTime)
    notas = db.Column(db.Text)
    
    # Relaciones
    premio = db.relationship('Premio', backref='canjes_realizados', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'cliente_id': self.cliente_id,
            'premio_id': self.premio_id,
            'puntos_utilizados': self.puntos_utilizados,
            'estado': self.estado,
            'fecha_canje': self.fecha_canje.isoformat() if self.fecha_canje else None,
            'fecha_entrega': self.fecha_entrega.isoformat() if self.fecha_entrega else None,
            'notas': self.notas,
            'premio': self.premio.to_dict() if self.premio else None
        }


class DetalleFactura(db.Model):
    """Modelo para detalles de facturas"""
    __tablename__ = 'detalles_factura'
    
    id = db.Column(db.Integer, primary_key=True)
    factura_id = db.Column(db.Integer, db.ForeignKey('facturas.id'), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)
    precio_unitario = db.Column(db.Float, nullable=False)
    descuento = db.Column(db.Float, default=0)
    subtotal = db.Column(db.Float, nullable=False)
    # Relación para acceder al producto desde el detalle
    producto = db.relationship('Producto', backref='detalles_factura', lazy=True)
    # Relación para acceder a la factura desde el detalle
    factura = db.relationship('Factura', backref='detalles_factura', lazy=True)

    def to_dict(self):
        return {
            'id': self.id,
            'producto_id': self.producto_id,
            'cantidad': self.cantidad,
            'precio_unitario': self.precio_unitario,
            'descuento': self.descuento,
            'subtotal': self.subtotal,
            'producto': self.producto.to_dict() if self.producto else None
        }


class Configuracion(db.Model):
    """Configuración clave-valor del sistema (toggles, ajustes globales)."""
    __tablename__ = 'configuracion'

    id = db.Column(db.Integer, primary_key=True)
    clave = db.Column(db.String(100), unique=True, nullable=False, index=True)
    valor = db.Column(db.Text)

    @staticmethod
    def obtener(clave, default=None):
        cfg = db.session.query(Configuracion).filter_by(clave=clave).first()
        return cfg.valor if cfg else default

    @staticmethod
    def establecer(clave, valor):
        cfg = db.session.query(Configuracion).filter_by(clave=clave).first()
        if cfg:
            cfg.valor = str(valor)
        else:
            cfg = Configuracion(clave=clave, valor=str(valor))
            db.session.add(cfg)
        return cfg

    @staticmethod
    def obtener_bool(clave, default=False):
        valor = Configuracion.obtener(clave)
        if valor is None:
            return default
        return str(valor).lower() in ('1', 'true', 'si', 'sí', 'on', 'yes')

    @staticmethod
    def siguiente_consecutivo(tipo_comprobante):
        """
        Devuelve el siguiente número secuencial para un tipo de comprobante
        de Hacienda (FE, TE, NC, ...), llevando una serie INDEPENDIENTE por
        tipo. Bloquea la fila con FOR UPDATE para evitar saltos/duplicados
        bajo concurrencia. El commit lo hace el llamador.
        """
        clave = f"hacienda_consecutivo_{str(tipo_comprobante).upper()}"
        cfg = (db.session.query(Configuracion)
               .filter_by(clave=clave)
               .with_for_update()
               .first())
        if cfg is None:
            cfg = Configuracion(clave=clave, valor="0")
            db.session.add(cfg)
            db.session.flush()
        try:
            actual = int(cfg.valor or 0)
        except (TypeError, ValueError):
            actual = 0
        siguiente = actual + 1
        cfg.valor = str(siguiente)
        return siguiente

    def to_dict(self):
        return {'clave': self.clave, 'valor': self.valor}
