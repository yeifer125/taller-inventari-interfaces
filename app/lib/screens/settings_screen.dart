import 'package:flutter/material.dart';
import 'package:qr_flutter/qr_flutter.dart';
import 'package:mobile_scanner/mobile_scanner.dart';
import 'package:url_launcher/url_launcher.dart';
import '../config/app_config.dart';
import '../services/api_service.dart';
import 'package:http/http.dart' as http;

class SettingsScreen extends StatefulWidget {
  const SettingsScreen({super.key});

  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  late TextEditingController _serverUrlController;
  late TextEditingController _ivaController;
  bool _verificando = false;
  String? _errorDetalle;

  // Estado Hacienda
  bool _haciendaActivo = true;
  bool _haciendaConfigurado = false;
  bool _haciendaDisponible = false;
  bool _cargandoHacienda = true;
  bool _servidorConectado = false;
  String? _urlRed;
  bool _cargandoRed = true;
  bool _creandoRespaldo = false;

  @override
  void initState() {
    super.initState();
    _serverUrlController =
        TextEditingController(text: AppConfig.getServerUrl());
    _ivaController =
        TextEditingController(text: AppConfig.ivaPorcentaje.toString());
    _cargarEstadoHacienda();
    _cargarEstadoRed();
  }

  Future<void> _cargarEstadoRed() async {
    final info = await ApiService.obtenerInfoRed();
    if (!mounted) return;
    setState(() {
      _cargandoRed = false;
      _servidorConectado = info != null;
      _urlRed = info?['url'];
    });
  }

  Future<void> _cargarEstadoHacienda() async {
    final estado = await ApiService.obtenerEstadoHacienda();
    if (!mounted) return;
    setState(() {
      _cargandoHacienda = false;
      if (estado != null) {
        _haciendaActivo = estado['activo'] ?? true;
        _haciendaConfigurado = estado['configurado'] ?? false;
        _haciendaDisponible = estado['modulo_disponible'] ?? false;
      }
    });
  }

  Future<void> _cambiarHacienda(bool valor) async {
    setState(() => _cargandoHacienda = true);
    final nuevo = await ApiService.toggleHacienda(valor);
    if (!mounted) return;
    setState(() {
      _cargandoHacienda = false;
      if (nuevo != null) _haciendaActivo = nuevo;
    });
    if (nuevo != null) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(nuevo
              ? '✅ Facturación electrónica ACTIVADA'
              : '⛔ Facturación electrónica DESACTIVADA'),
          backgroundColor: nuevo ? Colors.green : Colors.orange.shade800,
        ),
      );
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
            content: Text('No se pudo cambiar el estado. ¿Servidor conectado?'),
            backgroundColor: Colors.red),
      );
    }
  }

  @override
  void dispose() {
    _serverUrlController.dispose();
    _ivaController.dispose();
    super.dispose();
  }

  Future<void> _verificarYGuardar() async {
    String url = _serverUrlController.text.trim();
    if (url.isEmpty) return;

    if (!url.startsWith('http')) url = 'http://$url';
    if (url.endsWith('/')) url = url.substring(0, url.length - 1);

    setState(() {
      _verificando = true;
      _errorDetalle = null;
    });

    try {
      final response = await http
          .get(Uri.parse('$url/api/productos'))
          .timeout(const Duration(seconds: 5));

      if (response.statusCode >= 200 && response.statusCode < 500) {
        await AppConfig.setServerUrl(url);
        final iva = double.tryParse(_ivaController.text) ?? 13.0;
        await AppConfig.setIvaPorcentaje(iva);

        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(
                content: Text('✅ Servidor conectado y guardado'),
                backgroundColor: Colors.green),
          );
          Navigator.pop(context);
        }
      } else {
        setState(() => _errorDetalle =
            "El servidor respondió con error ${response.statusCode}");
      }
    } catch (e) {
      String msg = e.toString();
      if (msg.contains('OS Error: Connection refused')) {
        _errorDetalle =
            "Conexión rechazada. ¿Tu servidor permite conexiones externas?";
      } else if (msg.contains('TimeoutException')) {
        _errorDetalle =
            "Tiempo de espera agotado. ¿La IP es correcta y están en el mismo Wi-Fi?";
      } else if (msg.contains('Failed host lookup')) {
        _errorDetalle =
            "Formato de IP incorrecto. Usa algo como: 192.168.1.10:5000";
      } else {
        _errorDetalle = "Error: $msg";
      }
    } finally {
      if (mounted) setState(() => _verificando = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF8FAFC), // Un gris muy claro de fondo
      appBar: AppBar(title: const Text('Configuración del Sistema')),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('DIRECCIÓN IP DEL SERVIDOR',
                style: TextStyle(
                    fontSize: 11,
                    fontWeight: FontWeight.w900,
                    color: Colors.grey,
                    letterSpacing: 1)),
            const SizedBox(height: 8),
            TextField(
              controller: _serverUrlController,
              decoration: InputDecoration(
                filled: true,
                fillColor: Colors.white,
                hintText: 'Ej: 192.168.1.15:5000',
                prefixIcon: const Icon(Icons.dns_outlined),
                errorText: _errorDetalle,
                errorMaxLines: 3,
                border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(12),
                    borderSide: BorderSide.none),
              ),
            ),
            const SizedBox(height: 16),
            _buildConexionCard(),
            const SizedBox(height: 24),
            const Text('IVA (%)',
                style: TextStyle(
                    fontSize: 11,
                    fontWeight: FontWeight.w900,
                    color: Colors.grey)),
            const SizedBox(height: 8),
            TextField(
              controller: _ivaController,
              keyboardType: TextInputType.number,
              decoration: InputDecoration(
                filled: true,
                fillColor: Colors.white,
                prefixIcon: const Icon(Icons.percent),
                border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(12),
                    borderSide: BorderSide.none),
              ),
            ),
            const SizedBox(height: 24),
            _buildHaciendaCard(),
            const SizedBox(height: 16),
            Row(children: [
              Expanded(
                  child: OutlinedButton.icon(
                      onPressed: _creandoRespaldo ? null : _crearRespaldo,
                      icon: _creandoRespaldo
                          ? const SizedBox(
                              width: 16,
                              height: 16,
                              child: CircularProgressIndicator(strokeWidth: 2))
                          : const Icon(Icons.backup_outlined),
                      label: const Text('RESPALDAR'))),
              const SizedBox(width: 10),
              Expanded(
                  child: OutlinedButton.icon(
                      onPressed: _comprobarActualizacion,
                      icon: const Icon(Icons.system_update_outlined),
                      label: const Text('ACTUALIZACIÓN'))),
            ]),
            const SizedBox(height: 40),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: _verificando ? null : _verificarYGuardar,
                style: ElevatedButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 18),
                  shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(12)),
                ),
                child: Text(
                    _verificando ? 'CONECTANDO...' : 'VERIFICAR Y GUARDAR'),
              ),
            ),
            const SizedBox(height: 48),
            _buildAyudaPanel(),
          ],
        ),
      ),
    );
  }

  Future<void> _crearRespaldo() async {
    setState(() => _creandoRespaldo = true);
    final ok = await ApiService.crearRespaldo();
    if (!mounted) return;
    setState(() => _creandoRespaldo = false);
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(
        content: Text(ok
            ? '✅ Respaldo creado correctamente'
            : '❌ No se pudo crear el respaldo'),
        backgroundColor: ok ? Colors.green : Colors.red));
  }

  Future<void> _comprobarActualizacion() async {
    final info = await ApiService.comprobarActualizacion();
    if (!mounted) return;
    final actual = info?['version_actual'] ?? AppConfig.appVersion;
    final disponible = info?['version_disponible'] ?? 'desconocida';
    final enlace = info?['descarga_windows'] ?? info?['descarga_android'] ?? '';
    if (enlace.toString().isNotEmpty && disponible != actual) {
      final uri = Uri.tryParse(enlace.toString());
      if (uri != null && await canLaunchUrl(uri)) {
        await launchUrl(uri, mode: LaunchMode.externalApplication);
      }
    }
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(
        content: Text(
            'Versión actual: $actual · Disponible: $disponible${disponible != actual ? ' · Se abrió la descarga' : ' · Está actualizado'}')));
  }

  Future<void> _escanearServidor() async {
    final codigo = await showModalBottomSheet<String>(
      context: context,
      isScrollControlled: true,
      builder: (context) => SizedBox(
        height: MediaQuery.sizeOf(context).height * .65,
        child: MobileScanner(onDetect: (capture) {
          for (final barcode in capture.barcodes) {
            final valor = barcode.rawValue;
            if (valor != null &&
                (valor.startsWith('http://') || valor.startsWith('https://'))) {
              Navigator.pop(context, valor);
              return;
            }
          }
        }),
      ),
    );
    if (codigo == null || !mounted) return;
    _serverUrlController.text = codigo;
    await _verificarYGuardar();
  }

  Widget _buildConexionCard() {
    final color = _cargandoRed
        ? Colors.grey
        : (_servidorConectado ? Colors.green : Colors.red);
    return Card(
      elevation: 0,
      color: Colors.white,
      shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(12),
          side: BorderSide(color: color.withValues(alpha: 0.35))),
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Row(children: [
            Icon(_servidorConectado ? Icons.cloud_done : Icons.cloud_off,
                color: color),
            const SizedBox(width: 10),
            Expanded(
                child: Text(
                    _cargandoRed
                        ? 'Verificando servidor...'
                        : (_servidorConectado
                            ? 'Servidor conectado'
                            : 'Servidor desconectado'),
                    style:
                        TextStyle(fontWeight: FontWeight.bold, color: color))),
            IconButton(
                onPressed: _cargarEstadoRed, icon: const Icon(Icons.refresh)),
            IconButton(
                tooltip: 'Escanear QR del servidor',
                onPressed: _escanearServidor,
                icon: const Icon(Icons.qr_code_scanner)),
          ]),
          if (_urlRed != null) ...[
            const SizedBox(height: 6),
            Text('Dirección detectada: $_urlRed',
                style: const TextStyle(fontSize: 12)),
            const SizedBox(height: 10),
            Center(
                child: QrImageView(
                    data: _urlRed!,
                    size: 150,
                    backgroundColor: Colors.white,
                    semanticsLabel: 'Código QR para configurar el servidor')),
            const Center(
                child: Text('Escanea este código desde otro celular',
                    style: TextStyle(fontSize: 11, color: Colors.grey))),
          ],
        ]),
      ),
    );
  }

  Widget _buildHaciendaCard() {
    // Subtítulo dinámico según el estado de configuración
    String subtitulo;
    Color colorEstado;
    if (!_haciendaDisponible) {
      subtitulo = 'Módulo no instalado en el servidor';
      colorEstado = Colors.grey;
    } else if (!_haciendaConfigurado) {
      subtitulo = 'Faltan credenciales/certificado en el servidor';
      colorEstado = Colors.orange.shade700;
    } else if (_haciendaActivo) {
      subtitulo = 'Las facturas se envían a Hacienda';
      colorEstado = Colors.green;
    } else {
      subtitulo = 'Las facturas NO se envían a Hacienda';
      colorEstado = Colors.red;
    }

    return Card(
      elevation: 0,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
        side: BorderSide(
          color: colorEstado.withValues(alpha: 0.4),
          width: 1.5,
        ),
      ),
      color: Colors.white,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          children: [
            Icon(Icons.receipt_long, color: colorEstado, size: 28),
            const SizedBox(width: 16),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text('Facturación Electrónica',
                      style:
                          TextStyle(fontWeight: FontWeight.w900, fontSize: 15)),
                  const SizedBox(height: 4),
                  Text(subtitulo,
                      style: TextStyle(
                          fontSize: 12,
                          color: colorEstado,
                          fontWeight: FontWeight.w600)),
                ],
              ),
            ),
            _cargandoHacienda
                ? const SizedBox(
                    width: 24,
                    height: 24,
                    child: CircularProgressIndicator(strokeWidth: 2))
                : Switch(
                    value: _haciendaActivo,
                    activeThumbColor: Colors.green,
                    onChanged: _haciendaDisponible ? _cambiarHacienda : null,
                  ),
          ],
        ),
      ),
    );
  }

  Widget _buildAyudaPanel() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        const Row(
          children: [
            Icon(Icons.help_outline, color: Colors.blue, size: 20),
            SizedBox(width: 8),
            Text('GUÍA DE CONEXIÓN',
                style: TextStyle(
                    fontWeight: FontWeight.w900,
                    color: Colors.blue,
                    fontSize: 11,
                    letterSpacing: 1)),
          ],
        ),
        const SizedBox(height: 16),
        _ayudaItem(
            'Asegúrate que el servidor en tu PC esté corriendo actualmente.',
            Icons.computer),
        _ayudaItem(
            'En tu PC, abre la terminal y usa el comando "ipconfig" para ver tu IP IPv4.',
            Icons.terminal),
        _ayudaItem(
            '¡IMPORTANTE! El servidor Flask debe escuchar en 0.0.0.0, no en localhost.',
            Icons.warning_amber_rounded),
        _ayudaItem(
            'Si falla la conexión, desactiva el Firewall de Windows temporalmente.',
            Icons.security_outlined),
      ],
    );
  }

  Widget _ayudaItem(String texto, IconData icono) {
    return Card(
      elevation: 0,
      margin: const EdgeInsets.only(bottom: 12),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
        side: BorderSide(color: Colors.grey.shade200),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          children: [
            Icon(icono, size: 20, color: Colors.grey.shade600),
            const SizedBox(width: 16),
            Expanded(
              child: Text(
                texto,
                style: const TextStyle(
                    fontSize: 13, color: Colors.black87, height: 1.4),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
