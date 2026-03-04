"""
Aplicación Flask - API REST para Gestión de Inventario
Taller de Repuestos Automotrices
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from functools import wraps
import os
from dotenv import load_dotenv
import json

# Cargar variables de entorno
load_dotenv()

# Inicializar aplicación
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost/taller')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key-change-in-production')

# Inicializar extensiones
db = SQLAlchemy(app)
socketio = SocketIO(app, cors_allowed_origins="*")
CORS(app)

# ============ MODELOS DE BASE DE DATOS ============

class Producto(db.Model):
    """Modelo para productos del inventario"""
    __tablename__ = 'productos'
    
    id = db.Column(db.Integer, primary_key=True)
    codigo_barra = db.Column(db.String(50), unique=True, nullable=False, index=True)
    nombre = db.Column(db.String(255), nullable=False)
    descripcion = db.Column(db.Text)
    precio = db.Column(db.Float, nullable=False)
    cantidad = db.Column(db.Integer, default=0)
    pasillo = db.Column(db.String(50))  # Ubicación en pasillo (Ej: A1, B5)
    estante = db.Column(db.String(50))  # Número de estante
    imagen = db.Column(db.String(255))  # Path de imagen/QR
    proveedor = db.Column(db.String(255))
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_actualizacion = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    activo = db.Column(db.Boolean, default=True)
    
    facturas = db.relationship('DetalleFactura', backref='producto', lazy=True)
    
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
            'proveedor': self.proveedor,
            'activo': self.activo,
        }


class Factura(db.Model):
    """Modelo para facturas/ventas"""
    __tablename__ = 'facturas'
    
    id = db.Column(db.Integer, primary_key=True)
    numero_factura = db.Column(db.String(50), unique=True, nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    cliente = db.Column(db.String(255))
    total = db.Column(db.Float, default=0)
    impuesto = db.Column(db.Float, default=0)
    metodo_pago = db.Column(db.String(50))  # efectivo, tarjeta, transferencia
    estado = db.Column(db.String(50), default='completada')  # completada, cancelada
    notas = db.Column(db.Text)
    
    detalles = db.relationship('DetalleFactura', backref='factura', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'numero_factura': self.numero_factura,
            'fecha': self.fecha.isoformat() if self.fecha else None,
            'cliente': self.cliente,
            'total': self.total,
            'impuesto': self.impuesto,
            'metodo_pago': self.metodo_pago,
            'estado': self.estado,
            'detalles': [d.to_dict() for d in self.detalles]
        }


class DetalleFactura(db.Model):
    """Modelo para detalles de facturas"""
    __tablename__ = 'detalles_factura'
    
    id = db.Column(db.Integer, primary_key=True)
    factura_id = db.Column(db.Integer, db.ForeignKey('facturas.id'), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)
    precio_unitario = db.Column(db.Float, nullable=False)
    subtotal = db.Column(db.Float, nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'producto_id': self.producto_id,
            'producto_nombre': self.producto.nombre if self.producto else '',
            'cantidad': self.cantidad,
            'precio_unitario': self.precio_unitario,
            'subtotal': self.subtotal
        }


# ============ RUTAS API - PRODUCTOS ============

@app.route('/api/productos', methods=['GET'])
def obtener_productos():
    """Obtener lista de todos los productos"""
    try:
        productos = Producto.query.filter_by(activo=True).all()
        return jsonify({
            'exito': True,
            'datos': [p.to_dict() for p in productos]
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/productos/buscar', methods=['POST'])
def buscar_productos():
    """Buscar productos por código, nombre o pasillo"""
    try:
        datos = request.json
        termino = datos.get('termino', '').lower()
        
        query = Producto.query.filter_by(activo=True)
        
        if termino:
            query = query.filter(
                db.or_(
                    Producto.codigo_barra.ilike(f'%{termino}%'),
                    Producto.nombre.ilike(f'%{termino}%'),
                    Producto.pasillo.ilike(f'%{termino}%')
                )
            )
        
        productos = query.all()
        return jsonify({
            'exito': True,
            'total': len(productos),
            'datos': [p.to_dict() for p in productos]
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/productos/<int:id>', methods=['GET'])
def obtener_producto(id):
    """Obtener producto por ID"""
    try:
        producto = Producto.query.get_or_404(id)
        return jsonify({'exito': True, 'datos': producto.to_dict()}), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 404


@app.route('/api/productos', methods=['POST'])
def crear_producto():
    """Crear nuevo producto"""
    try:
        datos = request.json
        
        # Validar que no exista producto con mismo código de barra
        if Producto.query.filter_by(codigo_barra=datos['codigo_barra']).first():
            return jsonify({'exito': False, 'error': 'Código de barra ya existe'}), 400
        
        producto = Producto(
            codigo_barra=datos['codigo_barra'],
            nombre=datos['nombre'],
            descripcion=datos.get('descripcion'),
            precio=datos['precio'],
            cantidad=datos.get('cantidad', 0),
            pasillo=datos.get('pasillo'),
            estante=datos.get('estante'),
            proveedor=datos.get('proveedor')
        )
        
        db.session.add(producto)
        db.session.commit()
        
        # Notificar a clientes conectados
        socketio.emit('producto_creado', producto.to_dict())
        
        return jsonify({
            'exito': True,
            'mensaje': 'Producto creado',
            'datos': producto.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/productos/<int:id>', methods=['PUT'])
def actualizar_producto(id):
    """Actualizar producto"""
    try:
        producto = Producto.query.get_or_404(id)
        datos = request.json
        
        # Validar código de barra único
        if 'codigo_barra' in datos:
            existente = Producto.query.filter_by(codigo_barra=datos['codigo_barra']).first()
            if existente and existente.id != id:
                return jsonify({'exito': False, 'error': 'Código de barra ya existe'}), 400
        
        for campo, valor in datos.items():
            if hasattr(producto, campo):
                setattr(producto, campo, valor)
        
        db.session.commit()
        
        # Notificar cambios
        socketio.emit('producto_actualizado', producto.to_dict())
        
        return jsonify({
            'exito': True,
            'mensaje': 'Producto actualizado',
            'datos': producto.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/productos/<int:id>', methods=['DELETE'])
def eliminar_producto(id):
    """Eliminar producto (marcar como inactivo)"""
    try:
        producto = Producto.query.get_or_404(id)
        producto.activo = False
        db.session.commit()
        
        # Notificar eliminación
        socketio.emit('producto_eliminado', {'id': id})
        
        return jsonify({'exito': True, 'mensaje': 'Producto eliminado'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


# ============ RUTAS API - FACTURAS ============

@app.route('/api/facturas', methods=['GET'])
def obtener_facturas():
    """Obtener lista de facturas"""
    try:
        facturas = Factura.query.order_by(Factura.fecha.desc()).all()
        return jsonify({
            'exito': True,
            'datos': [f.to_dict() for f in facturas]
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/facturas/nueva', methods=['POST'])
def crear_factura():
    """Crear nueva factura"""
    try:
        datos = request.json
        
        # Generar número de factura
        ultima = Factura.query.order_by(Factura.id.desc()).first()
        numero = f"FAC-{(ultima.id + 1) if ultima else 1:06d}"
        
        factura = Factura(
            numero_factura=numero,
            cliente=datos.get('cliente', 'Consumidor Final'),
            metodo_pago=datos.get('metodo_pago', 'efectivo'),
            notas=datos.get('notas')
        )
        
        total = 0
        impuesto = 0
        
        # Procesar detalles
        for detalle in datos.get('detalles', []):
            producto = Producto.query.get(detalle['producto_id'])
            if not producto:
                return jsonify({'exito': False, 'error': f"Producto {detalle['producto_id']} no encontrado"}), 400
            
            cantidad = detalle['cantidad']
            if producto.cantidad < cantidad:
                return jsonify({'exito': False, 'error': f"Stock insuficiente de {producto.nombre}"}), 400
            
            precio = detalle.get('precio_unitario', producto.precio)
            subtotal = cantidad * precio
            
            detalle_factura = DetalleFactura(
                producto_id=detalle['producto_id'],
                cantidad=cantidad,
                precio_unitario=precio,
                subtotal=subtotal
            )
            factura.detalles.append(detalle_factura)
            
            # Actualizar stock
            producto.cantidad -= cantidad
            total += subtotal
        
        # Calcular impuesto (16% IVA para México)
        impuesto = total * 0.16
        
        factura.total = total + impuesto
        factura.impuesto = impuesto
        
        db.session.add(factura)
        db.session.commit()
        
        # Notificar nueva factura
        socketio.emit('factura_creada', factura.to_dict())
        
        return jsonify({
            'exito': True,
            'mensaje': 'Factura creada',
            'datos': factura.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/facturas/<int:id>', methods=['GET'])
def obtener_factura(id):
    """Obtener detalle de factura"""
    try:
        factura = Factura.query.get_or_404(id)
        return jsonify({'exito': True, 'datos': factura.to_dict()}), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 404


# ============ SOCKETIO EVENTOS ============

@socketio.on('connect')
def handle_connect():
    """Cliente conectado"""
    print(f"Cliente conectado: {request.sid}")
    emit('conexion_exitosa', {'mensaje': 'Conectado al servidor'})


@socketio.on('disconnect')
def handle_disconnect():
    """Cliente desconectado"""
    print(f"Cliente desconectado: {request.sid}")


# ============ RUTAS API - REPORTES Y ANALYTICS ============

@app.route('/api/reportes/dashboard', methods=['GET'])
def obtener_dashboard():
    """Obtener KPIs del dashboard ejecutivo"""
    try:
        from analytics import DashboardExecutivo
        from flask import request
        
        dias = request.args.get('dias', 30, type=int)
        kpis = DashboardExecutivo.calcular_kpis(db, dias=dias)
        
        return jsonify({
            'exito': True,
            'datos': kpis
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/dashboard/pdf', methods=['GET'])
def descargar_dashboard_pdf():
    """Descargar PDF del dashboard"""
    try:
        from analytics import DashboardExecutivo
        from reportes import GeneradorReportesPDF
        from flask import send_file
        
        dias = request.args.get('dias', 30, type=int)
        kpis = DashboardExecutivo.calcular_kpis(db, dias=dias)
        
        filename = GeneradorReportesPDF.reporte_dashboard(kpis)
        
        return send_file(filename, as_attachment=True, 
                        download_name=f"dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/dashboard/excel', methods=['GET'])
def descargar_dashboard_excel():
    """Descargar Excel del dashboard"""
    try:
        from analytics import DashboardExecutivo
        from reportes import GeneradorReportesExcel
        from flask import send_file
        
        dias = request.args.get('dias', 30, type=int)
        kpis = DashboardExecutivo.calcular_kpis(db, dias=dias)
        
        filename = GeneradorReportesExcel.crear_workbook_dashboard(kpis)
        
        if filename:
            return send_file(filename, as_attachment=True,
                            download_name=f"dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx")
        else:
            return jsonify({'exito': False, 'error': 'Excel no disponible'}), 500
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/ventas/periodo', methods=['GET'])
def reporte_ventas_periodo():
    """Reporte de ventas en un período"""
    try:
        from analytics import ReportesVentas
        from datetime import datetime, timedelta
        
        # Parámetros
        dias = request.args.get('dias', 30, type=int)
        fecha_fin = datetime.utcnow()
        fecha_inicio = fecha_fin - timedelta(days=dias)
        
        reporte = ReportesVentas.ventas_por_periodo(db, fecha_inicio, fecha_fin)
        
        return jsonify({
            'exito': True,
            'datos': reporte
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/ventas/metodos-pago', methods=['GET'])
def reporte_ventas_metodos():
    """Análisis de ventas por método de pago"""
    try:
        from analytics import ReportesVentas
        from datetime import datetime, timedelta
        
        dias = request.args.get('dias', 30, type=int)
        fecha_fin = datetime.utcnow()
        fecha_inicio = fecha_fin - timedelta(days=dias)
        
        reporte = ReportesVentas.ventas_por_metodo_pago(db, fecha_inicio, fecha_fin)
        
        return jsonify({
            'exito': True,
            'datos': reporte
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/inventario/abc', methods=['GET'])
def reporte_inventario_abc():
    """Análisis ABC de inventario"""
    try:
        from analytics import AnalisisInventario
        
        analisis = AnalisisInventario.analisis_abc(db)
        
        return jsonify({
            'exito': True,
            'datos': analisis
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/inventario/abc/pdf', methods=['GET'])
def descargar_abc_pdf():
    """Descargar PDF del análisis ABC"""
    try:
        from analytics import AnalisisInventario
        from reportes import GeneradorReportesPDF
        from flask import send_file
        
        analisis = AnalisisInventario.analisis_abc(db)
        filename = GeneradorReportesPDF.reporte_inventario_abc(analisis)
        
        return send_file(filename, as_attachment=True,
                        download_name=f"analisis_abc_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/inventario/rotacion', methods=['GET'])
def reporte_rotacion_inventario():
    """Análisis de rotación de inventario"""
    try:
        from analytics import AnalisisInventario
        
        dias = request.args.get('dias', 90, type=int)
        analisis = AnalisisInventario.rotacion_inventario(db, dias=dias)
        
        return jsonify({
            'exito': True,
            'datos': analisis
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/inventario/bajo-stock', methods=['GET'])
def reporte_bajo_stock():
    """Productos con stock bajo"""
    try:
        from analytics import AnalisisInventario
        
        limite = request.args.get('limite', 5, type=int)
        reporte = AnalisisInventario.productos_bajo_stock(db, limite=limite)
        
        return jsonify({
            'exito': True,
            'datos': reporte
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/productos-vendidos', methods=['GET'])
def productos_mas_vendidos():
    """Productos más vendidos en un período"""
    try:
        from analytics import ProductosMasVendidos
        from datetime import datetime, timedelta
        
        dias = request.args.get('dias', 30, type=int)
        limite = request.args.get('limite', 20, type=int)
        
        fecha_fin = datetime.utcnow()
        fecha_inicio = fecha_fin - timedelta(days=dias)
        
        ranking = ProductosMasVendidos.ranking_productos(db, fecha_inicio, fecha_fin, limite=limite)
        
        return jsonify({
            'exito': True,
            'datos': ranking
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/productos-vendidos/pdf', methods=['GET'])
def descargar_productos_vendidos_pdf():
    """Descargar PDF de productos más vendidos"""
    try:
        from analytics import ProductosMasVendidos
        from reportes import GeneradorReportesPDF
        from flask import send_file
        from datetime import datetime, timedelta
        
        dias = request.args.get('dias', 30, type=int)
        limite = request.args.get('limite', 20, type=int)
        
        fecha_fin = datetime.utcnow()
        fecha_inicio = fecha_fin - timedelta(days=dias)
        
        reporte = ProductosMasVendidos.ranking_productos(db, fecha_inicio, fecha_fin, limite=limite)
        filename = GeneradorReportesPDF.reporte_productos_vendidos(reporte)
        
        return send_file(filename, as_attachment=True,
                        download_name=f"productos_vendidos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/productos-vendidos/excel', methods=['GET'])
def descargar_productos_vendidos_excel():
    """Descargar Excel de productos más vendidos"""
    try:
        from analytics import ProductosMasVendidos
        from reportes import GeneradorReportesExcel
        from flask import send_file
        from datetime import datetime, timedelta
        
        dias = request.args.get('dias', 30, type=int)
        limite = request.args.get('limite', 20, type=int)
        
        fecha_fin = datetime.utcnow()
        fecha_inicio = fecha_fin - timedelta(days=dias)
        
        reporte = ProductosMasVendidos.ranking_productos(db, fecha_inicio, fecha_fin, limite=limite)
        filename = GeneradorReportesExcel.crear_workbook_productos_vendidos(reporte)
        
        if filename:
            return send_file(filename, as_attachment=True,
                            download_name=f"productos_vendidos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx")
        else:
            return jsonify({'exito': False, 'error': 'Excel no disponible'}), 500
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/prediccion-demanda/<int:producto_id>', methods=['GET'])
def prediccion_demanda(producto_id):
    """Predicción de demanda para un producto"""
    try:
        from analytics import PrediccionDemanda
        
        periodos = request.args.get('periodos', 30, type=int)
        dias_proyeccion = request.args.get('dias_proyeccion', 7, type=int)
        
        prediccion = PrediccionDemanda.promedio_movil(db, producto_id, periodos=periodos, 
                                                       dias_proyeccion=dias_proyeccion)
        
        return jsonify({
            'exito': True,
            'datos': prediccion
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/reportes/exportar/csv/<tipo>', methods=['GET'])
def exportar_csv(tipo):
    """Exportar datos a CSV"""
    try:
        from reportes import ExportadorCSV
        from flask import send_file
        
        if tipo == 'productos':
            productos = Producto.query.filter_by(activo=True).all()
            filename = ExportadorCSV.exportar_productos(productos)
        elif tipo == 'facturas':
            facturas = Factura.query.all()
            filename = ExportadorCSV.exportar_facturas(facturas)
        else:
            return jsonify({'exito': False, 'error': 'Tipo de exportación no válido'}), 400
        
        return send_file(filename, as_attachment=True, 
                        download_name=f"{tipo}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


# ============ RUTAS DE UTILIDAD ============

@app.route('/api/estadisticas', methods=['GET'])
def obtener_estadisticas():
    """Obtener estadísticas del taller"""
    try:
        total_productos = Producto.query.filter_by(activo=True).count()
        productos_bajo_stock = Producto.query.filter(
            Producto.activo == True,
            Producto.cantidad < 5
        ).count()
        total_facturas = Factura.query.count()
        
        # Ventas del mes
        from sqlalchemy import func
        from datetime import datetime, timedelta
        hace_treinta = datetime.utcnow() - timedelta(days=30)
        ventas_mes = db.session.query(func.sum(Factura.total)).filter(
            Factura.fecha >= hace_treinta
        ).scalar() or 0
        
        return jsonify({
            'exito': True,
            'datos': {
                'total_productos': total_productos,
                'productos_bajo_stock': productos_bajo_stock,
                'total_facturas': total_facturas,
                'ventas_mes': float(ventas_mes)
            }
        }), 200
    except Exception as e:
        return jsonify({'exito': False, 'error': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check"""
    return jsonify({'exito': True, 'estado': 'servidor activo'}), 200



# ============ ERROR HANDLERS ============

@app.errorhandler(404)
def no_encontrado(error):
    return jsonify({'exito': False, 'error': 'Recurso no encontrado'}), 404


@app.errorhandler(500)
def error_interno(error):
    return jsonify({'exito': False, 'error': 'Error interno del servidor'}), 500


# ============ INICIALIZACIÓN ============

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("✅ Base de datos inicializada")
    
    port = int(os.getenv('SERVER_PORT', 5000))
    host = os.getenv('SERVER_HOST', '0.0.0.0')
    
    print(f"🚀 Servidor iniciando en {host}:{port}")
    socketio.run(app, host=host, port=port, debug=True)
