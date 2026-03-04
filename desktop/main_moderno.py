"""
Aplicación de Escritorio Moderna - PyQt5
Gestión de Inventario - Taller de Repuestos Automotrices
Diseño: Material Design 3 + Tema Oscuro
"""

import sys
import json
import requests
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QPushButton, QTableWidget, QTableWidgetItem, QLineEdit,
    QLabel, QSpinBox, QDoubleSpinBox, QComboBox, QMessageBox,
    QDialog, QFormLayout, QHeaderView, QMenuBar, QMenu, QSplitter,
    QStatusBar, QProgressBar, QFrame
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QSize
from PyQt5.QtGui import QIcon, QColor, QFont, QPixmap
import socketio
from pagos import CarritoCompras, MetodoPago, DetalleVenta
import os

# ============================================================================
# TEMA MODERNO - PALETA DE COLORES
# ============================================================================

TEMA = {
    'primario': '#2196F3',      # Azul moderno
    'secundario': '#1E88E5',    # Azul oscuro
    'acentor': '#FF5722',       # Naranja
    'fondo': '#121212',         # Gris muy oscuro
    'fondo_secundario': '#1E1E1E',  # Gris oscuro
    'texto': '#FFFFFF',         # Blanco
    'texto_secundario': '#B0B0B0',  # Gris claro
    'error': '#CF6679',         # Rojo suave
    'exito': '#4CAF50',         # Verde
    'advertencia': '#FFC107',   # Amarillo
}

STYLESHEET = f"""
    QMainWindow {{
        background-color: {TEMA['fondo']};
        color: {TEMA['texto']};
    }}
    
    QWidget {{
        background-color: {TEMA['fondo']};
        color: {TEMA['texto']};
    }}
    
    QTabWidget::pane {{
        border: 1px solid {TEMA['fondo_secundario']};
    }}
    
    QTabBar::tab {{
        background-color: {TEMA['fondo_secundario']};
        color: {TEMA['texto_secundario']};
        padding: 8px 20px;
        border: none;
        border-bottom: 2px solid transparent;
        font-weight: bold;
    }}
    
    QTabBar::tab:selected {{
        background-color: {TEMA['fondo']};
        color: {TEMA['primario']};
        border-bottom: 2px solid {TEMA['primario']};
    }}
    
    QPushButton {{
        background-color: {TEMA['primario']};
        color: {TEMA['texto']};
        border: none;
        border-radius: 4px;
        padding: 8px 16px;
        font-weight: bold;
        font-size: 11px;
    }}
    
    QPushButton:hover {{
        background-color: {TEMA['secundario']};
    }}
    
    QPushButton:pressed {{
        background-color: #1565C0;
    }}
    
    QPushButton:disabled {{
        background-color: {TEMA['texto_secundario']};
        color: {TEMA['fondo']};
    }}
    
    QLineEdit {{
        background-color: {TEMA['fondo_secundario']};
        color: {TEMA['texto']};
        border: 1px solid {TEMA['texto_secundario']};
        border-radius: 4px;
        padding: 8px;
        selection-background-color: {TEMA['primario']};
    }}
    
    QLineEdit:focus {{
        border: 2px solid {TEMA['primario']};
    }}
    
    QTableWidget {{
        background-color: {TEMA['fondo_secundario']};
        alternate-background-color: {TEMA['fondo']};
        gridline-color: {TEMA['fondo']};
    }}
    
    QTableWidget::item {{
        padding: 5px;
        border: none;
    }}
    
    QTableWidget::item:selected {{
        background-color: {TEMA['primario']};
    }}
    
    QHeaderView::section {{
        background-color: {TEMA['fondo']};
        color: {TEMA['texto']};
        padding: 8px;
        border: none;
        border-bottom: 1px solid {TEMA['texto_secundario']};
        font-weight: bold;
    }}
    
    QComboBox {{
        background-color: {TEMA['fondo_secundario']};
        color: {TEMA['texto']};
        border: 1px solid {TEMA['texto_secundario']};
        border-radius: 4px;
        padding: 6px;
    }}
    
    QComboBox::drop-down {{
        border: none;
        width: 20px;
    }}
    
    QSpinBox, QDoubleSpinBox {{
        background-color: {TEMA['fondo_secundario']};
        color: {TEMA['texto']};
        border: 1px solid {TEMA['texto_secundario']};
        border-radius: 4px;
        padding: 6px;
    }}
    
    QLabel {{
        color: {TEMA['texto']};
    }}
    
    QMenuBar {{
        background-color: {TEMA['fondo_secundario']};
        color: {TEMA['texto']};
        border-bottom: 1px solid {TEMA['texto_secundario']};
    }}
    
    QMenuBar::item:selected {{
        background-color: {TEMA['primario']};
    }}
    
    QMenu {{
        background-color: {TEMA['fondo_secundario']};
        color: {TEMA['texto']};
        border: 1px solid {TEMA['texto_secundario']};
    }}
    
    QMenu::item:selected {{
        background-color: {TEMA['primario']};
    }}
    
    QStatusBar {{
        background-color: {TEMA['fondo_secundario']};
        color: {TEMA['texto_secundario']};
        border-top: 1px solid {TEMA['texto_secundario']};
    }}
    
    QDialog {{
        background-color: {TEMA['fondo']};
        color: {TEMA['texto']};
    }}
    
    QFormLayout {{
        spacing: 12px;
    }}
"""

# Configuración
API_URL = "http://localhost:5000/api"
SOCKETIO_URL = "http://localhost:5000"

# Cliente de SocketIO
sio = socketio.Client()


# ============================================================================
# WIDGETS PERSONALIZADOS
# ============================================================================

class BannerEstadisticas(QWidget):
    """Widget para mostrar estadísticas en la parte superior"""
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.cargar_estadisticas()
    
    def init_ui(self):
        layout = QHBoxLayout()
        layout.setSpacing(16)
        
        # Tarjeta: Total de Productos
        self.card_productos = self._crear_tarjeta("📦 Productos", "0", "#2196F3")
        layout.addWidget(self.card_productos)
        
        # Tarjeta: Bajo Stock
        self.card_bajo_stock = self._crear_tarjeta("⚠️ Bajo Stock", "0", "#FFC107")
        layout.addWidget(self.card_bajo_stock)
        
        # Tarjeta: Total Facturas
        self.card_facturas = self._crear_tarjeta("📄 Facturas", "0", "#4CAF50")
        layout.addWidget(self.card_facturas)
        
        # Tarjeta: Ventas Mes
        self.card_ventas = self._crear_tarjeta("💰 Ventas Mes", "$0.00", "#9C27B0")
        layout.addWidget(self.card_ventas)
        
        self.setLayout(layout)
    
    def _crear_tarjeta(self, titulo, valor, color):
        """Crear tarjeta de estadística"""
        widget = QFrame()
        widget.setStyleSheet(f"""
            QFrame {{
                background-color: {TEMA['fondo_secundario']};
                border-left: 4px solid {color};
                border-radius: 4px;
                padding: 16px;
            }}
        """)
        
        layout = QVBoxLayout()
        
        lbl_titulo = QLabel(titulo)
        lbl_titulo.setStyleSheet(f"color: {TEMA['texto_secundario']}; font-size: 12px;")
        
        lbl_valor = QLabel(valor)
        font = QFont()
        font.setPointSize(18)
        font.setBold(True)
        lbl_valor.setFont(font)
        lbl_valor.setStyleSheet(f"color: {color};")
        
        layout.addWidget(lbl_titulo)
        layout.addWidget(lbl_valor)
        widget.setLayout(layout)
        
        # Guardar referencias para actualizar
        widget.lbl_titulo = lbl_titulo
        widget.lbl_valor = lbl_valor
        
        return widget
    
    def cargar_estadisticas(self):
        """Cargar estadísticas del servidor"""
        try:
            resp = requests.get(f"{API_URL}/estadisticas")
            if resp.status_code == 200:
                data = resp.json()['datos']
                self.card_productos.lbl_valor.setText(str(data.get('total_productos', 0)))
                self.card_bajo_stock.lbl_valor.setText(str(data.get('productos_bajo_stock', 0)))
                self.card_facturas.lbl_valor.setText(str(data.get('total_facturas', 0)))
                ventas = data.get('ventas_mes', 0)
                self.card_ventas.lbl_valor.setText(f"${ventas:.2f}")
        except Exception as e:
            print(f"Error cargando estadísticas: {e}")


class VentanaAgregarProducto(QDialog):
    """Diálogo modernizado para agregar/editar producto"""
    
    def __init__(self, parent=None, producto=None):
        super().__init__(parent)
        self.producto = producto
        self.setWindowTitle("Agregar Producto" if not producto else "Editar Producto")
        self.setGeometry(100, 100, 600, 500)
        self.init_ui()
    
    def init_ui(self):
        """Inicializar interfaz"""
        layout = QFormLayout()
        layout.setSpacing(12)
        
        # Campos del formulario
        self.codigo_barra = QLineEdit()
        self.codigo_barra.setPlaceholderText("Ej: 7501000000000")
        
        self.nombre = QLineEdit()
        self.nombre.setPlaceholderText("Nombre del producto")
        
        self.descripcion = QLineEdit()
        self.descripcion.setPlaceholderText("Descripción breve")
        
        self.precio = QDoubleSpinBox()
        self.precio.setRange(0, 999999)
        self.precio.setSuffix(" $")
        
        self.cantidad = QSpinBox()
        self.cantidad.setRange(0, 999999)
        
        self.pasillo = QLineEdit()
        self.pasillo.setPlaceholderText("Ej: A")
        
        self.estante = QLineEdit()
        self.estante.setPlaceholderText("Ej: 1")
        
        self.proveedor = QLineEdit()
        self.proveedor.setPlaceholderText("Nombre del proveedor")
        
        layout.addRow("Código de Barra:", self.codigo_barra)
        layout.addRow("Nombre:", self.nombre)
        layout.addRow("Descripción:", self.descripcion)
        layout.addRow("Precio:", self.precio)
        layout.addRow("Cantidad:", self.cantidad)
        layout.addRow("Pasillo:", self.pasillo)
        layout.addRow("Estante:", self.estante)
        layout.addRow("Proveedor:", self.proveedor)
        
        # Si es edición, cargar datos
        if self.producto:
            self.codigo_barra.setText(self.producto.get('codigo_barra', ''))
            self.nombre.setText(self.producto.get('nombre', ''))
            self.descripcion.setText(self.producto.get('descripcion', ''))
            self.precio.setValue(self.producto.get('precio', 0))
            self.cantidad.setValue(self.producto.get('cantidad', 0))
            self.pasillo.setText(self.producto.get('pasillo', ''))
            self.estante.setText(self.producto.get('estante', ''))
            self.proveedor.setText(self.producto.get('proveedor', ''))
            self.codigo_barra.setReadOnly(True)
        
        # Botones
        btn_guardar = QPushButton("✅ Guardar")
        btn_cancelar = QPushButton("❌ Cancelar")
        
        btn_guardar.clicked.connect(self.guardar)
        btn_cancelar.clicked.connect(self.reject)
        
        botones = QHBoxLayout()
        botones.addStretch()
        botones.addWidget(btn_guardar)
        botones.addWidget(btn_cancelar)
        
        layout.addRow(botones)
        self.setLayout(layout)
    
    def guardar(self):
        """Guardar producto"""
        datos = {
            'codigo_barra': self.codigo_barra.text(),
            'nombre': self.nombre.text(),
            'descripcion': self.descripcion.text(),
            'precio': self.precio.value(),
            'cantidad': self.cantidad.value(),
            'pasillo': self.pasillo.text(),
            'estante': self.estante.text(),
            'proveedor': self.proveedor.text()
        }
        
        try:
            if self.producto:
                resp = requests.put(f"{API_URL}/productos/{self.producto['id']}", json=datos)
            else:
                resp = requests.post(f"{API_URL}/productos", json=datos)
            
            if resp.status_code in [200, 201]:
                QMessageBox.information(self, "✅ Éxito", "Producto guardado correctamente")
                self.accept()
            else:
                error = resp.json().get('error', 'Error desconocido')
                QMessageBox.warning(self, "❌ Error", f"No se pudo guardar: {error}")
        except Exception as e:
            QMessageBox.critical(self, "❌ Error", f"Error de conexión: {str(e)}")


class VentanaPrincipal(QMainWindow):
    """Ventana principal de la aplicación"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔧 Taller de Repuestos - Sistema de Inventario")
        self.setGeometry(100, 100, 1200, 700)
        self.setStyleSheet(STYLESHEET)
        self.init_ui()
    
    def init_ui(self):
        """Inicializar UI"""
        widget_central = QWidget()
        layout_principal = QVBoxLayout()
        
        # Banner de estadísticas
        self.banner = BannerEstadisticas()
        layout_principal.addWidget(self.banner)
        
        # Tabs
        self.tabs = QTabWidget()
        self.tab_productos = self._crear_tab_productos()
        self.tab_facturas = self._crear_tab_facturas()
        
        self.tabs.addTab(self.tab_productos, "📦 Productos")
        self.tabs.addTab(self.tab_facturas, "📄 Facturas")
        
        layout_principal.addWidget(self.tabs)
        
        widget_central.setLayout(layout_principal)
        self.setCentralWidget(widget_central)
        
        # Menú
        self._crear_menu()
        
        # Barra de estado
        self.statusBar().showMessage("🟢 Conectado")
    
    def _crear_menu(self):
        """Crear menú superior"""
        menubar = self.menuBar()
        
        # Menú Archivo
        menu_archivo = menubar.addMenu("📁 Archivo")
        accion_salir = menu_archivo.addAction("Salir")
        accion_salir.triggered.connect(self.close)
        
        # Menú Ayuda
        menu_ayuda = menubar.addMenu("❓ Ayuda")
        accion_acerca = menu_ayuda.addAction("Acerca de")
        accion_acerca.triggered.connect(self._mostrar_acerca)
    
    def _crear_tab_productos(self):
        """Crear pestaña de productos"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Barra de búsqueda
        busqueda_layout = QHBoxLayout()
        self.busqueda = QLineEdit()
        self.busqueda.setPlaceholderText("🔍 Buscar por código, nombre o pasillo...")
        btn_buscar = QPushButton("🔍 Buscar")
        btn_buscar.clicked.connect(self.buscar_productos)
        
        busqueda_layout.addWidget(self.busqueda)
        busqueda_layout.addWidget(btn_buscar)
        
        # Tabla
        self.tabla_productos = QTableWidget()
        self.tabla_productos.setColumnCount(8)
        self.tabla_productos.setHorizontalHeaderLabels([
            'ID', 'Código', 'Nombre', 'Precio', 'Cantidad', 'Pasillo', 'Estante', 'Proveedor'
        ])
        self.tabla_productos.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla_productos.setAlternatingRowColors(True)
        
        # Botones de acciones
        botones_layout = QHBoxLayout()
        
        btn_agregar = QPushButton("➕ Agregar")
        btn_editar = QPushButton("✏️ Editar")
        btn_eliminar = QPushButton("🗑️ Eliminar")
        btn_actualizar = QPushButton("🔄 Actualizar")
        
        btn_agregar.clicked.connect(self.agregar_producto)
        btn_editar.clicked.connect(self.editar_producto)
        btn_eliminar.clicked.connect(self.eliminar_producto)
        btn_actualizar.clicked.connect(self.cargar_productos)
        
        botones_layout.addWidget(btn_agregar)
        botones_layout.addWidget(btn_editar)
        botones_layout.addWidget(btn_eliminar)
        botones_layout.addWidget(btn_actualizar)
        botones_layout.addStretch()
        
        layout.addLayout(busqueda_layout)
        layout.addWidget(self.tabla_productos)
        layout.addLayout(botones_layout)
        
        widget.setLayout(layout)
        
        # Cargar productos
        self.cargar_productos()
        
        return widget
    
    def _crear_tab_facturas(self):
        """Crear pestaña de facturas"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        lbl_info = QLabel("📄 Módulo de Facturas - En desarrollo")
        lbl_info.setStyleSheet(f"color: {TEMA['texto_secundario']}; font-size: 14px;")
        
        btn_nueva_factura = QPushButton("➕ Nueva Factura")
        
        layout.addWidget(lbl_info)
        layout.addWidget(btn_nueva_factura)
        layout.addStretch()
        
        widget.setLayout(layout)
        return widget
    
    def cargar_productos(self):
        """Cargar productos del servidor"""
        try:
            resp = requests.get(f"{API_URL}/productos")
            if resp.status_code == 200:
                productos = resp.json()['datos']
                self.mostrar_productos(productos)
                self.statusBar().showMessage(f"✅ {len(productos)} productos cargados")
        except Exception as e:
            self.statusBar().showMessage(f"❌ Error: {str(e)}")
    
    def mostrar_productos(self, productos):
        """Mostrar productos en tabla"""
        self.tabla_productos.setRowCount(0)
        
        for i, prod in enumerate(productos):
            self.tabla_productos.insertRow(i)
            self.tabla_productos.setItem(i, 0, QTableWidgetItem(str(prod.get('id', ''))))
            self.tabla_productos.setItem(i, 1, QTableWidgetItem(prod.get('codigo_barra', '')))
            self.tabla_productos.setItem(i, 2, QTableWidgetItem(prod.get('nombre', '')))
            self.tabla_productos.setItem(i, 3, QTableWidgetItem(f"${prod.get('precio', 0):.2f}"))
            self.tabla_productos.setItem(i, 4, QTableWidgetItem(str(prod.get('cantidad', 0))))
            self.tabla_productos.setItem(i, 5, QTableWidgetItem(prod.get('pasillo', '')))
            self.tabla_productos.setItem(i, 6, QTableWidgetItem(prod.get('estante', '')))
            self.tabla_productos.setItem(i, 7, QTableWidgetItem(prod.get('proveedor', '')))
    
    def buscar_productos(self):
        """Buscar productos"""
        termino = self.busqueda.text()
        if not termino:
            self.cargar_productos()
            return
        
        try:
            resp = requests.post(f"{API_URL}/productos/buscar", json={'termino': termino})
            if resp.status_code == 200:
                productos = resp.json().get('datos', [])
                self.mostrar_productos(productos)
                self.statusBar().showMessage(f"✅ {len(productos)} resultado(s) encontrados")
        except Exception as e:
            self.statusBar().showMessage(f"❌ Error: {str(e)}")
    
    def agregar_producto(self):
        """Agregar nuevo producto"""
        dialogo = VentanaAgregarProducto(self)
        if dialogo.exec_() == QDialog.Accepted:
            self.cargar_productos()
    
    def editar_producto(self):
        """Editar producto seleccionado"""
        fila = self.tabla_productos.currentRow()
        if fila < 0:
            QMessageBox.warning(self, "⚠️ Advertencia", "Selecciona un producto para editar")
            return
        
        producto_id = int(self.tabla_productos.item(fila, 0).text())
        try:
            resp = requests.get(f"{API_URL}/productos/{producto_id}")
            if resp.status_code == 200:
                producto = resp.json()['datos']
                dialogo = VentanaAgregarProducto(self, producto)
                if dialogo.exec_() == QDialog.Accepted:
                    self.cargar_productos()
        except Exception as e:
            QMessageBox.critical(self, "❌ Error", f"Error: {str(e)}")
    
    def eliminar_producto(self):
        """Eliminar producto seleccionado"""
        fila = self.tabla_productos.currentRow()
        if fila < 0:
            QMessageBox.warning(self, "⚠️ Advertencia", "Selecciona un producto para eliminar")
            return
        
        nombre = self.tabla_productos.item(fila, 2).text()
        respuesta = QMessageBox.question(
            self, 
            "⚠️ Confirmar eliminación",
            f"¿Eliminar '{nombre}'?"
        )
        
        if respuesta == QMessageBox.Yes:
            producto_id = int(self.tabla_productos.item(fila, 0).text())
            try:
                resp = requests.delete(f"{API_URL}/productos/{producto_id}")
                if resp.status_code == 200:
                    QMessageBox.information(self, "✅ Éxito", "Producto eliminado")
                    self.cargar_productos()
            except Exception as e:
                QMessageBox.critical(self, "❌ Error", f"Error: {str(e)}")
    
    def _mostrar_acerca(self):
        """Mostrar diálogo Acerca de"""
        QMessageBox.information(
            self,
            "📋 Acerca de",
            "Sistema de Gestión de Inventario\n"
            "Taller de Repuestos Automotrices\n\n"
            "Versión: 2.0\n"
            "Diseño: Material Design 3\n"
            "© 2026"
        )


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    ventana = VentanaPrincipal()
    ventana.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
