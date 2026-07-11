import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:mobile_scanner/mobile_scanner.dart';
import '../services/api_service.dart';
import '../theme/app_theme.dart';

class ProductoFormScreen extends StatefulWidget {
  final Map<String, dynamic>? producto; // null = crear, no null = editar

  const ProductoFormScreen({super.key, this.producto});

  @override
  State<ProductoFormScreen> createState() => _ProductoFormScreenState();
}

class _ProductoFormScreenState extends State<ProductoFormScreen> {
  final _formKey = GlobalKey<FormState>();
  final _nombreController = TextEditingController();
  final _codigoController = TextEditingController();
  final _precioController = TextEditingController();
  final _cantidadController = TextEditingController();
  final _pasilloController = TextEditingController();
  final _estanteController = TextEditingController();
  final _proveedorController = TextEditingController();
  final _descripcionController = TextEditingController();
  // Ficha técnica del PRODUCTO (marca del repuesto: Castrol, Bosch, NGK)
  final _marcaProductoController = TextEditingController();
  final _modeloProductoController = TextEditingController();
  // Compatibilidad con VEHÍCULO (Toyota, Corolla, rango de años)
  final _marcaController = TextEditingController();
  final _modeloController = TextEditingController();
  final _categoriaController = TextEditingController();
  final _anioController = TextEditingController();
  final _anioFinController = TextEditingController();

  bool _guardando = false;
  bool get _esEdicion => widget.producto != null;

  @override
  void initState() {
    super.initState();
    if (_esEdicion) {
      _cargarDatosProducto();
    }
  }

  void _cargarDatosProducto() {
    final p = widget.producto!;
    _nombreController.text = p['nombre'] ?? '';
    _codigoController.text = p['codigo_barra'] ?? '';
    _precioController.text = (p['precio'] ?? 0).toString();
    _cantidadController.text = (p['cantidad'] ?? 0).toString();
    _pasilloController.text = p['pasillo'] ?? '';
    _estanteController.text = p['estante'] ?? '';
    _proveedorController.text = p['proveedor'] ?? '';
    _descripcionController.text = p['descripcion'] ?? '';
    // Ficha técnica del producto (marca del repuesto)
    _marcaProductoController.text = p['marca'] ?? '';
    _modeloProductoController.text = p['modelo'] ?? '';
    // Compatibilidad con vehículo
    _marcaController.text = p['marca_vehiculo'] ?? '';
    _modeloController.text = p['modelo_vehiculo'] ?? '';
    _categoriaController.text = p['categoria'] ?? '';
    _anioController.text = p['año_inicio']?.toString() ?? '';
    _anioFinController.text = p['año_fin']?.toString() ?? '';
  }

  @override
  void dispose() {
    _nombreController.dispose();
    _codigoController.dispose();
    _precioController.dispose();
    _cantidadController.dispose();
    _pasilloController.dispose();
    _estanteController.dispose();
    _proveedorController.dispose();
    _descripcionController.dispose();
    _marcaController.dispose();
    _modeloController.dispose();
    _categoriaController.dispose();
    _anioController.dispose();
    _anioFinController.dispose();
    _marcaProductoController.dispose();
    _modeloProductoController.dispose();
    super.dispose();
  }

  Future<void> _guardar() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() => _guardando = true);

    final datos = {
      'nombre': _nombreController.text.trim(),
      'codigo_barra': _codigoController.text.trim(),
      'precio': double.tryParse(_precioController.text) ?? 0,
      'cantidad': int.tryParse(_cantidadController.text) ?? 0,
      'pasillo': _pasilloController.text.trim(),
      'estante': _estanteController.text.trim(),
      'proveedor': _proveedorController.text.trim(),
      'descripcion': _descripcionController.text.trim(),
      // Ficha técnica del producto (marca del repuesto: Castrol, Bosch...)
      'marca': _marcaProductoController.text.trim(),
      'modelo': _modeloProductoController.text.trim(),
      // Compatibilidad con vehículo
      'marca_vehiculo': _marcaController.text.trim(),
      'modelo_vehiculo': _modeloController.text.trim(),
      'categoria': _categoriaController.text.trim(),
      'año_inicio': int.tryParse(_anioController.text),
      'año_fin': int.tryParse(_anioFinController.text),
    };

    bool exito;
    if (_esEdicion) {
      exito =
          await ApiService.actualizarProducto(widget.producto!['id'], datos);
    } else {
      exito = await ApiService.crearProducto(datos);
    }

    setState(() => _guardando = false);

    if (mounted) {
      if (exito) {
        Navigator.pop(context, true);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content:
                Text(_esEdicion ? 'Producto actualizado' : 'Producto creado'),
            backgroundColor: Colors.green,
          ),
        );
      } else {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Error al guardar el producto'),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(_esEdicion ? 'Editar Producto' : 'Nuevo Producto'),
        actions: [
          if (_esEdicion)
            Container(
              margin: const EdgeInsets.only(right: 8),
              decoration: BoxDecoration(
                color: AppTheme.errorColor.withValues(alpha: 0.1),
                borderRadius: BorderRadius.circular(12),
              ),
              child: IconButton(
                icon: const Icon(Icons.delete_rounded,
                    color: AppTheme.errorColor),
                onPressed: _eliminarProducto,
              ),
            ),
        ],
      ),
      body: Column(
        children: [
          Expanded(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(16),
              child: Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    _buildSectionHeader(
                        'Información Básica', Icons.info_rounded),
                    const SizedBox(height: 12),
                    TextFormField(
                      controller: _nombreController,
                      decoration: const InputDecoration(
                        labelText: 'Nombre del Producto *',
                        prefixIcon: Icon(Icons.inventory_2_rounded),
                        helperText: 'Ej: Filtro de aceite, Batería 12V',
                      ),
                      validator: (v) {
                        if (v == null || v.isEmpty) {
                          return 'El nombre es requerido';
                        }
                        if (v.length < 3) return 'Mínimo 3 caracteres';
                        return null;
                      },
                      textCapitalization: TextCapitalization.words,
                    ),
                    const SizedBox(height: 16),
                    TextFormField(
                      controller: _codigoController,
                      decoration: InputDecoration(
                        labelText: 'Código de Barra',
                        prefixIcon: const Icon(Icons.qr_code_rounded),
                        suffixIcon: Container(
                          margin: const EdgeInsets.only(right: 8),
                          child: ElevatedButton.icon(
                            onPressed: _escanearCodigo,
                            icon: const Icon(Icons.qr_code_scanner_rounded,
                                size: 18),
                            label: const Text('Escanear'),
                            style: ElevatedButton.styleFrom(
                              padding: const EdgeInsets.symmetric(
                                  horizontal: 12, vertical: 8),
                            ),
                          ),
                        ),
                        helperText: 'Escanea o ingresa el código manualmente',
                      ),
                      keyboardType: TextInputType.number,
                      inputFormatters: [FilteringTextInputFormatter.digitsOnly],
                    ),
                    const SizedBox(height: 16),
                    _buildSectionHeader(
                        'Precios y Stock', Icons.payments_rounded),
                    const SizedBox(height: 12),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: _precioController,
                            decoration: const InputDecoration(
                              labelText: 'Precio *',
                              prefixIcon: Icon(Icons.price_check_rounded),
                              helperText: '₡0.00',
                              suffixText: '₡',
                            ),
                            keyboardType: const TextInputType.numberWithOptions(
                                decimal: true),
                            validator: (v) {
                              if (v == null || v.isEmpty) {
                                return 'El precio es requerido';
                              }
                              final precio = double.tryParse(v);
                              if (precio == null || precio <= 0) {
                                return 'Precio inválido';
                              }
                              return null;
                            },
                          ),
                        ),
                        const SizedBox(width: 16),
                        Expanded(
                          child: TextFormField(
                            controller: _cantidadController,
                            decoration: const InputDecoration(
                              labelText: 'Cantidad *',
                              prefixIcon: Icon(Icons.inventory_rounded),
                              helperText: 'Unidades disponibles',
                            ),
                            keyboardType: TextInputType.number,
                            inputFormatters: [
                              FilteringTextInputFormatter.digitsOnly
                            ],
                            validator: (v) {
                              if (v == null || v.isEmpty) {
                                return 'La cantidad es requerida';
                              }
                              final cantidad = int.tryParse(v);
                              if (cantidad == null || cantidad < 0) {
                                return 'Cantidad inválida';
                              }
                              return null;
                            },
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 16),
                    _buildSectionHeader('Ubicación', Icons.location_on_rounded),
                    const SizedBox(height: 12),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: _pasilloController,
                            decoration: const InputDecoration(
                              labelText: 'Pasillo',
                              prefixIcon: Icon(Icons.door_sliding_rounded),
                              helperText: 'Ej: A, B, C',
                            ),
                            textCapitalization: TextCapitalization.characters,
                          ),
                        ),
                        const SizedBox(width: 16),
                        Expanded(
                          child: TextFormField(
                            controller: _estanteController,
                            decoration: const InputDecoration(
                              labelText: 'Estante',
                              prefixIcon: Icon(Icons.library_books_rounded),
                              helperText: 'Ej: 1, 2, 3',
                            ),
                            textCapitalization: TextCapitalization.characters,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 16),
                    _buildSectionHeader(
                        'Ficha Técnica del Producto', Icons.sell_rounded),
                    const SizedBox(height: 12),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: _marcaProductoController,
                            decoration: const InputDecoration(
                              labelText: 'Marca del producto',
                              prefixIcon:
                                  Icon(Icons.branding_watermark_outlined),
                              helperText: 'Ej: Castrol, Bosch, NGK',
                            ),
                            textCapitalization: TextCapitalization.words,
                          ),
                        ),
                        const SizedBox(width: 16),
                        Expanded(
                          child: TextFormField(
                            controller: _modeloProductoController,
                            decoration: const InputDecoration(
                              labelText: 'Modelo / referencia',
                              prefixIcon: Icon(Icons.qr_code_2_rounded),
                              helperText: 'Ej: 20W50, BA4800',
                            ),
                            textCapitalization: TextCapitalization.characters,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 12),
                    TextFormField(
                      controller: _categoriaController,
                      decoration: const InputDecoration(
                        labelText: 'Categoría',
                        prefixIcon: Icon(Icons.category_rounded),
                        helperText: 'Ej: Frenos, Filtros, Lubricantes',
                      ),
                      textCapitalization: TextCapitalization.words,
                    ),
                    const SizedBox(height: 16),
                    _buildSectionHeader('Compatibilidad con Vehículo',
                        Icons.car_repair_rounded),
                    const SizedBox(height: 12),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: _marcaController,
                            decoration: const InputDecoration(
                              labelText: 'Marca del vehículo',
                              prefixIcon: Icon(Icons.local_shipping_rounded),
                              helperText: 'Ej: Toyota, Nissan',
                            ),
                            textCapitalization: TextCapitalization.words,
                          ),
                        ),
                        const SizedBox(width: 16),
                        Expanded(
                          child: TextFormField(
                            controller: _modeloController,
                            decoration: const InputDecoration(
                              labelText: 'Modelo',
                              prefixIcon: Icon(Icons.style_rounded),
                              helperText: 'Ej: Corolla, D21',
                            ),
                            textCapitalization: TextCapitalization.words,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 12),
                    Row(
                      children: [
                        Expanded(
                          child: TextFormField(
                            controller: _anioController,
                            decoration: const InputDecoration(
                              labelText: 'Año desde',
                              prefixIcon: Icon(Icons.calendar_today_rounded),
                              helperText: 'Ej: 2010',
                            ),
                            keyboardType: TextInputType.number,
                            inputFormatters: [
                              FilteringTextInputFormatter.digitsOnly
                            ],
                          ),
                        ),
                        const SizedBox(width: 16),
                        Expanded(
                          child: TextFormField(
                            controller: _anioFinController,
                            decoration: const InputDecoration(
                              labelText: 'Año hasta',
                              prefixIcon: Icon(Icons.event_rounded),
                              helperText: 'Vacío = actual',
                            ),
                            keyboardType: TextInputType.number,
                            inputFormatters: [
                              FilteringTextInputFormatter.digitsOnly
                            ],
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 16),
                    _buildSectionHeader(
                        'Información Adicional', Icons.more_horiz_rounded),
                    const SizedBox(height: 12),
                    TextFormField(
                      controller: _proveedorController,
                      decoration: const InputDecoration(
                        labelText: 'Proveedor',
                        prefixIcon: Icon(Icons.business_rounded),
                        helperText: 'Nombre del proveedor (opcional)',
                      ),
                      textCapitalization: TextCapitalization.words,
                    ),
                    const SizedBox(height: 12),
                    TextFormField(
                      controller: _descripcionController,
                      decoration: const InputDecoration(
                        labelText: 'Descripción',
                        prefixIcon: Icon(Icons.description_rounded),
                        alignLabelWithHint: true,
                        helperText: 'Detalles adicionales del producto',
                      ),
                      maxLines: 2,
                      textCapitalization: TextCapitalization.sentences,
                    ),
                    const SizedBox(height: 20),
                  ],
                ),
              ),
            ),
          ),
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: Colors.white,
              boxShadow: [
                BoxShadow(
                  color: Colors.black.withValues(alpha: 0.1),
                  blurRadius: 10,
                  offset: const Offset(0, -2),
                ),
              ],
            ),
            child: ElevatedButton.icon(
              onPressed: _guardando ? null : _guardar,
              icon: _guardando
                  ? const SizedBox(
                      width: 20,
                      height: 20,
                      child: CircularProgressIndicator(
                        strokeWidth: 2,
                        color: Colors.white,
                      ),
                    )
                  : const Icon(Icons.save_rounded),
              label: Text(
                _guardando
                    ? 'Guardando...'
                    : (_esEdicion ? 'Actualizar Producto' : 'Guardar Producto'),
              ),
              style: ElevatedButton.styleFrom(
                padding: const EdgeInsets.symmetric(vertical: 16),
                backgroundColor:
                    _esEdicion ? AppTheme.accentColor : AppTheme.primaryColor,
                foregroundColor: Colors.white,
                elevation: 4,
                minimumSize: const Size(double.infinity, 48),
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildSectionHeader(String title, IconData icon) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
      decoration: BoxDecoration(
        color: Theme.of(context)
            .colorScheme
            .primaryContainer
            .withValues(alpha: 0.3),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        children: [
          Icon(
            icon,
            color: Theme.of(context).colorScheme.primary,
            size: 20,
          ),
          const SizedBox(width: 12),
          Text(
            title,
            style: Theme.of(context).textTheme.titleMedium?.copyWith(
                  color: Theme.of(context).colorScheme.primary,
                  fontWeight: FontWeight.bold,
                ),
          ),
        ],
      ),
    );
  }

  void _escanearCodigo() async {
    final result = await Navigator.push<String?>(
      context,
      MaterialPageRoute(
        builder: (context) => _ScannerProductoScreen(
          onBarcodeDetected: (codigo) {
            Navigator.pop(context, codigo);
          },
        ),
      ),
    );
    if (result != null) {
      _codigoController.text = result;
    }
  }

  Future<void> _eliminarProducto() async {
    final confirmar = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Eliminar producto'),
        content: const Text('¿Estás seguro de eliminar este producto?'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Cancelar'),
          ),
          ElevatedButton(
            onPressed: () => Navigator.pop(context, true),
            style: ElevatedButton.styleFrom(backgroundColor: Colors.red),
            child: const Text('Eliminar'),
          ),
        ],
      ),
    );

    if (confirmar == true) {
      final exito = await ApiService.eliminarProducto(widget.producto!['id']);
      if (mounted) {
        if (exito) {
          Navigator.pop(context, true);
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(
              content: Text('Producto eliminado'),
              backgroundColor: Colors.green,
            ),
          );
        } else {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(
              content: Text('Error al eliminar el producto'),
              backgroundColor: Colors.red,
            ),
          );
        }
      }
    }
  }
}

class _ScannerProductoScreen extends StatefulWidget {
  final Function(String) onBarcodeDetected;

  const _ScannerProductoScreen({required this.onBarcodeDetected});

  @override
  State<_ScannerProductoScreen> createState() => _ScannerProductoScreenState();
}

class _ScannerProductoScreenState extends State<_ScannerProductoScreen> {
  final MobileScannerController controller = MobileScannerController(
    detectionSpeed: DetectionSpeed.normal,
    facing: CameraFacing.back,
  );
  bool escaneado = false;

  @override
  void dispose() {
    controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Escanear Código'),
        backgroundColor: Colors.black,
        foregroundColor: Colors.white,
        actions: [
          Container(
            margin: const EdgeInsets.only(right: 8),
            decoration: BoxDecoration(
              color: Colors.white.withValues(alpha: 0.2),
              borderRadius: BorderRadius.circular(12),
            ),
            child: IconButton(
              icon: const Icon(Icons.flash_on_rounded),
              onPressed: () => controller.toggleTorch(),
            ),
          ),
        ],
      ),
      body: Stack(
        children: [
          MobileScanner(
            controller: controller,
            onDetect: (capture) {
              if (escaneado) return;
              final barcodes = capture.barcodes;
              for (final barcode in barcodes) {
                if (barcode.rawValue != null) {
                  escaneado = true;
                  controller.stop();
                  widget.onBarcodeDetected(barcode.rawValue!);
                  return;
                }
              }
            },
          ),
          Center(
            child: Container(
              width: 250,
              height: 250,
              decoration: BoxDecoration(
                border: Border.all(color: Colors.white, width: 2),
                borderRadius: BorderRadius.circular(12),
              ),
              child: const Center(
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(
                      Icons.qr_code_scanner_rounded,
                      color: Colors.white,
                      size: 48,
                    ),
                    SizedBox(height: 8),
                    Text(
                      'Escanea el código',
                      style: TextStyle(
                        color: Colors.white,
                        fontSize: 16,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
          Positioned(
            top: 100,
            left: 50,
            child: Container(
              width: 30,
              height: 30,
              decoration: const BoxDecoration(
                border: Border(
                  top: BorderSide(color: AppTheme.primaryColor, width: 3),
                  left: BorderSide(color: AppTheme.primaryColor, width: 3),
                ),
              ),
            ),
          ),
          Positioned(
            top: 100,
            right: 50,
            child: Container(
              width: 30,
              height: 30,
              decoration: const BoxDecoration(
                border: Border(
                  top: BorderSide(color: AppTheme.primaryColor, width: 3),
                  right: BorderSide(color: AppTheme.primaryColor, width: 3),
                ),
              ),
            ),
          ),
          Positioned(
            bottom: 100,
            left: 50,
            child: Container(
              width: 30,
              height: 30,
              decoration: const BoxDecoration(
                border: Border(
                  bottom: BorderSide(color: AppTheme.primaryColor, width: 3),
                  left: BorderSide(color: AppTheme.primaryColor, width: 3),
                ),
              ),
            ),
          ),
          Positioned(
            bottom: 100,
            right: 50,
            child: Container(
              width: 30,
              height: 30,
              decoration: const BoxDecoration(
                border: Border(
                  bottom: BorderSide(color: AppTheme.primaryColor, width: 3),
                  right: BorderSide(color: AppTheme.primaryColor, width: 3),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
