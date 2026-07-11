import 'package:flutter/material.dart';
import '../services/api_service.dart';

class EmpleadoFormScreen extends StatefulWidget {
  final Map<String, dynamic>? empleado;
  const EmpleadoFormScreen({super.key, this.empleado});

  @override
  State<EmpleadoFormScreen> createState() => _EmpleadoFormScreenState();
}

class _EmpleadoFormScreenState extends State<EmpleadoFormScreen> {
  final _formKey = GlobalKey<FormState>();
  final _nombreController = TextEditingController();
  final _apellidoController = TextEditingController();
  final _cedulaController = TextEditingController();
  final _telefonoController = TextEditingController();
  final _cargoController = TextEditingController();
  final _especialidadController = TextEditingController();
  final _salarioController = TextEditingController();

  bool _cargando = false;

  @override
  void initState() {
    super.initState();
    if (widget.empleado != null) {
      _nombreController.text = widget.empleado!['nombre'] ?? '';
      _apellidoController.text = widget.empleado!['apellido'] ?? '';
      _cedulaController.text = widget.empleado!['cedula'] ?? '';
      _telefonoController.text = widget.empleado!['telefono'] ?? '';
      _cargoController.text = widget.empleado!['cargo'] ?? '';
      _especialidadController.text = widget.empleado!['especialidad'] ?? '';
      _salarioController.text = widget.empleado!['salario']?.toString() ?? '';
    }
  }

  Future<void> _guardar() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() => _cargando = true);

    // Preparar datos, asegurando que salario sea un número válido o null
    double? salario;
    if (_salarioController.text.isNotEmpty) {
      salario = double.tryParse(_salarioController.text);
    }

    final datos = {
      'nombre': _nombreController.text.trim(),
      'apellido': _apellidoController.text.trim(),
      'cedula': _cedulaController.text.trim(),
      'telefono': _telefonoController.text.trim(),
      'cargo': _cargoController.text.trim(),
      'especialidad': _especialidadController.text.trim(),
      'salario': salario ?? 0.0,
    };

    bool exito;
    if (widget.empleado == null) {
      exito = await ApiService.crearEmpleado(datos);
    } else {
      exito =
          await ApiService.actualizarEmpleado(widget.empleado!['id'], datos);
    }

    setState(() => _cargando = false);

    if (exito) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
            content: Text('✅ Empleado guardado correctamente'),
            backgroundColor: Colors.green));
        Navigator.pop(context, true);
      }
    } else {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
          content: Text(
              '❌ Error al guardar. Verifique si la cédula ya existe o la conexión al servidor.'),
          backgroundColor: Colors.red,
          duration: Duration(seconds: 4),
        ));
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
            widget.empleado == null ? 'Nuevo Empleado' : 'Editar Empleado'),
        elevation: 0,
      ),
      body: _cargando
          ? const Center(child: CircularProgressIndicator())
          : SingleChildScrollView(
              padding: const EdgeInsets.all(24),
              child: Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text('Información Personal',
                        style: TextStyle(
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                            color: Color(0xFF0F172A))),
                    const SizedBox(height: 16),
                    TextFormField(
                      controller: _nombreController,
                      decoration: InputDecoration(
                        labelText: 'Nombre',
                        prefixIcon: const Icon(Icons.person_outline),
                        border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12)),
                      ),
                      validator: (v) =>
                          v!.isEmpty ? 'El nombre es obligatorio' : null,
                    ),
                    const SizedBox(height: 16),
                    TextFormField(
                      controller: _apellidoController,
                      decoration: InputDecoration(
                        labelText: 'Apellido',
                        prefixIcon: const Icon(Icons.person_outline),
                        border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12)),
                      ),
                      validator: (v) =>
                          v!.isEmpty ? 'El apellido es obligatorio' : null,
                    ),
                    const SizedBox(height: 16),
                    TextFormField(
                      controller: _cedulaController,
                      decoration: InputDecoration(
                        labelText: 'Cédula (Identificación)',
                        prefixIcon: const Icon(Icons.badge_outlined),
                        border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12)),
                        helperText: 'Debe ser única para cada empleado',
                      ),
                      validator: (v) =>
                          v!.isEmpty ? 'La cédula es obligatoria' : null,
                    ),
                    const SizedBox(height: 32),
                    const Text('Detalles Laborales',
                        style: TextStyle(
                            fontSize: 18,
                            fontWeight: FontWeight.bold,
                            color: Color(0xFF0F172A))),
                    const SizedBox(height: 16),
                    TextFormField(
                      controller: _cargoController,
                      decoration: InputDecoration(
                        labelText: 'Cargo (ej: Mecánico, Administrador)',
                        prefixIcon: const Icon(Icons.work_outline),
                        border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12)),
                        hintText:
                            'Use "Mecánico" para que aparezca en el taller',
                      ),
                    ),
                    const SizedBox(height: 16),
                    TextFormField(
                      controller: _especialidadController,
                      decoration: InputDecoration(
                        labelText: 'Especialidad',
                        prefixIcon: const Icon(Icons.star_outline),
                        border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12)),
                      ),
                    ),
                    const SizedBox(height: 16),
                    TextFormField(
                      controller: _salarioController,
                      decoration: InputDecoration(
                        labelText: 'Salario (opcional)',
                        prefixIcon: const Icon(Icons.payments_outlined),
                        border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12)),
                      ),
                      keyboardType: TextInputType.number,
                    ),
                    const SizedBox(height: 16),
                    TextFormField(
                      controller: _telefonoController,
                      decoration: InputDecoration(
                        labelText: 'Teléfono',
                        prefixIcon: const Icon(Icons.phone_outlined),
                        border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12)),
                      ),
                      keyboardType: TextInputType.phone,
                    ),
                    const SizedBox(height: 40),
                    SizedBox(
                      width: double.infinity,
                      height: 55,
                      child: ElevatedButton(
                        onPressed: _guardar,
                        style: ElevatedButton.styleFrom(
                          backgroundColor: const Color(0xFF0F172A),
                          shape: RoundedRectangleBorder(
                              borderRadius: BorderRadius.circular(12)),
                        ),
                        child: const Text('GUARDAR EMPLEADO',
                            style: TextStyle(
                                color: Colors.white,
                                fontWeight: FontWeight.bold,
                                fontSize: 16)),
                      ),
                    ),
                  ],
                ),
              ),
            ),
    );
  }
}
