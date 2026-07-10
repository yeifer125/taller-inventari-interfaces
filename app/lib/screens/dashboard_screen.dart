import 'package:flutter/material.dart';
import 'package:webview_flutter/webview_flutter.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:flutter/foundation.dart' show kIsWeb;
import '../config/app_config.dart';
// ignore: avoid_web_libraries_in_flutter
import 'dart:io' as io;

class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  WebViewController? _controller;
  bool _cargando = true;
  bool _esMobile = false;

  @override
  void initState() {
    super.initState();
    
    // Detectamos si es Android o iOS
    _esMobile = !kIsWeb && (io.Platform.isAndroid || io.Platform.isIOS);
    final String urlDashboard = '${AppConfig.getServerUrl()}/dashboard';

    if (_esMobile) {
      // Configuración para Móvil (WebView Interno)
      _controller = WebViewController()
        ..setJavaScriptMode(JavaScriptMode.unrestricted)
        ..setBackgroundColor(const Color(0x00000000))
        ..setNavigationDelegate(
          NavigationDelegate(
            onPageStarted: (String url) => setState(() => _cargando = true),
            onPageFinished: (String url) => setState(() => _cargando = false),
          ),
        )
        ..loadRequest(Uri.parse(urlDashboard));
    } else {
      // Configuración para Linux/PC (Abrir navegador externo)
      _abrirNavegadorExterno(urlDashboard);
    }
  }

  Future<void> _abrirNavegadorExterno(String url) async {
    final Uri uri = Uri.parse(url);
    if (await canLaunchUrl(uri)) {
      await launchUrl(uri, mode: LaunchMode.externalApplication);
    }
    // Volvemos atrás ya que en PC no podemos mostrar el WebView
    if (mounted) Navigator.pop(context);
  }

  @override
  Widget build(BuildContext context) {
    // Si no es mobile, mostramos un indicador mientras abre el navegador
    if (!_esMobile) {
      return const Scaffold(
        body: Center(child: CircularProgressIndicator()),
      );
    }

    return Scaffold(
      appBar: AppBar(
        title: const Text('Panel de Control Web'),
        elevation: 0,
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () => _controller?.reload(),
          ),
        ],
      ),
      body: Stack(
        children: [
          WebViewWidget(controller: _controller!),
          if (_cargando)
            const Center(
              child: CircularProgressIndicator(color: Color(0xFF0F172A)),
            ),
        ],
      ),
    );
  }
}
