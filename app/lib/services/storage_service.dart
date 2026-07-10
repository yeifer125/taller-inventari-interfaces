import 'package:shared_preferences/shared_preferences.dart';

class StorageService {
  static late SharedPreferences _prefs;

  static Future<void> init() async {
    _prefs = await SharedPreferences.getInstance();
  }

  // Guardar IP
  static Future<void> setServerUrl(String url) async {
    await _prefs.setString('server_url', url);
  }

  // Leer IP
  static String? getServerUrl() {
    return _prefs.getString('server_url');
  }

  // Guardar IVA
  static Future<void> setIva(double iva) async {
    await _prefs.setDouble('iva_porcentaje', iva);
  }

  // Leer IVA
  static double getIva() {
    return _prefs.getDouble('iva_porcentaje') ?? 13.0;
  }
}
