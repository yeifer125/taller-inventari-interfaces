import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../services/api_service.dart';

/// Formulario para registrar un cliente nuevo.
///
/// Se muestra como bottom sheet y devuelve el cliente creado (Map) o null.
/// Uso:
///   final cliente = await mostrarFormularioNuevoCliente(context);
///   if (cliente != null) { ... }
Future<Map<String, dynamic>?> mostrarFormularioNuevoCliente(
  BuildContext context, {
  String? nombreInicial,
}) {
  return showModalBottomSheet<Map<String, dynamic>>(
    context: context,
    isScrollControlled: true,
    backgroundColor: Colors.white,
    shape: const RoundedRectangleBorder(
      borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
    ),
    builder: (_) => _FormularioNuevoCliente(nombreInicial: nombreInicial),
  );
}

class _FormularioNuevoCliente extends StatefulWidget {
  final String? nombreInicial;

  const _FormularioNuevoCliente({this.nombreInicial});

  @override
  State<_FormularioNuevoCliente> createState() =>
      _FormularioNuevoClienteState();
}

class _FormularioNuevoClienteState extends State<_FormularioNuevoCliente> {
  final _formKey = GlobalKey<FormState>();
  late final TextEditingController _nombreCtrl;
  final _cedulaCtrl = TextEditingController();
  final _telefonoCtrl = TextEditingController();
  final _emailCtrl = TextEditingController();
  final _direccionCtrl = TextEditingController();
  bool _guardando = false;

  @override
  void initState() {
    super.initState();
    _nombreCtrl = TextEditingController(text: widget.nombreInicial ?? '');
  }

  @override
  void dispose() {
    _nombreCtrl.dispose();
    _cedulaCtrl.dispose();
    _telefonoCtrl.dispose();
    _emailCtrl.dispose();
    _direccionCtrl.dispose();
    super.dispose();
  }

  Future<void> _guardar() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() => _guardando = true);

    final res = await ApiService.crearCliente({
      'nombre': _nombreCtrl.text.trim(),
      'cedula': _cedulaCtrl.text.trim(),
      if (_telefonoCtrl.text.trim().isNotEmpty)
        'telefono': _telefonoCtrl.text.trim(),
      if (_emailCtrl.text.trim().isNotEmpty) 'email': _emailCtrl.text.trim(),
      if (_direccionCtrl.text.trim().isNotEmpty)
        'direccion': _direccionCtrl.text.trim(),
    });

    if (!mounted) return;
    setState(() => _guardando = false);

    if (res['exito'] == true) {
      Navigator.pop(context, res['datos'] as Map<String, dynamic>);
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('❌ ${res['error']}'),
          backgroundColor: Colors.red,
        ),
      );
    }
  }

  InputDecoration _decoracion(String label, IconData icono, {String? hint}) {
    return InputDecoration(
      labelText: label,
      hintText: hint,
      prefixIcon: Icon(icono, size: 20),
      border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
      contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
      isDense: true,
    );
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      // Deja espacio para el teclado en celulares
      padding:
          EdgeInsets.only(bottom: MediaQuery.of(context).viewInsets.bottom),
      child: SingleChildScrollView(
        padding: const EdgeInsets.fromLTRB(20, 16, 20, 24),
        child: Form(
          key: _formKey,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              // Barrita superior
              Center(
                child: Container(
                  width: 40,
                  height: 4,
                  margin: const EdgeInsets.only(bottom: 16),
                  decoration: BoxDecoration(
                    color: Colors.grey.shade300,
                    borderRadius: BorderRadius.circular(2),
                  ),
                ),
              ),
              Row(
                children: [
                  Container(
                    padding: const EdgeInsets.all(8),
                    decoration: BoxDecoration(
                      color: Colors.pink.withValues(alpha: 0.1),
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: const Icon(Icons.person_add_alt_1,
                        color: Colors.pink, size: 22),
                  ),
                  const SizedBox(width: 12),
                  const Text(
                    'Nuevo Cliente',
                    style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                  ),
                ],
              ),
              const SizedBox(height: 6),
              Text(
                'El cliente acumulará puntos en cada compra',
                style: TextStyle(fontSize: 12, color: Colors.grey.shade600),
              ),
              const SizedBox(height: 20),

              TextFormField(
                controller: _nombreCtrl,
                textCapitalization: TextCapitalization.words,
                decoration:
                    _decoracion('Nombre completo *', Icons.person_outline),
                validator: (v) => (v == null || v.trim().isEmpty)
                    ? 'El nombre es requerido'
                    : null,
              ),
              const SizedBox(height: 12),

              TextFormField(
                controller: _cedulaCtrl,
                keyboardType: TextInputType.number,
                inputFormatters: [
                  FilteringTextInputFormatter.allow(RegExp(r'[0-9\-]')),
                ],
                decoration: _decoracion('Cédula *', Icons.badge_outlined,
                    hint: 'Ej: 1-1111-1111'),
                validator: (v) => (v == null || v.trim().isEmpty)
                    ? 'La cédula es requerida'
                    : null,
              ),
              const SizedBox(height: 12),

              TextFormField(
                controller: _telefonoCtrl,
                keyboardType: TextInputType.phone,
                inputFormatters: [
                  FilteringTextInputFormatter.allow(RegExp(r'[0-9\-\+ ]')),
                ],
                decoration: _decoracion('Teléfono', Icons.phone_outlined,
                    hint: 'Ej: 8888-8888'),
              ),
              const SizedBox(height: 12),

              TextFormField(
                controller: _emailCtrl,
                keyboardType: TextInputType.emailAddress,
                decoration:
                    _decoracion('Correo electrónico', Icons.email_outlined),
                validator: (v) {
                  if (v == null || v.trim().isEmpty) return null; // opcional
                  final regex = RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$');
                  return regex.hasMatch(v.trim()) ? null : 'Correo no válido';
                },
              ),
              const SizedBox(height: 12),

              TextFormField(
                controller: _direccionCtrl,
                textCapitalization: TextCapitalization.sentences,
                decoration:
                    _decoracion('Dirección', Icons.location_on_outlined),
              ),
              const SizedBox(height: 20),

              ElevatedButton.icon(
                onPressed: _guardando ? null : _guardar,
                style: ElevatedButton.styleFrom(
                  backgroundColor: const Color(0xFF0F172A),
                  foregroundColor: Colors.white,
                  padding: const EdgeInsets.symmetric(vertical: 14),
                  shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(12)),
                ),
                icon: _guardando
                    ? const SizedBox(
                        width: 16,
                        height: 16,
                        child: CircularProgressIndicator(
                            strokeWidth: 2, color: Colors.white),
                      )
                    : const Icon(Icons.save_outlined, size: 18),
                label: Text(_guardando ? 'Guardando...' : 'GUARDAR CLIENTE'),
              ),
              const SizedBox(height: 8),
              TextButton(
                onPressed: _guardando ? null : () => Navigator.pop(context),
                child: const Text('Cancelar',
                    style: TextStyle(color: Colors.grey)),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
