import 'package:http/http.dart' as http;
import 'dart:convert';
import '../config/app_config.dart';

class ApiService {
  /// Tiempo máximo de espera para peticiones normales.
  static const Duration _timeout = Duration(seconds: 10);

  /// Tiempo máximo para operaciones de escritura (crear factura, etc.).
  static const Duration _timeoutEscritura = Duration(seconds: 20);

  static const Map<String, String> _jsonHeaders = {
    'Content-Type': 'application/json'
  };

  // ---------- Helpers HTTP con timeout ----------
  static Future<http.Response> _get(String ruta) {
    return http
        .get(Uri.parse('${AppConfig.getBaseUrl()}$ruta'))
        .timeout(_timeout);
  }

  static Future<http.Response> _post(String ruta,
      [Map<String, dynamic>? body]) {
    return http
        .post(
          Uri.parse('${AppConfig.getBaseUrl()}$ruta'),
          headers: _jsonHeaders,
          body: body != null ? jsonEncode(body) : null,
        )
        .timeout(_timeoutEscritura);
  }

  static Future<http.Response> _put(String ruta, Map<String, dynamic> body) {
    return http
        .put(
          Uri.parse('${AppConfig.getBaseUrl()}$ruta'),
          headers: _jsonHeaders,
          body: jsonEncode(body),
        )
        .timeout(_timeoutEscritura);
  }

  static Future<http.Response> _delete(String ruta) {
    return http
        .delete(Uri.parse('${AppConfig.getBaseUrl()}$ruta'))
        .timeout(_timeoutEscritura);
  }

  // ===== CONEXIÓN, RED Y MANTENIMIENTO =====
  static Future<bool> crearRespaldo() async {
    try {
      final response = await _post('/respaldo');
      return response.statusCode == 201;
    } catch (_) {
      return false;
    }
  }

  static Future<Map<String, dynamic>?> comprobarActualizacion() async {
    try {
      final response = await _get('/actualizacion');
      if (response.statusCode == 200) return jsonDecode(response.body)['datos'];
      return null;
    } catch (_) {
      return null;
    }
  }

  static Future<bool> verificarConexion() async {
    try {
      final response = await _get('/health');
      return response.statusCode == 200;
    } catch (_) {
      return false;
    }
  }

  static Future<Map<String, dynamic>?> obtenerInfoRed() async {
    try {
      final response = await _get('/network');
      if (response.statusCode == 200) return jsonDecode(response.body)['datos'];
      return null;
    } catch (_) {
      return null;
    }
  }

  // ===== PRODUCTOS =====
  static Future<List<dynamic>> obtenerProductos() async {
    try {
      final response = await _get('/productos');
      if (response.statusCode == 200) {
        final json = jsonDecode(response.body);
        return json['datos'] ?? [];
      }
      return [];
    } catch (e) {
      return [];
    }
  }

  static Future<Map<String, dynamic>?> buscarProductos(String termino) async {
    try {
      final response = await _post('/productos/buscar', {'termino': termino});
      if (response.statusCode == 200) return jsonDecode(response.body);
      return null;
    } catch (e) {
      return null;
    }
  }

  // ===== FACTURAS Y TRABAJOS =====
  static String urlFacturaPdf(int id) =>
      '${AppConfig.getBaseUrl()}/facturas/$id/pdf';

  static Future<List<dynamic>> obtenerFacturas() async {
    try {
      final response = await _get('/facturas');
      if (response.statusCode == 200) {
        final json = jsonDecode(response.body);
        return json['datos'] ?? [];
      }
      return [];
    } catch (e) {
      return [];
    }
  }

  static Future<Map<String, dynamic>?> obtenerDetalleFactura(int id) async {
    try {
      final response = await _get('/facturas/$id');
      if (response.statusCode == 200) {
        final json = jsonDecode(response.body);
        return json['datos'];
      }
      return null;
    } catch (e) {
      return null;
    }
  }

  static Future<Map<String, dynamic>> crearFactura(
      Map<String, dynamic> datos) async {
    try {
      // Enviar siempre el IVA configurado en la app para que el
      // backend calcule el mismo total que se mostró en pantalla.
      datos.putIfAbsent('iva_porcentaje', () => AppConfig.ivaPorcentaje);

      final response = await _post('/facturas/nueva', datos);
      final decoded = jsonDecode(response.body);
      if (response.statusCode == 201) {
        return {'exito': true, 'datos': decoded['datos']};
      } else {
        return {
          'exito': false,
          'error': decoded['error'] ?? 'Error desconocido'
        };
      }
    } catch (e) {
      return {'exito': false, 'error': 'Error de conexión: $e'};
    }
  }

  static Future<bool> actualizarFactura(
      int id, Map<String, dynamic> datos) async {
    try {
      datos.putIfAbsent('iva_porcentaje', () => AppConfig.ivaPorcentaje);
      final response = await _put('/facturas/$id', datos);
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  static Future<bool> finalizarTrabajo(int id) async {
    try {
      final response = await _post('/facturas/$id/finalizar');
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  static Future<Map<String, dynamic>?> actualizarEstadoTrabajo(
      int id, String estado) async {
    try {
      final response = await _put('/facturas/$id/estado', {'estado': estado});
      if (response.statusCode == 200) return jsonDecode(response.body)['datos'];
      return null;
    } catch (_) {
      return null;
    }
  }

  static Future<bool> eliminarFactura(int id) async {
    try {
      final response = await _delete('/facturas/$id');
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  // ===== PRODUCTOS ABM =====
  static Future<bool> crearProducto(Map<String, dynamic> datos) async {
    try {
      final response = await _post('/productos', datos);
      return response.statusCode == 201;
    } catch (e) {
      return false;
    }
  }

  static Future<bool> actualizarProducto(
      int id, Map<String, dynamic> datos) async {
    try {
      final response = await _put('/productos/$id', datos);
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  static Future<bool> eliminarProducto(int id) async {
    try {
      final response = await _delete('/productos/$id');
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  // ===== EMPLEADOS =====
  static Future<List<dynamic>> obtenerEmpleados() async {
    try {
      final response = await _get('/empleados');
      if (response.statusCode == 200) {
        final json = jsonDecode(response.body);
        return json['datos'] ?? [];
      }
      return [];
    } catch (e) {
      return [];
    }
  }

  static Future<bool> crearEmpleado(Map<String, dynamic> datos) async {
    try {
      final response = await _post('/empleados', datos);
      return response.statusCode == 201;
    } catch (e) {
      return false;
    }
  }

  static Future<bool> actualizarEmpleado(
      int id, Map<String, dynamic> datos) async {
    try {
      final response = await _put('/empleados/$id', datos);
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  static Future<bool> eliminarEmpleado(int id) async {
    try {
      final response = await _delete('/empleados/$id');
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  // ===== CLIENTES Y PUNTOS =====
  static Future<List<dynamic>> obtenerClientes() async {
    try {
      final response = await _get('/clientes');
      if (response.statusCode == 200) {
        final json = jsonDecode(response.body);
        return json['datos'] ?? [];
      }
      return [];
    } catch (e) {
      return [];
    }
  }

  static Future<Map<String, dynamic>?> buscarClientes(String termino) async {
    try {
      final response = await _post('/clientes/buscar', {'termino': termino});
      if (response.statusCode == 200) return jsonDecode(response.body);
      return null;
    } catch (e) {
      return null;
    }
  }

  /// Crea un cliente. Devuelve {'exito': bool, 'datos': cliente, 'error': mensaje}
  static Future<Map<String, dynamic>> crearCliente(
      Map<String, dynamic> datos) async {
    try {
      final response = await _post('/clientes', datos);
      final json = jsonDecode(response.body);
      if (response.statusCode == 201) {
        return {'exito': true, 'datos': json['datos']};
      }
      return {'exito': false, 'error': json['error'] ?? 'Error desconocido'};
    } catch (e) {
      return {'exito': false, 'error': 'Sin conexión con el servidor'};
    }
  }

  static Future<List<dynamic>> obtenerPremios() async {
    try {
      final response = await _get('/premios');
      if (response.statusCode == 200) {
        final json = jsonDecode(response.body);
        return json['datos'] ?? [];
      }
      return [];
    } catch (e) {
      return [];
    }
  }

  static Future<Map<String, dynamic>> realizarCanje(
      int clienteId, int premioId) async {
    try {
      final response = await _post(
          '/canjes', {'cliente_id': clienteId, 'premio_id': premioId});
      return jsonDecode(response.body);
    } catch (e) {
      return {'exito': false, 'error': e.toString()};
    }
  }

  static Future<Map<String, dynamic>?> obtenerEstadisticas() async {
    try {
      final response = await _get('/estadisticas');
      if (response.statusCode == 200) {
        final json = jsonDecode(response.body);
        return json['datos'];
      }
      return null;
    } catch (e) {
      return null;
    }
  }

  // ===== HACIENDA (Facturación Electrónica CR) =====

  /// Devuelve {activo, modulo_disponible, configurado} o null si falla.
  static Future<Map<String, dynamic>?> obtenerEstadoHacienda() async {
    try {
      final response = await _get('/hacienda/estado');
      if (response.statusCode == 200) {
        return jsonDecode(response.body)['datos'];
      }
      return null;
    } catch (e) {
      return null;
    }
  }

  /// Activa o desactiva el envío a Hacienda globalmente. Retorna el nuevo estado (bool) o null.
  static Future<bool?> toggleHacienda(bool activo) async {
    try {
      final response = await _post('/hacienda/toggle', {'activo': activo});
      if (response.statusCode == 200) {
        return jsonDecode(response.body)['datos']['activo'] as bool;
      }
      return null;
    } catch (e) {
      return null;
    }
  }

  /// Consulta el estado de Hacienda de una factura específica.
  static Future<Map<String, dynamic>?> estadoHaciendaFactura(int id) async {
    try {
      final response = await _get('/facturas/$id/hacienda');
      if (response.statusCode == 200) {
        return jsonDecode(response.body)['datos'];
      }
      return null;
    } catch (e) {
      return null;
    }
  }

  /// Reintenta el envío de una factura a Hacienda.
  static Future<bool> reenviarHacienda(int id) async {
    try {
      final response = await _post('/facturas/$id/reenviar-hacienda');
      return response.statusCode == 202;
    } catch (e) {
      return false;
    }
  }
}
