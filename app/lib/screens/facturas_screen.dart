import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';
import '../services/api_service.dart';
import 'nueva_factura_screen.dart';

class FacturasScreen extends StatefulWidget {
  final VoidCallback? onEstadisticasChanged;

  const FacturasScreen({super.key, this.onEstadisticasChanged});

  @override
  State<FacturasScreen> createState() => _FacturasScreenState();
}

class _FacturasScreenState extends State<FacturasScreen> {
  List<dynamic> facturas = [];
  bool cargando = true;

  @override
  void initState() {
    super.initState();
    cargarFacturas();
  }

  Future<void> cargarFacturas() async {
    try {
      final datos = await ApiService.obtenerFacturas();
      if (!mounted) return;
      setState(() {
        facturas = datos
            .where((f) => f['estado'] == 'completada' || f['tipo'] == 'venta')
            .toList();
        cargando = false;
      });
    } catch (e) {
      if (mounted) setState(() => cargando = false);
    }
  }

  Future<void> _eliminarFactura(Map<String, dynamic> f) async {
    final bool esCompletada = f['estado'] == 'completada';

    final confirmar = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text(
            esCompletada ? '¿Eliminar Registro de Venta?' : '¿Anular Orden?'),
        content: Text(esCompletada
            ? 'Esta venta ya fue cobrada. Se eliminará el registro pero el stock NO se devolverá (el repuesto ya se entregó).'
            : 'Se anulará la orden y los repuestos volverán al inventario.'),
        actions: [
          TextButton(
              onPressed: () => Navigator.pop(context, false),
              child: const Text('CANCELAR')),
          TextButton(
            onPressed: () => Navigator.pop(context, true),
            style: TextButton.styleFrom(foregroundColor: Colors.red),
            child: const Text('ELIMINAR'),
          ),
        ],
      ),
    );

    if (confirmar == true) {
      final exito = await ApiService.eliminarFactura(f['id']);
      if (exito) {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(const SnackBar(
              content: Text('✅ Registro eliminado correctamente')));
          cargarFacturas();
        }
      }
    }
  }

  Future<void> _abrirPdfFactura(Map<String, dynamic> f) async {
    final url = Uri.parse(ApiService.urlFacturaPdf(f['id']));
    if (await canLaunchUrl(url)) {
      await launchUrl(url, mode: LaunchMode.externalApplication);
    }
  }

  Future<void> _enviarCorreo(Map<String, dynamic> f) async {
    final cliente = Uri.encodeComponent((f['cliente'] ?? 'Cliente').toString());
    final asunto = Uri.encodeComponent('Comprobante ${f['numero_factura']}');
    final cuerpo = Uri.encodeComponent(
        'Hola $cliente, adjuntamos el comprobante ${f['numero_factura']} por ₡${f['total']}.\n\nPuede descargarlo desde el panel del taller.');
    final uri = Uri.parse('mailto:?subject=$asunto&body=$cuerpo');
    if (await canLaunchUrl(uri)) await launchUrl(uri);
  }

  void _compartirTicketWhatsApp(Map<String, dynamic> f) async {
    final cliente = f['cliente'] ?? 'Consumidor Final';
    final numero = f['numero_factura'] ?? 'N/A';
    final total = f['total'] ?? 0;
    final fecha = f['fecha']?.split('T')[0] ?? '';

    // FORMATO DE TICKET DIGITAL (SIMULACIÓN TÉRMICA)
    String ticket = "```\n"; // Fuente monoespaciada en WhatsApp
    ticket += "==============================\n";
    ticket += "   HERMANOS UGALDE TALLER     \n";
    ticket += "==============================\n";
    ticket += "FACTURA: $numero\n";
    ticket += "FECHA:   $fecha\n";
    ticket += "CLIENTE: $cliente\n";
    ticket += "------------------------------\n";
    ticket += "DESCRIPCION          TOTAL\n";
    ticket += "------------------------------\n";

    if (f['detalles'] != null) {
      for (var d in f['detalles']) {
        String nombre =
            (d['nombre'] ?? d['producto_nombre'] ?? 'Repuesto').toString();
        if (nombre.length > 18) nombre = "${nombre.substring(0, 15)}...";
        String cant = "x${d['cantidad']}".padRight(4);
        String sub = "₡${d['subtotal']}".padLeft(8);
        ticket += "$nombre\n$cant $sub\n";
      }
    }

    if (f['costo_mecanica'] != null && f['costo_mecanica'] > 0) {
      ticket += "MANO DE OBRA:        ₡${f['costo_mecanica']}\n";
    }

    ticket += "------------------------------\n";
    ticket += "TOTAL PAGADO:        ₡${total.toStringAsFixed(0)}\n";
    ticket += "==============================\n";
    ticket += "    ¡GRACIAS POR SU PREFERENCIA!   \n";
    ticket += "```";

    final url = "https://wa.me/?text=${Uri.encodeComponent(ticket)}";
    if (await canLaunchUrl(Uri.parse(url))) {
      await launchUrl(Uri.parse(url), mode: LaunchMode.externalApplication);
    }
  }

  @override
  Widget build(BuildContext context) {
    final bool canPop = Navigator.canPop(context);

    return Scaffold(
      backgroundColor: Colors.white,
      appBar: canPop ? AppBar(title: const Text('Historial de Ventas')) : null,
      body: cargando
          ? const Center(child: CircularProgressIndicator(color: Colors.black))
          : RefreshIndicator(
              onRefresh: cargarFacturas,
              color: Colors.black,
              child:
                  facturas.isEmpty ? _buildEmptyState() : _buildFacturasList(),
            ),
      floatingActionButton: FloatingActionButton(
        onPressed: () {
          Navigator.push(
                  context,
                  MaterialPageRoute(
                      builder: (context) => const NuevaFacturaScreen()))
              .then((value) {
            if (value == true) cargarFacturas();
          });
        },
        backgroundColor: const Color(0xFF0F172A),
        child: const Icon(Icons.add_rounded, color: Colors.white),
      ),
    );
  }

  Widget _buildEmptyState() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.receipt_long_outlined,
              size: 80, color: Colors.grey.shade300),
          const SizedBox(height: 16),
          const Text('No hay ventas registradas',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
          const Text('Las órdenes de taller pendientes aparecen en "Taller"',
              style: TextStyle(color: Colors.grey)),
        ],
      ),
    );
  }

  Widget _buildFacturasList() {
    return ListView.separated(
      padding: const EdgeInsets.all(16),
      itemCount: facturas.length,
      separatorBuilder: (_, __) => const Divider(color: Color(0xFFF1F5F9)),
      itemBuilder: (context, index) {
        final f = facturas[index];
        return ListTile(
          contentPadding: const EdgeInsets.symmetric(vertical: 8),
          leading: const CircleAvatar(
              backgroundColor: Color(0xFFF1F5F9),
              child:
                  Icon(Icons.receipt_long, color: Color(0xFF0F172A), size: 20)),
          title: Text(f['numero_factura'] ?? 'N/A',
              style: const TextStyle(fontWeight: FontWeight.bold)),
          subtitle:
              Text('${f['cliente']} • ${f['fecha']?.split('T')[0] ?? ''}'),
          trailing: Text('₡${(f['total'] ?? 0).toStringAsFixed(0)}',
              style: const TextStyle(
                  fontWeight: FontWeight.bold, color: Colors.green)),
          onTap: () => _cargarYMostrarDetalles(f['id']),
        );
      },
    );
  }

  Future<void> _cargarYMostrarDetalles(int id) async {
    showDialog(
        context: context,
        barrierDismissible: false,
        builder: (context) => const Center(
            child: CircularProgressIndicator(color: Colors.white)));
    final detalle = await ApiService.obtenerDetalleFactura(id);
    if (mounted) Navigator.pop(context);
    if (detalle != null) _mostrarDialogoDetalle(detalle);
  }

  void _mostrarDialogoDetalle(Map<String, dynamic> f) {
    showModalBottomSheet(
      context: context,
      backgroundColor: Colors.white,
      isScrollControlled: true,
      shape: const RoundedRectangleBorder(
          borderRadius: BorderRadius.vertical(top: Radius.circular(20))),
      builder: (context) => Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text('HERMANOS UGALDE',
                        style: TextStyle(
                            fontSize: 10,
                            fontWeight: FontWeight.w900,
                            color: Colors.blue,
                            letterSpacing: 1.5)),
                    Text('Factura ${f['numero_factura']}',
                        style: const TextStyle(
                            fontSize: 20, fontWeight: FontWeight.bold)),
                  ],
                ),
                Row(
                  children: [
                    IconButton(
                        tooltip: 'Abrir PDF / imprimir',
                        icon: const Icon(Icons.picture_as_pdf_outlined,
                            color: Colors.red),
                        onPressed: () => _abrirPdfFactura(f)),
                    IconButton(
                        tooltip: 'WhatsApp',
                        icon: const Icon(Icons.share_outlined,
                            color: Colors.blue),
                        onPressed: () => _compartirTicketWhatsApp(f)),
                    IconButton(
                        tooltip: 'Correo',
                        icon: const Icon(Icons.email_outlined,
                            color: Colors.orange),
                        onPressed: () => _enviarCorreo(f)),
                    IconButton(
                        icon:
                            const Icon(Icons.delete_outline, color: Colors.red),
                        onPressed: () {
                          Navigator.pop(context);
                          _eliminarFactura(f);
                        }),
                  ],
                ),
              ],
            ),
            const Divider(height: 24),
            _infoRow('Cliente', f['cliente']),
            _infoRow('Fecha', f['fecha']?.split('T')[0]),
            _infoRow('Método', f['metodo_pago']),
            if ((f['descuento'] ?? 0) > 0) _infoRow('Descuento', '₡${(f['descuento'] ?? 0).toStringAsFixed(0)}'),
            if ((f['efectivo_recibido'] ?? 0) > 0) _infoRow('Recibido / cambio', '₡${(f['efectivo_recibido'] ?? 0).toStringAsFixed(0)} / ₡${(f['cambio'] ?? 0).toStringAsFixed(0)}'),
            const SizedBox(height: 20),
            const Text('ARTÍCULOS VENDIDOS',
                style: TextStyle(
                    fontSize: 11,
                    fontWeight: FontWeight.bold,
                    color: Colors.grey,
                    letterSpacing: 1)),
            const SizedBox(height: 12),
            if (f['detalles'] != null)
              ...f['detalles'].map<Widget>((d) {
                final nombreArticulo =
                    d['nombre'] ?? d['producto_nombre'] ?? 'Repuesto';
                return Padding(
                  padding: const EdgeInsets.symmetric(vertical: 6),
                  child: Row(
                    children: [
                      Container(
                          padding: const EdgeInsets.all(6),
                          decoration: BoxDecoration(
                              color: const Color(0xFFF1F5F9),
                              borderRadius: BorderRadius.circular(6)),
                          child: Text('x${d['cantidad']}',
                              style: const TextStyle(
                                  fontWeight: FontWeight.bold, fontSize: 12))),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(nombreArticulo,
                                style: const TextStyle(
                                    fontWeight: FontWeight.bold, fontSize: 13)),
                            Text(
                                'Precio unitario: ₡${(d['precio_unitario'] ?? 0).toStringAsFixed(0)}',
                                style: const TextStyle(
                                    fontSize: 11, color: Colors.grey)),
                          ],
                        ),
                      ),
                      Text('₡${(d['subtotal'] ?? 0).toStringAsFixed(0)}',
                          style: const TextStyle(fontWeight: FontWeight.bold)),
                    ],
                  ),
                );
              }).toList(),
            const Divider(height: 32),
            _infoRow('Subtotal',
                '₡${((f['total'] ?? 0) - (f['impuesto'] ?? 0)).toStringAsFixed(0)}'),
            _infoRow(
                'IVA (13%)', '₡${(f['impuesto'] ?? 0).toStringAsFixed(0)}'),
            const SizedBox(height: 8),
            _infoRow('TOTAL PAGADO', '₡${(f['total'] ?? 0).toStringAsFixed(0)}',
                isBold: true),
            const SizedBox(height: 32),
            SizedBox(
                width: double.infinity,
                child: ElevatedButton(
                    onPressed: () => Navigator.pop(context),
                    style: ElevatedButton.styleFrom(
                        backgroundColor: const Color(0xFF0F172A),
                        padding: const EdgeInsets.symmetric(vertical: 16)),
                    child: const Text('CERRAR RECIBO',
                        style: TextStyle(
                            color: Colors.white,
                            fontWeight: FontWeight.bold)))),
          ],
        ),
      ),
    );
  }

  Widget _infoRow(String label, String? value, {bool isBold = false}) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(label, style: const TextStyle(color: Colors.grey, fontSize: 13)),
          Text(value ?? 'N/A',
              style: TextStyle(
                  fontWeight: isBold ? FontWeight.bold : FontWeight.w600,
                  fontSize: isBold ? 18 : 13,
                  color: isBold ? Colors.green : Colors.black)),
        ],
      ),
    );
  }
}
