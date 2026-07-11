import 'package:flutter/material.dart';
import '../services/api_service.dart';

class ReportesScreen extends StatefulWidget {
  const ReportesScreen({super.key});

  @override
  State<ReportesScreen> createState() => _ReportesScreenState();
}

class _ReportesScreenState extends State<ReportesScreen> {
  Map<String, dynamic>? estadisticas;
  List<dynamic> productos = [];
  List<dynamic> facturas = [];
  bool cargando = true;
  String _tabSeleccionada = 'estadisticas';

  @override
  void initState() {
    super.initState();
    _cargarDatos();
  }

  Future<void> _cargarDatos() async {
    try {
      final stats = await ApiService.obtenerEstadisticas();
      final prods = await ApiService.obtenerProductos();
      final facts = await ApiService.obtenerFacturas();

      setState(() {
        estadisticas = stats;
        productos = prods;
        facturas = facts;
        cargando = false;
      });
    } catch (e) {
      setState(() => cargando = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final bool canPop = Navigator.canPop(context);

    return Scaffold(
      backgroundColor: Colors.white,
      appBar: AppBar(
        title: const Text('Análisis y Reportes'),
        leading: canPop
            ? IconButton(
                icon: const Icon(Icons.arrow_back_ios_new, size: 20),
                onPressed: () => Navigator.pop(context),
              )
            : null,
      ),
      body: cargando
          ? const Center(child: CircularProgressIndicator(color: Colors.black))
          : RefreshIndicator(
              onRefresh: _cargarDatos,
              color: Colors.black,
              child: Column(
                children: [
                  Container(
                    height: 50,
                    margin:
                        const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                    decoration: BoxDecoration(
                      color: Colors.grey.shade100,
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Row(
                      children: [
                        _buildTabItem('Resumen', 'estadisticas'),
                        _buildTabItem('Stock', 'inventario'),
                        _buildTabItem('Ventas', 'facturas'),
                      ],
                    ),
                  ),
                  Expanded(
                    child: SingleChildScrollView(
                      physics: const AlwaysScrollableScrollPhysics(),
                      padding: const EdgeInsets.all(16),
                      child: _buildContent(),
                    ),
                  ),
                ],
              ),
            ),
    );
  }

  Widget _buildTabItem(String titulo, String tabId) {
    final isActivo = _tabSeleccionada == tabId;
    return Expanded(
      child: GestureDetector(
        onTap: () => setState(() => _tabSeleccionada = tabId),
        child: Container(
          margin: const EdgeInsets.all(4),
          decoration: BoxDecoration(
            color: isActivo ? Colors.white : Colors.transparent,
            borderRadius: BorderRadius.circular(8),
            boxShadow: isActivo
                ? [
                    BoxShadow(
                        color: Colors.black.withValues(alpha: 0.05),
                        blurRadius: 4)
                  ]
                : [],
          ),
          child: Center(
            // CORRECCIÓN: Center como hijo, no como alineación
            child: Text(titulo,
                style: TextStyle(
                    fontSize: 13,
                    fontWeight: isActivo ? FontWeight.bold : FontWeight.w500,
                    color: isActivo ? Colors.black : Colors.grey.shade600)),
          ),
        ),
      ),
    );
  }

  Widget _buildContent() {
    if (_tabSeleccionada == 'estadisticas') return _buildEstadisticas();
    if (_tabSeleccionada == 'inventario') return _buildInventario();
    return _buildFacturas();
  }

  Widget _buildEstadisticas() {
    if (estadisticas == null) return const SizedBox();
    return Column(
      children: [
        _buildStatCard(
            'Ventas Totales',
            '₡${(estadisticas!['ventas_mes'] ?? 0).toStringAsFixed(0)}',
            Icons.payments_outlined,
            Colors.green),
        const SizedBox(height: 12),
        Row(
          children: [
            Expanded(
                child: _buildMiniStat(
                    'Productos',
                    '${estadisticas!['total_productos']}',
                    Icons.inventory_2_outlined,
                    Colors.blue)),
            const SizedBox(width: 12),
            Expanded(
                child: _buildMiniStat(
                    'Facturas',
                    '${estadisticas!['total_facturas']}',
                    Icons.description_outlined,
                    Colors.purple)),
          ],
        ),
        const SizedBox(height: 12),
        _buildStatCard(
            'Alertas de Stock',
            '${estadisticas!['productos_bajo_stock']}',
            Icons.error_outline,
            Colors.orange),
      ],
    );
  }

  Widget _buildStatCard(
      String label, String value, IconData icon, Color color) {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: Colors.grey.shade100),
      ),
      child: Row(
        children: [
          CircleAvatar(
              backgroundColor: color.withValues(alpha: 0.1),
              child: Icon(icon, color: color, size: 22)),
          const SizedBox(width: 16),
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(label,
                  style: TextStyle(
                      color: Colors.grey.shade500,
                      fontSize: 12,
                      fontWeight: FontWeight.w500)),
              Text(value,
                  style: const TextStyle(
                      fontSize: 22, fontWeight: FontWeight.bold)),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildMiniStat(
      String label, String value, IconData icon, Color color) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: Colors.grey.shade100),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, color: color, size: 20),
          const SizedBox(height: 12),
          Text(label,
              style: TextStyle(
                  color: Colors.grey.shade500,
                  fontSize: 11,
                  fontWeight: FontWeight.w500)),
          Text(value,
              style:
                  const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
        ],
      ),
    );
  }

  Widget _buildInventario() {
    final bajos = productos.where((p) => (p['cantidad'] ?? 0) < 5).toList();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text('Artículos con bajo stock',
            style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
        const SizedBox(height: 16),
        if (bajos.isEmpty)
          const Center(child: Text('Todo el inventario está al día'))
        else
          ...bajos.map((p) => ListTile(
                contentPadding: EdgeInsets.zero,
                leading: const Icon(Icons.warning_amber_rounded,
                    color: Colors.orange),
                title: Text(p['nombre'] ?? '',
                    style: const TextStyle(
                        fontSize: 14, fontWeight: FontWeight.bold)),
                subtitle: Text('Quedan solo ${p['cantidad']} unidades',
                    style: const TextStyle(fontSize: 12)),
                trailing: const Icon(Icons.chevron_right, size: 18),
              )),
      ],
    );
  }

  Widget _buildFacturas() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Text('Historial de Ventas',
            style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
        const SizedBox(height: 16),
        ...facturas.take(10).map((f) => Container(
              margin: const EdgeInsets.only(bottom: 8),
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                border: Border(bottom: BorderSide(color: Colors.grey.shade100)),
              ),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(f['cliente'] ?? 'Consumidor Final',
                          style: const TextStyle(
                              fontWeight: FontWeight.bold, fontSize: 14)),
                      Text(f['fecha'] ?? '',
                          style: TextStyle(
                              color: Colors.grey.shade500, fontSize: 11)),
                    ],
                  ),
                  Text('₡${(f['total'] ?? 0).toStringAsFixed(0)}',
                      style: const TextStyle(
                          fontWeight: FontWeight.bold, color: Colors.green)),
                ],
              ),
            )),
      ],
    );
  }
}
