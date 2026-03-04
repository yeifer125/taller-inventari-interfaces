# 🐛 TROUBLESHOOTING - APK SIN CONEXIÓN

Si el APK no se conecta al servidor, sigue estos pasos:

---

## ✅ PASO 1: Verificar que el Backend está Corriendo

```bash
# Terminal 1: Inicia el backend
cd backend
python app.py

# Deberías ver:
# * Running on http://127.0.0.1:5000
```

---

## ✅ PASO 2: Obtener la IP Correcta de Tu Computadora

### En Windows:
```bash
ipconfig

# Busca algo como "IPv4 Address: 192.168.X.X"
# Ejemplo de salida:
# IPv4 Address. . . . . . . . . . : 192.168.1.100
```

### En Mac/Linux:
```bash
ifconfig
# o
ip addr

# Busca "inet" seguido de una dirección como 192.168.X.X
```

---

## ✅ PASO 3: Verificar Conectividad

### Si usas Emulador Android:
```bash
# Desde tu computadora, prueba:
curl http://10.0.2.2:5000/health

# Deberías ver:
# {"status": "ok"}
```

### Si usas Dispositivo Físico:
```bash
# Reemplaza XXX.XXX.XXX.XXX con tu IP real
curl http://192.168.1.100:5000/health

# Deberías ver:
# {"status": "ok"}
```

---

## ✅ PASO 4: Configurar URL en el APK

1. **Abre el APK** en tu dispositivo/emulador
2. **Toca el botón ⚙️** en la esquina superior derecha
3. **Ingresa la URL correcta:**

| Dispositivo | URL | Ejemplo |
|-------------|-----|---------|
| Emulador Android | http://10.0.2.2:5000 | `http://10.0.2.2:5000` |
| Dispositivo Físico | http://[TU_IP]:5000 | `http://192.168.1.100:5000` |
| Producción | https://tu-dominio.com | `https://app.talleril.com` |

4. **Toca "Probar"** para verificar la conexión
5. Si funciona, verás ✅

---

## 🚨 Si Aún No Funciona

### Error: "No se puede conectar"

**Causa probable:** La IP es incorrecta

**Solución:**
```bash
# 1. Verifica tu IP nuevamente
ipconfig  # Windows
ifconfig  # Mac/Linux

# 2. Verifica que el backend está corriendo
# Deberías ver "Running on http://127.0.0.1:5000"

# 3. Desde el dispositivo, prueba acceder a:
# http://192.168.1.100:5000/health
# (Reemplaza la IP con la correcta)
```

---

### Error: "Timeout - El servidor tardó demasiado"

**Causa probable:** Puerto bloqueado o firewall

**Solución:**
```bash
# 1. Verifica el Puerto 5000
# Abre tu firewall para:
#   - Puerto: 5000
#   - Protocolo: TCP
#   - Dirección: Entrante

# Windows Firewall:
# Settings → Privacy & Security → Windows Defender Firewall 
# → Allow an app through firewall
# → Permitir Python.exe en Puerto 5000

# Mac:
# System Preferences → Security & Privacy → Firewall
```

---

### Error: "Conexión rechazada"

**Causa probable:** Backend no está corriendo

**Solución:**
```bash
# 1. Verifica que el backend está activo
cd backend
python app.py

# 2. Verifica que ve "Running on http://127.0.0.1:5000"
# Si no aparece, hay error en el código

# 3. Lee el error en la terminal del backend
```

---

## 📝 Checklist de Diagnóstico

- [ ] Backend está corriendo (`cd backend && python app.py`)
- [ ] IP correcta obtenida (`ipconfig` o `ifconfig`)
- [ ] Dispositivo está en la misma red WiFi
- [ ] URL en APK es correcta (sin espacios, sin typos)
- [ ] Firewall permite puerto 5000
- [ ] Probé con `curl http://[IP]:5000/health`
- [ ] He esperado 10 segundos después de iniciar backend

---

## 🔍 Comandos de Debug

### Ver todos los endpoints disponibles:
```bash
curl http://192.168.1.100:5000/api/productos
```

### Ver logs del backend en tiempo real:
```bash
cd backend
python app.py

# Abre la app en otro terminal, verás los requests:
# GET /api/productos
# POST /api/facturas
```

### Verificar formato JSON:
```bash
curl -s http://192.168.1.100:5000/api/productos | python -m json.tool
```

---

## 💾 Guardar/Resetear Configuración

### Para guardar la configuración:
- La app guarda automáticamente la URL en memoria
- Después de cerrar/abrir la app, se mantiene (por ahora)

### Para hacer persistente (Mejora Futura):
- La configuración se podría guardar en `SharedPreferences`
- Actualmente solo persiste durante la sesión

### Para resetear a default:
1. Ve a ⚙️ Configuración
2. Toca "Resetear a Default"
3. Vuelve a probar con la URL original

---

## 📞 Obtén Más Ayuda

Si el error persiste:

1. **Lee el log completo del backend:**
   ```bash
   cd backend
   python app.py 2>&1 | tee backend.log
   ```

2. **Revisa la terminal del APK:**
   - En Android Studio: View → Tool Windows → Logcat

3. **Documenta el error exacto** y verifica:
   - IP de tu computadora
   - Puerto 5000 está abierto
   - Backend respondiendo a `curl`

---

## 🎯 RESUMEN RÁPIDO

```bash
# Terminal 1: Backend
cd backend
python app.py

# Terminal 2: Verificar conexión
curl http://192.168.1.100:5000/health

# APK: Configuración
⚙️ → Ingresa: http://192.168.1.100:5000 → Probar
```

Si todos los pasos funcionan, el APK debería funcionar correctamente.

---

**¿Aún tienes problemas?** Contacta al equipo de desarrollo con:
- Captura del error exacto
- Salida de `curl http://[IP]:5000/health`
- Log del backend
