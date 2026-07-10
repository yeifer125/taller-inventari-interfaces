import 'api_service.dart';

class EstadisticasService {
  static final EstadisticasService _instance = EstadisticasService._internal();
  factory EstadisticasService() => _instance;
  EstadisticasService._internal();

  Map<String, dynamic>? _estadisticas;
  bool _cargando = true;

  Map<String, dynamic>? get estadisticas => _estadisticas;
  bool get cargando => _cargando;

  Future<void> cargarEstadisticas() async {
    try {
      _cargando = true;
      final datos = await ApiService.obtenerEstadisticas();
      _estadisticas = datos;
      _cargando = false;
    } catch (e) {
      _estadisticas = null;
      _cargando = false;
      rethrow;
    }
  }

  void actualizarEstadisticas(Map<String, dynamic>? nuevasEstadisticas) {
    _estadisticas = nuevasEstadisticas;
  }

  // Getters convenientes para los valores comunes
  int get totalProductos => _estadisticas?['total_productos'] ?? 0;
  int get productosBajoStock => _estadisticas?['productos_bajo_stock'] ?? 0;
  int get totalFacturas => _estadisticas?['total_facturas'] ?? 0;
  double get ventasMes => _estadisticas?['ventas_mes'] ?? 0.0;
}
