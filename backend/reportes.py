"""
Módulo de Reportes y Exportación - Mejorado
Exportación a PDF, Excel y otros formatos
"""

from datetime import datetime, timedelta
from reportlab.lib.pagesizes import letter, A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfgen import canvas
import csv
import json
import os
from paths import carpeta_datos
try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    EXCEL_DISPONIBLE = True
except ImportError:
    EXCEL_DISPONIBLE = False


def _ruta_reporte(subcarpeta, nombre_archivo):
    """Ruta absoluta para un reporte, creando la carpeta si no existe.
    Funciona igual en desarrollo y empaquetado como .exe (Windows)."""
    return os.path.join(carpeta_datos('reportes', subcarpeta), nombre_archivo)


class GeneradorReportesPDF:
    """Generador de reportes profesionales en PDF"""
    
    @staticmethod
    def crear_directorio_reportes():
        """Crea directorios de reportes si no existen (junto al ejecutable en Windows)"""
        for sub in ('pdf', 'excel', 'csv', 'json'):
            carpeta_datos('reportes', sub)
    
    @staticmethod
    def reporte_dashboard(kpis, titulo="Dashboard Ejecutivo"):
        """Genera reporte PDF del dashboard"""
        GeneradorReportesPDF.crear_directorio_reportes()
        filename = _ruta_reporte("pdf", f"dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
        
        doc = SimpleDocTemplate(filename, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
        story = []
        styles = getSampleStyleSheet()
        
        # Encabezado
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=20,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=10,
            alignment=1,
            fontName='Helvetica-Bold'
        )
        
        story.append(Paragraph(titulo, title_style))
        fecha_str = kpis.get('fecha_fin', datetime.now().isoformat())
        story.append(Paragraph(f"Reporte generado: {fecha_str}", styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # KPIs principales
        kpi_data = [
            ['MÉTRICA', 'VALOR', 'VARIACIÓN'],
            ['Total Ventas', f"${kpis.get('total_ventas', 0):.2f}", 
             f"{kpis.get('variacion_respecto_anterior', 0):.2f}%"],
            ['Transacciones', str(kpis.get('num_transacciones', 0)), '-'],
            ['Ticket Promedio', f"${kpis.get('ticket_promedio', 0):.2f}", '-'],
            ['Promedio Diario', f"${kpis.get('promedio_diario', 0):.2f}", '-'],
            ['Valor Inventario', f"${kpis.get('valor_inventario', 0):.2f}", '-'],
            ['Stock Bajo', str(kpis.get('productos_bajo_stock', 0)), '-'],
        ]
        
        table = Table(kpi_data, colWidths=[2.5*inch, 2*inch, 1.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f0f4f8')),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9fafb')]),
        ]))
        
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
        
        # Método de pagos
        story.append(Paragraph('Métodos de Pago', styles['Heading2']))
        
        metodos = kpis.get('métodos_pago', {})
        metodos_data = [['Método', 'Total', 'Porcentaje']]
        total_metodos = sum(metodos.values())
        
        for metodo, total in sorted(metodos.items(), key=lambda x: x[1], reverse=True):
            porcentaje = (total / total_metodos * 100) if total_metodos > 0 else 0
            metodos_data.append([metodo, f"${total:.2f}", f"{porcentaje:.1f}%"])
        
        tabla_metodos = Table(metodos_data, colWidths=[2.5*inch, 2*inch, 1.5*inch])
        tabla_metodos.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
        ]))
        
        story.append(tabla_metodos)
        
        doc.build(story)
        return filename
    
    @staticmethod
    def reporte_productos_vendidos(reporte, titulo="Productos Más Vendidos"):
        """Genera reporte de productos más vendidos"""
        GeneradorReportesPDF.crear_directorio_reportes()
        filename = _ruta_reporte("pdf", f"productos_vendidos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
        
        doc = SimpleDocTemplate(filename, pagesize=landscape(letter), topMargin=0.5*inch, bottomMargin=0.5*inch)
        story = []
        styles = getSampleStyleSheet()
        
        # Título
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=10,
            alignment=1
        )
        
        story.append(Paragraph(titulo, title_style))
        periodo = reporte.get('periodo', {})
        story.append(Paragraph(f"Del {periodo.get('inicio')} al {periodo.get('fin')}", styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Tabla de productos
        data = [['Rank', 'Producto', 'Código', 'Cantidad', 'Precio Prom', 'Ingresos', 'N° Trans']]
        
        for i, prod in enumerate(reporte.get('productos', []), 1):
            data.append([
                str(i),
                prod.get('nombre', 'N/A')[:25],
                prod.get('codigo', 'N/A'),
                str(prod.get('cantidad', 0)),
                f"${prod.get('precio_promedio', 0):.2f}",
                f"${prod.get('ingresos', 0):.2f}",
                str(prod.get('transacciones', 0))
            ])
        
        table = Table(data, colWidths=[0.6*inch, 2.5*inch, 1.2*inch, 1*inch, 1.2*inch, 1.5*inch, 1*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9fafb')]),
        ]))
        
        story.append(table)
        doc.build(story)
        return filename
    
    @staticmethod
    def reporte_inventario_abc(analisis_abc, titulo="Análisis ABC de Inventario"):
        """Genera reporte de análisis ABC"""
        GeneradorReportesPDF.crear_directorio_reportes()
        filename = _ruta_reporte("pdf", f"analisis_abc_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
        
        doc = SimpleDocTemplate(filename, pagesize=landscape(letter))
        story = []
        styles = getSampleStyleSheet()
        
        # Título
        story.append(Paragraph(titulo, styles['Heading1']))
        story.append(Spacer(1, 0.2*inch))
        
        # Resumen
        resumen = analisis_abc.get('resumen', {})
        resumen_data = [
            ['CATEGORÍA', 'PRODUCTOS', 'VALOR TOTAL', '% DEL TOTAL'],
            ['A (Alto Valor)', str(resumen.get('num_productos_a', 0)), 
             f"${resumen.get('valor_a', 0):.2f}", 
             f"{(resumen.get('valor_a', 0) / resumen.get('valor_total', 1) * 100):.1f}%"],
            ['B (Valor Medio)', str(resumen.get('num_productos_b', 0)), 
             f"${resumen.get('valor_b', 0):.2f}", 
             f"{(resumen.get('valor_b', 0) / resumen.get('valor_total', 1) * 100):.1f}%"],
            ['C (Bajo Valor)', str(resumen.get('num_productos_c', 0)), 
             f"${resumen.get('valor_c', 0):.2f}", 
             f"{(resumen.get('valor_c', 0) / resumen.get('valor_total', 1) * 100):.1f}%"],
        ]
        
        tabla_resumen = Table(resumen_data, colWidths=[2*inch, 1.5*inch, 2*inch, 1.5*inch])
        tabla_resumen.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('BACKGROUND', (0, 1), (0, 3), colors.HexColor('#fff4e6')),
        ]))
        
        story.append(tabla_resumen)
        story.append(PageBreak())
        
        # Detalle por categoría
        for categoria in ['A', 'B', 'C']:
            story.append(Paragraph(f'Categoría {categoria}', styles['Heading2']))
            
            productos = analisis_abc.get(categoria, [])[:10]  # Top 10 por categoría
            
            if productos:
                data = [['Producto', 'Código', 'Cantidad', 'Precio', 'Valor Total']]
                
                for prod in productos:
                    data.append([
                        prod.get('nombre', 'N/A')[:20],
                        prod.get('codigo', 'N/A'),
                        str(prod.get('cantidad', 0)),
                        f"${prod.get('precio', 0):.2f}",
                        f"${prod.get('valor_total', 0):.2f}"
                    ])
                
                table = Table(data, colWidths=[2.5*inch, 1.2*inch, 1*inch, 1*inch, 1.5*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('GRID', (0, 0), (-1, -1), 1, colors.lightgrey),
                ]))
                
                story.append(table)
            
            story.append(Spacer(1, 0.3*inch))
        
        doc.build(story)
        return filename


class GeneradorReportesExcel:
    """Generador de reportes en Excel (XLSX)"""
    
    @staticmethod
    def crear_workbook_dashboard(kpis):
        """Crea workbook de Excel con dashboard"""
        if not EXCEL_DISPONIBLE:
            return None
        
        GeneradorReportesPDF.crear_directorio_reportes()
        
        from openpyxl import Workbook
        from openpyxl.utils import get_column_letter
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Dashboard"
        
        # Estilos
        estilo_titulo = Font(name='Calibri', size=14, bold=True, color='FFFFFF')
        relleno_titulo = PatternFill(start_color='1f4788', end_color='1f4788', fill_type='solid')
        estilo_encabezado = Font(name='Calibri', size=11, bold=True, color='FFFFFF')
        relleno_encabezado = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        
        # Título
        ws['A1'] = 'DASHBOARD EJECUTIVO'
        ws['A1'].font = estilo_titulo
        ws['A1'].fill = relleno_titulo
        ws.merge_cells('A1:C1')
        
        # Generado
        ws['A2'] = f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
        # Encabezados
        ws['A4'] = 'MÉTRICA'
        ws['B4'] = 'VALOR'
        ws['C4'] = 'NOTA'
        
        for col in ['A', 'B', 'C']:
            ws[f'{col}4'].font = estilo_encabezado
            ws[f'{col}4'].fill = relleno_encabezado
        
        # Datos
        row = 5
        datos_kpi = [
            ('Total Ventas', f"${kpis.get('total_ventas', 0):.2f}"),
            ('Transacciones', kpis.get('num_transacciones', 0)),
            ('Ticket Promedio', f"${kpis.get('ticket_promedio', 0):.2f}"),
            ('Promedio Diario', f"${kpis.get('promedio_diario', 0):.2f}"),
            ('Valor Inventario', f"${kpis.get('valor_inventario', 0):.2f}"),
            ('Productos Bajo Stock', kpis.get('productos_bajo_stock', 0)),
            ('Variación %', f"{kpis.get('variacion_respecto_anterior', 0):.2f}%"),
        ]
        
        for metrica, valor in datos_kpi:
            ws[f'A{row}'] = metrica
            ws[f'B{row}'] = valor
            row += 1
        
        # Ajustar anchos
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 20
        
        # Métodos de pago
        row += 2
        ws[f'A{row}'] = 'MÉTODOS DE PAGO'
        ws[f'A{row}'].font = estilo_encabezado
        ws[f'A{row}'].fill = relleno_encabezado
        
        row += 1
        ws[f'A{row}'] = 'Método'
        ws[f'B{row}'] = 'Total'
        
        for col in ['A', 'B']:
            ws[f'{col}{row}'].font = estilo_encabezado
            ws[f'{col}{row}'].fill = relleno_encabezado
        
        row += 1
        for metodo, total in sorted(kpis.get('métodos_pago', {}).items(), key=lambda x: x[1], reverse=True):
            ws[f'A{row}'] = metodo
            ws[f'B{row}'] = f"${total:.2f}"
            row += 1
        
        filename = _ruta_reporte("excel", f"dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx")
        wb.save(filename)
        return filename
    
    @staticmethod
    def crear_workbook_productos_vendidos(reporte):
        """Crea workbook de productos más vendidos"""
        if not EXCEL_DISPONIBLE:
            return None
        
        from openpyxl import Workbook
        
        GeneradorReportesPDF.crear_directorio_reportes()
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Productos Vendidos"
        
        # Encabezados
        encabezados = ['Rank', 'Producto', 'Código', 'Cantidad', 'Precio Promedio', 'Ingresos', 'Transacciones']
        for col, header in enumerate(encabezados, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, size=11)
            cell.fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
            cell.font = Font(bold=True, color='FFFFFF')
        
        # Datos
        for row_idx, prod in enumerate(reporte.get('productos', []), 2):
            ws.cell(row=row_idx, column=1, value=row_idx - 1)
            ws.cell(row=row_idx, column=2, value=prod.get('nombre', 'N/A'))
            ws.cell(row=row_idx, column=3, value=prod.get('codigo', 'N/A'))
            ws.cell(row=row_idx, column=4, value=prod.get('cantidad', 0))
            ws.cell(row=row_idx, column=5, value=prod.get('precio_promedio', 0))
            ws.cell(row=row_idx, column=6, value=prod.get('ingresos', 0))
            ws.cell(row=row_idx, column=7, value=prod.get('transacciones', 0))
        
        # Ajustar anchos
        ws.column_dimensions['A'].width = 8
        ws.column_dimensions['B'].width = 30
        ws.column_dimensions['C'].width = 12
        ws.column_dimensions['D'].width = 12
        ws.column_dimensions['E'].width = 15
        ws.column_dimensions['F'].width = 15
        ws.column_dimensions['G'].width = 15
        
        filename = _ruta_reporte("excel", f"productos_vendidos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx")
        wb.save(filename)
        return filename


class ExportadorCSV:
    """Exportador de datos a CSV"""
    
    @staticmethod
    def exportar_productos(productos):
        """Exporta productos a CSV"""
        GeneradorReportesPDF.crear_directorio_reportes()
        filename = _ruta_reporte("csv", f"productos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['ID', 'Código', 'Nombre', 'Descripción', 'Precio', 'Cantidad', 
                         'Pasillo', 'Estante', 'Proveedor', 'Creación', 'Actualización']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for p in productos:
                writer.writerow({
                    'ID': p.id,
                    'Código': p.codigo_barra,
                    'Nombre': p.nombre,
                    'Descripción': p.descripcion or '',
                    'Precio': f"{p.precio:.2f}",
                    'Cantidad': p.cantidad,
                    'Pasillo': p.pasillo or '',
                    'Estante': p.estante or '',
                    'Proveedor': p.proveedor or '',
                    'Creación': p.fecha_creacion.strftime('%Y-%m-%d %H:%M') if p.fecha_creacion else '',
                    'Actualización': p.fecha_actualizacion.strftime('%Y-%m-%d %H:%M') if p.fecha_actualizacion else ''
                })
        
        return filename
    
    @staticmethod
    def exportar_facturas(facturas):
        """Exporta facturas a CSV"""
        GeneradorReportesPDF.crear_directorio_reportes()
        filename = _ruta_reporte("csv", f"facturas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['Número', 'Fecha', 'Cliente', 'Total', 'Impuesto', 'Método Pago', 'Estado']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for f in facturas:
                writer.writerow({
                    'Número': f.numero_factura,
                    'Fecha': f.fecha.strftime('%Y-%m-%d %H:%M'),
                    'Cliente': f.cliente or '',
                    'Total': f"{f.total:.2f}",
                    'Impuesto': f"{f.impuesto:.2f}",
                    'Método Pago': f.metodo_pago or '',
                    'Estado': f.estado
                })
        
        return filename


class GeneradorReportesJSON:
    """Generador de reportes en JSON"""
    
    @staticmethod
    def exportar_reporte(datos, nombre="reporte"):
        """Exporta reporte completo a JSON"""
        GeneradorReportesPDF.crear_directorio_reportes()
        filename = _ruta_reporte("json", f"{nombre}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        
        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(datos, jsonfile, indent=2, ensure_ascii=False, default=str)
        
        return filename

