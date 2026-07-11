/// Utilidades de búsqueda de productos (repuestos).
///
/// Busca en:
///  - Datos del producto: nombre, descripción, código de barras, código OEM
///  - Ficha técnica del producto: marca (Castrol, Bosch), modelo, año, categoría
///  - Compatibilidad con vehículo: marca (Toyota), modelo (Corolla), rango de años
///
/// Soporta varias palabras (todas deben coincidir — búsqueda AND):
///   "castrol"              → productos marca Castrol
///   "filtro toyota"        → filtros compatibles con Toyota
///   "corolla 1995"         → repuestos de Corolla compatibles con el año 1995
library;

bool productoCoincideConBusqueda(dynamic producto, String busqueda) {
  final query = busqueda.trim().toLowerCase();
  if (query.isEmpty) return true;

  // Texto unificado del producto
  final texto = [
    producto['nombre'],
    producto['descripcion'],
    producto['codigo_barra'],
    producto['codigo_oem'],
    // Ficha técnica del producto (marca del repuesto: Castrol, Bosch, NGK)
    producto['marca'],
    producto['modelo'],
    producto['año'],
    producto['categoria'],
    // Compatibilidad con vehículo
    producto['marca_vehiculo'],
    producto['modelo_vehiculo'],
  ].where((c) => c != null).join(' ').toLowerCase();

  final anioInicio = producto['año_inicio'];
  final anioFin = producto['año_fin'];

  // Cada palabra debe coincidir con algo
  final palabras = query.split(RegExp(r'\s+')).where((p) => p.isNotEmpty);
  for (final palabra in palabras) {
    bool coincide = texto.contains(palabra);

    // Palabra de 4 dígitos = año → verificar rango de compatibilidad del vehículo
    if (!coincide && RegExp(r'^\d{4}$').hasMatch(palabra)) {
      final anio = int.parse(palabra);
      if (anioInicio != null) {
        final fin = anioFin ?? 9999; // sin año_fin = modelo sigue vigente
        coincide = anio >= anioInicio && anio <= fin;
      }
    }

    if (!coincide) return false;
  }
  return true;
}
