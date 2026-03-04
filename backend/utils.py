"""
Utilidades para generar códigos de barras y QR
"""

import barcode
from barcode.writer import ImageWriter
from io import BytesIO
import qrcode
import os


def generar_codigo_barras(codigo, guardar_en='backend/barcodes'):
    """Generar código de barras EAN-13"""
    try:
        # Crear directorio si no existe
        os.makedirs(guardar_en, exist_ok=True)
        
        # Generar código de barras
        ean = barcode.get_barcode_class('ean13')
        bb = ean(codigo, writer=ImageWriter())
        ruta = os.path.join(guardar_en, codigo)
        bb.save(ruta)
        
        return f"{ruta}.png"
    except Exception as e:
        print(f"Error generando código de barras: {e}")
        return None


def generar_qr(datos, guardar_en='backend/qr_codes'):
    """Generar código QR"""
    try:
        os.makedirs(guardar_en, exist_ok=True)
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(datos)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        ruta = os.path.join(guardar_en, f"qr_{hash(datos)}.png")
        img.save(ruta)
        
        return ruta
    except Exception as e:
        print(f"Error generando QR: {e}")
        return None


def generar_factura_pdf(factura):
    """Generar PDF de factura (requiere reportlab)"""
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    
    # Crear documento
    pdf_filename = f"facturas/factura_{factura.numero_factura}.pdf"
    doc = SimpleDocTemplate(pdf_filename, pagesize=letter)
    
    # Estilos
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1f77d4'),
        spaceAfter=30,
        alignment=1  # Center
    )
    
    story = []
    
    # Título
    story.append(Paragraph("FACTURA DE VENTA", title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Información de factura
    data = [
        [f"Factura: {factura.numero_factura}", f"Fecha: {factura.fecha.strftime('%d/%m/%Y')}"],
        [f"Cliente: {factura.cliente}", f"Método: {factura.metodo_pago}"],
    ]
    
    table = Table(data, colWidths=[3.5*inch, 3.5*inch])
    table.setStyle(TableStyle([
        ('FONT', (0, 0), (-1, -1), 'Helvetica', 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
    ]))
    story.append(table)
    story.append(Spacer(1, 0.3*inch))
    
    # Detalles de productos
    detalles_data = [
        ['Producto', 'Cantidad', 'Precio Unitario', 'Subtotal']
    ]
    
    for detalle in factura.detalles:
        detalles_data.append([
            detalle.producto.nombre,
            str(detalle.cantidad),
            f"${detalle.precio_unitario:.2f}",
            f"${detalle.subtotal:.2f}",
        ])
    
    detalles_table = Table(detalles_data, colWidths=[2.5*inch, 1*inch, 1.5*inch, 1.5*inch])
    detalles_table.setStyle(TableStyle([
        ('FONT', (0, 0), (-1, -1), 'Helvetica', 9),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
    ]))
    story.append(detalles_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Totales
    totales_data = [
        ['Subtotal:', f"${factura.total - factura.impuesto:.2f}"],
        ['IVA (16%):', f"${factura.impuesto:.2f}"],
        ['TOTAL:', f"${factura.total:.2f}"],
    ]
    
    totales_table = Table(totales_data, colWidths=[5*inch, 2*inch])
    totales_table.setStyle(TableStyle([
        ('FONT', (0, 0), (-1, -2), 'Helvetica', 10),
        ('FONT', (0, -1), (-1, -1), 'Helvetica-Bold', 12),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('BACKGROUND', (0, -1), (-1, -1), colors.lightblue),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    story.append(totales_table)
    
    # Generar PDF
    doc.build(story)
    return pdf_filename
