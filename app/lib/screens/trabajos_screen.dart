import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';
import '../services/api_service.dart';
import 'nuevo_trabajo_screen.dart';

class TrabajosScreen extends StatefulWidget {
  const TrabajosScreen({super.key});

  @override
  State<TrabajosScreen> createState() => _TrabajosScreenState();
}

class _TrabajosScreenState extends State<TrabajosScreen> {
  List<dynamic> trabajos = [];
  bool cargando = true;

  @override
  void initState() {
    super.initState();
    cargarTrabajos();
  }

  Future<void> cargarTrabajos() async {
    setState(() => cargando = true);
    try {
      final todas = await ApiService.obtenerFacturas();
      if (!mounted) return;
      setState(() {
        trabajos = todas
            .where((f) =>
                f['tipo'] == 'trabajo' &&
                !{'completada', 'cancelada'}.contains(f['estado']))
            .toList();
        cargando = false;
      });
    } catch (e) {
      if (mounted) setState(() => cargando = false);
    }
  }

  Future<void> _finalizarYCobrar(int id) async {
    showDialog(
        context: context,
        barrierDismissible: false,
        builder: (context) => const Center(child: CircularProgressIndicator()));
    final exito = await ApiService.finalizarTrabajo(id);
    if (mounted) Navigator.pop(context);

    if (exito) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
            content: Text('✅ Trabajo cobrado y movido a Ventas'),
            backgroundColor: Colors.green));
        setState(() => trabajos.removeWhere((t) => t['id'] == id));
      }
    }
  }

  Future<void> _anularTrabajo(int id) async {
    final exito = await ApiService.eliminarFactura(id);
    if (exito) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('🚫 Orden anulada y borrada')));
        setState(() => trabajos.removeWhere((t) => t['id'] == id));
      }
    }
  }

  void _enviarProforma(Map<String, dynamic> t) async {
    showDialog(
        context: context,
        barrierDismissible: false,
        builder: (context) => const Center(child: CircularProgressIndicator()));
    final detalle = await ApiService.obtenerDetalleFactura(t['id']);
    if (mounted) Navigator.pop(context);

    if (detalle == null) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('Error al obtener detalles')));
      }
      return;
    }

    final cliente = detalle['cliente'] ?? 'Cliente';
    final placa = (detalle['placa']?.toString().isNotEmpty == true)
        ? detalle['placa']
        : (t['placa'] ?? 'N/A');
    final total = detalle['total'] ?? 0;
    final mecanica = detalle['costo_mecanica'] ?? 0;

    String mensaje = "*PROFORMA - TALLER HERMANOS UGALDE*\n\n";
    mensaje += "Estimado/a *$cliente*,\n";
    mensaje += "Adjuntamos el presupuesto para el vehículo placa: *$placa*\n\n";

    if (detalle['detalles'] != null) {
      mensaje += "*REPUESTOS:*\n";
      for (var d in detalle['detalles']) {
        final nombreProd = d['nombre_producto'] ?? d['nombre'] ?? 'Repuesto';
        mensaje += "- $nombreProd (x${d['cantidad']}): ₡${d['subtotal']}\n";
      }
    }

    mensaje += "\n*MANO DE OBRA:* ₡$mecanica\n";
    mensaje += "----------------------------\n";
    mensaje += "*TOTAL ESTIMADO: ₡${total.toStringAsFixed(2)}*\n\n";
    mensaje += "_Precios sujetos a cambios. IVA incluido._";

    final url = "https://wa.me/?text=${Uri.encodeComponent(mensaje)}";
    if (await canLaunchUrl(Uri.parse(url))) {
      await launchUrl(Uri.parse(url), mode: LaunchMode.externalApplication);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.white,
      body: cargando
          ? const Center(child: CircularProgressIndicator(color: Colors.black))
          : RefreshIndicator(
              onRefresh: cargarTrabajos,
              color: Colors.black,
              child:
                  trabajos.isEmpty ? _buildEmptyState() : _buildTrabajosList(),
            ),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () {
          Navigator.push(
                  context,
                  MaterialPageRoute(
                      builder: (context) => const NuevoTrabajoScreen()))
              .then((value) {
            if (value == true) cargarTrabajos();
          });
        },
        backgroundColor: const Color(0xFF0F172A),
        icon: const Icon(Icons.add_task_rounded, color: Colors.white),
        label: const Text('NUEVO TRABAJO',
            style: TextStyle(color: Colors.white, fontWeight: FontWeight.bold)),
      ),
    );
  }

  Widget _buildEmptyState() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.engineering_outlined,
              size: 80, color: Colors.grey.shade300),
          const SizedBox(height: 16),
          const Text('No hay trabajos en curso',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
          const Text('Los trabajos finalizados se mueven a "Ventas"',
              style: TextStyle(color: Colors.grey)),
        ],
      ),
    );
  }

  Widget _buildTrabajosList() {
    return ListView.separated(
      padding: const EdgeInsets.all(16),
      itemCount: trabajos.length,
      separatorBuilder: (_, __) => const Divider(color: Color(0xFFF1F5F9)),
      itemBuilder: (context, index) {
        final t = trabajos[index];
        final mecanico =
            t['empleado'] != null ? t['empleado']['nombre'] : 'No asignado';

        return ListTile(
          contentPadding: const EdgeInsets.symmetric(vertical: 8),
          leading: const CircleAvatar(
              backgroundColor: Color(0xFFF1F5F9),
              child: Icon(Icons.car_repair, color: Color(0xFF0F172A))),
          title: Text(t['cliente'] ?? 'Cliente',
              style: const TextStyle(fontWeight: FontWeight.bold)),
          subtitle: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                  'Placa: ${t['placa'] ?? 'N/A'} • Total: ₡${(t['total'] ?? 0).toStringAsFixed(0)}'),
              Text('Mecánico: $mecanico',
                  style: const TextStyle(
                      color: Colors.blue,
                      fontWeight: FontWeight.w500,
                      fontSize: 12)),
              Text('Estado: ${_nombreEstado(t['estado'])}',
                  style: const TextStyle(
                      color: Colors.orange,
                      fontWeight: FontWeight.bold,
                      fontSize: 12)),
            ],
          ),
          trailing: const Icon(Icons.more_vert),
          onTap: () => _mostrarOpcionesTrabajo(t),
        );
      },
    );
  }

  String _nombreEstado(String? estado) =>
      const {
        'pendiente': 'Recibido',
        'recibido': 'Recibido',
        'diagnostico': 'En diagnóstico',
        'esperando_repuestos': 'Esperando repuestos',
        'en_reparacion': 'En reparación',
        'listo_entrega': 'Listo para entregar',
        'completada': 'Completado',
        'cancelada': 'Cancelado',
      }[estado] ??
      'Recibido';

  Future<void> _cambiarEstado(Map<String, dynamic> trabajo) async {
    const estados = {
      'recibido': 'Recibido',
      'diagnostico': 'En diagnóstico',
      'esperando_repuestos': 'Esperando repuestos',
      'en_reparacion': 'En reparación',
      'listo_entrega': 'Listo para entregar',
    };
    final elegido = await showDialog<String>(
      context: context,
      builder: (context) => SimpleDialog(
        title: const Text('Estado del trabajo'),
        children: estados.entries
            .map((e) => SimpleDialogOption(
                  onPressed: () => Navigator.pop(context, e.key),
                  child: Text(e.value),
                ))
            .toList(),
      ),
    );
    if (elegido == null) return;
    final actualizado =
        await ApiService.actualizarEstadoTrabajo(trabajo['id'], elegido);
    if (!mounted) return;
    if (actualizado != null) {
      setState(() {
        final i = trabajos.indexWhere((t) => t['id'] == trabajo['id']);
        if (i >= 0) trabajos[i] = actualizado;
      });
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(
          content: Text('Estado: ${_nombreEstado(elegido)}'),
          backgroundColor: Colors.green));
    }
  }

  void _mostrarOpcionesTrabajo(Map<String, dynamic> t) {
    showModalBottomSheet(
      context: context,
      shape: const RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(20))),
      builder: (context) => Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text('Orden: ${t['numero_factura']}',
                style:
                    const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
            const SizedBox(height: 24),
            SizedBox(
              width: double.infinity,
              child: OutlinedButton.icon(
                onPressed: () {
                  Navigator.pop(context);
                  _cambiarEstado(t);
                },
                icon: const Icon(Icons.sync_alt),
                label: const Text('CAMBIAR ESTADO'),
              ),
            ),
            const SizedBox(height: 12),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton.icon(
                onPressed: () {
                  Navigator.pop(context);
                  _finalizarYCobrar(t['id']);
                },
                icon: const Icon(Icons.payments_outlined),
                label: const Text('FINALIZAR Y COBRAR'),
                style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.green,
                    foregroundColor: Colors.white),
              ),
            ),
            const SizedBox(height: 12),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton.icon(
                onPressed: () {
                  Navigator.pop(context);
                  Navigator.push(
                          context,
                          MaterialPageRoute(
                              builder: (context) =>
                                  NuevoTrabajoScreen(trabajoAEditar: t)))
                      .then((value) {
                    if (value == true) cargarTrabajos();
                  });
                },
                icon: const Icon(Icons.edit_note_outlined),
                label: const Text('EDITAR / AGREGAR REPUESTOS'),
                style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.orange,
                    foregroundColor: Colors.white),
              ),
            ),
            const SizedBox(height: 12),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton.icon(
                onPressed: () {
                  Navigator.pop(context);
                  _enviarProforma(t);
                },
                icon: const Icon(Icons.share_outlined),
                label: const Text('ENVIAR PROFORMA (WhatsApp)'),
                style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.blue,
                    foregroundColor: Colors.white),
              ),
            ),
            const SizedBox(height: 12),
            SizedBox(
              width: double.infinity,
              child: OutlinedButton.icon(
                onPressed: () {
                  Navigator.pop(context);
                  _anularTrabajo(t['id']);
                },
                icon: const Icon(Icons.delete_outline, color: Colors.red),
                label: const Text('ANULAR Y DEVOLVER STOCK',
                    style: TextStyle(color: Colors.red)),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
