"""
Aplicación de Escritorio - PyQt5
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
    QDialog, QFormLayout, QHeaderView, QMenuBar, QMenu
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QIcon, QColor, QFont
import socketio
from pagos import CarritoCompras, MetodoPago, DetalleVenta
import os

# ============================================================================
# TEMA MATERIAL DESIGN 3 - CLARO (Similar al APK)
# ============================================================================

STYLESHEET = """
    /* COLORES MD3 */
    QMainWindow, QWidget, QDialog {
        background-color: #FFFFFF;
        color: #212121;
    }
    
    /* TABS - Estilo APK */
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
        font-size: 13px;
        font-weight: 500;
    }
    QTabBar::tab:selected {
        background-color: transparent;
        color: #2196F3;
        border-bottom: 3px solid #2196F3;
    }
    QTabBar::tab:hover:!selected {
        background-color: #F5F5F5;
    }
    
    /* BOTONES - Estilo Material Design 3 */
    QPushButton {
        background-color: #2196F3;
        color: #FFFFFF;
        border: none;
        border-radius: 6px;
        padding: 6px 12px;
        font-weight: 600;
        font-size: 11px;
        min-width: 70px;
    }
    QPushButton:hover {
        background-color: #1976D2;
    }
    QPushButton:pressed {
        background-color: #1565C0;
    }
    QPushButton:disabled {
        background-color: #BDBDBD;
        color: #9E9E9E;
    }
    
    /* INPUTS - Estilo Material Design 3 */
    QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
        background-color: #F5F5F5;
        color: #212121;
        border: 1px solid #E0E0E0;
        border-radius: 6px;
        padding: 6px 8px;
        selection-background-color: #2196F3;
        font-size: 11px;
    }
    QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
        background-color: #FFFFFF;
        border: 2px solid #2196F3;
        padding: 9px 11px;
        outline: none;
    }
    
    /* TABLA - Estilo limpio */
    QTableWidget {
        background-color: #FFFFFF;
        alternate-background-color: #F5F5F5;
        gridline-color: #E0E0E0;
        border: 1px solid #E0E0E0;
        border-radius: 4px;
    }
    QTableWidget::item {
        padding: 8px;
        height: 40px;
    }
    QTableWidget::item:selected {
        background-color: #E3F2FD;
        color: #212121;
    }
    QTableWidget::item:hover {
        background-color: #F5F5F5;
    }
    QHeaderView::section {
        background-color: #F5F5F5;
        color: #212121;
        padding: 12px;
        border: none;
        border-bottom: 1px solid #E0E0E0;
        border-right: 1px solid #E0E0E0;
        font-weight: 600;
        font-size: 12px;
        text-align: left;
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
        border-radius: 4px;
        padding: 4px;
    }
    QMenu::item:selected {
        background-color: #E3F2FD;
        color: #2196F3;
    }
    
    /* LABELS */
    QLabel {
        color: #212121;
        font-size: 13px;
        font-weight: 600;
    }
    
    /* DIÁLOGOS */
    QDialog {
        background-color: #FFFFFF;
        color: #212121;
    }
"""

# Configuración
API_URL = "http://localhost:5000/api"
SOCKETIO_URL = "http://localhost:5000"

# Cliente de SocketIO
sio = socketio.Client()


class VentanaAgregarProducto(QDialog):
    """Diálogo para agregar/editar producto"""
    
    def __init__(self, parent=None, producto=None):
        super().__init__(parent)
        self.producto = producto
        titulo = "Nuevo Producto" if not producto else "Editar Producto"
        self.setWindowTitle(titulo)
        self.setGeometry(100, 100, 550, 500)
        self.setModal(True)
        self.init_ui()
    
    def init_ui(self):
        """Inicializar interfaz"""
        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Título
        titulo = QLabel("Nuevo Producto" if not self.producto else "Editar Producto")
        font = titulo.font()
        font.setPointSize(11)
        font.setBold(True)
        titulo.setFont(font)
        layout.addWidget(titulo)
        
        # Campos del formulario
        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        self.codigo_barra = QLineEdit()
        self.codigo_barra.setPlaceholderText("Ej: 123456789012")
        self.nombre = QLineEdit()
        self.nombre.setPlaceholderText("Nombre del producto")
        self.descripcion = QLineEdit()
        self.descripcion.setPlaceholderText("Descripción opcional")
        
        self.precio = QDoubleSpinBox()
        self.precio.setRange(0, 999999)
        self.precio.setSingleStep(0.01)
        self.precio.setDecimals(2)
        
        self.cantidad = QSpinBox()
        self.cantidad.setRange(0, 999999)
        
        self.pasillo = QLineEdit()
        self.pasillo.setPlaceholderText("A, B, C...")
        self.estante = QLineEdit()
        self.estante.setPlaceholderText("1, 2, 3...")
        self.proveedor = QLineEdit()
        self.proveedor.setPlaceholderText("Nombre del proveedor")
        
        form_layout.addRow("Código de Barra:", self.codigo_barra)
        form_layout.addRow("Nombre:", self.nombre)
        form_layout.addRow("Descripción:", self.descripcion)
        form_layout.addRow("Precio ($):", self.precio)
        form_layout.addRow("Cantidad:", self.cantidad)
        form_layout.addRow("Pasillo:", self.pasillo)
        form_layout.addRow("Estante:", self.estante)
        form_layout.addRow("Proveedor:", self.proveedor)
        
        # Si es edición, cargar datos
        if self.producto:
            self.codigo_barra.setText(self.producto['codigo_barra'])
            self.nombre.setText(self.producto['nombre'])
            self.descripcion.setText(self.producto.get('descripcion', ''))
            self.precio.setValue(self.producto['precio'])
            self.cantidad.setValue(self.producto['cantidad'])
            self.pasillo.setText(self.producto.get('pasillo', ''))
            self.estante.setText(self.producto.get('estante', ''))
            self.proveedor.setText(self.producto.get('proveedor', ''))
            self.codigo_barra.setReadOnly(True)
        
        layout.addLayout(form_layout)
        layout.addStretch()
        
        # Botones
        botones = QHBoxLayout()
        botones.setSpacing(12)
        botones.addStretch()
        
        btn_guardar = QPushButton("Guardar")
        btn_cancelar = QPushButton("Cancelar")
        btn_guardar.setMaximumWidth(100)
        btn_cancelar.setMaximumWidth(100)
        
        btn_guardar.clicked.connect(self.guardar)
        btn_cancelar.clicked.connect(self.reject)
        
        botones.addWidget(btn_cancelar)
        botones.addWidget(btn_guardar)
        
        layout.addLayout(botones)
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
                # Editar
                resp = requests.put(
                    f"{API_URL}/productos/{self.producto['id']}",
                    json=datos
                )
            else:
                # Crear
                resp = requests.post(
                    f"{API_URL}/productos",
                    json=datos
                )
            
            if resp.status_code in [200, 201]:
                QMessageBox.information(self, "Éxito", "Producto guardado correctamente")
                self.accept()
            else:
                error = resp.json().get('error', 'Error desconocido')
                QMessageBox.warning(self, "Error", f"No se pudo guardar: {error}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error de conexión: {str(e)}")
    
    def get_datos(self):
        """Obtener datos del formulario"""
        return {
            'codigo_barra': self.codigo_barra.text(),
            'nombre': self.nombre.text(),
            'descripcion': self.descripcion.text(),
            'precio': self.precio.value(),
            'cantidad': self.cantidad.value(),
            'pasillo': self.pasillo.text(),
            'estante': self.estante.text(),
            'proveedor': self.proveedor.text()
        }


class DialogoAgregarVenta(QDialog):
    """Diálogo para seleccionar productos y cantidades para la venta"""
    def __init__(self, productos, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Agregar productos a la venta")
        self.productos = productos
        self.seleccion = []  # [(id, nombre, cantidad, precio)]
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(5)
        self.tabla.setHorizontalHeaderLabels([
            'ID', 'Nombre', 'Precio', 'Stock', 'Cantidad a vender'
        ])
        self.tabla.setRowCount(len(self.productos))
        for i, prod in enumerate(self.productos):
            self.tabla.setItem(i, 0, QTableWidgetItem(str(prod['id'])))
            self.tabla.setItem(i, 1, QTableWidgetItem(prod['nombre']))
            self.tabla.setItem(i, 2, QTableWidgetItem(f"${prod['precio']:.2f}"))
            self.tabla.setItem(i, 3, QTableWidgetItem(str(prod['cantidad'])))
            spin = QSpinBox()
            spin.setRange(0, prod['cantidad'])
            self.tabla.setCellWidget(i, 4, spin)
        layout.addWidget(self.tabla)
        btn_aceptar = QPushButton("Agregar al carrito")
        btn_aceptar.clicked.connect(self.aceptar)
        layout.addWidget(btn_aceptar)
        self.setLayout(layout)

    def aceptar(self):
        self.seleccion = []
        for i in range(self.tabla.rowCount()):
            cantidad = self.tabla.cellWidget(i, 4).value()
            if cantidad > 0:
                prod = self.productos[i]
                self.seleccion.append((prod['id'], prod['nombre'], cantidad, prod['precio']))
        self.accept()


class TabProductos(QWidget):
    """Pestaña de gestión de productos"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.cargar_productos()
    
    def init_ui(self):
        """Inicializar interfaz"""
        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Barra de búsqueda
        busqueda_layout = QHBoxLayout()
        busqueda_layout.setSpacing(6)
        self.busqueda = QLineEdit()
        self.busqueda.setPlaceholderText("Buscar por código, nombre o pasillo...")
        self.busqueda.setMaximumHeight(30)
        btn_buscar = QPushButton("Buscar")
        btn_buscar.setMaximumWidth(100)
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
        btn_agregar = QPushButton("Nuevo Producto")
        btn_editar = QPushButton("Editar")
        btn_eliminar = QPushButton("Eliminar")
        btn_actualizar = QPushButton("Actualizar")
        
        for btn in [btn_agregar, btn_editar, btn_eliminar, btn_actualizar]:
            pass
        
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
            
            # Colorear si hay bajo stock
            cantidad = prod['cantidad']
            item_cantidad = QTableWidgetItem(str(cantidad))
            if cantidad < 5:
                item_cantidad.setBackground(QColor(255, 200, 200))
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
            resp = requests.post(
                f"{API_URL}/productos/buscar",
                json={'termino': termino}
            )
            if resp.status_code == 200:
                productos = resp.json()['datos']
                self.mostrar_productos(productos)
        except Exception as e:
            print(f"Error en búsqueda: {e}")
    
    def agregar_producto(self):
        """Agregar nuevo producto"""
        dialogo = VentanaAgregarProducto(self)
        if dialogo.exec() == QDialog.Accepted:
            self.cargar_productos()
    
    def editar_producto(self):
        """Editar producto seleccionado"""
        fila = self.tabla.currentRow()
        if fila < 0:
            QMessageBox.warning(self, "Advertencia", "Selecciona un producto")
            return
        
        producto_id = int(self.tabla.item(fila, 0).text())
        
        try:
            resp = requests.get(f"{API_URL}/productos/{producto_id}")
            if resp.status_code == 200:
                producto = resp.json()['datos']
                dialogo = VentanaAgregarProducto(self, producto)
                if dialogo.exec() == QDialog.Accepted:
                    self.cargar_productos()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al cargar producto: {e}")
    
    def eliminar_producto(self):
        """Eliminar producto"""
        fila = self.tabla.currentRow()
        if fila < 0:
            QMessageBox.warning(self, "Advertencia", "Selecciona un producto")
            return
        
        producto_id = int(self.tabla.item(fila, 0).text())
        nombre = self.tabla.item(fila, 2).text()
        
        resp = QMessageBox.question(
            self,
            "Confirmar eliminación",
            f"¿Eliminar producto '{nombre}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if resp == QMessageBox.Yes:
            try:
                resultado = requests.delete(f"{API_URL}/productos/{producto_id}")
                if resultado.status_code == 200:
                    QMessageBox.information(self, "Éxito", "Producto eliminado")
                    self.cargar_productos()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error al eliminar: {e}")


class TabVentas(QWidget):
    """Pestaña de gestión de ventas"""
    def __init__(self):
        super().__init__()
        self.carrito = CarritoCompras()
        self.init_ui()
        self.cargar_historial()

    def init_ui(self):
        layout = QVBoxLayout()
        # Tabla de carrito
        self.tabla_carrito = QTableWidget()
        self.tabla_carrito.setColumnCount(4)
        self.tabla_carrito.setHorizontalHeaderLabels([
            'ID', 'Nombre', 'Cantidad', 'Subtotal'
        ])
        self.tabla_carrito.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        # Botones de acciones
        btn_agregar = QPushButton("Agregar producto")
        btn_quitar = QPushButton("Quitar producto")
        btn_cobrar = QPushButton("Cobrar venta")
        btn_agregar.clicked.connect(self.agregar_producto)
        btn_quitar.clicked.connect(self.quitar_producto)
        btn_cobrar.clicked.connect(self.cobrar_venta)
        botones = QHBoxLayout()
        botones.addWidget(btn_agregar)
        botones.addWidget(btn_quitar)
        botones.addWidget(btn_cobrar)
        # Historial de ventas
        self.tabla_historial = QTableWidget()
        self.tabla_historial.setColumnCount(5)
        self.tabla_historial.setHorizontalHeaderLabels([
            'Fecha', 'Cliente', 'Total', 'Método', 'Productos'
        ])
        self.tabla_historial.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(QLabel("Carrito de compras"))
        layout.addWidget(self.tabla_carrito)
        layout.addLayout(botones)
        layout.addWidget(QLabel("Historial de ventas"))
        layout.addWidget(self.tabla_historial)
        self.setLayout(layout)
        self.actualizar_tabla_carrito()

    def agregar_producto(self):
        # Obtener productos reales del inventario
        try:
            resp = requests.get(f"{API_URL}/productos")
            if resp.status_code == 200:
                productos = resp.json()['datos']
                dialogo = DialogoAgregarVenta(productos, self)
                if dialogo.exec() == QDialog.Accepted:
                    for prod_id, nombre, cantidad, precio in dialogo.seleccion:
                        self.carrito.agregar_producto(prod_id, nombre, cantidad, precio)
                    self.actualizar_tabla_carrito()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo cargar productos: {e}")

    def quitar_producto(self):
        fila = self.tabla_carrito.currentRow()
        if fila < 0:
            return
        producto_id = int(self.tabla_carrito.item(fila, 0).text())
        self.carrito.eliminar_producto(producto_id)
        self.actualizar_tabla_carrito()

    def cobrar_venta(self):
        if not self.carrito.detalles:
            QMessageBox.warning(self, "Carrito vacío", "Agrega productos antes de cobrar")
            return
        venta = {
            'fecha': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'cliente': self.carrito.cliente,
            'total': sum(d.subtotal for d in self.carrito.detalles),
            'metodo': self.carrito.metodo_pago.value,
            'productos': [d.to_dict() for d in self.carrito.detalles]
        }
        self.guardar_venta(venta)
        # Actualizar inventario en el backend correctamente
        for d in self.carrito.detalles:
            try:
                # Obtener producto actual
                resp = requests.get(f"{API_URL}/productos/{d.producto_id}")
                if resp.status_code == 200:
                    producto = resp.json()['datos']
                    nueva_cantidad = max(0, producto['cantidad'] - d.cantidad)
                    requests.put(f"{API_URL}/productos/{d.producto_id}", json={"cantidad": nueva_cantidad})
            except Exception as e:
                print(f"Error actualizando inventario: {e}")
        self.carrito = CarritoCompras()
        self.actualizar_tabla_carrito()
        self.cargar_historial()
        QMessageBox.information(self, "Venta registrada", "La venta se ha guardado correctamente")

    def guardar_venta(self, venta):
        archivo = os.path.join(os.path.dirname(__file__), 'ventas.json')
        ventas = []
        if os.path.exists(archivo):
            with open(archivo, 'r') as f:
                ventas = json.load(f)
        ventas.append(venta)
        with open(archivo, 'w') as f:
            json.dump(ventas, f, indent=2)

    def cargar_historial(self):
        archivo = os.path.join(os.path.dirname(__file__), 'ventas.json')
        ventas = []
        if os.path.exists(archivo):
            with open(archivo, 'r') as f:
                ventas = json.load(f)
        self.tabla_historial.setRowCount(0)
        for i, v in enumerate(ventas):
            self.tabla_historial.insertRow(i)
            self.tabla_historial.setItem(i, 0, QTableWidgetItem(v['fecha']))
            self.tabla_historial.setItem(i, 1, QTableWidgetItem(v['cliente']))
            self.tabla_historial.setItem(i, 2, QTableWidgetItem(f"${v['total']:.2f}"))
            self.tabla_historial.setItem(i, 3, QTableWidgetItem(v['metodo']))
            self.tabla_historial.setItem(i, 4, QTableWidgetItem(str(len(v['productos']))))

    def actualizar_tabla_carrito(self):
        self.tabla_carrito.setRowCount(0)
        for i, d in enumerate(self.carrito.detalles):
            self.tabla_carrito.insertRow(i)
            self.tabla_carrito.setItem(i, 0, QTableWidgetItem(str(d.producto_id)))
            self.tabla_carrito.setItem(i, 1, QTableWidgetItem(d.nombre_producto))
            self.tabla_carrito.setItem(i, 2, QTableWidgetItem(str(d.cantidad)))
            self.tabla_carrito.setItem(i, 3, QTableWidgetItem(f"${d.subtotal:.2f}"))


class VentanaPrincipal(QMainWindow):
    """Ventana principal de la aplicación"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Inventario - Taller de Repuestos")
        self.setGeometry(100, 100, 1200, 700)
        
        # Intentar conectar a servidor
        self.conectar_servidor()
        
        self.init_ui()
    
    def init_ui(self):
        """Inicializar interfaz principal"""
        # Widget central
        central = QWidget()
        layout = QVBoxLayout()
        
        # Crear tabs
        self.tabs = QTabWidget()
        self.tab_productos = TabProductos()
        self.tab_ventas = TabVentas()
        self.tabs.addTab(self.tab_productos, "Productos")
        self.tabs.addTab(self.tab_ventas, "Ventas")
        # Aquí irán más tabs (Facturas, Reportes, etc.)
        
        layout.addWidget(self.tabs)
        central.setLayout(layout)
        self.setCentralWidget(central)
        
        # Menú
        self.crear_menu()
    
    def crear_menu(self):
        """Crear menú principal"""
        menubar = self.menuBar()
        
        # Menú Archivo
        menu_archivo = menubar.addMenu("Archivo")
        accion_salir = menu_archivo.addAction("Salir")
        accion_salir.triggered.connect(self.close)
        
        # Menú Ayuda
        menu_ayuda = menubar.addMenu("Ayuda")
        accion_acerca = menu_ayuda.addAction("Acerca de")
        accion_acerca.triggered.connect(self.mostrar_acerca)
    
    def mostrar_acerca(self):
        """Mostrar diálogo acerca de"""
        QMessageBox.information(
            self,
            "Acerca de",
            "Sistema de Gestión de Inventario\nv1.0\n\n"
            "Para usar esta aplicación, asegúrate de que:\n"
            "1. El servidor Flask esté corriendo en puerto 5000\n"
            "2. PostgreSQL esté activo\n"
            "3. Tengas conexión de red"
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
            print(f"Asegúrate de que está corriendo en {API_URL}")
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
