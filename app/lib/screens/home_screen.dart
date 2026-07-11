import 'package:flutter/material.dart';
import '../services/estadisticas_service.dart';
import '../widgets/shimmer_widget.dart';
import '../widgets/animated_widgets.dart';
import 'producto_form_screen.dart';
import 'nueva_factura_screen.dart';
import 'productos_screen.dart';
import 'reportes_screen.dart';
import 'empleados_screen.dart';
import 'clientes_screen.dart';
import 'facturas_screen.dart';

class HomeScreen extends StatefulWidget {
  final VoidCallback? onEstadisticasChanged;

  const HomeScreen({super.key, this.onEstadisticasChanged});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  bool cargando = true;

  @override
  void initState() {
    super.initState();
    cargarEstadisticas();
  }

  Future<void> cargarEstadisticas() async {
    try {
      await EstadisticasService().cargarEstadisticas();
      if (mounted) {
        setState(() => cargando = false);
        widget.onEstadisticasChanged?.call();
      }
    } catch (e) {
      if (mounted) setState(() => cargando = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        // Fila de estadísticas Premium
        Container(
          padding: const EdgeInsets.symmetric(vertical: 16, horizontal: 8),
          decoration: BoxDecoration(
            color: Colors.white,
            border: Border(
                bottom: BorderSide(color: Colors.grey.shade100, width: 1)),
          ),
          child: cargando
              ? _buildLoadingStats()
              : Row(
                  mainAxisAlignment: MainAxisAlignment.spaceAround,
                  children: [
                    _buildMiniStat('Stock',
                        '${EstadisticasService().totalProductos}', Colors.blue,
                        destino: const ProductosScreen()),
                    _buildMiniStat(
                        'Alerta',
                        '${EstadisticasService().productosBajoStock}',
                        Colors.orange,
                        destino: const ProductosScreen(soloBajoStock: true)),
                    _buildMiniStat('Ventas',
                        '${EstadisticasService().totalFacturas}', Colors.green,
                        destino: const FacturasScreen()),
                    _buildMiniStat(
                        'Hoy',
                        '₡${EstadisticasService().ventasMes.toStringAsFixed(0)}',
                        Colors.purple,
                        destino: const ReportesScreen()),
                  ],
                ),
        ),

        // Menú de acciones
        Expanded(
          child: ListView(
            padding: const EdgeInsets.symmetric(vertical: 8),
            children: [
              _buildActionTile(
                  context,
                  'Nueva Factura',
                  'Crear una nota de venta',
                  Icons.receipt_long_outlined,
                  Colors.green,
                  const NuevaFacturaScreen()),
              _buildActionTile(
                  context,
                  'Nuevo Producto',
                  'Añadir repuesto al inventario',
                  Icons.add_box_outlined,
                  Colors.blue,
                  const ProductoFormScreen()),
              _buildActionTile(
                  context,
                  'Catálogo',
                  'Ver y buscar repuestos',
                  Icons.inventory_2_outlined,
                  Colors.orange,
                  const ProductosScreen()),
              _buildActionTile(
                  context,
                  'Clientes y Puntos',
                  'Fidelidad y canje de premios',
                  Icons.people_outline,
                  Colors.pink,
                  const ClientesScreen()),
              _buildActionTile(
                  context,
                  'Empleados',
                  'Gestión de personal y nómina',
                  Icons.badge_outlined,
                  Colors.teal,
                  const EmpleadosScreen()),
              _buildActionTile(
                  context,
                  'Reportes',
                  'Análisis de ventas y stock',
                  Icons.bar_chart_outlined,
                  Colors.purple,
                  const ReportesScreen()),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildLoadingStats() {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceAround,
      children: List.generate(
          4,
          (index) => ShimmerContainer(
                width: 60,
                height: 40,
                borderRadius: BorderRadius.circular(8),
              )),
    );
  }

  Widget _buildMiniStat(String label, String value, Color color,
      {Widget? destino}) {
    return Material(
      color: Colors.transparent,
      child: InkWell(
        borderRadius: BorderRadius.circular(10),
        onTap: destino == null
            ? null
            : () {
                Navigator.push(
                        context, MaterialPageRoute(builder: (_) => destino))
                    .then((_) => cargarEstadisticas());
              },
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 4),
          child: Column(
            children: [
              Container(
                padding: const EdgeInsets.all(8),
                decoration: BoxDecoration(
                  color: color.withValues(alpha: 0.1),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Text(
                  value,
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.w900,
                    color: color,
                    letterSpacing: -0.5,
                  ),
                ),
              ),
              const SizedBox(height: 4),
              Text(
                label.toUpperCase(),
                style: TextStyle(
                  fontSize: 9,
                  color: Colors.grey.shade500,
                  fontWeight: FontWeight.w900,
                  letterSpacing: 1,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildActionTile(BuildContext context, String title, String sub,
      IconData icon, Color color, Widget screen) {
    return AnimatedActionButton(
      onPressed: () {
        Navigator.push(context, MaterialPageRoute(builder: (_) => screen))
            .then((_) => cargarEstadisticas());
      },
      child: Container(
        margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(12),
          border: Border.all(color: Colors.grey.shade100),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withValues(alpha: 0.05),
              blurRadius: 10,
              offset: const Offset(0, 2),
            ),
          ],
        ),
        child: ListTile(
          contentPadding:
              const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
          leading: Container(
            padding: const EdgeInsets.all(8),
            decoration: BoxDecoration(
              color: color.withValues(alpha: 0.1),
              borderRadius: BorderRadius.circular(8),
            ),
            child: Icon(icon, color: color, size: 22),
          ),
          title: Text(
            title,
            style: const TextStyle(
                fontSize: 14,
                fontWeight: FontWeight.bold,
                color: Color(0xFF0F172A)),
          ),
          subtitle: Text(
            sub,
            style: TextStyle(fontSize: 12, color: Colors.grey.shade600),
          ),
          trailing: Container(
            padding: const EdgeInsets.all(4),
            decoration: BoxDecoration(
              color: color.withValues(alpha: 0.1),
              borderRadius: BorderRadius.circular(4),
            ),
            child: Icon(Icons.arrow_forward_ios, size: 14, color: color),
          ),
        ),
      ),
    );
  }
}
