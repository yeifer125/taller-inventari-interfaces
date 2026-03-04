"""
Módulo de Reportes y Exportación
"""

from datetime import datetime, timedelta
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import csv
import json


class GeneradorReportes:
    """Generador de reportes en PDF y Excel"""
    
    @staticmethod
    def reporte_ventas(facturas, inicio, fin, titulo="Reporte de Ventas"):
        """Generar reporte de ventas en PDF"""
        filename = f"reportes/ventas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        # Título
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#1f77d4'),
            spaceAfter=30,
            alignment=1
        )
        
        story.append(Paragraph(titulo, title_style))
        story.append(Paragraph(f"Del {inicio} al {fin}", styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Tabla de datos
        data = [['Factura', 'Fecha', 'Cliente', 'Total', 'Método de Pago']]
        total_ventas = 0
        
        for factura in facturas:
            data.append([
                factura.numero_factura,
                factura.fecha.strftime('%d/%m/%Y'),
                factura.cliente,
                f"${factura.total:.2f}",
                factura.metodo_pago or 'N/A'
            ])
            total_ventas += factura.total
        
        # Agregar total
        data.append(['', '', 'TOTAL:', f"${total_ventas:.2f}", ''])
        
        table = Table(data, colWidths=[1.5*inch, 1.2*inch, 2*inch, 1.2*inch, 1.6*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        story.append(table)
        doc.build(story)
        
        return filename
    
    @staticmethod
    def reporte_inventario(productos, titulo="Reporte de Inventario"):
        """Generar reporte de inventario"""
        filename = f"reportes/inventario_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Título
        story.append(Paragraph(titulo, styles['Heading1']))
        story.append(Paragraph(f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}", 
                              styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Tabla
        data = [['Código', 'Nombre', 'Cantidad', 'Precio', 'Pasillo', 'Estante', 'Proveedor']]
        
        for producto in productos:
            color_fondo = colors.HexColor('#ffcccc') if producto.cantidad < 5 else colors.white
            
            data.append([
                producto.codigo_barra,
                producto.nombre[:20],
                str(producto.cantidad),
                f"${producto.precio:.2f}",
                producto.pasillo or '-',
                producto.estante or '-',
                producto.proveedor or '-'
            ])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')]),
        ]))
        
        story.append(table)
        doc.build(story)
        
        return filename
    
    @staticmethod
    def exportar_csv(datos, tipo="productos"):
        """Exportar datos a CSV"""
        filename = f"exports/{tipo}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            if tipo == "productos":
                fieldnames = ['ID', 'Código', 'Nombre', 'Precio', 'Cantidad', 
                             'Pasillo', 'Estante', 'Proveedor']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for p in datos:
                    writer.writerow({
                        'ID': p.id,
                        'Código': p.codigo_barra,
                        'Nombre': p.nombre,
                        'Precio': p.precio,
                        'Cantidad': p.cantidad,
                        'Pasillo': p.pasillo or '',
                        'Estante': p.estante or '',
                        'Proveedor': p.proveedor or ''
                    })
            
            elif tipo == "facturas":
                fieldnames = ['Factura', 'Fecha', 'Cliente', 'Total', 'IVA', 'Método']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for f in datos:
                    writer.writerow({
                        'Factura': f.numero_factura,
                        'Fecha': f.fecha,
                        'Cliente': f.cliente,
                        'Total': f.total,
                        'IVA': f.impuesto,
                        'Método': f.metodo_pago or ''
                    })
        
        return filename
    
    @staticmethod
    def exportar_json(datos, tipo="productos"):
        """Exportar datos a JSON"""
        filename = f"exports/{tipo}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(datos, jsonfile, indent=2, ensure_ascii=False, 
                     default=str)
        
        return filename


class CalculadorEstadisticas:
    """Calcular estadísticas del negocio"""
    
    @staticmethod
    def estadisticas_periodo(facturas, dias=30):
        """Calcular estadísticas de un período"""
        hace_n_dias = datetime.utcnow() - timedelta(days=dias)
        
        facturas_periodo = [f for f in facturas if f.fecha >= hace_n_dias]
        
        total_ventas = sum(f.total for f in facturas_periodo)
        numero_transacciones = len(facturas_periodo)
        venta_promedio = total_ventas / numero_transacciones if numero_transacciones > 0 else 0
        
        return {
            'período_días': dias,
            'total_ventas': total_ventas,
            'número_transacciones': numero_transacciones,
            'venta_promedio': venta_promedio,
            'venta_máxima': max([f.total for f in facturas_periodo]) if facturas_periodo else 0,
            'venta_mínima': min([f.total for f in facturas_periodo]) if facturas_periodo else 0,
        }
    
    @staticmethod
    def analisis_abc(productos):
        """
        Análisis ABC de inventario (por valor)
        A: 80% del valor (20% de productos)
        B: 15% del valor (30% de productos)
        C: 5% del valor (50% de productos)
        """
        # Calcular valor total de cada producto
        productos_valor = [
            (p.id, p.nombre, p.cantidad * p.precio, p.cantidad * p.precio / sum(prod.cantidad * prod.precio for prod in productos) * 100)
            for p in productos
        ]
        
        # Ordenar por valor descendente
        productos_valor.sort(key=lambda x: x[2], reverse=True)
        
        total_valor = sum(pv[2] for pv in productos_valor)
        
        categorias = {'A': [], 'B': [], 'C': []}
        acumulado = 0
        
        for pv in productos_valor:
            acumulado += pv[2]
            porcentaje = (acumulado / total_valor) * 100
            
            if porcentaje <= 80:
                categorias['A'].append(pv)
            elif porcentaje <= 95:
                categorias['B'].append(pv)
            else:
                categorias['C'].append(pv)
        
        return categorias
