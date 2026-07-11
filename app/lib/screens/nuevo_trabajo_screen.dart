import 'package:flutter/material.dart';
import '../services/api_service.dart';
import '../utils/busqueda_productos.dart';

class NuevoTrabajoScreen extends StatefulWidget {
  final Map<String, dynamic>? trabajoAEditar; // Recibe datos si es edición

  const NuevoTrabajoScreen({super.key, this.trabajoAEditar});

  @override
  State<NuevoTrabajoScreen> createState() => _NuevoTrabajoScreenState();
}

class _NuevoTrabajoScreenState extends State<NuevoTrabajoScreen> {
  final _clienteController = TextEditingController();
  final _placaController = TextEditingController();
  final _mecanicaController = TextEditingController(text: '0');
  final _busquedaController = TextEditingController();

  List<dynamic> _carrito = [];
  List<dynamic> _productosTodos = [];
  List<dynamic> _productosFiltrados = [];
  List<dynamic> _mecanicos = [];
  Map<String, dynamic>? _mecanicoSeleccionado;

  bool _cargando = true;
  bool _procesando = false;

  bool get _esEdicion => widget.trabajoAEditar != null;

  double get subtotalRepuestos => _carrito.fold(
      0.0,
      (sum, item) =>
          sum +
          (double.parse(item['precio'].toString()) * item['cantidad_factura']));
  double get costoMecanica => double.tryParse(_mecanicaController.text) ?? 0.0;
  double get total => subtotalRepuestos + costoMecanica;
  int get puntosEstimados => (total / 10000).floor();

  @override
  void initState() {
    super.initState();
    _inicializarDatos();
    _busquedaController.addListener(_filtrarProductos);
  }

  Future<void> _inicializarDatos() async {
    // 1. Cargar productos y mecánicos
    final prods = await ApiService.obtenerProductos();
    final emps = await ApiService.obtenerEmpleados();

    _mecanicos = emps
        .where((e) =>
            e['cargo']?.toString().toLowerCase().contains('mecánico') == true ||
            e['especialidad']?.toString().toLowerCase().contains('mecánica') ==
                true)
        .toList();

    if (_esEdicion) {
      // 2. Si es edición, cargar datos de la orden
      final t = widget.trabajoAEditar!;
      _clienteController.text = t['cliente'] ?? '';
      _placaController.text = t['placa'] ?? '';
      _mecanicaController.text = (t['costo_mecanica'] ?? 0).toString();

      if (t['empleado_id'] != null) {
        _mecanicoSeleccionado = _mecanicos.firstWhere(
          (m) => m['id'] == t['empleado_id'],
          orElse: () => null,
        );
      }

      // Cargar detalles (repuestos ya asignados)
      if (t['detalles'] != null) {
        _carrito = List.from(t['detalles'].map((d) => {
              'id': d['producto_id'],
              'nombre': d['nombre_producto'] ?? d['nombre'] ?? 'Repuesto',
              'precio': d['precio_unitario'],
              'cantidad_factura': d['cantidad'],
              'cantidad': 999
            }));
      }
    }

    setState(() {
      _productosTodos = prods;
      _productosFiltrados = prods;
      _cargando = false;
    });
  }

  void _filtrarProductos() {
    final query = _busquedaController.text;
    setState(() {
      _productosFiltrados = _productosTodos
          .where((p) => productoCoincideConBusqueda(p, query))
          .toList();
    });
  }

  void _agregarAlCarrito(Map<String, dynamic> producto) {
    setState(() {
      final index = _carrito.indexWhere((p) => p['id'] == producto['id']);
      if (index >= 0) {
        _carrito[index]['cantidad_factura']++;
      } else {
        _carrito.add({...producto, 'cantidad_factura': 1});
      }
    });
  }

  Future<void> _guardarTrabajo() async {
    if (_clienteController.text.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Ingresa el nombre del cliente')));
      return;
    }
    if (_mecanicoSeleccionado == null) {
      ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Por favor asigne un mecánico')));
      return;
    }

    setState(() => _procesando = true);

    final datos = {
      'cliente': _clienteController.text,
      'placa': _placaController.text.toUpperCase(),
      'costo_mecanica': costoMecanica,
      'empleado_id': _mecanicoSeleccionado!['id'],
      'tipo': 'trabajo',
      'estado': 'recibido',
      'detalles': _carrito
          .map((p) => {
                'producto_id': p['id'],
                'cantidad': p['cantidad_factura'],
                'precio_unitario': p['precio']
              })
          .toList()
    };

    bool exito;
    if (_esEdicion) {
      exito = await ApiService.actualizarFactura(
          widget.trabajoAEditar!['id'], datos);
    } else {
      final res = await ApiService.crearFactura(datos);
      exito = res['exito'];
    }

    setState(() => _procesando = false);

    if (exito) {
      if (mounted) {
        Navigator.pop(context, true);
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(
            content: Text(_esEdicion
                ? '✅ Orden actualizada'
                : '✅ Orden abierta y asignada a ${_mecanicoSeleccionado!['nombre']}'),
            backgroundColor: Colors.green));
      }
    } else {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
            content: Text('❌ Error al guardar la orden'),
            backgroundColor: Colors.red));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF8FAFC),
      appBar: AppBar(
        title: Text(_esEdicion ? 'Editar Orden Taller' : 'Nueva Orden Taller'),
        elevation: 0,
      ),
      body: _cargando
          ? const Center(child: CircularProgressIndicator())
          : Column(
              children: [
                Container(
                  color: Colors.white,
                  padding: const EdgeInsets.all(20),
                  child: Column(
                    children: [
                      TextField(
                        controller: _clienteController,
                        decoration: const InputDecoration(
                          labelText: 'Nombre del Cliente',
                          prefixIcon: Icon(Icons.person_outline),
                          filled: true,
                          fillColor: Color(0xFFF1F5F9),
                          border: OutlineInputBorder(
                              borderSide: BorderSide.none,
                              borderRadius:
                                  BorderRadius.all(Radius.circular(12))),
                        ),
                      ),
                      const SizedBox(height: 12),
                      DropdownButtonFormField<Map<String, dynamic>>(
                        initialValue: _mecanicoSeleccionado,
                        decoration: const InputDecoration(
                          labelText: 'Asignar Mecánico',
                          prefixIcon: Icon(Icons.engineering_outlined),
                          filled: true,
                          fillColor: Color(0xFFF1F5F9),
                          border: OutlineInputBorder(
                              borderSide: BorderSide.none,
                              borderRadius:
                                  BorderRadius.all(Radius.circular(12))),
                        ),
                        items: _mecanicos
                            .map((m) => DropdownMenuItem(
                                  value: m as Map<String, dynamic>,
                                  child:
                                      Text('${m['nombre']} ${m['apellido']}'),
                                ))
                            .toList(),
                        onChanged: (val) =>
                            setState(() => _mecanicoSeleccionado = val),
                      ),
                      const SizedBox(height: 12),
                      Row(
                        children: [
                          Expanded(
                            child: TextField(
                              controller: _placaController,
                              textCapitalization: TextCapitalization.characters,
                              decoration: const InputDecoration(
                                labelText: 'Placa',
                                prefixIcon: Icon(Icons.directions_car_outlined),
                                filled: true,
                                fillColor: Color(0xFFF1F5F9),
                                border: OutlineInputBorder(
                                    borderSide: BorderSide.none,
                                    borderRadius:
                                        BorderRadius.all(Radius.circular(12))),
                              ),
                            ),
                          ),
                          const SizedBox(width: 12),
                          Expanded(
                            child: TextField(
                              controller: _mecanicaController,
                              keyboardType: TextInputType.number,
                              decoration: const InputDecoration(
                                labelText: 'Mano de Obra ₡',
                                prefixIcon: Icon(Icons.handyman_outlined),
                                filled: true,
                                fillColor: Color(0xFFF1F5F9),
                                border: OutlineInputBorder(
                                    borderSide: BorderSide.none,
                                    borderRadius:
                                        BorderRadius.all(Radius.circular(12))),
                              ),
                              onChanged: (_) => setState(() {}),
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.fromLTRB(20, 20, 20, 10),
                  child: TextField(
                    controller: _busquedaController,
                    decoration: InputDecoration(
                      hintText: 'Buscar repuesto para agregar...',
                      prefixIcon: const Icon(Icons.search),
                      filled: true,
                      fillColor: Colors.white,
                      border: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(12),
                          borderSide: BorderSide.none),
                    ),
                  ),
                ),
                SizedBox(
                  height: 140,
                  child: ListView.builder(
                    scrollDirection: Axis.horizontal,
                    padding: const EdgeInsets.symmetric(horizontal: 16),
                    itemCount: _productosFiltrados.length,
                    itemBuilder: (context, index) {
                      final p = _productosFiltrados[index];
                      return Container(
                        width: 150,
                        margin: const EdgeInsets.only(
                            right: 12, bottom: 10, top: 5),
                        padding: const EdgeInsets.all(12),
                        decoration: BoxDecoration(
                          color: Colors.white,
                          borderRadius: BorderRadius.circular(15),
                          boxShadow: [
                            BoxShadow(
                                color: Colors.black.withValues(alpha: 0.05),
                                blurRadius: 5)
                          ],
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(p['nombre'],
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                                style: const TextStyle(
                                    fontWeight: FontWeight.bold, fontSize: 12)),
                            Text('Stock: ${p['cantidad']}',
                                style: const TextStyle(
                                    color: Colors.grey, fontSize: 10)),
                            const Spacer(),
                            Row(
                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                              children: [
                                Text('₡${p['precio']}',
                                    style: const TextStyle(
                                        fontWeight: FontWeight.bold,
                                        color: Colors.blue,
                                        fontSize: 11)),
                                InkWell(
                                  onTap: () => _agregarAlCarrito(p),
                                  child: Container(
                                    padding: const EdgeInsets.all(4),
                                    decoration: const BoxDecoration(
                                        color: Colors.blue,
                                        shape: BoxShape.circle),
                                    child: const Icon(Icons.add,
                                        color: Colors.white, size: 14),
                                  ),
                                )
                              ],
                            )
                          ],
                        ),
                      );
                    },
                  ),
                ),
                Expanded(
                  child: ListView.builder(
                    padding: const EdgeInsets.symmetric(horizontal: 20),
                    itemCount: _carrito.length,
                    itemBuilder: (context, index) {
                      final p = _carrito[index];
                      return Container(
                        margin: const EdgeInsets.only(bottom: 8),
                        decoration: BoxDecoration(
                            color: Colors.white,
                            borderRadius: BorderRadius.circular(12)),
                        child: ListTile(
                          title: Text(p['nombre'],
                              style: const TextStyle(
                                  fontWeight: FontWeight.bold, fontSize: 14)),
                          subtitle: Text(
                              '₡${p['precio']} x ${p['cantidad_factura']}'),
                          trailing: IconButton(
                            icon: const Icon(Icons.remove_circle_outline,
                                color: Colors.red),
                            onPressed: () =>
                                setState(() => _carrito.removeAt(index)),
                          ),
                        ),
                      );
                    },
                  ),
                ),
                Container(
                  padding: const EdgeInsets.all(24),
                  decoration: const BoxDecoration(
                    color: Colors.white,
                    borderRadius:
                        BorderRadius.vertical(top: Radius.circular(30)),
                    boxShadow: [
                      BoxShadow(color: Colors.black12, blurRadius: 10)
                    ],
                  ),
                  child: Column(
                    children: [
                      if (_mecanicoSeleccionado != null && puntosEstimados > 0)
                        Padding(
                          padding: const EdgeInsets.only(bottom: 8),
                          child: Text(
                              'El mecánico ganará $puntosEstimados puntos al finalizar',
                              style: const TextStyle(
                                  color: Colors.blue,
                                  fontWeight: FontWeight.bold,
                                  fontSize: 12)),
                        ),
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          const Text('TOTAL',
                              style: TextStyle(
                                  fontWeight: FontWeight.bold,
                                  color: Colors.grey)),
                          Text('₡${total.toStringAsFixed(0)}',
                              style: const TextStyle(
                                  fontSize: 24,
                                  fontWeight: FontWeight.w900,
                                  color: Color(0xFF0F172A))),
                        ],
                      ),
                      const SizedBox(height: 16),
                      SizedBox(
                        width: double.infinity,
                        child: ElevatedButton(
                          onPressed: _procesando ? null : _guardarTrabajo,
                          style: ElevatedButton.styleFrom(
                            padding: const EdgeInsets.symmetric(vertical: 18),
                            shape: RoundedRectangleBorder(
                                borderRadius: BorderRadius.circular(15)),
                            backgroundColor: _esEdicion
                                ? Colors.orange
                                : const Color(0xFF0F172A),
                          ),
                          child: Text(_procesando
                              ? 'GUARDANDO...'
                              : (_esEdicion
                                  ? 'ACTUALIZAR ORDEN'
                                  : 'GUARDAR ORDEN')),
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
    );
  }
}
