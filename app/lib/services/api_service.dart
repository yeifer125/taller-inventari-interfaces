import 'package:http/http.dart' as http;
import 'dart:convert';
import '../config/app_config.dart';

class ApiService {
  // ===== PRODUCTOS =====
  static Future<List<dynamic>> obtenerProductos() async {
    try {
      final response =
          await http.get(Uri.parse('${AppConfig.getBaseUrl()}/productos'));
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
      final response = await http.post(
        Uri.parse('${AppConfig.getBaseUrl()}/productos/buscar'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'termino': termino}),
      );
      if (response.statusCode == 200) return jsonDecode(response.body);
      return null;
    } catch (e) {
      return null;
    }
  }

  // ===== FACTURAS Y TRABAJOS =====
  static Future<List<dynamic>> obtenerFacturas() async {
    try {
      final response =
          await http.get(Uri.parse('${AppConfig.getBaseUrl()}/facturas'));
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
      final response =
          await http.get(Uri.parse('${AppConfig.getBaseUrl()}/facturas/$id'));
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
      final response = await http.post(
        Uri.parse('${AppConfig.getBaseUrl()}/facturas/nueva'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(datos),
      );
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
      final response = await http.put(
        Uri.parse('${AppConfig.getBaseUrl()}/facturas/$id'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(datos),
      );
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  static Future<bool> finalizarTrabajo(int id) async {
    try {
      final response = await http.post(
        Uri.parse('${AppConfig.getBaseUrl()}/facturas/$id/finalizar'),
      );
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  static Future<bool> eliminarFactura(int id) async {
    try {
      final response = await http
          .delete(Uri.parse('${AppConfig.getBaseUrl()}/facturas/$id'));
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  // ===== PRODUCTOS ABM =====
  static Future<bool> crearProducto(Map<String, dynamic> datos) async {
    try {
      final response = await http.post(
        Uri.parse('${AppConfig.getBaseUrl()}/productos'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(datos),
      );
      return response.statusCode == 201;
    } catch (e) {
      return false;
    }
  }

  static Future<bool> actualizarProducto(
      int id, Map<String, dynamic> datos) async {
    try {
      final response = await http.put(
        Uri.parse('${AppConfig.getBaseUrl()}/productos/$id'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(datos),
      );
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  static Future<bool> eliminarProducto(int id) async {
    try {
      final response = await http
          .delete(Uri.parse('${AppConfig.getBaseUrl()}/productos/$id'));
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  // ===== EMPLEADOS =====
  static Future<List<dynamic>> obtenerEmpleados() async {
    try {
      final response =
          await http.get(Uri.parse('${AppConfig.getBaseUrl()}/empleados'));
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
      final response = await http.post(
        Uri.parse('${AppConfig.getBaseUrl()}/empleados'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(datos),
      );
      return response.statusCode == 201;
    } catch (e) {
      return false;
    }
  }

  static Future<bool> actualizarEmpleado(
      int id, Map<String, dynamic> datos) async {
    try {
      final response = await http.put(
        Uri.parse('${AppConfig.getBaseUrl()}/empleados/$id'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(datos),
      );
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  static Future<bool> eliminarEmpleado(int id) async {
    try {
      final response = await http
          .delete(Uri.parse('${AppConfig.getBaseUrl()}/empleados/$id'));
      return response.statusCode == 200;
    } catch (e) {
      return false;
    }
  }

  // ===== CLIENTES Y PUNTOS =====
  static Future<List<dynamic>> obtenerClientes() async {
    try {
      final response =
          await http.get(Uri.parse('${AppConfig.getBaseUrl()}/clientes'));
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
      final response = await http.post(
        Uri.parse('${AppConfig.getBaseUrl()}/clientes/buscar'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'termino': termino}),
      );
      if (response.statusCode == 200) return jsonDecode(response.body);
      return null;
    } catch (e) {
      return null;
    }
  }

  static Future<bool> crearCliente(Map<String, dynamic> datos) async {
    try {
      final response = await http.post(
        Uri.parse('${AppConfig.getBaseUrl()}/clientes'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(datos),
      );
      return response.statusCode == 201;
    } catch (e) {
      return false;
    }
  }

  static Future<List<dynamic>> obtenerPremios() async {
    try {
      final response =
          await http.get(Uri.parse('${AppConfig.getBaseUrl()}/premios'));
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
      final response = await http.post(
        Uri.parse('${AppConfig.getBaseUrl()}/canjes'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'cliente_id': clienteId, 'premio_id': premioId}),
      );
      return jsonDecode(response.body);
    } catch (e) {
      return {'exito': false, 'error': e.toString()};
    }
  }

  static Future<Map<String, dynamic>?> obtenerEstadisticas() async {
    try {
      final response =
          await http.get(Uri.parse('${AppConfig.getBaseUrl()}/estadisticas'));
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
      final response = await http
          .get(Uri.parse('${AppConfig.getBaseUrl()}/hacienda/estado'));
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
      final response = await http.post(
        Uri.parse('${AppConfig.getBaseUrl()}/hacienda/toggle'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'activo': activo}),
      );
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
      final response = await http
          .get(Uri.parse('${AppConfig.getBaseUrl()}/facturas/$id/hacienda'));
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
      final response = await http.post(
        Uri.parse('${AppConfig.getBaseUrl()}/facturas/$id/reenviar-hacienda'),
      );
      return response.statusCode == 202;
    } catch (e) {
      return false;
    }
  }
}
