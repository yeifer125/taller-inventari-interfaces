"""
Módulo de Escaneo de Códigos de Barras y QR
Para desktop con PyQt5
"""

import cv2
import numpy as np
from pyzbar import pyzbar
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton
from PyQt5.QtCore import QTimer, pyqtSignal
from PyQt5.QtGui import QImage, QPixmap
from PyQt5.QtWidgets import QCamera, QCameraViewfinder


class EscanerQR(QDialog):
    """Diálogo para escanear códigos QR/Códigos de Barras"""
    
    codigo_escaneado = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📷 Escanear Código Barras/QR")
        self.setGeometry(100, 100, 640, 480)
        
        # Captura de video
        self.cap = cv2.VideoCapture(0)
        
        # Timer para actualizar frames
        self.timer = QTimer()
        self.timer.timeout.connect(self.actualizar_frame)
        
        self.init_ui()
        self._fps = 0
        self._frame_count = 0
    
    def init_ui(self):
        """Inicializar interfaz"""
        layout = QVBoxLayout()
        
        self.label_video = QLabel()
        self.label_video.setMinimumSize(640, 480)
        
        self.label_codigo = QLabel("Esperando escaneo...")
        
        btn_cerrar = QPushButton("❌ Cerrar")
        btn_cerrar.clicked.connect(self.cerrar)
        
        layout.addWidget(self.label_video)
        layout.addWidget(self.label_codigo)
        layout.addWidget(btn_cerrar)
        
        self.setLayout(layout)
        
        # Iniciar captura
        self.timer.start(30)
    
    def actualizar_frame(self):
        """Actualizar frame de video"""
        ret, frame = self.cap.read()
        
        if not ret:
            return
        
        # Detectar códigos
        codigos = pyzbar.decode(frame)
        
        if codigos:
            for barcode in codigos:
                x, y, w, h = barcode.rect
                codigo = barcode.data.decode('utf-8')
                
                # Dibujar rectángulo
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.putText(frame, codigo, (x, y - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                
                # Emitir señal
                self.codigo_escaneado.emit(codigo)
                self.label_codigo.setText(f"✅ Código: {codigo}")
        
        # Convertir a QPixmap
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = frame_rgb.shape
        bytes_per_line = ch * w
        qt_image = QImage(frame_rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qt_image)
        
        self.label_video.setPixmap(
            pixmap.scaledToWidth(640, Qt.SmoothTransformation)
        )
    
    def cerrar(self):
        """Cerrar escáner"""
        self.timer.stop()
        self.cap.release()
        self.accept()


class GeneradorCodigosBarras:
    """Generar códigos de barras EAN-13"""
    
    @staticmethod
    def generar_ean13(codigo):
        """
        Generar código EAN-13
        
        Args:
            codigo (str): Código numérico de 12 dígitos
        
        Returns:
            str: Ruta del archivo generado
        """
        import barcode
        from barcode.writer import ImageWriter
        
        try:
            # Agregar dígito de control automátic
            if len(codigo) == 12:
                ean = barcode.get_barcode_class('ean13')
                bb = ean(codigo, writer=ImageWriter())
                ruta = f"barcodes/{codigo}"
                bb.save(ruta)
                return f"{ruta}.png"
            else:
                return None
        except:
            return None
    
    @staticmethod
    def validar_ean13(codigo):
        """Validar si es un código EAN-13 válido"""
        if len(codigo) != 13 or not codigo.isdigit():
            return False
        
        # Algoritmo de validación
        total = 0
        for i, digito in enumerate(codigo[:12]):
            peso = 1 if i % 2 == 0 else 3
            total += int(digito) * peso
        
        digito_control = (10 - (total % 10)) % 10
        return int(codigo[12]) == digito_control
