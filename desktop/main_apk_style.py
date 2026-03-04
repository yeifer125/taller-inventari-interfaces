"""
Aplicación Desktop - PyQt5 con diseño idéntico al APK
Gestión de Inventario - Taller de Repuestos Automotrices
"""

import sys
import json
import requests
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QPushButton, QTableWidget, QTableWidgetItem, QLineEdit,
    QLabel, QSpinBox, QDoubleSpinBox, QComboBox, QMessageBox,
    QDialog, QFormLayout, QHeaderView, QMenuBar, QScrollArea, QGridLayout,
    QFrame, QStackedWidget
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QSize
from PyQt5.QtGui import QIcon, QColor, QFont, QPixmap
import socketio
from pagos import CarritoCompras, MetodoPago, DetalleVenta
import os

# ============================================================================
# TEMA MATERIAL DESIGN 3 - IDÉNTICO AL APK
# ============================================================================

STYLESHEET = """
    /* VENTANA PRINCIPAL */
    QMainWindow, QWidget, QDialog {
        background-color: #FFFFFF;
        color: #212121;
    }
    
    /* TABS - Estilo APK (sin emojis) */
    QTabWidget::pane {
        border: none;
        background-color: #FFFFFF;
        top: -1px;
    }
    QTabBar::tab {
        background-color: transparent;
        color: #757575;
        padding: 12px 20px;
        border: none;
        border-bottom: 3px solid transparent;
        font-size: 12px;
        font-weight: 600;
    }
    QTabBar::tab:selected {
        background-color: transparent;
        color: #2196F3;
        border-bottom: 3px solid #2196F3;
    }
    QTabBar::tab:hover:!selected {
        background-color: #F5F5F5;
    }
    
    /* BOTONES - Estilo MD3 compacto */
    QPushButton {
        background-color: #2196F3;
        color: #FFFFFF;
        border: none;
        border-radius: 6px;
        padding: 8px 14px;
        font-weight: 600;
        font-size: 11px;
        min-width: 60px;
    }
    QPushButton:hover {
        background-color: #1976D2;
    }
    QPushButton:pressed {
        background-color: #1565C0;
    }
    
    /* INPUTS */
    QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
        background-color: #F5F5F5;
        color: #212121;
        border: 1px solid #E0E0E0;
        border-radius: 6px;
        padding: 8px 10px;
        selection-background-color: #2196F3;
        font-size: 11px;
    }
    QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
        background-color: #FFFFFF;
        border: 2px solid #2196F3;
        padding: 7px 9px;
    }
    
    /* TABLA */
    QTableWidget {
        background-color: #FFFFFF;
        alternate-background-color: #F5F5F5;
        gridline-color: #E0E0E0;
        border: 1px solid #E0E0E0;
        border-radius: 4px;
    }
    QTableWidget::item {
        padding: 8px;
        height: 36px;
    }
    QTableWidget::item:selected {
        background-color: #E3F2FD;
    }
    QTableWidget::item:hover {
        background-color: #F5F5F5;
    }
    QHeaderView::section {
        background-color: #F5F5F5;
        color: #212121;
        padding: 10px;
        border: none;
        border-bottom: 1px solid #E0E0E0;
        font-weight: 600;
        font-size: 11px;
    }
    
    /* MENÚ */
    QMenuBar {
        background-color: #FFFFFF;
        color: #212121;
        border-bottom: 1px solid #E0E0E0;
        padding: 4px;
    }
    QMenuBar::item:selected {
        background-color: #E3F2FD;
    }
    QMenu {
        background-color: #FFFFFF;
        color: #212121;
        border: 1px solid #E0E0E0;
    }
    
    /* LABELS */
    QLabel {
        color: #212121;
        font-size: 11px;
    }
"""

# Configuración
API_URL = "http://localhost:5000/api"
sio = socketio.Client()


class TarjetaEstadistica(QFrame):
    """Card de estadística similar al APK"""
    def __init__(self, titulo, valor, color, icono_char="📊"):
        super().__init__()
        self.setStyleSheet(f"""
            QFrame {{
                background-color: #FFFFFF;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
            }}
        """)
        
        layout = QHBoxLayout()
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)
        
        # Icono con color de fondo
        icon_box = QLabel(icono_char)
        icon_box.setFont(QFont('Arial', 20))
        icon_box.setFixedSize(48, 48)
        icon_box.setAlignment(Qt.AlignCenter)
        icon_box.setStyleSheet(f"""
            background-color: {color}20;
            border-radius: 8px;
            color: {color};
        """)
        
        # Textos
        texto_box = QVBoxLayout()
        titulo_label = QLabel(titulo)
        titulo_font = titulo_label.font()
        titulo_font.setPointSize(10)
        titulo_font.setBold(True)
        titulo_label.setFont(titulo_font)
        
        valor_label = QLabel(valor)
        valor_font = valor_label.font()
        valor_font.setPointSize(12)
        valor_font.setBold(True)
        valor_label.setFont(valor_font)
        valor_label.setStyleSheet(f"color: {color};")
        
        texto_box.addWidget(titulo_label)
        texto_box.addWidget(valor_label)
        
        layout.addWidget(icon_box)
        layout.addLayout(texto_box)
        layout.addStretch()
        
        self.setLayout(layout)


class HomeTab(QWidget):
    """Pestaña de inicio con estadísticas"""
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.cargar_estadisticas()
    
    def init_ui(self):
        """Inicializar interfaz"""
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        # Tarjeta de bienvenida
        welcome_frame = QFrame()
        welcome_frame.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
            }
        """)
        welcome_layout = QVBoxLayout()
        welcome_layout.setContentsMargins(16, 16, 16, 16)
        welcome_layout.setSpacing(8)
        
        welcome_title = QLabel("¡Bienvenido!")
        welcome_font = welcome_title.font()
        welcome_font.setPointSize(14)
        welcome_font.setBold(True)
        welcome_title.setFont(welcome_font)
        
        welcome_subtitle = QLabel("Sistema de Gestión de Inventario")
        welcome_subtitle.setStyleSheet("color: #999999;")
        
        welcome_layout.addWidget(welcome_title)
        welcome_layout.addWidget(welcome_subtitle)
        welcome_frame.setLayout(welcome_layout)
        
        layout.addWidget(welcome_frame)
        
        # Estadísticas en grid
        grid_layout = QGridLayout()
        grid_layout.setSpacing(12)
        
        self.tarjeta_productos = TarjetaEstadistica("Productos", "0", "#2196F3", "📦")
        self.tarjeta_bajo_stock = TarjetaEstadistica("Bajo Stock", "0", "#FF9800", "⚠️")
        self.tarjeta_facturas = TarjetaEstadistica("Facturas", "0", "#4CAF50", "📄")
        self.tarjeta_ventas = TarjetaEstadistica("Ventas", "$0.00", "#9C27B0", "📈")
        
        grid_layout.addWidget(self.tarjeta_productos, 0, 0)
        grid_layout.addWidget(self.tarjeta_bajo_stock, 0, 1)
        grid_layout.addWidget(self.tarjeta_facturas, 1, 0)
        grid_layout.addWidget(self.tarjeta_ventas, 1, 1)
        
        layout.addLayout(grid_layout)
        
        # Acciones rápidas
        acciones_label = QLabel("Acciones Rápidas")
        acciones_font = acciones_label.font()
        acciones_font.setPointSize(11)
        acciones_font.setBold(True)
        acciones_label.setFont(acciones_font)
        layout.addWidget(acciones_label)
        
        # Botones de acciones
        acciones_grid = QGridLayout()
        acciones_grid.setSpacing(12)
        
        btn_nuevo_prod = QPushButton("Nuevo Producto")
        btn_nueva_factura = QPushButton("Nueva Factura")
        btn_buscar = QPushButton("Buscar")
        btn_reportes = QPushButton("Reportes")
        
        for btn in [btn_nuevo_prod, btn_nueva_factura, btn_buscar, btn_reportes]:
            btn.setMinimumHeight(40)
            btn.setStyleSheet("""
                QPushButton {
                    font-size: 12px;
                    padding: 10px;
                }
            """)
        
        acciones_grid.addWidget(btn_nuevo_prod, 0, 0)
        acciones_grid.addWidget(btn_nueva_factura, 0, 1)
        acciones_grid.addWidget(btn_buscar, 1, 0)
        acciones_grid.addWidget(btn_reportes, 1, 1)
        
        layout.addLayout(acciones_grid)
        layout.addStretch()
        
        self.setLayout(layout)
    
    def cargar_estadisticas(self):
        """Cargar estadísticas del servidor"""
        try:
            resp = requests.get(f"{API_URL}/estadisticas")
            if resp.status_code == 200:
                datos = resp.json()['datos']
                self.tarjeta_productos.findChild(QLabel, None).setText(f"{datos.get('total_productos', 0)}")
                self.tarjeta_bajo_stock.findChild(QLabel, None).setText(f"{datos.get('bajo_stock', 0)}")
                self.tarjeta_facturas.findChild(QLabel, None).setText(f"{datos.get('total_facturas', 0)}")
                ventas = datos.get('ventas_mes', 0)
                self.tarjeta_ventas.findChild(QLabel, None).setText(f"${ventas:.2f}")
        except Exception as e:
            print(f"Error al cargar estadísticas: {e}")


class ProductosTab(QWidget):
    """Pestaña de productos - diseño similar al APK"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.cargar_productos()
    
    def init_ui(self):
        """Inicializar interfaz"""
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        
        # Barra de búsqueda
        busqueda_layout = QHBoxLayout()
        busqueda_layout.setSpacing(8)
        self.busqueda = QLineEdit()
        self.busqueda.setPlaceholderText("Buscar código, nombre o pasillo...")
        self.busqueda.setMaximumHeight(36)
        btn_buscar = QPushButton("Buscar")
        btn_buscar.setMaximumWidth(80)
        btn_buscar.clicked.connect(self.buscar_productos)
        
        busqueda_layout.addWidget(self.busqueda)
        busqueda_layout.addWidget(btn_buscar)
        
        # Tabla de productos
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(8)
        self.tabla.setHorizontalHeaderLabels([
            'ID', 'Código', 'Nombre', 'Precio', 'Cantidad', 'Pasillo', 'Estante', 'Proveedor'
        ])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.setSelectionBehavior(QTableWidget.SelectRows)
        
        # Botones de acciones
        botones_layout = QHBoxLayout()
        botones_layout.setSpacing(8)
        btn_agregar = QPushButton("Nuevo")
        btn_editar = QPushButton("Editar")
        btn_eliminar = QPushButton("Eliminar")
        btn_actualizar = QPushButton("Actualizar")
        
        btn_agregar.clicked.connect(self.agregar_producto)
        btn_editar.clicked.connect(self.editar_producto)
        btn_eliminar.clicked.connect(self.eliminar_producto)
        btn_actualizar.clicked.connect(self.cargar_productos)
        
        botones_layout.addWidget(btn_agregar)
        botones_layout.addWidget(btn_editar)
        botones_layout.addWidget(btn_eliminar)
        botones_layout.addWidget(btn_actualizar)
        
        layout.addLayout(busqueda_layout)
        layout.addWidget(self.tabla)
        layout.addLayout(botones_layout)
        
        self.setLayout(layout)
    
    def cargar_productos(self):
        """Cargar productos del servidor"""
        try:
            resp = requests.get(f"{API_URL}/productos")
            if resp.status_code == 200:
                productos = resp.json()['datos']
                self.mostrar_productos(productos)
        except Exception as e:
            print(f"Error al cargar productos: {e}")
    
    def mostrar_productos(self, productos):
        """Mostrar productos en tabla"""
        self.tabla.setRowCount(0)
        
        for i, prod in enumerate(productos):
            self.tabla.insertRow(i)
            self.tabla.setItem(i, 0, QTableWidgetItem(str(prod['id'])))
            self.tabla.setItem(i, 1, QTableWidgetItem(prod['codigo_barra']))
            self.tabla.setItem(i, 2, QTableWidgetItem(prod['nombre']))
            self.tabla.setItem(i, 3, QTableWidgetItem(f"${prod['precio']:.2f}"))
            
            # Colorear bajo stock en rojo como el APK
            cantidad = prod['cantidad']
            item_cantidad = QTableWidgetItem(str(cantidad))
            if cantidad < 5:
                item_cantidad.setBackground(QColor(255, 100, 100))
                item_cantidad.setForeground(QColor(255, 255, 255))
            self.tabla.setItem(i, 4, item_cantidad)
            
            self.tabla.setItem(i, 5, QTableWidgetItem(prod.get('pasillo', '')))
            self.tabla.setItem(i, 6, QTableWidgetItem(prod.get('estante', '')))
            self.tabla.setItem(i, 7, QTableWidgetItem(prod.get('proveedor', '')))
    
    def buscar_productos(self):
        """Buscar productos"""
        termino = self.busqueda.text()
        if not termino:
            self.cargar_productos()
            return
        
        try:
            resp = requests.post(f"{API_URL}/productos/buscar", json={'termino': termino})
            if resp.status_code == 200:
                productos = resp.json()['datos']
                self.mostrar_productos(productos)
        except Exception as e:
            print(f"Error en búsqueda: {e}")
    
    def agregar_producto(self):
        """Agregar nuevo producto"""
        QMessageBox.information(self, "Nuevo Producto", "Funcionalidad en desarrollo")
    
    def editar_producto(self):
        """Editar producto"""
        fila = self.tabla.currentRow()
        if fila < 0:
            QMessageBox.warning(self, "Advertencia", "Selecciona un producto")
    
    def eliminar_producto(self):
        """Eliminar producto"""
        fila = self.tabla.currentRow()
        if fila < 0:
            QMessageBox.warning(self, "Advertencia", "Selecciona un producto")


class VentanaPrincipal(QMainWindow):
    """Ventana principal - Diseño idéntico al APK"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Inventario - Taller de Repuestos")
        self.setGeometry(100, 100, 1200, 700)
        self.init_ui()
        self.conectar_servidor()
    
    def init_ui(self):
        """Inicializar interfaz principal"""
        central = QWidget()
        layout = QVBoxLayout()
        
        # Crear tabs
        self.tabs = QTabWidget()
        self.tab_inicio = HomeTab()
        self.tab_productos = ProductosTab()
        
        self.tabs.addTab(self.tab_inicio, "Inicio")
        self.tabs.addTab(self.tab_productos, "Productos")
        
        layout.addWidget(self.tabs)
        central.setLayout(layout)
        self.setCentralWidget(central)
        
        # Menú
        self.crear_menu()
    
    def crear_menu(self):
        """Crear menú principal"""
        menubar = self.menuBar()
        
        menu_archivo = menubar.addMenu("Archivo")
        accion_salir = menu_archivo.addAction("Salir")
        accion_salir.triggered.connect(self.close)
        
        menu_ayuda = menubar.addMenu("Ayuda")
        accion_acerca = menu_ayuda.addAction("Acerca de")
        accion_acerca.triggered.connect(self.mostrar_acerca)
    
    def mostrar_acerca(self):
        """Mostrar diálogo acerca de"""
        QMessageBox.information(
            self,
            "Acerca de",
            "Sistema de Gestión de Inventario\nv1.0\n\n"
            "Diseño idéntico al APK\n"
            "Backend: localhost:5000"
        )
    
    def conectar_servidor(self):
        """Verificar conexión con servidor"""
        try:
            resp = requests.get(f"{API_URL}/health", timeout=2)
            if resp.status_code == 200:
                print("✅ Conectado al servidor")
                return True
        except:
            print("⚠️ No se pudo conectar al servidor")
            return False


def main():
    """Punto de entrada"""
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    ventana = VentanaPrincipal()
    ventana.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
