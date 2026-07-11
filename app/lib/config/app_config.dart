import 'package:http/http.dart' as http;
import '../services/storage_service.dart';

class AppConfig {
  static const String defaultServerUrl = 'http://127.0.0.1:5000';

  static String get baseUrl => '${getServerUrl()}/api';
  static String get productosUrl => '${getBaseUrl()}/productos';
  static String get facturasUrl => '${getBaseUrl()}/facturas';
  static String get estadisticasUrl => '${getBaseUrl()}/estadisticas';
  static String get healthCheck =>
      '${getBaseUrl()}/health'; // Corregido a /api/health

  static const String appName = 'Taller Hermanos Ugalde';
  static const String appVersion = '1.0.0';

  static String getServerUrl() {
    return StorageService.getServerUrl() ?? defaultServerUrl;
  }

  static String getBaseUrl() {
    return '${getServerUrl()}/api';
  }

  static double get ivaPorcentaje => StorageService.getIva();

  static Future<void> setServerUrl(String url) async {
    String normalizedUrl = url.trim();
    if (!normalizedUrl.startsWith('http')) {
      normalizedUrl = 'http://$normalizedUrl';
    }
    if (normalizedUrl.endsWith('/')) {
      normalizedUrl = normalizedUrl.substring(0, normalizedUrl.length - 1);
    }
    await StorageService.setServerUrl(normalizedUrl);
  }

  static Future<void> setIvaPorcentaje(double valor) async {
    await StorageService.setIva(valor);
  }

  static Future<bool> verificarConexion(String url) async {
    String targetUrl = url.trim();
    if (!targetUrl.startsWith('http')) targetUrl = 'http://$targetUrl';
    if (targetUrl.endsWith('/')) {
      targetUrl = targetUrl.substring(0, targetUrl.length - 1);
    }

    try {
      // Intentamos conectar al endpoint /api/health que está en tu app.py
      final response = await http
          .get(Uri.parse('$targetUrl/api/health'))
          .timeout(const Duration(seconds: 4));
      return response.statusCode == 200;
    } catch (_) {
      return false;
    }
  }
}
