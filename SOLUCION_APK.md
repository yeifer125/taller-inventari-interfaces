# 🔧 SOLUCIONES - Problemas del APK

**Última actualización:** 3 de marzo de 2026

---

## 🔴 PROBLEMAS IDENTIFICADOS

### 1. **URL del Servidor Hardcodeada**
- **Problema:** La URL `http://192.168.50.12:5000` estaba fija en el código
- **Impacto:** El APK no funcionaba en otros dispositivos o redes

### 2. **Sin Configuración Dinámica**
- **Problema:** Cambiar el servidor requería recompilar el APK
- **Impacto:** No hay flexibilidad para diferentes entornos

### 3. **IP Privada Específica**
- **Problema:** La IP 192.168.50.12 solo funciona en esa red particular
- **Impacto:** El APK no funciona en otras redes

---

## ✅ SOLUCIONES IMPLEMENTADAS

### 1. **Sistema de Configuración Centralizado**
```
mobile/lib/config/app_config.dart ← NUEVO
```
- URLs configurables dinámicamente
- Métodos para cambiar servidor en tiempo de ejecución
- Valores por defecto sensatos

### 2. **Servicio API Actualizado**
```
mobile/lib/services/api_service.dart ← ACTUALIZADO
```
- Ahora usa `AppConfig.getBaseUrl()` en lugar de constante hardcodeada
- Todas las URLs se obtienen dinámicamente

### 3. **Pantalla de Configuración Dentro de la App**
```
mobile/lib/screens/settings_screen.dart ← NUEVO
```
- Ingreso de URL del servidor
- Probar conexión
- Resetear a valores por defecto
- Instrucciones integradas

### 4. **Icono de Configuración en AppBar**
```
mobile/lib/main.dart ← ACTUALIZADO
```
- Acceso rápido a configuración (⚙️)
- Navegación directa

---

## 🚀 CÓMO USAR EL APK CONFIGURADO

### Para Emulador Android
1. Asegúrate que el backend está corriendo:
   ```bash
   cd backend
   python app.py
   ```

2. En el APK, ve a **⚙️ Configuración**

3. Ingresa como URL del servidor:
   ```
   http://10.0.2.2:5000
   ```
   > **Nota:** `10.0.2.2` es cómo el emulador accede a `localhost` de la máquina host

4. Haz clic en **Probar** para verificar la conexión

### Para Dispositivo Físico en Red Local
1. Encuentra la IP de tu computadora:
   ```bash
   # Windows: ipconfig
   # Mac/Linux: ifconfig o ip addr
   ```
   Busca algo como `192.168.1.X` o `192.168.50.X`

2. Asegúrate que el backend está corriendo:
   ```bash
   cd backend
   python app.py
   ```

3. En el APK, ve a **⚙️ Configuración**

4. Ingresa como URL del servidor:
   ```
   http://192.168.1.100:5000
   ```
   (Reemplaza `192.168.1.100` con tu IP real)

5. Haz clic en **Probar** para verificar la conexión

### Para Producción
1. Despliega el backend en un servidor accesible

2. En el APK, ve a **⚙️ Configuración**

3. Ingresa la URL completa:
   ```
   https://tu-dominio.com
   ```

4. Haz clic en **Probar**

---

## 🔧 CAMBIOS DE CÓDIGO

### Archivo: `mobile/lib/config/app_config.dart` (NUEVO)
```dart
// Centraliza toda la configuración
class AppConfig {
  static const String DEFAULT_SERVER_URL = 'http://192.168.50.12:5000';
  static String getBaseUrl() => '${getServerUrl()}/api';
  static void setServerUrl(String url) { /* ... */ }
}
```

### Archivo: `mobile/lib/services/api_service.dart` (ACTUALIZADO)
```dart
// Antes:
const String BASE_URL = 'http://192.168.50.12:5000/api';

// Después:
import '../config/app_config.dart';
// y usar: AppConfig.getBaseUrl()
```

### Archivo: `mobile/lib/main.dart` (ACTUALIZADO)
```dart
// Agregado import:
import 'screens/settings_screen.dart';

// Agregado botón de configuración:
actions: [
  IconButton(
    icon: const Icon(Icons.settings),
    onPressed: () { 
      Navigator.push(...SettingsScreen());
    },
  ),
]
```

---

## 📝 COMPILAR EL APK ACTUALIZADO

```bash
cd mobile

# Limpiar y preparar
flutter clean
flutter pub get

# Compilar en release
flutter build apk --release

# Resultado:
# ✓ build/app/outputs/apk/release/app-release.apk
```

---

## ✅ VERIFICACIÓN

- [x] Configuración centralizada implementada
- [x] API Service usando configuración dinámica
- [x] Pantalla de Settings agregada
- [x] Instrucciones integradas en la app
- [x] Capaz de cambiar URL sin recompilar

---

## 📌 NOTAS IMPORTANTES

1. **Firewall:** Abre el puerto 5000 en tu firewall si es necesario
2. **Misma Red:** El dispositivo y PC deben estar en la misma red WiFi
3. **Backend Activo:** El servidor Flask debe estar corriendo
4. **URL Correcta:** Verifica la IP con `ipconfig` o `ifconfig`
5. **Prueba Primero:** Usa el botón "Probar" antes de usar la app

---

## 🐛 Si Aún No Funciona

1. **Verifica la URL:**
   ```bash
   curl http://[tu-ip]:5000/health
   # Debe responder: {"status": "ok"}
   ```

2. **Verifica logs del backend:**
   ```bash
   # Terminal del backend debe mostrar las requests
   ```

3. **Reinstala el APK:**
   ```bash
   flutter build apk --release
   # Desinstala la app anterior e instala la nueva
   ```

4. **Revisa el puerto:**
   ```bash
   # Verifica que el backend corre en puerto 5000
   # Si no, cambia la URL incluida el puerto correcto
   ```

---

## 📚 Archivos Modificados/Creados

```
mobile/
├── lib/
│   ├── config/
│   │   └── app_config.dart           ✅ NUEVO
│   ├── services/
│   │   └── api_service.dart          📝 ACTUALIZADO
│   ├── screens/
│   │   └── settings_screen.dart      ✅ NUEVO
│   └── main.dart                     📝 ACTUALIZADO
```

---

## 🎯 Próximas Mejoras Sugeridas

- [ ] Guardar URL en SharedPreferences para persistencia
- [ ] Agregar soporte para múltiples servidores favoritos
- [ ] Implementar certificados SSL/TLS para HTTPS
- [ ] Agregar indicador visual de estado de conexión
- [ ] Auto-detección de servidor en la red local

---

**¿Preguntas?** Revisa la pantalla de Configuración de la app para más instrucciones.
