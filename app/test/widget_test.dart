// Basic Flutter widget test for the Taller app.

import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';

import 'package:taller_inventario/main.dart';
import 'package:taller_inventario/services/storage_service.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('La app se construye correctamente', (WidgetTester tester) async {
    SharedPreferences.setMockInitialValues({});
    await StorageService.init();
    await tester.pumpWidget(const TallerApp());
    await tester.pump();

    // Verifica que el título de la app aparece.
    expect(find.text('UGALDE'), findsOneWidget);
  });
}
