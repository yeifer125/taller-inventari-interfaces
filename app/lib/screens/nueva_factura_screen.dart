import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:mobile_scanner/mobile_scanner.dart';
import '../services/api_service.dart';
import '../config/app_config.dart';
import '../utils/busqueda_productos.dart';
import '../widgets/nuevo_cliente_form.dart';

class NuevaFacturaScreen extends StatefulWidget {
  const NuevaFacturaScreen({super.key});

  @override
  State<NuevaFacturaScreen> createState() => _NuevaFacturaScreenState();
}

class _NuevaFacturaScreenState extends State<NuevaFacturaScreen> {
  final _clienteController = TextEditingController(text: 'Consumidor Final');
  final _busquedaController = TextEditingController();
  final _descuentoController = TextEditingController(text: '0');
  final _efectivoController = TextEditingController(text: '0');

  final List<dynamic> _carrito = [];
  List<dynamic> _productosTodos = [];
  List<dynamic> _productosFiltrados = [];
  List<dynamic> _clientes = [];
  Map<String, dynamic>? _clienteSeleccionado;

  bool _cargando = true;
  bool _procesando = false;
  String _metodoPago = 'efectivo';

  double _numero(TextEditingController controller) =>
      double.tryParse(controller.text) ?? 0;
  double _descuentoLinea(dynamic item) =>
      (item['descuento_linea'] as num?)?.toDouble() ?? 0;
  double _subtotalBrutoItem(dynamic item) =>
      double.parse(item['precio'].toString()) * item['cantidad_factura'];
  double get subtotalBruto =>
      _carrito.fold(0.0, (sum, item) => sum + _subtotalBrutoItem(item));
  double get descuentosLineas =>
      _carrito.fold(0.0, (sum, item) => sum + _descuentoLinea(item));
  double get descuentoGeneral => _numero(_descuentoController);
  double get subtotal => subtotalBruto - descuentosLineas - descuentoGeneral;
  double get impuesto =>
      subtotal.clamp(0, double.infinity) * (AppConfig.ivaPorcentaje / 100);
  double get total => subtotal.clamp(0, double.infinity) + impuesto;
  double get efectivoRecibido => _numero(_efectivoController);
  double get cambio => _metodoPago == 'efectivo'
      ? (efectivoRecibido - total).clamp(0, double.infinity)
      : 0;
  int get puntosGanados => (total / 10000).floor();

  @override
  void initState() {
    super.initState();
    _cargarDatos();
    _busquedaController.addListener(_filtrarProductos);
    _descuentoController.addListener(_actualizarTotales);
    _efectivoController.addListener(_actualizarTotales);
  }

  void _actualizarTotales() {
    if (mounted) setState(() {});
  }

  @override
  void dispose() {
    _clienteController.dispose();
    _busquedaController.dispose();
    _descuentoController.dispose();
    _efectivoController.dispose();
    super.dispose();
  }

  Future<void> _cargarDatos() async {
    final prods = await ApiService.obtenerProductos();
    final clis = await ApiService.obtenerClientes();
    setState(() {
      _productosTodos = prods;
      _productosFiltrados = prods;
      _clientes = clis;
      _cargando = false;
    });
  }

  /// Registra un cliente nuevo y lo deja seleccionado para esta venta.
  /// Si el usuario ya escribió un nombre ocasional, lo precarga en el formulario.
  Future<void> _registrarClienteNuevo() async {
    final nombreEscrito = _clienteController.text.trim();
    final cliente = await mostrarFormularioNuevoCliente(
      context,
      nombreInicial: nombreEscrito == 'Consumidor Final' ? null : nombreEscrito,
    );
    if (cliente != null && mounted) {
      setState(() {
        _clientes.add(cliente);
        _clienteSeleccionado = cliente;
      });
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(
              '✅ Cliente "${cliente['nombre']}" registrado y seleccionado'),
          backgroundColor: Colors.green,
        ),
      );
    }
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
    if ((producto['cantidad'] ?? 0) <= 0) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
          content: Text('❌ Sin stock disponible'),
          backgroundColor: Colors.red));
      return;
    }

    setState(() {
      final index = _carrito.indexWhere((p) => p['id'] == producto['id']);
      if (index >= 0) {
        if (_carrito[index]['cantidad_factura'] < producto['cantidad']) {
          _carrito[index]['cantidad_factura']++;
        }
      } else {
        _carrito
            .add({...producto, 'cantidad_factura': 1, 'descuento_linea': 0.0});
      }
    });
  }

  Future<void> _escanearCodigo() async {
    final String? codigoEscaneado = await showModalBottomSheet<String>(
      context: context,
      isScrollControlled: true,
      builder: (context) => SizedBox(
        height: MediaQuery.of(context).size.height * 0.7,
        child: Column(
          children: [
            const SizedBox(height: 16),
            const Text('Escanear Código de Barra',
                style: TextStyle(fontWeight: FontWeight.bold, fontSize: 18)),
            const SizedBox(height: 16),
            Expanded(
              child: MobileScanner(
                onDetect: (capture) {
                  final List<Barcode> barcodes = capture.barcodes;
                  for (final barcode in barcodes) {
                    if (barcode.rawValue != null) {
                      Navigator.pop(context, barcode.rawValue);
                      break;
                    }
                  }
                },
              ),
            ),
            Padding(
              padding: const EdgeInsets.all(16),
              child: OutlinedButton(
                  onPressed: () => Navigator.pop(context),
                  child: const Text('CANCELAR')),
            ),
          ],
        ),
      ),
    );

    if (codigoEscaneado != null && mounted) {
      final producto = _productosTodos.firstWhere(
        (p) => p['codigo_barra'].toString() == codigoEscaneado,
        orElse: () => null,
      );

      if (!mounted) return;
      if (producto != null) {
        _agregarAlCarrito(producto);
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(
            content: Text('Añadido: ${producto['nombre']}'),
            backgroundColor: Colors.green,
            duration: const Duration(seconds: 1)));
      } else {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(
            content: Text('Producto no encontrado: $codigoEscaneado'),
            backgroundColor: Colors.orange));
      }
    }
  }

  Future<void> _editarDescuentoLinea(int index) async {
    final item = _carrito[index];
    final controller =
        TextEditingController(text: _descuentoLinea(item).toStringAsFixed(0));
    final valor = await showDialog<double>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('Descuento: ${item['nombre']}'),
        content: TextField(
          controller: controller,
          autofocus: true,
          keyboardType: const TextInputType.numberWithOptions(decimal: true),
          decoration: const InputDecoration(
              labelText: 'Descuento en colones', prefixText: '₡ '),
        ),
        actions: [
          TextButton(
              onPressed: () => Navigator.pop(context),
              child: const Text('CANCELAR')),
          FilledButton(
              onPressed: () =>
                  Navigator.pop(context, double.tryParse(controller.text) ?? 0),
              child: const Text('APLICAR')),
        ],
      ),
    );
    controller.dispose();
    if (valor == null || !mounted) return;
    final bruto = _subtotalBrutoItem(item);
    if (valor < 0 || valor > bruto) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
          content: Text('Descuento inválido para este producto'),
          backgroundColor: Colors.red));
      return;
    }
    setState(() => item['descuento_linea'] = valor);
  }

  Future<void> _guardarFactura() async {
    if (_carrito.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Agrega al menos un producto')));
      return;
    }

    if (descuentoGeneral < 0 ||
        descuentoGeneral + descuentosLineas > subtotalBruto) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
        content: Text('El descuento no puede superar el subtotal'),
        backgroundColor: Colors.red,
      ));
      return;
    }
    if (_metodoPago == 'efectivo' && efectivoRecibido < total) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
        content: Text('El efectivo recibido es menor que el total'),
        backgroundColor: Colors.red,
      ));
      return;
    }

    setState(() => _procesando = true);

    final datos = {
      'cliente': _clienteSeleccionado != null
          ? _clienteSeleccionado!['nombre']
          : _clienteController.text,
      'cliente_id': _clienteSeleccionado?['id'],
      'metodo_pago': _metodoPago,
      'descuento': descuentoGeneral,
      'efectivo_recibido': _metodoPago == 'efectivo' ? efectivoRecibido : 0,
      'detalles': _carrito
          .map((p) => {
                'producto_id': p['id'],
                'cantidad': p['cantidad_factura'],
                'precio_unitario': p['precio'],
                'descuento': _descuentoLinea(p),
              })
          .toList()
    };

    final resultado = await ApiService.crearFactura(datos);
    setState(() => _procesando = false);

    if (resultado['exito'] == true) {
      if (mounted) {
        String msg = '✅ Venta realizada con éxito';
        if (puntosGanados > 0 && _clienteSeleccionado != null) {
          msg += '\n¡El cliente ganó $puntosGanados puntos!';
        }
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(
            content: Text(msg),
            backgroundColor: Colors.green,
            duration: const Duration(seconds: 4)));
        Navigator.pop(context, true);
      }
    } else {
      if (mounted) {
        showDialog(
            context: context,
            builder: (context) => AlertDialog(
                    title: const Text('Error al Facturar'),
                    content: Text(resultado['error'] ?? 'Error'),
                    actions: [
                      TextButton(
                          onPressed: () => Navigator.pop(context),
                          child: const Text('OK'))
                    ]));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Shortcuts(
      shortcuts: const {
        SingleActivator(LogicalKeyboardKey.enter, control: true):
            _ConfirmarVentaIntent(),
      },
      child: Actions(
        actions: {
          _ConfirmarVentaIntent:
              CallbackAction<_ConfirmarVentaIntent>(onInvoke: (_) {
            if (!_procesando) _guardarFactura();
            return null;
          }),
        },
        child: Scaffold(
          backgroundColor: const Color(0xFFF8FAFC),
          appBar:
              AppBar(title: const Text('Nueva Venta Directa'), elevation: 0),
          body: _cargando
              ? const Center(
                  child: CircularProgressIndicator(color: Colors.black))
              : Column(
                  children: [
                    Container(
                      color: Colors.white,
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        children: [
                          Autocomplete<Map<String, dynamic>>(
                            displayStringForOption:
                                (Map<String, dynamic> option) =>
                                    option['nombre'],
                            optionsBuilder:
                                (TextEditingValue textEditingValue) {
                              if (textEditingValue.text == '') {
                                return const Iterable<
                                    Map<String, dynamic>>.empty();
                              }
                              return _clientes
                                  .cast<Map<String, dynamic>>()
                                  .where((Map<String, dynamic> option) {
                                return option['nombre']
                                        .toString()
                                        .toLowerCase()
                                        .contains(textEditingValue.text
                                            .toLowerCase()) ||
                                    option['cedula']
                                        .toString()
                                        .contains(textEditingValue.text);
                              });
                            },
                            onSelected: (Map<String, dynamic> selection) {
                              setState(() => _clienteSeleccionado = selection);
                            },
                            fieldViewBuilder: (context, controller, focusNode,
                                onFieldSubmitted) {
                              return TextField(
                                controller: controller,
                                focusNode: focusNode,
                                decoration: InputDecoration(
                                  labelText: 'Buscar Cliente (Fidelidad)',
                                  hintText: 'Nombre o cédula...',
                                  prefixIcon: const Icon(Icons.person_search),
                                  suffixIcon: _clienteSeleccionado != null
                                      ? IconButton(
                                          icon: const Icon(Icons.clear,
                                              color: Colors.red),
                                          onPressed: () {
                                            setState(() =>
                                                _clienteSeleccionado = null);
                                            controller.clear();
                                          })
                                      : null,
                                  filled: true,
                                  fillColor: const Color(0xFFF1F5F9),
                                  border: OutlineInputBorder(
                                      borderSide: BorderSide.none,
                                      borderRadius: BorderRadius.circular(12)),
                                ),
                              );
                            },
                          ),
                          if (_clienteSeleccionado == null) ...[
                            const SizedBox(height: 12),
                            TextField(
                              controller: _clienteController,
                              decoration: const InputDecoration(
                                labelText: 'Nombre Cliente Ocasional',
                                prefixIcon: Icon(Icons.person_outline),
                                filled: true,
                                fillColor: Color(0xFFF1F5F9),
                                border: OutlineInputBorder(
                                    borderSide: BorderSide.none,
                                    borderRadius:
                                        BorderRadius.all(Radius.circular(12))),
                              ),
                            ),
                            const SizedBox(height: 8),
                            Align(
                              alignment: Alignment.centerLeft,
                              child: TextButton.icon(
                                onPressed: _registrarClienteNuevo,
                                style: TextButton.styleFrom(
                                  foregroundColor: Colors.pink,
                                  padding: const EdgeInsets.symmetric(
                                      horizontal: 8, vertical: 4),
                                ),
                                icon: const Icon(Icons.person_add_alt_1,
                                    size: 18),
                                label: const Text(
                                  '¿Cliente nuevo? Regístralo para que gane puntos',
                                  style: TextStyle(
                                      fontSize: 12,
                                      fontWeight: FontWeight.w600),
                                ),
                              ),
                            ),
                          ] else ...[
                            const SizedBox(height: 12),
                            Container(
                              padding: const EdgeInsets.all(12),
                              decoration: BoxDecoration(
                                  color: Colors.blue.shade50,
                                  borderRadius: BorderRadius.circular(12),
                                  border:
                                      Border.all(color: Colors.blue.shade200)),
                              child: Row(
                                children: [
                                  const Icon(Icons.stars, color: Colors.blue),
                                  const SizedBox(width: 8),
                                  Expanded(
                                    child: Text(
                                        'Cliente: ${_clienteSeleccionado!['nombre']}\nPuntos actuales: ${_clienteSeleccionado!['puntos_acumulados']}',
                                        style: const TextStyle(
                                            fontWeight: FontWeight.bold,
                                            fontSize: 13,
                                            color: Colors.blue)),
                                  ),
                                ],
                              ),
                            ),
                          ],
                        ],
                      ),
                    ),
                    Padding(
                      padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
                      child: TextField(
                        controller: _busquedaController,
                        decoration: InputDecoration(
                          hintText:
                              'Buscar: nombre, código, marca, modelo o año...',
                          prefixIcon: const Icon(Icons.search),
                          suffixIcon: IconButton(
                              icon: const Icon(Icons.qr_code_scanner),
                              onPressed: _escanearCodigo),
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
                                        fontWeight: FontWeight.bold,
                                        fontSize: 13)),
                                Text('Stock: ${p['cantidad']}',
                                    style: TextStyle(
                                        color: p['cantidad'] < 5
                                            ? Colors.red
                                            : Colors.green,
                                        fontSize: 11)),
                                const Spacer(),
                                Row(
                                  mainAxisAlignment:
                                      MainAxisAlignment.spaceBetween,
                                  children: [
                                    Text('₡${p['precio']}',
                                        style: const TextStyle(
                                            fontWeight: FontWeight.w900,
                                            color: Colors.blue,
                                            fontSize: 12)),
                                    InkWell(
                                      onTap: () => _agregarAlCarrito(p),
                                      child: Container(
                                        padding: const EdgeInsets.all(4),
                                        decoration: const BoxDecoration(
                                            color: Colors.blue,
                                            shape: BoxShape.circle),
                                        child: const Icon(Icons.add,
                                            color: Colors.white, size: 16),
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
                      child: _carrito.isEmpty
                          ? Center(
                              child: Column(
                                  mainAxisAlignment: MainAxisAlignment.center,
                                  children: [
                                  Icon(Icons.shopping_cart_outlined,
                                      size: 40, color: Colors.grey.shade300),
                                  const Text('Selecciona productos para vender',
                                      style: TextStyle(color: Colors.grey))
                                ]))
                          : ListView.builder(
                              padding:
                                  const EdgeInsets.symmetric(horizontal: 16),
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
                                            fontWeight: FontWeight.bold,
                                            fontSize: 14)),
                                    subtitle: Text(
                                        '₡${p['precio']} x ${p['cantidad_factura']} = ₡${(_subtotalBrutoItem(p) - _descuentoLinea(p)).toStringAsFixed(0)}${_descuentoLinea(p) > 0 ? ' (desc. ₡${_descuentoLinea(p).toStringAsFixed(0)})' : ''}'),
                                    onTap: () => _editarDescuentoLinea(index),
                                    trailing: Row(
                                      mainAxisSize: MainAxisSize.min,
                                      children: [
                                        IconButton(
                                            icon: const Icon(
                                                Icons.remove_circle_outline,
                                                color: Colors.red),
                                            onPressed: () {
                                              setState(() {
                                                if (p['cantidad_factura'] > 1) {
                                                  p['cantidad_factura']--;
                                                } else {
                                                  _carrito.removeAt(index);
                                                }
                                              });
                                            }),
                                        Text('${p['cantidad_factura']}',
                                            style: const TextStyle(
                                                fontWeight: FontWeight.bold)),
                                        IconButton(
                                            icon: const Icon(
                                                Icons.add_circle_outline,
                                                color: Colors.green),
                                            onPressed: () {
                                              if (p['cantidad_factura'] <
                                                  p['cantidad']) {
                                                setState(() =>
                                                    p['cantidad_factura']++);
                                              }
                                            }),
                                      ],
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
                          DropdownButtonFormField<String>(
                            initialValue: _metodoPago,
                            decoration: const InputDecoration(
                                labelText: 'Método de pago',
                                prefixIcon: Icon(Icons.payments_outlined),
                                isDense: true,
                                border: OutlineInputBorder()),
                            items: const [
                              DropdownMenuItem(
                                  value: 'efectivo', child: Text('Efectivo')),
                              DropdownMenuItem(
                                  value: 'tarjeta', child: Text('Tarjeta')),
                              DropdownMenuItem(
                                  value: 'sinpe', child: Text('SINPE Móvil')),
                              DropdownMenuItem(
                                  value: 'transferencia',
                                  child: Text('Transferencia')),
                            ],
                            onChanged: (value) => setState(
                                () => _metodoPago = value ?? 'efectivo'),
                          ),
                          const SizedBox(height: 10),
                          TextField(
                            controller: _descuentoController,
                            keyboardType: const TextInputType.numberWithOptions(
                                decimal: true),
                            decoration: const InputDecoration(
                                labelText: 'Descuento general',
                                prefixText: '₡ ',
                                prefixIcon: Icon(Icons.discount_outlined),
                                isDense: true,
                                border: OutlineInputBorder()),
                          ),
                          if (_metodoPago == 'efectivo') ...[
                            const SizedBox(height: 10),
                            TextField(
                              controller: _efectivoController,
                              keyboardType:
                                  const TextInputType.numberWithOptions(
                                      decimal: true),
                              decoration: const InputDecoration(
                                  labelText: 'Efectivo recibido',
                                  prefixText: '₡ ',
                                  prefixIcon: Icon(
                                      Icons.account_balance_wallet_outlined),
                                  isDense: true,
                                  border: OutlineInputBorder()),
                            ),
                          ],
                          const SizedBox(height: 12),
                          if (_clienteSeleccionado != null && puntosGanados > 0)
                            Padding(
                              padding: const EdgeInsets.only(bottom: 12),
                              child: Row(
                                mainAxisAlignment: MainAxisAlignment.center,
                                children: [
                                  const Icon(Icons.add_circle,
                                      color: Colors.blue, size: 16),
                                  const SizedBox(width: 4),
                                  Text(
                                      'El cliente ganará $puntosGanados puntos',
                                      style: const TextStyle(
                                          color: Colors.blue,
                                          fontWeight: FontWeight.bold,
                                          fontSize: 13)),
                                ],
                              ),
                            ),
                          Row(
                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                              children: [
                                const Text('SUBTOTAL',
                                    style: TextStyle(color: Colors.grey)),
                                Text('₡${subtotalBruto.toStringAsFixed(0)}'),
                              ]),
                          if (descuentosLineas + descuentoGeneral > 0)
                            Row(
                                mainAxisAlignment:
                                    MainAxisAlignment.spaceBetween,
                                children: [
                                  const Text('DESCUENTO',
                                      style: TextStyle(color: Colors.red)),
                                  Text(
                                      '- ₡${(descuentosLineas + descuentoGeneral).toStringAsFixed(0)}',
                                      style:
                                          const TextStyle(color: Colors.red)),
                                ]),
                          Row(
                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                              children: [
                                const Text('IVA',
                                    style: TextStyle(color: Colors.grey)),
                                Text('₡${impuesto.toStringAsFixed(0)}'),
                              ]),
                          const Divider(),
                          Row(
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              const Text('TOTAL A COBRAR',
                                  style: TextStyle(
                                      fontWeight: FontWeight.bold,
                                      color: Colors.grey)),
                              Text('₡${total.toStringAsFixed(0)}',
                                  style: const TextStyle(
                                      fontSize: 26,
                                      fontWeight: FontWeight.w900,
                                      color: Colors.green)),
                            ],
                          ),
                          if (_metodoPago == 'efectivo')
                            Row(
                                mainAxisAlignment:
                                    MainAxisAlignment.spaceBetween,
                                children: [
                                  const Text('CAMBIO',
                                      style: TextStyle(
                                          fontWeight: FontWeight.bold,
                                          color: Colors.blue)),
                                  Text('₡${cambio.toStringAsFixed(0)}',
                                      style: const TextStyle(
                                          fontWeight: FontWeight.bold,
                                          color: Colors.blue)),
                                ]),
                          const SizedBox(height: 20),
                          SizedBox(
                            width: double.infinity,
                            child: ElevatedButton(
                              onPressed: _procesando ? null : _guardarFactura,
                              style: ElevatedButton.styleFrom(
                                padding:
                                    const EdgeInsets.symmetric(vertical: 18),
                                shape: RoundedRectangleBorder(
                                    borderRadius: BorderRadius.circular(15)),
                                backgroundColor: const Color(0xFF0F172A),
                              ),
                              child: Text(
                                  _procesando
                                      ? 'PROCESANDO...'
                                      : 'CONFIRMAR VENTA',
                                  style: const TextStyle(
                                      fontWeight: FontWeight.bold,
                                      color: Colors.white)),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
        ),
      ),
    );
  }
}

class _ConfirmarVentaIntent extends Intent {
  const _ConfirmarVentaIntent();
}
