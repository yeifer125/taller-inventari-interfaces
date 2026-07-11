import 'package:flutter/gestures.dart';
import 'package:flutter/services.dart';
import 'package:flutter/material.dart';
import 'screens/home_screen.dart';
import 'screens/productos_screen.dart';
import 'screens/facturas_screen.dart';
import 'screens/trabajos_screen.dart'; // Nueva importación
import 'screens/settings_screen.dart';
import 'screens/dashboard_screen.dart';
import 'screens/nueva_factura_screen.dart';
import 'theme/app_theme.dart';
import 'services/storage_service.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await StorageService.init();
  runApp(const TallerApp());
}

/// Permite deslizar listas arrastrando con el MOUSE en PC (Windows/Linux),
/// igual que con el dedo en celulares. También habilita trackpad y stylus.
class ScrollConMouse extends MaterialScrollBehavior {
  @override
  Set<PointerDeviceKind> get dragDevices => {
        PointerDeviceKind.touch,
        PointerDeviceKind.mouse,
        PointerDeviceKind.trackpad,
        PointerDeviceKind.stylus,
      };
}

class TallerApp extends StatelessWidget {
  const TallerApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Hermanos Ugalde',
      theme: AppTheme.lightTheme,
      scrollBehavior: ScrollConMouse(),
      home: const MainScreen(),
      debugShowCheckedModeBanner: false,
    );
  }
}

class MainScreen extends StatefulWidget {
  const MainScreen({super.key});

  @override
  State<MainScreen> createState() => _MainScreenState();
}

class _MainScreenState extends State<MainScreen> {
  int _currentIndex = 0;
  final PageController _pageController = PageController();

  void _irA(int index) {
    setState(() => _currentIndex = index);
    _pageController.animateToPage(index,
        duration: const Duration(milliseconds: 250), curve: Curves.easeOut);
  }

  @override
  Widget build(BuildContext context) {
    final esEscritorio = MediaQuery.sizeOf(context).width >= 900;
    return Shortcuts(
      shortcuts: const {
        SingleActivator(LogicalKeyboardKey.f2): _NuevaVentaIntent(),
        SingleActivator(LogicalKeyboardKey.keyF, control: true):
            _CatalogoIntent(),
      },
      child: Actions(
        actions: {
          _NuevaVentaIntent: CallbackAction<_NuevaVentaIntent>(onInvoke: (_) {
            Navigator.push(context,
                MaterialPageRoute(builder: (_) => const NuevaFacturaScreen()));
            return null;
          }),
          _CatalogoIntent: CallbackAction<_CatalogoIntent>(onInvoke: (_) {
            _irA(2);
            return null;
          }),
        },
        child: Scaffold(
          backgroundColor: Colors.white,
          appBar: AppBar(
            toolbarHeight: 80,
            title: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('HERMANOS',
                    style: TextStyle(
                        fontSize: 12,
                        fontWeight: FontWeight.w900,
                        color: Colors.grey.shade500,
                        letterSpacing: 2)),
                const Text('UGALDE',
                    style: TextStyle(
                        fontSize: 24,
                        fontWeight: FontWeight.w900,
                        letterSpacing: -1,
                        height: 0.9)),
              ],
            ),
            actions: [
              Center(
                child: Padding(
                  padding: const EdgeInsets.only(right: 8),
                  child: InkWell(
                    onTap: () => Navigator.push(
                        context,
                        MaterialPageRoute(
                            builder: (context) => const DashboardScreen())),
                    borderRadius: BorderRadius.circular(10),
                    child: Container(
                      padding: const EdgeInsets.symmetric(
                          horizontal: 12, vertical: 8),
                      decoration: BoxDecoration(
                          color: Colors.blue.withValues(alpha: 0.1),
                          borderRadius: BorderRadius.circular(10)),
                      child: const Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(Icons.analytics_outlined,
                              size: 18, color: Colors.blue),
                          SizedBox(width: 4),
                          Text('WEB',
                              style: TextStyle(
                                  color: Colors.blue,
                                  fontWeight: FontWeight.bold,
                                  fontSize: 12)),
                        ],
                      ),
                    ),
                  ),
                ),
              ),
              Center(
                child: Padding(
                  padding: const EdgeInsets.only(right: 16),
                  child: CircleAvatar(
                    radius: 20,
                    backgroundColor: const Color(0xFFF1F5F9),
                    child: IconButton(
                      icon: const Icon(Icons.settings_outlined,
                          color: Color(0xFF0F172A), size: 20),
                      onPressed: () => Navigator.push(
                              context,
                              MaterialPageRoute(
                                  builder: (_) => const SettingsScreen()))
                          .then((_) => setState(() {})),
                    ),
                  ),
                ),
              ),
            ],
          ),
          body: Row(
            children: [
              if (esEscritorio)
                NavigationRail(
                  selectedIndex: _currentIndex,
                  onDestinationSelected: _irA,
                  labelType: NavigationRailLabelType.all,
                  destinations: const [
                    NavigationRailDestination(
                        icon: Icon(Icons.grid_view_rounded),
                        label: Text('Panel')),
                    NavigationRailDestination(
                        icon: Icon(Icons.engineering_outlined),
                        label: Text('Taller')),
                    NavigationRailDestination(
                        icon: Icon(Icons.inventory_2_outlined),
                        label: Text('Stock')),
                    NavigationRailDestination(
                        icon: Icon(Icons.receipt_long_outlined),
                        label: Text('Ventas')),
                  ],
                ),
              Expanded(
                child: PageView(
                  controller: _pageController,
                  onPageChanged: (index) =>
                      setState(() => _currentIndex = index),
                  children: const [
                    HomeScreen(),
                    TrabajosScreen(),
                    ProductosScreen(),
                    FacturasScreen(),
                  ],
                ),
              ),
            ],
          ),
          bottomNavigationBar: esEscritorio
              ? null
              : Container(
                  decoration: BoxDecoration(
                      border: Border(
                          top: BorderSide(
                              color: Colors.grey.shade100, width: 1))),
                  child: BottomNavigationBar(
                    currentIndex: _currentIndex,
                    backgroundColor: Colors.white,
                    elevation: 0,
                    type: BottomNavigationBarType.fixed,
                    selectedItemColor: const Color(0xFF0F172A),
                    unselectedItemColor: Colors.grey.shade400,
                    onTap: (index) => _pageController.animateToPage(index,
                        duration: const Duration(milliseconds: 300),
                        curve: Curves.easeInOut),
                    items: const [
                      BottomNavigationBarItem(
                          icon: Icon(Icons.grid_view_rounded), label: 'Panel'),
                      BottomNavigationBarItem(
                          icon: Icon(Icons.engineering_outlined),
                          label: 'Taller'), // NUEVO ITEM
                      BottomNavigationBarItem(
                          icon: Icon(Icons.inventory_2_outlined),
                          label: 'Stock'),
                      BottomNavigationBarItem(
                          icon: Icon(Icons.receipt_long_outlined),
                          label: 'Ventas'),
                    ],
                  ),
                ),
        ),
      ),
    );
  }
}

class _NuevaVentaIntent extends Intent {
  const _NuevaVentaIntent();
}

class _CatalogoIntent extends Intent {
  const _CatalogoIntent();
}
