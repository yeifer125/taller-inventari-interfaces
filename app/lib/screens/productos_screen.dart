import 'dart:async';
import 'package:flutter/material.dart';
import '../services/api_service.dart';
import '../utils/busqueda_productos.dart';
import '../widgets/shimmer_widget.dart';
import '../widgets/animated_widgets.dart';
import '../widgets/modern_dialogs.dart';
import 'producto_form_screen.dart';

class ProductosScreen extends StatefulWidget {
  final VoidCallback? onEstadisticasChanged;

  /// Si es true, la pantalla abre mostrando solo productos con bajo stock (< 5)
  final bool soloBajoStock;

  const ProductosScreen(
      {super.key, this.onEstadisticasChanged, this.soloBajoStock = false});

  @override
  State<ProductosScreen> createState() => _ProductosScreenState();
}

class _ProductosScreenState extends State<ProductosScreen> {
  List<dynamic> productos = [];
  List<dynamic> productosFiltrados = [];
  bool cargando = true;
  final controladorBusqueda = TextEditingController();
  Timer? _debounceTimer;
  String _terminoBusqueda = '';
  late bool _filtroBajoStock;

  @override
  void initState() {
    super.initState();
    _filtroBajoStock = widget.soloBajoStock;
    cargarProductos();
    controladorBusqueda.addListener(_onSearchChanged);
  }

  @override
  void dispose() {
    controladorBusqueda.removeListener(_onSearchChanged);
    controladorBusqueda.dispose();
    _debounceTimer?.cancel();
    super.dispose();
  }

  /// Aplica el filtro de bajo stock (si está activo) a una lista de productos
  List<dynamic> _aplicarFiltroBajoStock(List<dynamic> lista) {
    if (!_filtroBajoStock) return lista;
    return lista.where((p) => (p['cantidad'] ?? 0) < 5).toList();
  }

  void _onSearchChanged() {
    if (_debounceTimer?.isActive ?? false) _debounceTimer!.cancel();
    _debounceTimer = Timer(const Duration(milliseconds: 500), () {
      setState(() {
        _terminoBusqueda = controladorBusqueda.text.trim();
        if (_terminoBusqueda.isEmpty) {
          productosFiltrados = _aplicarFiltroBajoStock(productos);
        } else {
          productosFiltrados = _aplicarFiltroBajoStock(
            productos
                .where((p) => productoCoincideConBusqueda(p, _terminoBusqueda))
                .toList(),
          );
        }
      });
    });
  }

  Future<void> cargarProductos() async {
    try {
      final datos = await ApiService.obtenerProductos();
      if (!mounted) return; // Seguridad: No actualizar si la pantalla se cerró
      setState(() {
        productos = datos;
        productosFiltrados =
            _aplicarFiltroBajoStock(datos); // Inicializar lista filtrada
        cargando = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() => cargando = false);
      ModernSnackBar.showError(context,
          message: 'Error al cargar productos: $e');
    }
  }

  Future<void> buscar(String termino) async {
    if (termino.isEmpty) {
      cargarProductos();
      return;
    }
    final resultado = await ApiService.buscarProductos(termino);
    if (resultado != null && mounted) {
      setState(() => productos = resultado['datos'] ?? []);
    }
  }

  /// Subtítulo de la lista: código + marca del producto + vehículo compatible
  /// Ej: "Cód: F-001 • Castrol • Toyota Corolla 1989-1995"
  String _subtituloProducto(dynamic p) {
    var texto = 'Cód: ${p['codigo_barra'] ?? 'N/A'}';

    // Marca del producto (Castrol, Bosch, NGK...)
    if (p['marca'] != null && p['marca'].toString().isNotEmpty) {
      texto += ' • ${p['marca']}';
    }

    final partesVehiculo = <String>[];
    if (p['marca_vehiculo'] != null &&
        p['marca_vehiculo'].toString().isNotEmpty) {
      partesVehiculo.add(p['marca_vehiculo'].toString());
    }
    if (p['modelo_vehiculo'] != null &&
        p['modelo_vehiculo'].toString().isNotEmpty) {
      partesVehiculo.add(p['modelo_vehiculo'].toString());
    }
    if (p['año_inicio'] != null) {
      final fin = p['año_fin'] != null ? '${p['año_fin']}' : 'hoy';
      partesVehiculo.add('${p['año_inicio']}-$fin');
    }
    if (partesVehiculo.isNotEmpty) {
      texto += ' • ${partesVehiculo.join(' ')}';
    }
    return texto;
  }

  @override
  Widget build(BuildContext context) {
    final bool canPop = Navigator.canPop(context);

    return Scaffold(
      backgroundColor: Colors.white,
      appBar: canPop
          ? AppBar(
              title: Text(_filtroBajoStock
                  ? 'Alertas de Stock'
                  : 'Inventario de Repuestos'))
          : null,
      body: Column(
        children: [
          if (_filtroBajoStock)
            Container(
              width: double.infinity,
              margin: const EdgeInsets.fromLTRB(16, 12, 16, 0),
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
              decoration: BoxDecoration(
                color: Colors.orange.withValues(alpha: 0.1),
                borderRadius: BorderRadius.circular(10),
                border: Border.all(color: Colors.orange.withValues(alpha: 0.3)),
              ),
              child: Row(
                children: [
                  const Icon(Icons.warning_amber_rounded,
                      color: Colors.orange, size: 18),
                  const SizedBox(width: 8),
                  const Expanded(
                    child: Text(
                      'Mostrando solo productos con bajo stock (menos de 5)',
                      style: TextStyle(
                          fontSize: 12,
                          color: Colors.deepOrange,
                          fontWeight: FontWeight.w600),
                    ),
                  ),
                  InkWell(
                    onTap: () => setState(() {
                      _filtroBajoStock = false;
                      productosFiltrados = productos;
                      _onSearchChanged();
                    }),
                    child: const Padding(
                      padding: EdgeInsets.all(4),
                      child: Text('VER TODO',
                          style: TextStyle(
                              fontSize: 11,
                              fontWeight: FontWeight.bold,
                              color: Colors.deepOrange)),
                    ),
                  ),
                ],
              ),
            ),
          Padding(
            padding: const EdgeInsets.all(16),
            child: TextField(
              controller: controladorBusqueda,
              onChanged: (value) =>
                  _onSearchChanged(), // Usar el nuevo método debounced
              decoration: InputDecoration(
                hintText: 'Buscar: nombre, código, marca, modelo o año...',
                prefixIcon: const Icon(Icons.search, size: 20),
                suffixIcon: _terminoBusqueda.isNotEmpty
                    ? IconButton(
                        icon: const Icon(Icons.clear, size: 18),
                        onPressed: () {
                          controladorBusqueda.clear();
                          _onSearchChanged(); // Limpiar búsqueda inmediatamente
                        },
                      )
                    : null,
                filled: true,
                fillColor: const Color(0xFFF8FAFC),
                border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(12),
                    borderSide: BorderSide.none),
                enabledBorder: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(12),
                  borderSide:
                      const BorderSide(color: Color(0xFFE2E8F0), width: 1),
                ),
                focusedBorder: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(12),
                  borderSide:
                      const BorderSide(color: Color(0xFF3B82F6), width: 2),
                ),
                contentPadding:
                    const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
              ),
            ),
          ),
          Expanded(
            child: cargando
                ? _buildLoadingState()
                : RefreshIndicator(
                    onRefresh: cargarProductos,
                    color: Colors.black,
                    child: productosFiltrados.isEmpty
                        ? _buildEmptyState()
                        : ListView.separated(
                            padding: const EdgeInsets.symmetric(horizontal: 16),
                            itemCount: productosFiltrados.length,
                            separatorBuilder: (_, __) => const Divider(
                                color: Color(0xFFF1F5F9), height: 1),
                            itemBuilder: (context, index) {
                              final p = productosFiltrados[index];
                              final bajoStock = (p['cantidad'] ?? 0) < 5;
                              return DismissibleCard(
                                dismissibleKey: p['id'].toString(),
                                onDismissed: () => _eliminarProducto(p),
                                child: ListTile(
                                  contentPadding:
                                      const EdgeInsets.symmetric(vertical: 8),
                                  leading: Container(
                                    padding: const EdgeInsets.all(8),
                                    decoration: BoxDecoration(
                                      color: bajoStock
                                          ? Colors.red.withValues(alpha: 0.1)
                                          : const Color(0xFFF1F5F9),
                                      borderRadius: BorderRadius.circular(8),
                                    ),
                                    child: Icon(
                                      Icons.inventory_2_outlined,
                                      color: bajoStock
                                          ? Colors.red
                                          : const Color(0xFF0F172A),
                                      size: 20,
                                    ),
                                  ),
                                  title: Text(p['nombre'] ?? '',
                                      style: const TextStyle(
                                          fontWeight: FontWeight.bold,
                                          fontSize: 14)),
                                  subtitle: Text(_subtituloProducto(p),
                                      style: const TextStyle(fontSize: 12)),
                                  trailing: Column(
                                    mainAxisAlignment: MainAxisAlignment.center,
                                    crossAxisAlignment: CrossAxisAlignment.end,
                                    children: [
                                      Text(
                                          '₡${(p['precio'] ?? 0).toStringAsFixed(0)}',
                                          style: const TextStyle(
                                              fontWeight: FontWeight.bold)),
                                      Text('Stock: ${p['cantidad']}',
                                          style: TextStyle(
                                              color: bajoStock
                                                  ? Colors.red
                                                  : Colors.grey,
                                              fontSize: 11,
                                              fontWeight: FontWeight.bold)),
                                    ],
                                  ),
                                  onTap: () => _mostrarFichaTecnica(p),
                                ),
                              );
                            },
                          ),
                  ),
          ),
        ],
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () => Navigator.push(context,
                MaterialPageRoute(builder: (_) => const ProductoFormScreen()))
            .then((_) => cargarProductos()),
        backgroundColor: const Color(0xFF0F172A),
        child: const Icon(Icons.add, color: Colors.white),
      ),
    );
  }

  Widget _buildLoadingState() {
    return Padding(
      padding: const EdgeInsets.all(16),
      child: Column(
        children: [
          Expanded(
            child: ListView.separated(
              itemCount: 5,
              separatorBuilder: (_, __) => const SizedBox(height: 12),
              itemBuilder: (context, index) => ShimmerContainer(
                width: double.infinity,
                height: 80,
                borderRadius: BorderRadius.circular(12),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildEmptyState() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Container(
            padding: const EdgeInsets.all(32),
            decoration: const BoxDecoration(
              color: Color(0xFFF1F5F9),
              shape: BoxShape.circle,
            ),
            child: Icon(
              Icons.inventory_2_outlined,
              size: 64,
              color: Colors.grey.shade400,
            ),
          ),
          const SizedBox(height: 24),
          Text(
            'No hay productos',
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
              color: Colors.grey.shade600,
            ),
          ),
          const SizedBox(height: 8),
          Text(
            'Agrega tu primer producto al inventario',
            style: TextStyle(
              fontSize: 14,
              color: Colors.grey.shade500,
            ),
          ),
          const SizedBox(height: 24),
          ElevatedButton.icon(
            onPressed: () => Navigator.push(context,
                MaterialPageRoute(builder: (_) => const ProductoFormScreen())),
            icon: const Icon(Icons.add),
            label: const Text('AGREGAR PRODUCTO'),
            style: ElevatedButton.styleFrom(
              backgroundColor: const Color(0xFF0F172A),
              foregroundColor: Colors.white,
              padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 16),
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(12),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Future<void> _eliminarProducto(Map<String, dynamic> producto) async {
    final confirmar = await ModernDialog.showConfirmation(
      context,
      title: '¿Eliminar Producto?',
      message:
          '¿Estás seguro de que quieres eliminar "${producto['nombre']}"? Esta acción no se puede deshacer.',
      icon: Icons.warning_amber_rounded,
    );

    if (confirmar == true) {
      try {
        final exito = await ApiService.eliminarProducto(producto['id']);
        if (!mounted) return;
        if (exito) {
          ModernSnackBar.showSuccess(
            context,
            message: 'Producto eliminado correctamente',
            actionLabel: 'DESHACER',
            onAction: () {
              // Aquí podrías implementar lógica de deshacer
            },
          );
          await cargarProductos(); // Recargar productos
          widget.onEstadisticasChanged
              ?.call(); // Notificar cambio de estadísticas
        }
      } catch (e) {
        if (!mounted) return;
        ModernSnackBar.showError(context,
            message: 'Error al eliminar producto: $e');
      }
    }
  }

  void _mostrarFichaTecnica(Map<String, dynamic> p) {
    final bajoStock = (p['cantidad'] ?? 0) < 5;

    showModalBottomSheet(
      context: context,
      backgroundColor: Colors.white,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(20))),
      builder: (context) => DraggableScrollableSheet(
        initialChildSize: 0.75,
        minChildSize: 0.5,
        maxChildSize: 0.95,
        expand: false,
        builder: (context, scrollController) => SingleChildScrollView(
          controller: scrollController,
          child: Padding(
            padding: const EdgeInsets.fromLTRB(24, 12, 24, 32),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Center(
                    child: Container(
                        width: 40,
                        height: 4,
                        decoration: BoxDecoration(
                            color: Colors.grey.shade300,
                            borderRadius: BorderRadius.circular(2)))),
                const SizedBox(height: 20),

                // 1. Cabecera: Nombre y Estado de Stock
                Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(p['nombre'] ?? 'Sin nombre',
                              style: const TextStyle(
                                  fontSize: 22,
                                  fontWeight: FontWeight.w900,
                                  letterSpacing: -0.5)),
                          const SizedBox(height: 4),
                          Text('CÓDIGO: ${p['codigo_barra']}',
                              style: const TextStyle(
                                  color: Colors.grey,
                                  fontSize: 12,
                                  fontWeight: FontWeight.bold,
                                  letterSpacing: 1)),
                        ],
                      ),
                    ),
                    if (bajoStock)
                      Container(
                        padding: const EdgeInsets.symmetric(
                            horizontal: 8, vertical: 4),
                        decoration: BoxDecoration(
                            color: Colors.red.shade50,
                            borderRadius: BorderRadius.circular(6),
                            border: Border.all(color: Colors.red.shade200)),
                        child: const Text('BAJO STOCK',
                            style: TextStyle(
                                color: Colors.red,
                                fontSize: 10,
                                fontWeight: FontWeight.bold)),
                      ),
                  ],
                ),

                const Divider(height: 40),

                // 2. DETALLES COMERCIALES
                const Text('DETALLES COMERCIALES',
                    style: TextStyle(
                        fontSize: 11,
                        fontWeight: FontWeight.w900,
                        color: Colors.grey,
                        letterSpacing: 1)),
                const SizedBox(height: 12),
                _buildDetailRow(Icons.business_center_outlined, 'Proveedor',
                    p['proveedor'] ?? 'No especificado'),
                _buildDetailRow(Icons.payments_outlined, 'Precio Venta',
                    '₡${(p['precio'] ?? 0).toStringAsFixed(0)}'),
                _buildDetailRow(Icons.inventory_2_outlined, 'Existencia Actual',
                    '${p['cantidad']} unidades'),

                const SizedBox(height: 24),

                // 3. UBICACIÓN EN TALLER
                const Text('UBICACIÓN EN TALLER',
                    style: TextStyle(
                        fontSize: 11,
                        fontWeight: FontWeight.w900,
                        color: Colors.grey,
                        letterSpacing: 1)),
                const SizedBox(height: 12),
                Row(
                  children: [
                    Expanded(
                        child: _buildInfoTag(Icons.door_sliding_outlined,
                            'Pasillo', p['pasillo'] ?? 'N/A')),
                    const SizedBox(width: 12),
                    Expanded(
                        child: _buildInfoTag(
                            Icons.shelves, 'Estante', p['estante'] ?? 'N/A')),
                  ],
                ),

                const SizedBox(height: 24),

                // 4. FICHA TÉCNICA
                const Text('FICHA TÉCNICA',
                    style: TextStyle(
                        fontSize: 11,
                        fontWeight: FontWeight.w900,
                        color: Colors.grey,
                        letterSpacing: 1)),
                const SizedBox(height: 16),

                Wrap(
                  spacing: 12,
                  runSpacing: 12,
                  children: [
                    _buildInfoCard('MARCA', p['marca'] ?? 'N/A',
                        Icons.branding_watermark_outlined, Colors.blue),
                    _buildInfoCard('MODELO', p['modelo'] ?? 'N/A',
                        Icons.qr_code_2_rounded, Colors.orange),
                    _buildInfoCard('CATEGORÍA', p['categoria'] ?? 'N/A',
                        Icons.category_outlined, Colors.green),
                    _buildInfoCard('CÓDIGO OEM', p['codigo_oem'] ?? 'N/A',
                        Icons.tag, Colors.purple),
                  ],
                ),

                const SizedBox(height: 24),

                // 4b. COMPATIBILIDAD CON VEHÍCULO
                const Text('COMPATIBLE CON VEHÍCULO',
                    style: TextStyle(
                        fontSize: 11,
                        fontWeight: FontWeight.w900,
                        color: Colors.grey,
                        letterSpacing: 1)),
                const SizedBox(height: 16),

                Wrap(
                  spacing: 12,
                  runSpacing: 12,
                  children: [
                    _buildInfoCard('MARCA', p['marca_vehiculo'] ?? 'N/A',
                        Icons.local_shipping_outlined, Colors.teal),
                    _buildInfoCard('MODELO', p['modelo_vehiculo'] ?? 'N/A',
                        Icons.directions_car_outlined, Colors.indigo),
                    _buildInfoCard(
                      'AÑOS',
                      p['año_inicio'] != null
                          ? '${p['año_inicio']} - ${p['año_fin'] ?? 'actual'}'
                          : 'N/A',
                      Icons.calendar_month_outlined,
                      Colors.deepOrange,
                    ),
                  ],
                ),

                const SizedBox(height: 24),

                // 5. DESCRIPCIÓN
                const Text('DESCRIPCIÓN',
                    style: TextStyle(
                        fontSize: 11,
                        fontWeight: FontWeight.w900,
                        color: Colors.grey,
                        letterSpacing: 1)),
                const SizedBox(height: 8),
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                      color: const Color(0xFFF8FAFC),
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(color: const Color(0xFFE2E8F0))),
                  child: Text(p['descripcion'] ?? 'Sin descripción adicional.',
                      style: const TextStyle(
                          fontSize: 14, color: Colors.black87, height: 1.4)),
                ),

                const SizedBox(height: 32),

                // 6. Botones
                Row(
                  children: [
                    Expanded(
                      child: OutlinedButton(
                        onPressed: () => Navigator.pop(context),
                        style: OutlinedButton.styleFrom(
                            padding: const EdgeInsets.symmetric(vertical: 16),
                            shape: RoundedRectangleBorder(
                                borderRadius: BorderRadius.circular(12))),
                        child: const Text('CERRAR',
                            style: TextStyle(
                                fontWeight: FontWeight.bold,
                                color: Color(0xFF0F172A))),
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: ElevatedButton(
                        onPressed: () {
                          Navigator.pop(context);
                          Navigator.push(
                                  context,
                                  MaterialPageRoute(
                                      builder: (_) =>
                                          ProductoFormScreen(producto: p)))
                              .then((_) => cargarProductos());
                        },
                        style: ElevatedButton.styleFrom(
                            backgroundColor: const Color(0xFF0F172A),
                            padding: const EdgeInsets.symmetric(vertical: 16),
                            shape: RoundedRectangleBorder(
                                borderRadius: BorderRadius.circular(12))),
                        child: const Text('EDITAR',
                            style: TextStyle(
                                fontWeight: FontWeight.bold,
                                color: Colors.white)),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildInfoCard(
      String label, String value, IconData icon, Color color) {
    return Container(
      width: (MediaQuery.of(context).size.width / 2) - 30,
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.05),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: color.withValues(alpha: 0.1)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, size: 18, color: color),
          const SizedBox(height: 8),
          Text(label,
              style: TextStyle(
                  fontSize: 10, color: color, fontWeight: FontWeight.bold)),
          const SizedBox(height: 2),
          Text(value,
              style: const TextStyle(
                  fontSize: 14,
                  fontWeight: FontWeight.bold,
                  color: Color(0xFF0F172A)),
              maxLines: 1,
              overflow: TextOverflow.ellipsis),
        ],
      ),
    );
  }

  Widget _buildInfoTag(IconData icon, String label, String value) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
      decoration: BoxDecoration(
          color: const Color(0xFFF1F5F9),
          borderRadius: BorderRadius.circular(12)),
      child: Row(
        children: [
          Icon(icon, size: 18, color: const Color(0xFF64748B)),
          const SizedBox(width: 8),
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(label,
                  style: const TextStyle(
                      fontSize: 10,
                      color: Color(0xFF64748B),
                      fontWeight: FontWeight.bold)),
              Text(value,
                  style: const TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.bold,
                      color: Color(0xFF0F172A))),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildDetailRow(IconData icon, String label, String value) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: Row(
        children: [
          Icon(icon, size: 20, color: const Color(0xFF64748B)),
          const SizedBox(width: 12),
          Text('$label:',
              style: const TextStyle(fontSize: 13, color: Color(0xFF64748B))),
          const SizedBox(width: 8),
          Expanded(
              child: Text(value,
                  style: const TextStyle(
                      fontSize: 13,
                      fontWeight: FontWeight.bold,
                      color: Color(0xFF0F172A)),
                  textAlign: TextAlign.right)),
        ],
      ),
    );
  }
}
