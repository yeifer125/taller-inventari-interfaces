import 'package:flutter_test/flutter_test.dart';
import 'package:taller_inventario/utils/busqueda_productos.dart';

void main() {
  final filtroToyota = {
    'nombre': 'Filtro de aceite',
    'codigo_barra': 'F-001',
    'codigo_oem': '90915-YZZE1',
    'marca_vehiculo': 'Toyota',
    'modelo_vehiculo': 'Corolla',
    'categoria': 'Filtros',
    'año_inicio': 1989,
    'año_fin': 1995,
    'cantidad': 10,
  };

  final bujiaNissan = {
    'nombre': 'Bujía NGK',
    'codigo_barra': 'B-002',
    'codigo_oem': null,
    'marca_vehiculo': 'Nissan',
    'modelo_vehiculo': 'D21',
    'categoria': null,
    'año_inicio': 1990,
    'año_fin': null, // sigue vigente
    'cantidad': 50,
  };

  final generico = {
    'nombre': 'Aceite 20W50',
    'codigo_barra': 'A-003',
    'cantidad': 5,
  };

  final aceiteCastrol = {
    'nombre': 'Aceite Motor 5W30',
    'codigo_barra': 'AC-010',
    'marca': 'Castrol', // marca del PRODUCTO (no del vehículo)
    'modelo': '5W30 Sintético',
    'categoria': 'Lubricantes',
    'cantidad': 12,
  };

  group('Búsqueda de productos', () {
    test('vacío coincide con todo', () {
      expect(productoCoincideConBusqueda(filtroToyota, ''), true);
      expect(productoCoincideConBusqueda(generico, '   '), true);
    });

    test('por nombre (como antes)', () {
      expect(productoCoincideConBusqueda(filtroToyota, 'filtro'), true);
      expect(productoCoincideConBusqueda(filtroToyota, 'FILTRO'), true);
      expect(productoCoincideConBusqueda(bujiaNissan, 'filtro'), false);
    });

    test('por código de barras (como antes)', () {
      expect(productoCoincideConBusqueda(filtroToyota, 'f-001'), true);
      expect(productoCoincideConBusqueda(bujiaNissan, 'f-001'), false);
    });

    test('por MARCA del vehículo', () {
      expect(productoCoincideConBusqueda(filtroToyota, 'toyota'), true);
      expect(productoCoincideConBusqueda(bujiaNissan, 'toyota'), false);
      expect(productoCoincideConBusqueda(bujiaNissan, 'nissan'), true);
    });

    test('por MODELO del vehículo', () {
      expect(productoCoincideConBusqueda(filtroToyota, 'corolla'), true);
      expect(productoCoincideConBusqueda(bujiaNissan, 'd21'), true);
      expect(productoCoincideConBusqueda(filtroToyota, 'd21'), false);
    });

    test('por AÑO dentro del rango de compatibilidad', () {
      expect(productoCoincideConBusqueda(filtroToyota, '1990'), true); // 1989-1995
      expect(productoCoincideConBusqueda(filtroToyota, '1989'), true); // límite inferior
      expect(productoCoincideConBusqueda(filtroToyota, '1995'), true); // límite superior
      expect(productoCoincideConBusqueda(filtroToyota, '2000'), false); // fuera
      expect(productoCoincideConBusqueda(filtroToyota, '1985'), false); // antes
    });

    test('año sin año_fin = sigue vigente', () {
      expect(productoCoincideConBusqueda(bujiaNissan, '2024'), true);
      expect(productoCoincideConBusqueda(bujiaNissan, '1990'), true);
      expect(productoCoincideConBusqueda(bujiaNissan, '1985'), false);
    });

    test('producto sin datos de vehículo no truena', () {
      expect(productoCoincideConBusqueda(generico, 'aceite'), true);
      expect(productoCoincideConBusqueda(generico, 'toyota'), false);
      expect(productoCoincideConBusqueda(generico, '1995'), false);
    });

    test('por código OEM', () {
      expect(productoCoincideConBusqueda(filtroToyota, '90915'), true);
    });

    test('por MARCA DEL PRODUCTO (Castrol, Bosch...)', () {
      expect(productoCoincideConBusqueda(aceiteCastrol, 'castrol'), true);
      expect(productoCoincideConBusqueda(aceiteCastrol, 'CASTROL'), true);
      expect(productoCoincideConBusqueda(filtroToyota, 'castrol'), false);
    });

    test('por MODELO DEL PRODUCTO y categoría', () {
      expect(productoCoincideConBusqueda(aceiteCastrol, '5w30'), true);
      expect(productoCoincideConBusqueda(aceiteCastrol, 'lubricantes'), true);
      expect(productoCoincideConBusqueda(aceiteCastrol, 'sintético'), true);
    });

    test('combinada con marca de producto', () {
      expect(productoCoincideConBusqueda(aceiteCastrol, 'aceite castrol'), true);
      expect(productoCoincideConBusqueda(aceiteCastrol, 'castrol 5w30'), true);
      expect(productoCoincideConBusqueda(aceiteCastrol, 'castrol toyota'), false);
    });

    test('combinada: varias palabras (AND)', () {
      expect(productoCoincideConBusqueda(filtroToyota, 'filtro toyota'), true);
      expect(productoCoincideConBusqueda(filtroToyota, 'toyota 1990'), true);
      expect(productoCoincideConBusqueda(filtroToyota, 'filtro corolla 1993'), true);
      expect(productoCoincideConBusqueda(filtroToyota, 'filtro nissan'), false);
      expect(productoCoincideConBusqueda(filtroToyota, 'toyota 2010'), false);
      expect(productoCoincideConBusqueda(bujiaNissan, 'nissan d21 2020'), true);
    });
  });
}
