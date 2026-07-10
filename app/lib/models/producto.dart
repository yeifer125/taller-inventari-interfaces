class Producto {
  final int id;
  final String codigoBarra;
  final String nombre;
  final String? descripcion;
  final double precio;
  final int cantidad;
  final String? pasillo;
  final String? estante;
  final String? imagen;
  final String? proveedor;

  // ===== CAMPOS PARA BÚSQUEDA INTELIGENTE =====
  final String? categoria;           // "Filtro de aire", "Filtro de gasolina"
  final String? marcaVehiculo;       // "Toyota", "Nissan", "Ford"
  final String? modeloVehiculo;      // "Corolla", "D21"
  final int? anioInicio;              // 1989
  final int? anioFin;                 // 1992
  final String? codigoOem;           // Código del fabricante

  final DateTime? fechaCreacion;
  final DateTime? fechaActualizacion;
  final bool activo;

  Producto({
    required this.id,
    required this.codigoBarra,
    required this.nombre,
    this.descripcion,
    required this.precio,
    required this.cantidad,
    this.pasillo,
    this.estante,
    this.imagen,
    this.proveedor,
    this.categoria,
    this.marcaVehiculo,
    this.modeloVehiculo,
    this.anioInicio,
    this.anioFin,
    this.codigoOem,
    this.fechaCreacion,
    this.fechaActualizacion,
    this.activo = true,
  });

  /// Crear desde JSON del backend
  factory Producto.fromJson(Map<String, dynamic> json) {
    return Producto(
      id: json['id'] ?? 0,
      codigoBarra: json['codigo_barra'] ?? '',
      nombre: json['nombre'] ?? '',
      descripcion: json['descripcion'],
      precio: (json['precio'] ?? 0).toDouble(),
      cantidad: json['cantidad'] ?? 0,
      pasillo: json['pasillo'],
      estante: json['estante'],
      imagen: json['imagen'],
      proveedor: json['proveedor'],
      // Campos de búsqueda inteligente
      categoria: json['categoria'],
      marcaVehiculo: json['marca_vehiculo'],
      modeloVehiculo: json['modelo_vehiculo'],
      anioInicio: json['año_inicio'],
      anioFin: json['año_fin'],
      codigoOem: json['codigo_oem'],
      fechaCreacion: json['fecha_creacion'] != null 
        ? DateTime.parse(json['fecha_creacion']) 
        : null,
      fechaActualizacion: json['fecha_actualizacion'] != null 
        ? DateTime.parse(json['fecha_actualizacion']) 
        : null,
      activo: json['activo'] ?? true,
    );
  }

  /// Convertir a JSON para enviar al backend
  Map<String, dynamic> toJson() {
    return {
      'codigo_barra': codigoBarra,
      'nombre': nombre,
      'descripcion': descripcion,
      'precio': precio,
      'cantidad': cantidad,
      'pasillo': pasillo,
      'estante': estante,
      'imagen': imagen,
      'proveedor': proveedor,
      'categoria': categoria,
      'marca_vehiculo': marcaVehiculo,
      'modelo_vehiculo': modeloVehiculo,
      'año_inicio': anioInicio,
      'año_fin': anioFin,
      'codigo_oem': codigoOem,
      'activo': activo,
    };
  }

  /// Copiar con cambios
  Producto copyWith({
    int? id,
    String? codigoBarra,
    String? nombre,
    String? descripcion,
    double? precio,
    int? cantidad,
    String? pasillo,
    String? estante,
    String? imagen,
    String? proveedor,
    String? categoria,
    String? marcaVehiculo,
    String? modeloVehiculo,
    int? anioInicio,
    int? anioFin,
    String? codigoOem,
    DateTime? fechaCreacion,
    DateTime? fechaActualizacion,
    bool? activo,
  }) {
    return Producto(
      id: id ?? this.id,
      codigoBarra: codigoBarra ?? this.codigoBarra,
      nombre: nombre ?? this.nombre,
      descripcion: descripcion ?? this.descripcion,
      precio: precio ?? this.precio,
      cantidad: cantidad ?? this.cantidad,
      pasillo: pasillo ?? this.pasillo,
      estante: estante ?? this.estante,
      imagen: imagen ?? this.imagen,
      proveedor: proveedor ?? this.proveedor,
      categoria: categoria ?? this.categoria,
      marcaVehiculo: marcaVehiculo ?? this.marcaVehiculo,
      modeloVehiculo: modeloVehiculo ?? this.modeloVehiculo,
      anioInicio: anioInicio ?? this.anioInicio,
      anioFin: anioFin ?? this.anioFin,
      codigoOem: codigoOem ?? this.codigoOem,
      fechaCreacion: fechaCreacion ?? this.fechaCreacion,
      fechaActualizacion: fechaActualizacion ?? this.fechaActualizacion,
      activo: activo ?? this.activo,
    );
  }

  @override
  String toString() => 'Producto($id: $nombre - $marcaVehiculo $modeloVehiculo)';
}
