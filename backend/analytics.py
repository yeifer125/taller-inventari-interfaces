"""
Módulo de Análisis y Estadísticas - Analytics Engine
Contiene toda la lógica de análisis de datos, predicciones y KPIs
"""

from datetime import datetime, timedelta
from sqlalchemy import func, and_
from collections import defaultdict
import statistics
import math


class DashboardExecutivo:
    """Dashboard ejecutivo con KPIs principales"""
    
    @staticmethod
    def calcular_kpis(db, dias=30):
        """
        Calcula los KPIs principales del negocio para un período
        
        Args:
            db: Instancia de SQLAlchemy
            dias: Período en días a analizar (default 30)
        
        Returns:
            dict: Diccionario con todos los KPIs
        """
        from app import Factura, DetalleFactura, Producto
        
        fecha_inicio = datetime.utcnow() - timedelta(days=dias)
        
        # Facturas en el período (con límite para performance)
        facturas = Factura.query.filter(Factura.fecha >= fecha_inicio).limit(1000).all()
        facturas_todos = Factura.query.limit(1000).all()
        
        # Cálculos básicos
        total_ventas = sum(f.total for f in facturas) if facturas else 0
        num_transacciones = len(facturas)
        
        # Ticket promedio
        ticket_promedio = total_ventas / num_transacciones if num_transacciones > 0 else 0
        
        # Ingresos por día
        ingresos_diarios = defaultdict(float)
        for f in facturas:
            fecha_key = f.fecha.strftime('%Y-%m-%d')
            ingresos_diarios[fecha_key] += f.total
        
        promedio_diario = sum(ingresos_diarios.values()) / len(ingresos_diarios) if ingresos_diarios else 0
        
        # Métodos de pago
        metodos_pago = defaultdict(float)
        for f in facturas:
            metodo = f.metodo_pago or 'Sin especificar'
            metodos_pago[metodo] += f.total
        
        # Productos más vendidos (con límite)
        detalles = DetalleFactura.query.filter(
            DetalleFactura.factura_id.in_([f.id for f in facturas])
        ).limit(5000).all()
        
        ventas_por_producto = defaultdict(lambda: {'cantidad': 0, 'ingreso': 0})
        for detalle in detalles:
            if detalle.producto:
                ventas_por_producto[detalle.producto.nombre]['cantidad'] += detalle.cantidad
                ventas_por_producto[detalle.producto.nombre]['ingreso'] += detalle.subtotal
        
        # Inventario actual (con límite)
        productos = Producto.query.filter_by(activo=True).limit(500).all()
        valor_inventario = sum(p.cantidad * p.precio for p in productos)
        productos_bajo_stock = sum(1 for p in productos if p.cantidad < 5)
        
        # Comparativa con período anterior
        fecha_inicio_anterior = fecha_inicio - timedelta(days=dias)
        facturas_anterior = Factura.query.filter(
            and_(Factura.fecha >= fecha_inicio_anterior, Factura.fecha < fecha_inicio)
        ).all()
        total_ventas_anterior = sum(f.total for f in facturas_anterior) if facturas_anterior else 0
        variacion_porcentaje = ((total_ventas - total_ventas_anterior) / total_ventas_anterior * 100) if total_ventas_anterior > 0 else 0
        
        return {
            'período_días': dias,
            'fecha_inicio': fecha_inicio.isoformat(),
            'fecha_fin': datetime.utcnow().isoformat(),
            'total_ventas': round(total_ventas, 2),
            'num_transacciones': num_transacciones,
            'ticket_promedio': round(ticket_promedio, 2),
            'promedio_diario': round(promedio_diario, 2),
            'métodos_pago': {k: round(v, 2) for k, v in metodos_pago.items()},
            'productos_mas_vendidos': sorted(
                [{'nombre': k, **v} for k, v in ventas_por_producto.items()],
                key=lambda x: x['ingreso'],
                reverse=True
            )[:10],
            'valor_inventario': round(valor_inventario, 2),
            'productos_bajo_stock': productos_bajo_stock,
            'variacion_respecto_anterior': round(variacion_porcentaje, 2),
            'tendencia': 'POSITIVA' if variacion_porcentaje > 0 else ('NEGATIVA' if variacion_porcentaje < 0 else 'ESTABL')
        }


class ReportesVentas:
    """Reportes detallados de ventas"""
    
    @staticmethod
    def ventas_por_periodo(db, fecha_inicio, fecha_fin):
        """
        Reporte de ventas en un período específico
        """
        from app import Factura, DetalleFactura
        
        facturas = Factura.query.filter(
            and_(Factura.fecha >= fecha_inicio, Factura.fecha <= fecha_fin)
        ).all()
        
        detalles = DetalleFactura.query.filter(
            DetalleFactura.factura_id.in_([f.id for f in facturas])
        ).all()
        
        # Agrupar por día
        ventas_por_dia = defaultdict(lambda: {'total': 0, 'transacciones': 0, 'items': 0})
        
        for factura in facturas:
            fecha_key = factura.fecha.strftime('%Y-%m-%d')
            ventas_por_dia[fecha_key]['total'] += factura.total
            ventas_por_dia[fecha_key]['transacciones'] += 1
        
        for detalle in detalles:
            fecha_key = detalle.factura.fecha.strftime('%Y-%m-%d')
            ventas_por_dia[fecha_key]['items'] += detalle.cantidad
        
        # Estructurar datos
        reporte = {
            'periodo': {
                'inicio': fecha_inicio.isoformat(),
                'fin': fecha_fin.isoformat()
            },
            'resumen': {
                'total_ventas': round(sum(f.total for f in facturas), 2),
                'num_transacciones': len(facturas),
                'num_items_vendidos': sum(d.cantidad for d in detalles),
                'ticket_promedio': round(sum(f.total for f in facturas) / len(facturas), 2) if facturas else 0,
            },
            'ventas_diarias': sorted(
                [{'fecha': fecha, **datos} for fecha, datos in ventas_por_dia.items()],
                key=lambda x: x['fecha']
            ),
            'facturas': [
                {
                    'numero_factura': f.numero_factura,
                    'fecha': f.fecha.isoformat(),
                    'cliente': f.cliente,
                    'total': round(f.total, 2),
                    'metodo_pago': f.metodo_pago,
                    'items': len([d for d in detalles if d.factura_id == f.id])
                }
                for f in facturas
            ]
        }
        
        return reporte
    
    @staticmethod
    def ventas_por_metodo_pago(db, fecha_inicio, fecha_fin):
        """Análisis de ventas por método de pago"""
        from app import Factura
        
        facturas = Factura.query.filter(
            and_(Factura.fecha >= fecha_inicio, Factura.fecha <= fecha_fin)
        ).all()
        
        metodos = defaultdict(lambda: {'total': 0, 'transacciones': 0})
        
        for f in facturas:
            metodo = f.metodo_pago or 'Sin especificar'
            metodos[metodo]['total'] += f.total
            metodos[metodo]['transacciones'] += 1
        
        return {
            'periodo': {'inicio': fecha_inicio.isoformat(), 'fin': fecha_fin.isoformat()},
            'metodos_pago': [
                {
                    'metodo': metodo,
                    'total': round(datos['total'], 2),
                    'transacciones': datos['transacciones'],
                    'porcentaje': round(datos['total'] / sum(f.total for f in facturas) * 100, 2) if facturas else 0
                }
                for metodo, datos in sorted(metodos.items(), key=lambda x: x[1]['total'], reverse=True)
            ]
        }


class AnalisisInventario:
    """Análisis de inventario y gestión de stock"""
    
    @staticmethod
    def analisis_abc(db):
        """
        Análisis ABC de inventario (Pareto)
        A: Alto valor (80% del valor con ~20% de productos)
        B: Valor medio (15% del valor con ~30% de productos)
        C: Bajo valor (5% del valor con ~50% de productos)
        """
        from app import Producto
        
        productos = Producto.query.filter_by(activo=True).limit(500).all()
        
        # Calcular valor de cada producto
        productos_valor = []
        for p in productos:
            valor_total = p.cantidad * p.precio
            productos_valor.append({
                'id': p.id,
                'nombre': p.nombre,
                'codigo': p.codigo_barra,
                'cantidad': p.cantidad,
                'precio': p.precio,
                'valor_total': valor_total
            })
        
        # Ordenar por valor descendente
        productos_valor.sort(key=lambda x: x['valor_total'], reverse=True)
        
        valor_total_inventario = sum(p['valor_total'] for p in productos_valor)
        
        if valor_total_inventario == 0:
            return {'A': [], 'B': [], 'C': []}
        
        categorias = {'A': [], 'B': [], 'C': []}
        acumulado = 0
        
        for producto in productos_valor:
            acumulado += producto['valor_total']
            porcentaje_acumulado = (acumulado / valor_total_inventario) * 100
            
            if porcentaje_acumulado <= 80:
                producto['categoria'] = 'A'
                categorias['A'].append(producto)
            elif porcentaje_acumulado <= 95:
                producto['categoria'] = 'B'
                categorias['B'].append(producto)
            else:
                producto['categoria'] = 'C'
                categorias['C'].append(producto)
        
        return {
            'A': sorted(categorias['A'], key=lambda x: x['valor_total'], reverse=True),
            'B': sorted(categorias['B'], key=lambda x: x['valor_total'], reverse=True),
            'C': sorted(categorias['C'], key=lambda x: x['valor_total'], reverse=True),
            'resumen': {
                'valor_total': round(valor_total_inventario, 2),
                'num_productos_a': len(categorias['A']),
                'num_productos_b': len(categorias['B']),
                'num_productos_c': len(categorias['C']),
                'valor_a': round(sum(p['valor_total'] for p in categorias['A']), 2),
                'valor_b': round(sum(p['valor_total'] for p in categorias['B']), 2),
                'valor_c': round(sum(p['valor_total'] for p in categorias['C']), 2),
            }
        }
    
    @staticmethod
    def rotacion_inventario(db, dias=90):
        """
        Calcula la rotación de inventario (cuántas veces se vende el stock en el período)
        Rotación = (Cantidad vendida / Cantidad promedio en inventario) * 100
        """
        from app import DetalleFactura, Factura, Producto
        
        fecha_inicio = datetime.utcnow() - timedelta(days=dias)
        
        # Ventas en el período (con límite)
        detalles = DetalleFactura.query.filter(
            DetalleFactura.factura_id.in_(
                db.session.query(Factura.id).filter(Factura.fecha >= fecha_inicio).limit(1000)
            )
        ).limit(5000).all()
        
        # Agrupar ventas por producto
        ventas_producto = defaultdict(lambda: {'cantidad': 0, 'ingresos': 0})
        
        for detalle in detalles:
            if detalle.producto:
                ventas_producto[detalle.producto_id]['cantidad'] += detalle.cantidad
                ventas_producto[detalle.producto_id]['ingresos'] += detalle.subtotal
        
        # Productos actuales (con límite)
        productos = Producto.query.filter_by(activo=True).limit(500).all()
        
        rotacion_datos = []
        for p in productos:
            cantidad_vendida = ventas_producto[p.id]['cantidad']
            
            if p.cantidad > 0 and cantidad_vendida > 0:
                rotacion = cantidad_vendida / p.cantidad if p.cantidad > 0 else 0
                dias_rotacion = dias / rotacion if rotacion > 0 else float('inf')
            elif cantidad_vendida > 0:
                rotacion = 999  # Rotación muy alta (stock fue reducido a 0)
                dias_rotacion = 1
            else:
                rotacion = 0
                dias_rotacion = float('inf')
            
            rotacion_datos.append({
                'producto_id': p.id,
                'nombre': p.nombre,
                'codigo': p.codigo_barra,
                'stock_actual': p.cantidad,
                'cantidad_vendida': cantidad_vendida,
                'rotacion': round(rotacion, 2),
                'dias_rotacion': round(dias_rotacion, 2) if dias_rotacion != float('inf') else 'N/A',
                'velocidad': 'ALTA' if rotacion > 2 else ('MEDIA' if rotacion > 0.5 else 'BAJA'),
                'ingresos': round(ventas_producto[p.id]['ingresos'], 2)
            })
        
        return {
            'periodo_dias': dias,
            'productos': sorted(rotacion_datos, key=lambda x: x['rotacion'], reverse=True),
            'resumen': {
                'total_productos': len(productos),
                'productos_alta_rotacion': sum(1 for r in rotacion_datos if r['velocidad'] == 'ALTA'),
                'productos_rotacion_media': sum(1 for r in rotacion_datos if r['velocidad'] == 'MEDIA'),
                'productos_baja_rotacion': sum(1 for r in rotacion_datos if r['velocidad'] == 'BAJA'),
                'productos_sin_movimiento': sum(1 for r in rotacion_datos if r['cantidad_vendida'] == 0),
            }
        }
    
    @staticmethod
    def productos_bajo_stock(db, limite=5):
        """Productos con stock por debajo del límite"""
        from app import Producto
        
        productos = Producto.query.filter(
            and_(Producto.activo == True, Producto.cantidad < limite)
        ).order_by(Producto.cantidad).all()
        
        return {
            'limite_minimo': limite,
            'total_productos_bajo_stock': len(productos),
            'productos': [
                {
                    'id': p.id,
                    'nombre': p.nombre,
                    'codigo': p.codigo_barra,
                    'stock': p.cantidad,
                    'precio': round(p.precio, 2),
                    'valor_total': round(p.cantidad * p.precio, 2),
                    'proveedor': p.proveedor,
                    'urgencia': 'CRITICA' if p.cantidad == 0 else ('ALTA' if p.cantidad < 2 else 'MEDIA')
                }
                for p in productos
            ]
        }


class ProductosMasVendidos:
    """Análisis de productos más vendidos"""
    
    @staticmethod
    def ranking_productos(db, fecha_inicio, fecha_fin, limite=20):
        """
        Ranking de productos más vendidos en el período
        """
        from app import DetalleFactura, Factura
        
        detalles = DetalleFactura.query.filter(
            DetalleFactura.factura_id.in_(
                db.session.query(Factura.id).filter(
                    and_(Factura.fecha >= fecha_inicio, Factura.fecha <= fecha_fin)
                )
            )
        ).all()
        
        productos_vendidos = defaultdict(lambda: {
            'nombre': '',
            'codigo': '',
            'cantidad': 0,
            'ingresos': 0,
            'transacciones': 0,
            'precio_promedio': 0
        })
        
        for detalle in detalles:
            if detalle.producto:
                prod = productos_vendidos[detalle.producto_id]
                prod['nombre'] = detalle.producto.nombre
                prod['codigo'] = detalle.producto.codigo_barra
                prod['cantidad'] += detalle.cantidad
                prod['ingresos'] += detalle.subtotal
                prod['transacciones'] += 1
        
        # Calcular precio promedio
        for prod_id, datos in productos_vendidos.items():
            if datos['cantidad'] > 0:
                datos['precio_promedio'] = round(datos['ingresos'] / datos['cantidad'], 2)
        
        # Ordenar por ingresos
        ranking = sorted(
            [{'producto_id': pid, **datos} for pid, datos in productos_vendidos.items()],
            key=lambda x: x['ingresos'],
            reverse=True
        )[:limite]
        
        return {
            'periodo': {'inicio': fecha_inicio.isoformat(), 'fin': fecha_fin.isoformat()},
            'limite': limite,
            'total_productos': len(ranking),
            'productos': ranking,
            'resumen': {
                'total_items_vendidos': sum(d['cantidad'] for d in ranking),
                'ingresos_totales': round(sum(d['ingresos'] for d in ranking), 2),
                'producto_mas_vendido': ranking[0]['nombre'] if ranking else 'N/A',
                'producto_mayor_ingreso': max(ranking, key=lambda x: x['ingresos'])['nombre'] if ranking else 'N/A'
            }
        }


class PrediccionDemanda:
    """Predicción de demanda usando métodos estadísticos simples"""
    
    @staticmethod
    def promedio_movil(db, producto_id, periodos=30, dias_proyeccion=7):
        """
        Predicción usando promedio móvil simple
        """
        from app import DetalleFactura, Factura, Producto
        
        producto = Producto.query.get(producto_id)
        if not producto:
            return {'error': 'Producto no encontrado'}
        
        # Obtener datos históricos
        fecha_inicio = datetime.utcnow() - timedelta(days=periodos)
        
        detalles = DetalleFactura.query.filter(
            and_(
                DetalleFactura.producto_id == producto_id,
                DetalleFactura.factura_id.in_(
                    db.session.query(Factura.id).filter(Factura.fecha >= fecha_inicio)
                )
            )
        ).all()
        
        # Agrupar por día
        ventas_diarias = defaultdict(int)
        for detalle in detalles:
            fecha_key = detalle.factura.fecha.strftime('%Y-%m-%d')
            ventas_diarias[fecha_key] += detalle.cantidad
        
        if not ventas_diarias:
            return {
                'producto': producto.nombre,
                'ventral_diaria_promedio': 0,
                'prediccion': [0] * dias_proyeccion,
                'confianza': 'BAJA - Sin datos históricos'
            }
        
        # Ordenar por fecha
        fechas_ordenadas = sorted(ventas_diarias.keys())
        valores = [ventas_diarias[f] for f in fechas_ordenadas]
        
        # Calcular promedio móvil
        promedio = sum(valores) / len(valores) if valores else 0
        
        # Predicción simple: promedio móvil de los últimos 7 días
        ventana = min(7, len(valores))
        ultimos_valores = valores[-ventana:]
        promedio_reciente = sum(ultimos_valores) / len(ultimos_valores) if ultimos_valores else promedio
        
        # Predicción para los próximos días (simple repeating del promedio reciente)
        prediccion = [round(promedio_reciente, 2)] * dias_proyeccion
        
        # Calcular desviación estándar para confianza
        try:
            desv_est = statistics.stdev(valores) if len(valores) > 1 else 0
            coef_variacion = (desv_est / promedio * 100) if promedio > 0 else 0
            
            if coef_variacion < 25:
                confianza = 'ALTA'
            elif coef_variacion < 50:
                confianza = 'MEDIA'
            else:
                confianza = 'BAJA'
        except:
            desv_est = 0
            confianza = 'BAJA'
        
        return {
            'producto': producto.nombre,
            'codigo': producto.codigo_barra,
            'stock_actual': producto.cantidad,
            'periodo_analisis_dias': periodos,
            'datos_historicos': len(valores),
            'venta_diaria_promedio': round(promedio, 2),
            'venta_reciente_promedio': round(promedio_reciente, 2),
            'desviacion_estandar': round(desv_est, 2),
            'prediccion_proximos_dias': prediccion,
            'prediccion_total': round(sum(prediccion), 2),
            'confianza': confianza,
            'recomendacion': PrediccionDemanda._generar_recomendacion(
                producto.cantidad, sum(prediccion), confianza
            )
        }
    
    @staticmethod
    def _generar_recomendacion(stock_actual, demanda_proyectada, confianza):
        """Genera recomendación de compra"""
        if stock_actual < demanda_proyectada * 0.5:
            return 'COMPRA URGENTE - Stock crítico'
        elif stock_actual < demanda_proyectada:
            return 'REALIZAR COMPRA - Stock bajo'
        elif stock_actual > demanda_proyectada * 3:
            return 'STOCK EXCESIVO - Considerar descuentos'
        else:
            return 'Stock adecuado'


class ExportacionDatos:
    """Funciones de exportación de datos"""
    
    @staticmethod
    def preparar_datos_excel(reporte, tipo='dashboard'):
        """Prepara estructura de datos para exportación a Excel"""
        if tipo == 'dashboard':
            return {
                'nombre_hoja': 'Dashboard',
                'datos': [
                    ['DASHBOARD EJECUTIVO', reporte.get('fecha_fin', '')],
                    [],
                    ['MÉTRICA', 'VALOR'],
                    ['Total Ventas', f"${reporte.get('total_ventas', 0):.2f}"],
                    ['Número de Transacciones', reporte.get('num_transacciones', 0)],
                    ['Ticket Promedio', f"${reporte.get('ticket_promedio', 0):.2f}"],
                    ['Valor Inventario', f"${reporte.get('valor_inventario', 0):.2f}"],
                    ['Productos Bajo Stock', reporte.get('productos_bajo_stock', 0)],
                    ['Variación %', f"{reporte.get('variacion_respecto_anterior', 0):.2f}%"],
                ]
            }
        
        elif tipo == 'productos_mas_vendidos':
            datos = [['PRODUCTOS MÁS VENDIDOS']]
            datos.append([])
            datos.append(['Rank', 'Producto', 'Código', 'Cantidad', 'Ingresos', 'Transacciones'])
            
            for i, prod in enumerate(reporte.get('productos', []), 1):
                datos.append([
                    i,
                    prod['nombre'],
                    prod['codigo'],
                    prod['cantidad'],
                    f"${prod['ingresos']:.2f}",
                    prod['transacciones']
                ])
            
            return {'nombre_hoja': 'Productos Vendidos', 'datos': datos}
        
        return {'nombre_hoja': 'Reporte', 'datos': []}
