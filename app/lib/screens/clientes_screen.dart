import 'package:flutter/material.dart';
import '../services/api_service.dart';
import '../widgets/nuevo_cliente_form.dart';

class ClientesScreen extends StatefulWidget {
  const ClientesScreen({super.key});

  @override
  State<ClientesScreen> createState() => _ClientesScreenState();
}

class _ClientesScreenState extends State<ClientesScreen> {
  List<dynamic> clientes = [];
  bool cargando = true;
  String filtro = "";

  @override
  void initState() {
    super.initState();
    _cargarClientes();
  }

  Future<void> _cargarClientes() async {
    setState(() => cargando = true);
    final lista = await ApiService.obtenerClientes();
    setState(() {
      clientes = lista;
      cargando = false;
    });
  }

  void _mostrarCanje(Map<String, dynamic> cliente) async {
    final premios = await ApiService.obtenerPremios();
    if (!mounted) return;

    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(20))),
      builder: (context) => DraggableScrollableSheet(
        initialChildSize: 0.7,
        expand: false,
        builder: (_, scrollController) => Column(
          children: [
            Padding(
              padding: const EdgeInsets.all(16.0),
              child: Text('Canjear Puntos - ${cliente['nombre']}',
                  style: const TextStyle(
                      fontSize: 18, fontWeight: FontWeight.bold)),
            ),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16.0),
              child: Text('Puntos disponibles: ${cliente['puntos_acumulados']}',
                  style: const TextStyle(
                      color: Colors.blue, fontWeight: FontWeight.bold)),
            ),
            const Divider(),
            Expanded(
              child: ListView.builder(
                controller: scrollController,
                itemCount: premios.length,
                itemBuilder: (context, index) {
                  final p = premios[index];
                  final puedeCanjear =
                      cliente['puntos_acumulados'] >= p['puntos_requeridos'];
                  return ListTile(
                    title: Text(p['nombre']),
                    subtitle: Text('${p['puntos_requeridos']} puntos'),
                    trailing: ElevatedButton(
                      onPressed: puedeCanjear
                          ? () => _realizarCanje(cliente['id'], p['id'])
                          : null,
                      child: const Text('CANJEAR'),
                    ),
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _realizarCanje(int clienteId, int premioId) async {
    final res = await ApiService.realizarCanje(clienteId, premioId);
    if (mounted) {
      Navigator.pop(context);
      if (res['exito'] == true) {
        ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
            content: Text('✅ Canje realizado con éxito'),
            backgroundColor: Colors.green));
        _cargarClientes();
      } else {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(
            content: Text('❌ Error: ${res['error']}'),
            backgroundColor: Colors.red));
      }
    }
  }

  Future<void> _nuevoCliente() async {
    final cliente = await mostrarFormularioNuevoCliente(context);
    if (cliente != null && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text('✅ Cliente "${cliente['nombre']}" registrado'),
          backgroundColor: Colors.green,
        ),
      );
      _cargarClientes();
    }
  }

  @override
  Widget build(BuildContext context) {
    final clientesFiltrados = clientes
        .where((c) =>
            c['nombre']
                .toString()
                .toLowerCase()
                .contains(filtro.toLowerCase()) ||
            c['cedula'].toString().contains(filtro))
        .toList();

    return Scaffold(
      appBar: AppBar(
        title: const Text('Clientes y Fidelidad'),
      ),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: _nuevoCliente,
        backgroundColor: const Color(0xFF0F172A),
        icon: const Icon(Icons.person_add_alt_1, color: Colors.white),
        label: const Text('NUEVO CLIENTE',
            style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold)),
      ),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.all(16.0),
            child: TextField(
              decoration: const InputDecoration(
                hintText: 'Buscar por nombre o cédula...',
                prefixIcon: Icon(Icons.search),
                border: OutlineInputBorder(),
              ),
              onChanged: (v) => setState(() => filtro = v),
            ),
          ),
          Expanded(
            child: cargando
                ? const Center(child: CircularProgressIndicator())
                : ListView.builder(
                    itemCount: clientesFiltrados.length,
                    itemBuilder: (context, index) {
                      final c = clientesFiltrados[index];
                      return Card(
                        margin: const EdgeInsets.symmetric(
                            horizontal: 16, vertical: 8),
                        child: ListTile(
                          title: Text(c['nombre'],
                              style:
                                  const TextStyle(fontWeight: FontWeight.bold)),
                          subtitle: Text(
                              'Cédula: ${c['cedula']} • Tel: ${c['telefono'] ?? 'N/A'}'),
                          trailing: Column(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              Text('${c['puntos_acumulados']}',
                                  style: const TextStyle(
                                      fontSize: 18,
                                      fontWeight: FontWeight.bold,
                                      color: Colors.blue)),
                              const Text('PTS',
                                  style: TextStyle(
                                      fontSize: 10,
                                      fontWeight: FontWeight.bold)),
                            ],
                          ),
                          onTap: () => _mostrarCanje(c),
                        ),
                      );
                    },
                  ),
          ),
        ],
      ),
    );
  }
}
