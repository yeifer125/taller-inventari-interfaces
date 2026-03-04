"""
Módulo Dashboard - UI para Reportes y Estadísticas
Interfaz visual simplificada para visualizar el dashboard ejecutivo
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QTableWidget, QTableWidgetItem, QPushButton, QLabel, QComboBox,
    QGroupBox, QGridLayout, QMessageBox, QScrollArea
)
from PyQt5.QtCore import Qt, pyqtSignal, QThread
from PyQt5.QtGui import QColor, QFont, QBrush, QIcon
from datetime import datetime, timedelta
import requests
import json


class APIClient(QThread):
    """Cliente para llamadas asincrónicas a la API"""
    
    data_received = pyqtSignal(dict)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, endpoint, params=None):
        super().__init__()
        self.endpoint = endpoint
        self.params = params or {}
        self.base_url = "http://localhost:5000/api"
    
    def run(self):
        try:
            url = f"{self.base_url}{self.endpoint}"
            response = requests.get(url, params=self.params)
            
            if response.status_code == 200:
                data = response.json()
                self.data_received.emit(data)
            else:
                self.error_occurred.emit(f"Error {response.status_code}: {response.text}")
        except Exception as e:
            self.error_occurred.emit(f"Error de conexión: {str(e)}")


class KPIWidget(QGroupBox):
    """Widget para mostrar un KPI individual"""
    
    def __init__(self, titulo, valor_inicial="0", unidad=""):
        super().__init__(titulo)
        
        layout = QVBoxLayout()
        
        # Valor principal
        self.label_valor = QLabel(valor_inicial)
        font = QFont()
        font.setPointSize(24)
        font.setBold(True)
        self.label_valor.setFont(font)
        self.label_valor.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(self.label_valor)
        
        # Unidad
        if unidad:
            label_unidad = QLabel(unidad)
            label_unidad.setAlignment(Qt.AlignCenter)
            layout.addWidget(label_unidad)
        
        self.setLayout(layout)
    
    def set_value(self, valor):
        """Actualizar el valor mostrado"""
        self.label_valor.setText(str(valor))


class DashboardWidget(QWidget):
    """Widget principal del Dashboard Ejecutivo"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.api_client = None
        self.kpi_widgets = {}
        
        self.init_ui()
        self.cargar_datos()
    
    def init_ui(self):
        """Inicializar interfaz"""
        layout = QVBoxLayout()
        
        # Encabezado
        header = QGroupBox("Dashboard Ejecutivo")
        header_layout = QHBoxLayout()
        
        # Periodo
        label_periodo = QLabel("Período (días):")
        self.combo_periodo = QComboBox()
        self.combo_periodo.addItems(["7", "30", "90", "180", "365"])
        self.combo_periodo.setCurrentText("30")
        self.combo_periodo.currentTextChanged.connect(self.cargar_datos)
        
        btn_actualizar = QPushButton("🔄 Actualizar")
        btn_actualizar.clicked.connect(self.cargar_datos)
        
        header_layout.addWidget(label_periodo)
        header_layout.addWidget(self.combo_periodo)
        header_layout.addStretch()
        header_layout.addWidget(btn_actualizar)
        
        header.setLayout(header_layout)
        layout.addWidget(header)
        
        # KPIs principales
        kpi_layout = QGridLayout()
        
        self.kpi_widgets['ventas'] = KPIWidget("Total Ventas", "$0.00", "últimos días")
        self.kpi_widgets['transacciones'] = KPIWidget("Transacciones", "0", "operaciones")
        self.kpi_widgets['ticket'] = KPIWidget("Ticket Promedio", "$0.00", "por venta")
        self.kpi_widgets['inventario'] = KPIWidget("Valor Inventario", "$0.00", "total almacén")
        self.kpi_widgets['bajo_stock'] = KPIWidget("Bajo Stock", "0", "productos")
        self.kpi_widgets['variacion'] = KPIWidget("Variación", "0%", "respecto al período anterior")
        
        kpi_layout.addWidget(self.kpi_widgets['ventas'], 0, 0)
        kpi_layout.addWidget(self.kpi_widgets['transacciones'], 0, 1)
        kpi_layout.addWidget(self.kpi_widgets['ticket'], 0, 2)
        kpi_layout.addWidget(self.kpi_widgets['inventario'], 1, 0)
        kpi_layout.addWidget(self.kpi_widgets['bajo_stock'], 1, 1)
        kpi_layout.addWidget(self.kpi_widgets['variacion'], 1, 2)
        
        layout.addLayout(kpi_layout)
        
        # Tabla de métodos de pago
        layout.addWidget(self.crear_tabla_metodos_pago())
        
        # Tabla de productos más vendidos
        layout.addWidget(self.crear_tabla_productos_vendidos())
        
        self.setLayout(layout)
    
    def crear_tabla_metodos_pago(self):
        """Crear tabla de métodos de pago"""
        group = QGroupBox("Métodos de Pago")
        layout = QVBoxLayout()
        
        self.tabla_metodos = QTableWidget()
        self.tabla_metodos.setColumnCount(3)
        self.tabla_metodos.setHorizontalHeaderLabels(["Método", "Total", "Porcentaje"])
        self.tabla_metodos.setMaximumHeight(150)
        
        layout.addWidget(self.tabla_metodos)
        group.setLayout(layout)
        
        return group
    
    def crear_tabla_productos_vendidos(self):
        """Crear tabla de productos más vendidos"""
        group = QGroupBox("Productos Más Vendidos (Top 10)")
        layout = QVBoxLayout()
        
        self.tabla_productos = QTableWidget()
        self.tabla_productos.setColumnCount(5)
        self.tabla_productos.setHorizontalHeaderLabels(
            ["Producto", "Código", "Cantidad", "Ingresos", "Transacciones"]
        )
        
        # Botones de acción
        btn_layout = QHBoxLayout()
        btn_descargar_pdf = QPushButton("📄 Descargar PDF")
        btn_descargar_excel = QPushButton("📊 Descargar Excel")
        
        btn_descargar_pdf.clicked.connect(self.descargar_productos_pdf)
        btn_descargar_excel.clicked.connect(self.descargar_productos_excel)
        
        btn_layout.addStretch()
        btn_layout.addWidget(btn_descargar_pdf)
        btn_layout.addWidget(btn_descargar_excel)
        
        layout.addWidget(self.tabla_productos)
        layout.addLayout(btn_layout)
        
        group.setLayout(layout)
        return group
    
    def cargar_datos(self):
        """Cargar datos del dashboard"""
        dias = int(self.combo_periodo.currentText())
        
        # Cargar KPIs
        self.api_client = APIClient("/reportes/dashboard", {"dias": dias})
        self.api_client.data_received.connect(self.actualizar_kpis)
        self.api_client.error_occurred.connect(self.mostrar_error)
        self.api_client.start()
        
        # Cargar productos más vendidos
        self.api_client_productos = APIClient("/reportes/productos-vendidos", {"dias": dias, "limite": 10})
        self.api_client_productos.data_received.connect(self.actualizar_productos)
        self.api_client_productos.error_occurred.connect(self.mostrar_error)
        self.api_client_productos.start()
    
    def actualizar_kpis(self, data):
        """Actualizar los KPIs con datos recibidos"""
        if not data.get('exito'):
            self.mostrar_error(data.get('error', 'Error desconocido'))
            return
        
        kpis = data.get('datos', {})
        
        # Actualizar widgets
        self.kpi_widgets['ventas'].set_value(f"${kpis.get('total_ventas', 0):.2f}")
        self.kpi_widgets['transacciones'].set_value(kpis.get('num_transacciones', 0))
        self.kpi_widgets['ticket'].set_value(f"${kpis.get('ticket_promedio', 0):.2f}")
        self.kpi_widgets['inventario'].set_value(f"${kpis.get('valor_inventario', 0):.2f}")
        self.kpi_widgets['bajo_stock'].set_value(kpis.get('productos_bajo_stock', 0))
        
        variacion = kpis.get('variacion_respecto_anterior', 0)
        color = "🟢" if variacion > 0 else ("🔴" if variacion < 0 else "⚪")
        self.kpi_widgets['variacion'].set_value(f"{color} {variacion:.2f}%")
        
        # Actualizar tabla de métodos de pago
        self.actualizar_tabla_metodos(kpis.get('métodos_pago', {}))
    
    def actualizar_tabla_metodos(self, metodos_pago):
        """Actualizar tabla de métodos de pago"""
        self.tabla_metodos.setRowCount(0)
        
        total_metodos = sum(metodos_pago.values()) if metodos_pago else 0
        
        for i, (metodo, total) in enumerate(sorted(metodos_pago.items(), key=lambda x: x[1], reverse=True)):
            self.tabla_metodos.insertRow(i)
            
            porcentaje = (total / total_metodos * 100) if total_metodos > 0 else 0
            
            self.tabla_metodos.setItem(i, 0, QTableWidgetItem(metodo))
            self.tabla_metodos.setItem(i, 1, QTableWidgetItem(f"${total:.2f}"))
            self.tabla_metodos.setItem(i, 2, QTableWidgetItem(f"{porcentaje:.1f}%"))
    
    def actualizar_productos(self, data):
        """Actualizar tabla de productos más vendidos"""
        if not data.get('exito'):
            return
        
        productos = data.get('datos', {}).get('productos', [])
        
        self.tabla_productos.setRowCount(0)
        
        for i, prod in enumerate(productos):
            self.tabla_productos.insertRow(i)
            
            self.tabla_productos.setItem(i, 0, QTableWidgetItem(prod.get('nombre', 'N/A')))
            self.tabla_productos.setItem(i, 1, QTableWidgetItem(prod.get('codigo', 'N/A')))
            self.tabla_productos.setItem(i, 2, QTableWidgetItem(str(prod.get('cantidad', 0))))
            self.tabla_productos.setItem(i, 3, QTableWidgetItem(f"${prod.get('ingresos', 0):.2f}"))
            self.tabla_productos.setItem(i, 4, QTableWidgetItem(str(prod.get('transacciones', 0))))
    
    def descargar_productos_pdf(self):
        """Descargar PDF de productos"""
        dias = int(self.combo_periodo.currentText())
        
        try:
            response = requests.get(
                "http://localhost:5000/api/reportes/productos-vendidos/pdf",
                params={"dias": dias},
                stream=True
            )
            
            if response.status_code == 200:
                filename = f"reportes_productos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                with open(filename, 'wb') as f:
                    f.write(response.content)
                
                QMessageBox.information(self, "Éxito", f"PDF descargado: {filename}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al descargar: {str(e)}")
    
    def descargar_productos_excel(self):
        """Descargar Excel de productos"""
        dias = int(self.combo_periodo.currentText())
        
        try:
            response = requests.get(
                "http://localhost:5000/api/reportes/productos-vendidos/excel",
                params={"dias": dias},
                stream=True
            )
            
            if response.status_code == 200:
                filename = f"reportes_productos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                with open(filename, 'wb') as f:
                    f.write(response.content)
                
                QMessageBox.information(self, "Éxito", f"Excel descargado: {filename}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error al descargar: {str(e)}")
    
    def mostrar_error(self, error):
        """Mostrar error en interfaz"""
        print(f"Error: {error}")


class AnalisisABCWidget(QWidget):
    """Widget para mostrar análisis ABC"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        layout = QVBoxLayout()
        
        # Botones de acción
        btn_layout = QHBoxLayout()
        btn_cargar = QPushButton("🔄 Cargar Análisis ABC")
        btn_pdf = QPushButton("📄 Descargar PDF")
        btn_excel = QPushButton("📊 Descargar Excel")
        
        btn_cargar.clicked.connect(self.cargar_analisis)
        btn_pdf.clicked.connect(self.descargar_pdf)
        btn_excel.clicked.connect(self.descargar_excel)
        
        btn_layout.addWidget(btn_cargar)
        btn_layout.addWidget(btn_pdf)
        btn_layout.addWidget(btn_excel)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        # Tabla ABC
        self.tabla_abc = QTableWidget()
        self.tabla_abc.setColumnCount(6)
        self.tabla_abc.setHorizontalHeaderLabels(
            ["Categoría", "Productos", "Valor Total", "% del Total", "Stock", "Acciones"]
        )
        
        layout.addWidget(self.tabla_abc)
        
        self.setLayout(layout)
    
    def cargar_analisis(self):
        """Cargar análisis ABC"""
        try:
            response = requests.get("http://localhost:5000/api/reportes/inventario/abc")
            data = response.json()
            
            if data.get('exito'):
                self.mostrar_datos(data['datos'])
        except Exception as e:
            print(f"Error: {e}")
    
    def mostrar_datos(self, datos):
        """Mostrar datos en tabla"""
        resumen = datos.get('resumen', {})
        
        self.tabla_abc.setRowCount(0)
        
        categorias_info = [
            ('A', resumen.get('num_productos_a', 0), resumen.get('valor_a', 0), 80),
            ('B', resumen.get('num_productos_b', 0), resumen.get('valor_b', 0), 15),
            ('C', resumen.get('num_productos_c', 0), resumen.get('valor_c', 0), 5),
        ]
        
        for i, (cat, num_prod, valor, porcentaje) in enumerate(categorias_info):
            self.tabla_abc.insertRow(i)
            
            self.tabla_abc.setItem(i, 0, QTableWidgetItem(f"Categoría {cat}"))
            self.tabla_abc.setItem(i, 1, QTableWidgetItem(str(num_prod)))
            self.tabla_abc.setItem(i, 2, QTableWidgetItem(f"${valor:.2f}"))
            self.tabla_abc.setItem(i, 3, QTableWidgetItem(f"{porcentaje}%"))
    
    def descargar_pdf(self):
        """Descargar PDF"""
        try:
            response = requests.get("http://localhost:5000/api/reportes/inventario/abc/pdf", stream=True)
            
            if response.status_code == 200:
                filename = f"analisis_abc_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                with open(filename, 'wb') as f:
                    f.write(response.content)
        except Exception as e:
            print(f"Error: {e}")
    
    def descargar_excel(self):
        """Descargar Excel"""
        QMessageBox.information(self, "Info", "Función en desarrollo")


class ReportesWindow(QMainWindow):
    """Ventana principal de Reportes"""
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("Dashboard de Reportes y Estadísticas")
        self.setGeometry(100, 100, 1400, 900)
        
        # Tabs
        tabs = QTabWidget()
        
        tabs.addTab(DashboardWidget(), "📊 Dashboard Ejecutivo")
        tabs.addTab(AnalisisABCWidget(), "📈 Análisis ABC")
        tabs.addTab(self.crear_tab_prediccion(), "🔮 Predicción de Demanda")
        tabs.addTab(self.crear_tab_bajo_stock(), "⚠️ Stock Bajo")
        
        self.setCentralWidget(tabs)
    
    def crear_tab_prediccion(self):
        """Crear tab de predicción"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        label = QLabel("Módulo de Predicción de Demanda")
        label.setFont(QFont("Arial", 14, QFont.Bold))
        
        layout.addWidget(label)
        layout.addStretch()
        
        widget.setLayout(layout)
        return widget
    
    def crear_tab_bajo_stock(self):
        """Crear tab de productos con stock bajo"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        label = QLabel("Productos con Stock Bajo")
        label.setFont(QFont("Arial", 14, QFont.Bold))
        
        layout.addWidget(label)
        layout.addStretch()
        
        widget.setLayout(layout)
        return widget


if __name__ == '__main__':
    from PyQt5.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    window = ReportesWindow()
    window.show()
    sys.exit(app.exec_())
