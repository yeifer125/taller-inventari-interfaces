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
        
        self.valor_label = QLabel(valor)
        valor_font = self.valor_label.font()
        valor_font.setPointSize(12)
        valor_font.setBold(True)
        self.valor_label.setFont(valor_font)
        self.valor_label.setStyleSheet(f"color: {color};")
        
        texto_box.addWidget(titulo_label)
        texto_box.addWidget(self.valor_label)
        
        layout.addWidget(icon_box)
        layout.addLayout(texto_box)
        layout.addStretch()
        
        self.setLayout(layout)


class VentanaProducto(QDialog):
    """Diálogo para agregar/editar producto"""
    def __init__(self, parent=None, producto=None):
        super().__init__(parent)
        self.producto = producto
        titulo = "Nuevo Producto" if not producto else "Editar Producto"
        self.setWindowTitle(titulo)
        self.setGeometry(100, 100, 500, 500)
        self.setModal(True)
        self.init_ui()
    
    def init_ui(self):
        """Inicializar interfaz"""
        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(16, 16, 16, 16)
        
        # Título
        titulo = QLabel("Nuevo Producto" if not self.producto else "Editar Producto")
        font = titulo.font()
        font.setPointSize(12)
        font.setBold(True)
        titulo.setFont(font)
        layout.addWidget(titulo)
        
        # Formulario
        form = QFormLayout()
        form.setSpacing(10)
        
        self.codigo = QLineEdit()
        self.codigo.setPlaceholderText("Ej: 123456789012")
        self.nombre = QLineEdit()
        self.nombre.setPlaceholderText("Nombre del producto")
        self.descripcion = QLineEdit()
        self.descripcion.setPlaceholderText("Descripción (opcional)")
        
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
        
        form.addRow("Código:", self.codigo)
        form.addRow("Nombre:", self.nombre)
        form.addRow("Descripción:", self.descripcion)
        form.addRow("Precio:", self.precio)
        form.addRow("Cantidad:", self.cantidad)
        form.addRow("Pasillo:", self.pasillo)
        form.addRow("Estante:", self.estante)
        form.addRow("Proveedor:", self.proveedor)
        
        layout.addLayout(form)
        
        # Si es edición, cargar datos
        if self.producto:
            self.codigo.setText(self.producto['codigo_barra'])
            self.nombre.setText(self.producto['nombre'])
            self.descripcion.setText(self.producto.get('descripcion', ''))
            self.precio.setValue(self.producto['precio'])
            self.cantidad.setValue(self.producto['cantidad'])
            self.pasillo.setText(self.producto.get('pasillo', ''))
            self.estante.setText(self.producto.get('estante', ''))
            self.proveedor.setText(self.producto.get('proveedor', ''))
            self.codigo.setReadOnly(True)
        
        # Botones
        layout.addStretch()
        botones = QHBoxLayout()
        botones.setSpacing(10)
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
        if not self.nombre.text():
            QMessageBox.warning(self, "Error", "El nombre es requerido")
            return
        
        datos = {
            'codigo_barra': self.codigo.text(),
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
                mensaje = "Producto actualizado"
            else:
                resp = requests.post(f"{API_URL}/productos", json=datos)
                mensaje = "Producto creado"
            
            if resp.status_code in [200, 201]:
                QMessageBox.information(self, "Éxito", mensaje)
                self.accept()
            else:
                error = resp.json().get('error', 'Error desconocido')
                QMessageBox.warning(self, "Error", f"No se pudo guardar: {error}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error de conexión: {str(e)}")


class HomeTab(QWidget):
    """Pestaña de inicio con estadísticas"""
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.cargar_estadisticas()
        
        # Auto-refresh estadísticas cada 10 segundos
        self.timer_estadisticas = QTimer()
        self.timer_estadisticas.timeout.connect(self.cargar_estadisticas)
        self.timer_estadisticas.start(10000)  # 10 segundos
    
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
        
        btn_nuevo_prod.clicked.connect(self.nuevo_producto)
        btn_nueva_factura.clicked.connect(self.nueva_factura)
        btn_buscar.clicked.connect(self.abrir_tab_productos)
        btn_reportes.clicked.connect(self.ver_reportes)
        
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
    
    def nuevo_producto(self):
        """Abrir diálogo para crear nuevo producto"""
        dialogo = VentanaProducto(self)
        if dialogo.exec() == QDialog.Accepted:
            self.cargar_estadisticas()
    
    def nueva_factura(self):
        """Abrir pestaña de facturas"""
        ventana_principal = self.window()
        if hasattr(ventana_principal, 'tabs'):
            ventana_principal.tabs.setCurrentIndex(2)  # Facturas tab
    
    def abrir_tab_productos(self):
        """Abrir pestaña de productos"""
        ventana_principal = self.window()
        if hasattr(ventana_principal, 'tabs'):
            ventana_principal.tabs.setCurrentIndex(1)
    
    def ver_reportes(self):
        """Abrir pestaña de reportes"""
        ventana_principal = self.window()
        if hasattr(ventana_principal, 'tabs'):
            ventana_principal.tabs.setCurrentIndex(3)  # Reportes tab
            # Recargar datos
            if hasattr(ventana_principal, 'tab_reportes'):
                ventana_principal.tab_reportes.cargar_datos()
    
    def cargar_estadisticas(self):
        """Cargar estadísticas del servidor"""
        try:
            resp = requests.get(f"{API_URL}/estadisticas")
            if resp.status_code == 200:
                datos = resp.json()['datos']
                self.tarjeta_productos.valor_label.setText(f"{datos.get('total_productos', 0)}")
                self.tarjeta_bajo_stock.valor_label.setText(f"{datos.get('productos_bajo_stock', 0)}")
                self.tarjeta_facturas.valor_label.setText(f"{datos.get('total_facturas', 0)}")
                ventas = datos.get('ventas_mes', 0)
                self.tarjeta_ventas.valor_label.setText(f"${ventas:.2f}")
        except Exception as e:
            print(f"Error al cargar estadísticas: {e}")


class FacturasTab(QWidget):
    """Pestaña de crear facturas - Diseño similar al APK"""
    
    def __init__(self):
        super().__init__()
        self.productos_seleccionados = []
        self.productos_disponibles = []
        self.init_ui()
        self.cargar_productos()
        
        # Auto-refresh productos disponibles cada 7 segundos
        self.timer_productos = QTimer()
        self.timer_productos.timeout.connect(self.cargar_productos_auto)
        self.timer_productos.start(7000)  # 7 segundos
        
        # Escuchar cambios de productos
        try:
            sio.on('producto_actualizado', self.cargar_productos)
            sio.on('producto_creado', self.cargar_productos)
        except:
            pass
    
    def cargar_productos_auto(self):
        """Auto-refresh silencioso de productos"""
        try:
            self.actualizar_combo_productos()
        except:
            pass  # Error silencioso
    
    def init_ui(self):
        """Inicializar interfaz"""
        layout = QHBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        # Panel izquierdo: formulario y selector de productos
        panel_izq = QVBoxLayout()
        panel_izq.setSpacing(12)
        
        # Cliente
        cliente_label = QLabel("Cliente")
        self.cliente = QLineEdit()
        self.cliente.setPlaceholderText("Nombre del cliente (opcional)")
        cliente_label.setStyleSheet("font-weight: bold;")
        panel_izq.addWidget(cliente_label)
        panel_izq.addWidget(self.cliente)
        
        # Método de pago
        pago_label = QLabel("Método de Pago")
        self.metodo_pago = QComboBox()
        self.metodo_pago.addItems(["Efectivo", "Tarjeta", "Transferencia", "Cheque"])
        pago_label.setStyleSheet("font-weight: bold;")
        panel_izq.addWidget(pago_label)
        panel_izq.addWidget(self.metodo_pago)
        
        # Notas
        notas_label = QLabel("Notas")
        self.notas = QLineEdit()
        self.notas.setPlaceholderText("Observaciones (opcional)")
        notas_label.setStyleSheet("font-weight: bold;")
        panel_izq.addWidget(notas_label)
        panel_izq.addWidget(self.notas)
        
        # Selector de productos
        selector_label = QLabel("Agregar Productos")
        self.combo_productos = QComboBox()
        btn_agregar_prod = QPushButton("Agregar")
        btn_agregar_prod.clicked.connect(self.agregar_producto_a_factura)
        selector_label.setStyleSheet("font-weight: bold;")
        
        panel_izq.addWidget(selector_label)
        selector_layout = QHBoxLayout()
        selector_layout.addWidget(self.combo_productos)
        selector_layout.addWidget(btn_agregar_prod)
        panel_izq.addLayout(selector_layout)
        
        panel_izq.addStretch()
        
        # Panel derecho: tabla y totales
        panel_der = QVBoxLayout()
        panel_der.setSpacing(12)
        
        # Tabla de productos seleccionados
        tabla_label = QLabel("Productos Seleccionados")
        tabla_label.setStyleSheet("font-weight: bold;")
        panel_der.addWidget(tabla_label)
        
        self.tabla_factura = QTableWidget()
        self.tabla_factura.setColumnCount(5)
        self.tabla_factura.setHorizontalHeaderLabels(['Producto', 'Precio', 'Cant.', 'Subtotal', 'Eliminar'])
        self.tabla_factura.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabla_factura.setMaximumHeight(200)
        panel_der.addWidget(self.tabla_factura)
        
        # Totales
        totales_frame = QFrame()
        totales_frame.setStyleSheet("""
            QFrame {
                background-color: #F5F5F5;
                border: 1px solid #E0E0E0;
                border-radius: 6px;
            }
        """)
        totales_layout = QFormLayout()
        totales_layout.setSpacing(8)
        
        self.label_subtotal = QLabel("$0.00")
        self.label_subtotal.setStyleSheet("font-weight: bold;")
        self.label_impuesto = QLabel("$0.00")
        self.label_total = QLabel("$0.00")
        self.label_total.setStyleSheet("font-weight: bold; color: #2196F3; font-size: 14px;")
        
        totales_layout.addRow("Subtotal:", self.label_subtotal)
        totales_layout.addRow("Impuesto (16%):", self.label_impuesto)
        totales_layout.addRow("Total:", self.label_total)
        
        totales_frame.setLayout(totales_layout)
        panel_der.addWidget(totales_frame)
        
        # Botones
        botones_layout = QHBoxLayout()
        btn_guardar = QPushButton("Guardar Factura")
        btn_limpiar = QPushButton("Limpiar")
        btn_guardar.clicked.connect(self.guardar_factura)
        btn_limpiar.clicked.connect(self.limpiar_factura)
        botones_layout.addWidget(btn_limpiar)
        botones_layout.addWidget(btn_guardar)
        panel_der.addLayout(botones_layout)
        
        # Agregar paneles a layout principal
        layout.addLayout(panel_izq, 1)
        layout.addLayout(panel_der, 1)
        
        self.setLayout(layout)
    
    def cargar_productos(self):
        """Cargar productos disponibles"""
        try:
            resp = requests.get(f"{API_URL}/productos")
            if resp.status_code == 200:
                self.productos_disponibles = resp.json()['datos']
                self.actualizar_combo_productos()
        except Exception as e:
            print(f"Error al cargar productos: {e}")
    
    def actualizar_combo_productos(self):
        """Actualizar combobox con productos"""
        self.combo_productos.clear()
        for prod in self.productos_disponibles:
            self.combo_productos.addItem(f"{prod['nombre']} (${prod['precio']:.2f})", prod['id'])
    
    def agregar_producto_a_factura(self):
        """Agregar producto a la factura"""
        if not self.productos_disponibles:
            QMessageBox.warning(self, "Error", "No hay productos disponibles")
            return
        
        producto_id = self.combo_productos.currentData()
        producto = next((p for p in self.productos_disponibles if p['id'] == producto_id), None)
        
        if not producto:
            return
        
        # Buscar si ya existe en la tabla
        existe = False
        for i in range(self.tabla_factura.rowCount()):
            if int(self.tabla_factura.item(i, 0).text().split('|')[0]) == producto_id:
                cantidad = int(self.tabla_factura.cellWidget(i, 2).value())
                if cantidad < producto['cantidad']:
                    self.tabla_factura.cellWidget(i, 2).setValue(cantidad + 1)
                else:
                    QMessageBox.warning(self, "Stock", f"Stock insuficiente. Disponible: {producto['cantidad']}")
                existe = True
                break
        
        if not existe:
            row = self.tabla_factura.rowCount()
            self.tabla_factura.insertRow(row)
            
            # Producto
            self.tabla_factura.setItem(row, 0, QTableWidgetItem(f"{producto_id}|{producto['nombre']}"))
            
            # Precio
            precio = QTableWidgetItem(f"${producto['precio']:.2f}")
            precio.setData(Qt.UserRole, producto['precio'])
            self.tabla_factura.setItem(row, 1, precio)
            
            # Cantidad
            spin = QSpinBox()
            spin.setRange(1, producto['cantidad'])
            spin.setValue(1)
            spin.setMaximumWidth(60)
            spin.valueChanged.connect(self.actualizar_totales)
            self.tabla_factura.setCellWidget(row, 2, spin)
            
            # Subtotal (será calculado)
            self.tabla_factura.setItem(row, 3, QTableWidgetItem(f"${producto['precio']:.2f}"))
            
            # Eliminar
            btn_eliminar = QPushButton("X")
            btn_eliminar.setMaximumWidth(40)
            btn_eliminar.clicked.connect(lambda: self.eliminar_fila_tabla(row))
            self.tabla_factura.setCellWidget(row, 4, btn_eliminar)
        
        self.actualizar_totales()
    
    def eliminar_fila_tabla(self, row):
        """Eliminar fila de la tabla"""
        self.tabla_factura.removeRow(row)
        self.actualizar_totales()
    
    def actualizar_totales(self):
        """Actualizar cálculo de totales"""
        subtotal = 0.0
        
        for i in range(self.tabla_factura.rowCount()):
            precio = float(self.tabla_factura.item(i, 1).text().replace("$", ""))
            cantidad = self.tabla_factura.cellWidget(i, 2).value()
            subtotal_fila = precio * cantidad
            self.tabla_factura.setItem(i, 3, QTableWidgetItem(f"${subtotal_fila:.2f}"))
            subtotal += subtotal_fila
        
        impuesto = subtotal * 0.16
        total = subtotal + impuesto
        
        self.label_subtotal.setText(f"${subtotal:.2f}")
        self.label_impuesto.setText(f"${impuesto:.2f}")
        self.label_total.setText(f"${total:.2f}")
    
    def guardar_factura(self):
        """Guardar factura en el servidor"""
        if self.tabla_factura.rowCount() == 0:
            QMessageBox.warning(self, "Error", "Agrega al menos un producto")
            return
        
        # Recopilar detalles
        detalles = []
        for i in range(self.tabla_factura.rowCount()):
            prod_id = int(self.tabla_factura.item(i, 0).text().split('|')[0])
            cantidad = self.tabla_factura.cellWidget(i, 2).value()
            precio = float(self.tabla_factura.item(i, 1).text().replace("$", ""))
            
            detalles.append({
                'producto_id': prod_id,
                'cantidad': cantidad,
                'precio_unitario': precio
            })
        
        datos = {
            'cliente': self.cliente.text() or 'Consumidor Final',
            'metodo_pago': self.metodo_pago.currentText().lower(),
            'notas': self.notas.text(),
            'detalles': detalles
        }
        
        try:
            print(f"📤 POST a: {API_URL}/facturas/nueva")
            print(f"📋 Datos: {datos}")
            resp = requests.post(f"{API_URL}/facturas/nueva", json=datos, timeout=5)
            print(f"📥 Status: {resp.status_code}")
            print(f"📥 Response text: {resp.text[:300]}")
            
            if resp.status_code in [200, 201]:
                try:
                    resultado = resp.json()
                    numero = resultado.get('datos', {}).get('numero_factura', 'OK')
                    QMessageBox.information(self, "Éxito", f"Factura creada: {numero}")
                    self.limpiar_factura()
                except Exception as je:
                    print(f"❌ Error al parsear JSON: {je}")
                    QMessageBox.warning(self, "Error JSON", f"No se pudo parsear respuesta: {str(je)}\n\nRespuesta: {resp.text[:200]}")
            else:
                try:
                    error = resp.json().get('error', 'Error desconocido')
                except:
                    error = resp.text[:200]
                QMessageBox.warning(self, "Error", f"Status: {resp.status_code}\n{error}")
        except requests.exceptions.Timeout:
            QMessageBox.critical(self, "Error", "⏱️ Timeout: El servidor tardó demasiado")
        except requests.exceptions.ConnectionError as ce:
            QMessageBox.critical(self, "Error", f"❌ No hay conexión: {str(ce)}")
        except Exception as e:
            print(f"❌ Excepción: {type(e).__name__}: {str(e)}")
            QMessageBox.critical(self, "Error", f"Error: {type(e).__name__}\n{str(e)}")
    
    def limpiar_factura(self):
        """Limpiar formulario"""
        self.cliente.clear()
        self.notas.clear()
        self.metodo_pago.setCurrentIndex(0)
        self.tabla_factura.setRowCount(0)
        self.actualizar_totales()


class ReportesTab(QWidget):
    """Pestaña de reportes - Estadísticas, Inventario y Facturas"""
    
    def __init__(self):
        super().__init__()
        self.estadisticas = {}
        self.productos = []
        self.facturas = []
        self.tab_seleccionada = "estadisticas"
        self.init_ui()
        self.cargar_datos()
        
        # Auto-refresh reportes cada 15 segundos
        self.timer_reportes = QTimer()
        self.timer_reportes.timeout.connect(self.cargar_datos_auto)
        self.timer_reportes.start(15000)  # 15 segundos
    
    def cargar_datos_auto(self):
        """Auto-refresh silencioso de reportes"""
        try:
            self.cargar_datos()
        except:
            pass  # Error silencioso
    
    def init_ui(self):
        """Inicializar interfaz"""
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)
        
        # Botones de pestañas
        tabs_layout = QHBoxLayout()
        
        btn_stats = QPushButton("📈 Estadísticas")
        btn_stats.clicked.connect(lambda: self.cambiar_tab("estadisticas"))
        btn_stats.setMaximumWidth(150)
        
        btn_inv = QPushButton("📦 Inventario")
        btn_inv.clicked.connect(lambda: self.cambiar_tab("inventario"))
        btn_inv.setMaximumWidth(150)
        
        btn_fact = QPushButton("💰 Facturas")
        btn_fact.clicked.connect(lambda: self.cambiar_tab("facturas"))
        btn_fact.setMaximumWidth(150)
        
        self.botones_tab = {
            "estadisticas": btn_stats,
            "inventario": btn_inv,
            "facturas": btn_fact
        }
        
        tabs_layout.addWidget(btn_stats)
        tabs_layout.addWidget(btn_inv)
        tabs_layout.addWidget(btn_fact)
        tabs_layout.addStretch()
        
        layout.addLayout(tabs_layout)
        layout.addSpacing(12)
        
        # Área de contenido
        self.content_layout = QVBoxLayout()
        layout.addLayout(self.content_layout)
        layout.addStretch()
        
        self.setLayout(layout)
    
    def cambiar_tab(self, tab_id):
        """Cambiar a una pestaña diferente"""
        self.tab_seleccionada = tab_id
        
        # Actualizar estilos de botones
        for tab, btn in self.botones_tab.items():
            if tab == tab_id:
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #2196F3;
                        color: white;
                        border: none;
                        border-radius: 4px;
                        padding: 8px;
                        font-weight: bold;
                    }
                """)
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #F5F5F5;
                        color: black;
                        border: 1px solid #E0E0E0;
                        border-radius: 4px;
                        padding: 8px;
                    }
                """)
        
        # Actualizar contenido
        self.mostrar_contenido()
    
    def cargar_datos(self):
        """Cargar datos del servidor"""
        try:
            # Estadísticas
            resp = requests.get(f"{API_URL}/estadisticas", timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                # Manejar ambas estructuras posibles
                self.estadisticas = data.get('datos', data) if 'datos' in data else data
                print(f"📊 Estadísticas cargadas: {self.estadisticas}")
        except Exception as e:
            print(f"❌ Error cargando estadísticas: {e}")
            self.estadisticas = {}
        
        try:
            # Productos
            resp = requests.get(f"{API_URL}/productos", timeout=5)
            if resp.status_code == 200:
                self.productos = resp.json().get('datos', [])
                print(f"📦 Productos cargados: {len(self.productos)}")
        except Exception as e:
            print(f"❌ Error cargando productos: {e}")
            self.productos = []
        
        try:
            # Facturas
            resp = requests.get(f"{API_URL}/facturas", timeout=5)
            if resp.status_code == 200:
                todas = resp.json().get('datos', [])
                self.facturas = list(reversed(todas))  # TODAS las facturas
                print(f"💰 Facturas cargadas: {len(self.facturas)} (todas)")
        except Exception as e:
            print(f"❌ Error cargando facturas: {e}")
            self.facturas = []
        
        self.mostrar_contenido()
    
    def mostrar_contenido(self):
        """Mostrar contenido según la pestaña seleccionada"""
        # Limpiar layout de forma segura
        try:
            while self.content_layout.count() > 0:
                item = self.content_layout.takeAt(0)
                if item is not None:
                    widget = item.widget()
                    if widget is not None:
                        widget.deleteLater()
                    else:
                        # Si es un layout, limpiar recursivamente
                        layout = item.layout()
                        if layout is not None:
                            while layout.count():
                                subitem = layout.takeAt(0)
                                if subitem:
                                    subwidget = subitem.widget()
                                    if subwidget is not None:
                                        subwidget.deleteLater()
        except Exception as e:
            print(f"Error limpiando layout: {e}")
        
        if self.tab_seleccionada == "estadisticas":
            self.mostrar_estadisticas()
        elif self.tab_seleccionada == "inventario":
            self.mostrar_inventario()
        elif self.tab_seleccionada == "facturas":
            self.mostrar_facturas()
    
    def mostrar_estadisticas(self):
        """Mostrar tarjetas de estadísticas"""
        titulo = QLabel("📊 Resumen General")
        titulo.setStyleSheet("font-weight: bold; font-size: 16px;")
        self.content_layout.addWidget(titulo)
        
        # Obtener valores de forma segura
        total_prod = self.estadisticas.get('total_productos', 0) if self.estadisticas else 0
        bajo_stock = self.estadisticas.get('productos_bajo_stock', 0) if self.estadisticas else 0
        total_fact = self.estadisticas.get('total_facturas', 0) if self.estadisticas else 0
        ventas_mes = self.estadisticas.get('ventas_mes', 0) if self.estadisticas else 0
        
        print(f"Datos estadísticas: prod={total_prod}, bajo={bajo_stock}, fact={total_fact}, ventas={ventas_mes}")
        
        datos = [
            ("📦 Total Productos", f"{total_prod}", "#2196F3"),
            ("⚠️ Bajo Stock", f"{bajo_stock}", "#FF9800"),
            ("📄 Total Facturas", f"{total_fact}", "#4CAF50"),
            ("💰 Ventas Mes", f"${ventas_mes:.2f}", "#9C27B0")
        ]
        
        grid = QGridLayout()
        grid.setSpacing(12)
        
        for i, (titulo, valor, color) in enumerate(datos):
            tarjeta = self.crear_tarjeta_stats(titulo, valor, color)
            grid.addWidget(tarjeta, i // 2, i % 2)
        
        self.content_layout.addLayout(grid)
    
    def crear_tarjeta_stats(self, titulo, valor, color):
        """Crear una tarjeta de estadística"""
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                padding: 16px;
            }}
        """)
        
        layout = QHBoxLayout()
        
        # Icono/color
        icon_label = QLabel(titulo.split()[0])
        icon_label.setStyleSheet(f"""
            color: {color};
            font-size: 24px;
            font-weight: bold;
            min-width: 40px;
            min-height: 40px;
        """)
        
        # Texto
        text_layout = QVBoxLayout()
        titulo_label = QLabel(titulo.split(maxsplit=1)[1] if len(titulo.split()) > 1 else titulo)
        titulo_label.setStyleSheet("color: #666; font-size: 12px;")
        valor_label = QLabel(valor)
        valor_label.setStyleSheet(f"font-size: 20px; font-weight: bold; color: {color};")
        
        text_layout.addWidget(titulo_label)
        text_layout.addWidget(valor_label)
        
        layout.addWidget(icon_label, alignment=Qt.AlignCenter)
        layout.addLayout(text_layout)
        layout.addStretch()
        
        frame.setLayout(layout)
        return frame
    
    def mostrar_inventario(self):
        """Mostrar productos con bajo stock"""
        titulo = QLabel("🏢 Estado del Inventario")
        titulo.setStyleSheet("font-weight: bold; font-size: 16px;")
        self.content_layout.addWidget(titulo)
        
        bajo_stock = [p for p in self.productos if p.get('cantidad', 0) < 5]
        
        if not bajo_stock:
            msg = QLabel("✅ Todos los productos tienen stock suficiente")
            msg.setAlignment(Qt.AlignCenter)
            msg.setStyleSheet("color: #4CAF50; font-size: 14px; padding: 32px;")
            self.content_layout.addWidget(msg)
        else:
            # Tabla
            tabla = QTableWidget()
            tabla.setColumnCount(4)
            tabla.setHorizontalHeaderLabels(['Producto', 'Stock', 'Código', 'Precio'])
            tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            tabla.setMaximumHeight(300)
            
            for i, prod in enumerate(bajo_stock):
                tabla.insertRow(i)
                tabla.setItem(i, 0, QTableWidgetItem(prod.get('nombre', '')))
                stock_item = QTableWidgetItem(str(prod.get('cantidad', 0)))
                stock_item.setBackground(QColor("#FFE0E0"))
                tabla.setItem(i, 1, stock_item)
                tabla.setItem(i, 2, QTableWidgetItem(prod.get('codigo_barra', '')))
                tabla.setItem(i, 3, QTableWidgetItem(f"${prod.get('precio', 0):.2f}"))
            
            self.content_layout.addWidget(tabla)
    
    def mostrar_facturas(self):
        """Mostrar historial completo de facturas"""
        titulo = QLabel(f"📋 Historial de Facturas ({len(self.facturas)} total)")
        titulo.setStyleSheet("font-weight: bold; font-size: 16px; margin-bottom: 12px;")
        self.content_layout.addWidget(titulo)
        
        if not self.facturas:
            msg = QLabel("📭 No hay facturas registradas")
            msg.setAlignment(Qt.AlignCenter)
            msg.setStyleSheet("color: #999; font-size: 14px; padding: 32px;")
            self.content_layout.addWidget(msg)
        else:
            # Tabla con scroll - EXPANDIDA
            tabla = QTableWidget()
            tabla.setColumnCount(4)
            tabla.setHorizontalHeaderLabels(['Factura', 'Cliente', 'Total', 'Método'])
            tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            tabla.setAlternatingRowColors(True)
            tabla.setMinimumHeight(400)  # Reducido: 400px
            tabla.setMinimumWidth(900)   # NUEVO: ancho mínimo
            tabla.setRowHeight(0, 32)    # Altura de filas más grande
            
            for i, fact in enumerate(self.facturas):
                tabla.insertRow(i)
                tabla.setRowHeight(i, 32)  # Filas más altas para mejor lectura
                tabla.setItem(i, 0, QTableWidgetItem(fact.get('numero_factura', 'N/A')))
                tabla.setItem(i, 1, QTableWidgetItem(fact.get('cliente', 'Consumidor Final')))
                total_item = QTableWidgetItem(f"${fact.get('total', 0):.2f}")
                total_item.setForeground(QColor("#4CAF50"))
                tabla.setItem(i, 2, total_item)
                tabla.setItem(i, 3, QTableWidgetItem(fact.get('metodo_pago', '').upper()))
            
            # Agregar tabla con scroll - MÁS GRANDE
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setWidget(tabla)
            scroll.setMinimumHeight(450)  # Reducido: 450px
            scroll.setStyleSheet("""
                QScrollArea {
                    border: 1px solid #E0E0E0;
                    border-radius: 4px;
                    background-color: #FFFFFF;
                }
                QScrollBar:vertical {
                    min-width: 14px;
                }
            """)
            
            self.content_layout.addWidget(scroll)
            self.content_layout.addStretch()


class ProductosTab(QWidget):
    """Pestaña de productos - diseño similar al APK"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.cargar_productos()
        
        # Auto-refresh cada 5 segundos
        self.timer_refresh = QTimer()
        self.timer_refresh.timeout.connect(self.cargar_productos_auto)
        self.timer_refresh.start(5000)  # 5 segundos
        
        # Escuchar cambios en tiempo real (WebSocket)
        try:
            sio.on('producto_actualizado', self.on_producto_actualizado)
            sio.on('producto_creado', self.on_producto_actualizado)
            sio.on('producto_eliminado', self.on_producto_actualizado)
        except:
            pass
    
    def on_producto_actualizado(self, data=None):
        """Callback cuando un producto se actualiza"""
        print("🔄 Producto actualizado detectado, refrescando...")
        self.cargar_productos()
    
    def cargar_productos_auto(self):
        """Auto-refresh sin mostrar errores en consola"""
        try:
            resp = requests.get(f"{API_URL}/productos", timeout=3)
            if resp.status_code == 200:
                productos = resp.json()['datos']
                self.mostrar_productos(productos)
        except:
            pass  # Error silencioso
    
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
        dialogo = VentanaProducto(self)
        if dialogo.exec() == QDialog.Accepted:
            self.cargar_productos()
    
    def editar_producto(self):
        """Editar producto"""
        fila = self.tabla.currentRow()
        if fila < 0:
            QMessageBox.warning(self, "Advertencia", "Selecciona un producto")
            return
        
        producto_id = int(self.tabla.item(fila, 0).text())
        
        try:
            resp = requests.get(f"{API_URL}/productos/{producto_id}")
            if resp.status_code == 200:
                producto = resp.json()['datos']
                dialogo = VentanaProducto(self, producto)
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
            f"¿Eliminar '{nombre}'?",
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
        self.tab_facturas = FacturasTab()
        self.tab_reportes = ReportesTab()
        
        self.tabs.addTab(self.tab_inicio, "Inicio")
        self.tabs.addTab(self.tab_productos, "Productos")
        self.tabs.addTab(self.tab_facturas, "Facturas")
        self.tabs.addTab(self.tab_reportes, "📊 Reportes")
        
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
