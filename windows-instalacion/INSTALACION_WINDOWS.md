# Instalación en Windows — Taller Hermanos Ugalde

Sistema con dos programas independientes:

| Programa | Qué es | Dónde corre |
|---|---|---|
| **ServidorTaller.exe** | El servidor (base de datos + API + panel web) | PC del taller, en segundo plano |
| **App Taller (Flutter)** | La aplicación con la que se trabaja | La misma PC, y celulares Android |

Los celulares/tablets se conectan al servidor por la red WiFi del taller.

```
   [PC Windows]  ←──── WiFi ────→  [Celular 1]
   ServidorTaller.exe (2do plano)  [Celular 2]
   App de escritorio               [Tablet]
```

---

## PARTE A — Compilar (en la máquina del desarrollador, una sola vez)

> Flutter **no puede** generar el `.exe` de Windows desde Linux.
> Ambas compilaciones deben hacerse en una PC con Windows.

### Requisitos
1. **Python 3.11 o superior** — [python.org](https://www.python.org/downloads/) (marcar ✅ "Add Python to PATH")
2. **Flutter SDK** — [instrucciones](https://docs.flutter.dev/get-started/install/windows)
3. **Visual Studio 2022 Community** con la carga "Desarrollo de escritorio con C++" (lo pide Flutter)

### Pasos
1. Copiar la carpeta completa `taller-gil-flutter` a la PC Windows
2. Doble clic en `windows-instalacion\1-compilar-servidor.bat`
   → genera `backend\dist\ServidorTaller\`
3. Doble clic en `windows-instalacion\2-compilar-app.bat`
   → genera `app\build\windows\x64\runner\Release\`

---

## PARTE B — Instalar en la PC del taller

### 1. Copiar archivos
Copiar a la PC del taller (por USB o red):
- La carpeta **`ServidorTaller`** completa (del paso A.2) → por ejemplo a `C:\Taller\ServidorTaller\`
- La carpeta **`Release`** completa (del paso A.3) → por ejemplo a `C:\Taller\App\`
- Los archivos `.bat` de `windows-instalacion\` → **dentro** de `C:\Taller\ServidorTaller\`

### 2. Instalar el servidor (una sola vez)
1. Click derecho en `instalar-servidor.bat` → **"Ejecutar como administrador"**
2. Esto hace dos cosas:
   - Abre el puerto **5000** en el Firewall (para que los celulares se conecten)
   - Configura el servidor para que **arranque solo** al encender la PC (minimizado)

### 3. Iniciar
- Reiniciar la PC (arranca solo), **o** doble clic en `iniciar-servidor.bat`
- El script muestra la **IP** que hay que poner en los celulares (ej: `192.168.1.10:5000`)

### 4. La app de escritorio
- Doble clic en `C:\Taller\App\TallerUgalde.exe` (crear acceso directo en el escritorio)
- Se conecta automáticamente a `127.0.0.1:5000` (el servidor de la misma PC) — no hay que configurar nada

---

## PARTE C — Conectar los celulares

1. Conectar el celular a la **misma red WiFi** que la PC del taller
2. Instalar el APK de la app (generar con `flutter build apk --release`)
3. Abrir la app → **Ajustes** (⚙️ arriba a la derecha) → Servidor
4. Escribir la IP que mostró `iniciar-servidor.bat`, por ejemplo:
   ```
   192.168.1.10:5000
   ```
5. Probar conexión → Guardar

> 💡 **Consejo**: en el router del taller, asignar **IP fija** (reserva DHCP) a la PC
> del servidor. Así la IP nunca cambia y no hay que reconfigurar los celulares.

---

## Uso diario

| Acción | Cómo |
|---|---|
| Encender el sistema | Encender la PC — el servidor arranca solo |
| Usar la app en la PC | Doble clic en el acceso directo de la app |
| Ver panel de estadísticas | Botón **WEB** en la app, o `http://127.0.0.1:5000/dashboard` |
| Detener el servidor | `detener-servidor.bat` |
| Reiniciar el servidor | `detener-servidor.bat` y luego `iniciar-servidor.bat` |

## ¿Dónde quedan los datos?

Todo queda **junto al .exe** en `C:\Taller\ServidorTaller\`:
- `instance\taller_inventario.db` → **la base de datos** (¡respaldar este archivo!)
- `reportes\` → PDF, Excel y CSV generados
- `.env` → configuración opcional (Hacienda, puerto, etc.)

**Respaldo recomendado**: copiar `instance\taller_inventario.db` a un USB o a la nube
regularmente (se puede copiar aunque el servidor esté corriendo).

## Problemas frecuentes

| Problema | Solución |
|---|---|
| Los celulares no conectan | ¿Misma WiFi? ¿Firewall abierto? Volver a ejecutar `instalar-servidor.bat` como admin |
| "Sin conexión" en la app de PC | El servidor no está corriendo → `iniciar-servidor.bat` |
| Cambió la IP de la PC | Ver IP nueva con `iniciar-servidor.bat` y actualizarla en los celulares (o poner IP fija en el router) |
| Antivirus bloquea el .exe | Agregar excepción para `C:\Taller\ServidorTaller\` |
| Puerto 5000 ocupado | Crear archivo `.env` junto al exe con `SERVER_PORT=5001` |
