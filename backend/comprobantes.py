"""Generación de comprobantes individuales en PDF."""
import os
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from paths import carpeta_datos


def generar_factura_pdf(factura):
    carpeta = carpeta_datos('reportes', 'facturas')
    nombre = f"factura_{factura.numero_factura}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    ruta = os.path.join(carpeta, nombre)
    doc = SimpleDocTemplate(ruta, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    estilos = getSampleStyleSheet()
    titulo = ParagraphStyle('TituloTaller', parent=estilos['Heading1'], alignment=1, textColor=colors.HexColor('#0f172a'))
    story = [Paragraph('TALLER HERMANOS UGALDE', titulo), Paragraph('COMPROBANTE DE VENTA', estilos['Heading2']), Spacer(1, 12)]
    info = [
        ['Factura', factura.numero_factura, 'Fecha', factura.fecha.strftime('%d/%m/%Y %H:%M') if factura.fecha else ''],
        ['Cliente', factura.cliente or 'Consumidor Final', 'Método', factura.metodo_pago or 'efectivo'],
    ]
    table = Table(info, colWidths=[.9*inch, 2.8*inch, .9*inch, 2.3*inch])
    table.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.5,colors.lightgrey), ('FONT',(0,0),(-1,-1),'Helvetica',9), ('BACKGROUND',(0,0),(0,-1),colors.HexColor('#f1f5f9')), ('BACKGROUND',(2,0),(2,-1),colors.HexColor('#f1f5f9'))]))
    story += [table, Spacer(1, 18)]
    filas = [['Producto', 'Cant.', 'Precio', 'Descuento', 'Subtotal']]
    for d in factura.detalles_factura:
        filas.append([d.producto.nombre if d.producto else 'Repuesto', str(d.cantidad), f'₡{d.precio_unitario:,.0f}', f'₡{(d.descuento or 0):,.0f}', f'₡{d.subtotal:,.0f}'])
    detalle = Table(filas, colWidths=[2.8*inch, .55*inch, 1.0*inch, 1.0*inch, 1.1*inch])
    detalle.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.5,colors.lightgrey), ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#0f172a')), ('TEXTCOLOR',(0,0),(-1,0),colors.white), ('ALIGN',(1,1),(-1,-1),'RIGHT'), ('FONT',(0,0),(-1,-1),'Helvetica',9)]))
    story += [detalle, Spacer(1, 18)]
    totales = [
        ['Subtotal', f'₡{(factura.subtotal or 0):,.0f}'],
        ['Descuento', f'- ₡{(factura.descuento or 0):,.0f}'],
        ['IVA', f'₡{(factura.impuesto or 0):,.0f}'],
        ['TOTAL', f'₡{(factura.total or 0):,.0f}'],
    ]
    if (factura.efectivo_recibido or 0) > 0:
        totales += [['Recibido', f'₡{factura.efectivo_recibido:,.0f}'], ['Cambio', f'₡{(factura.cambio or 0):,.0f}']]
    resumen = Table(totales, colWidths=[5.3*inch, 1.15*inch], hAlign='RIGHT')
    resumen.setStyle(TableStyle([('ALIGN',(1,0),(1,-1),'RIGHT'), ('FONT',(0,0),(-1,-1),'Helvetica',10), ('FONT',(0,-3),(-1,-3),'Helvetica-Bold',13), ('LINEABOVE',(0,-3),(-1,-3),1,colors.black)]))
    story += [resumen, Spacer(1, 24), Paragraph('Gracias por su preferencia.', estilos['Normal'])]
    doc.build(story)
    return ruta
