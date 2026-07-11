import 'package:flutter/material.dart';
import '../services/api_service.dart';
import '../config/app_config.dart';

class FacturaFormScreen extends StatefulWidget {
  const FacturaFormScreen({super.key});

  @override
  State<FacturaFormScreen> createState() => _FacturaFormScreenState();
}

class _FacturaFormScreenState extends State<FacturaFormScreen> {
  final _clienteController = TextEditingController();
  final List<Map<String, dynamic>> _productosSeleccionados = [];
  List<dynamic> _productosDisponibles = [];
  bool _cargando = true;
  bool _guardando = false;

  @override
  void initState() {
    super.initState();
    _cargarProductos();
  }

  Future<void> _cargarProductos() async {
    final datos = await ApiService.obtenerProductos();
    setState(() {
      _productosDisponibles = datos;
      _cargando = false;
    });
  }

  double get _subtotal => _productosSeleccionados.fold(
      0.0, (sum, p) => sum + (p['subtotal'] as double));

  // Aquí usamos el IVA configurable
  double get _porcentajeIva => AppConfig.ivaPorcentaje / 100;
  double get _impuesto => _subtotal * _porcentajeIva;
  double get _total => _subtotal + _impuesto;

  void _agregarProducto(Map<String, dynamic> producto) {
    final existeIndex = _productosSeleccionados
        .indexWhere((p) => p['producto_id'] == producto['id']);
    if (existeIndex >= 0) {
      setState(() {
        _productosSeleccionados[existeIndex]['cantidad']++;
        _productosSeleccionados[existeIndex]['subtotal'] =
            _productosSeleccionados[existeIndex]['cantidad'] *
                _productosSeleccionados[existeIndex]['precio_unitario'];
      });
    } else {
      setState(() {
        _productosSeleccionados.add({
          'producto_id': producto['id'],
          'producto_nombre': producto['nombre'],
          'cantidad': 1,
          'precio_unitario': (producto['precio'] as num).toDouble(),
          'subtotal': (producto['precio'] as num).toDouble(),
          'stock_disponible': producto['cantidad'],
        });
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Nueva Factura')),
      body: _cargando
          ? const Center(child: CircularProgressIndicator())
          : SingleChildScrollView(
              padding: const EdgeInsets.all(12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  TextField(
                      controller: _clienteController,
                      decoration: const InputDecoration(
                          labelText: 'Cliente',
                          border: OutlineInputBorder(),
                          isDense: true)),
                  const SizedBox(height: 12),
                  ElevatedButton.icon(
                      onPressed: _mostrarBusqueda,
                      icon: const Icon(Icons.search),
                      label: const Text('Agregar Productos')),
                  const SizedBox(height: 16),
                  if (_productosSeleccionados.isNotEmpty) ...[
                    ..._productosSeleccionados.map((p) => Card(
                          elevation: 0,
                          shape: RoundedRectangleBorder(
                              side: BorderSide(color: Colors.grey.shade200),
                              borderRadius: BorderRadius.circular(8)),
                          child: ListTile(
                            title: Text(p['producto_nombre'],
                                style: const TextStyle(
                                    fontSize: 13, fontWeight: FontWeight.bold)),
                            subtitle: Text(
                                '₡${p['precio_unitario'].toStringAsFixed(0)} x ${p['cantidad']}'),
                            trailing: Text(
                                '₡${p['subtotal'].toStringAsFixed(0)}',
                                style: const TextStyle(
                                    fontWeight: FontWeight.bold,
                                    color: Colors.green)),
                          ),
                        )),
                    const Divider(),
                    _row('Subtotal', '₡${_subtotal.toStringAsFixed(0)}'),
                    _row('IVA (${AppConfig.ivaPorcentaje}%)',
                        '₡${_impuesto.toStringAsFixed(0)}'),
                    _row('TOTAL', '₡${_total.toStringAsFixed(0)}',
                        isTotal: true),
                  ],
                  const SizedBox(height: 20),
                  ElevatedButton(
                    onPressed: _guardando || _productosSeleccionados.isEmpty
                        ? null
                        : _guardar,
                    style: ElevatedButton.styleFrom(
                        backgroundColor: Colors.green,
                        foregroundColor: Colors.white,
                        padding: const EdgeInsets.all(16)),
                    child:
                        Text(_guardando ? 'Guardando...' : 'FINALIZAR VENTA'),
                  ),
                ],
              ),
            ),
    );
  }

  void _mostrarBusqueda() {
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      builder: (context) => DraggableScrollableSheet(
        initialChildSize: 0.8,
        builder: (context, scroll) => Column(
          children: [
            const Padding(
                padding: EdgeInsets.all(16),
                child: Text('Lista de Repuestos',
                    style: TextStyle(fontWeight: FontWeight.bold))),
            Expanded(
              child: ListView.builder(
                controller: scroll,
                itemCount: _productosDisponibles.length,
                itemBuilder: (context, i) {
                  final p = _productosDisponibles[i];
                  return ListTile(
                    title: Text(p['nombre']),
                    subtitle: Text(
                        '₡${p['precio']?.toStringAsFixed(0)} | Stock: ${p['cantidad']}'),
                    onTap: () {
                      Navigator.pop(context);
                      _agregarProducto(p);
                    },
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _guardar() async {
    setState(() => _guardando = true);
    await ApiService.crearFactura({
      'cliente': _clienteController.text.isEmpty
          ? 'Consumidor Final'
          : _clienteController.text,
      'detalles': _productosSeleccionados
          .map((p) => {
                'producto_id': p['producto_id'],
                'cantidad': p['cantidad'],
                'precio_unitario': p['precio_unitario']
              })
          .toList(),
    });
    setState(() => _guardando = false);
    if (mounted) Navigator.pop(context, true);
  }

  Widget _row(String label, String value, {bool isTotal = false}) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 2),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(label,
              style: TextStyle(
                  fontWeight: isTotal ? FontWeight.bold : FontWeight.normal,
                  fontSize: isTotal ? 16 : 13)),
          Text(value,
              style: TextStyle(
                  fontWeight: FontWeight.bold,
                  fontSize: isTotal ? 18 : 13,
                  color: isTotal ? Colors.green : null)),
        ],
      ),
    );
  }
}
