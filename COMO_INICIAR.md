# 🚀 Cómo Iniciar el Sistema - Guía de Scripts

## 📋 Resumen

Se han creado 3 scripts para iniciar el sistema de distintas formas:

| Script | Uso | Recomendación |
|--------|-----|---------|
| `iniciar_interactivo.sh` | Menú interactivo | ✅ **MEJOR** - Prueba esto primero |
| `iniciar_con_tmux.sh` | Inicia en TMUX automáticamente | ✅ **RECOMENDADO** - Si sabes TMUX |
| `iniciar_todo.sh` | Intenta usar terminales gráficas | ⚠️ Menos compatible |

---

## 🎯 Opción 1: Script Interactivo (RECOMENDADO)

```bash
./iniciar_interactivo.sh
```

Este script te ofrece 3 opciones:
1. **Modo TMUX** - Inicia todo automáticamente en TMUX
2. **Modo Manual** - Te muestra comandos para ejecutar manualmente
3. **Verificar Requisitos** - Revisa qué está instalado
4. **Salir**

---

## 🎯 Opción 2: TMUX (Para expertos)

### Instalación (si no tienes TMUX):
```bash
sudo apt install tmux
```

### Iniciar:
```bash
./iniciar_con_tmux.sh
```

### Controles TMUX:
- **Navegar entre ventanas:** `Ctrl+B` → `0` (Backend) o `1` (Desktop)
- **Ver logs:** `Ctrl+B` → `[` (scroll)
- **Salir del scroll:** `q`
- **Detach (dejar corriendo):** `Ctrl+B` → `D`
- **Re-adjuntar:** `tmux attach-session -t taller_gil`
- **Matar sesión:** `tmux kill-session -t taller_gil`

---

## 🎯 Opción 3: Manual (Máximo Control)

### Terminal 1 (Backend):
```bash
cd backend
source venv/bin/activate
python app.py
```

Deberías ver:
```
✅ Base de datos inicializada
🚀 Servidor iniciando en 0.0.0.0:5000
```

### Terminal 2 (Desktop):
```bash
cd desktop
source venv/bin/activate
python main.py
```

---

## ⚠️ Si algo no funciona

### Error: "venv no existe"
```bash
# Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Desktop
cd desktop
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Error: "Módulo no encontrado"
```bash
# Backend
cd backend/venv/bin
./pip install -r ../../requirements.txt

# Desktop
cd desktop/venv/bin
./pip install -r ../../requirements.txt
```

### Error: "PostgreSQL no conecta"
Verifica que PostgreSQL esté corriendo:
```bash
sudo systemctl start postgresql
# o
brew services start postgresql  # macOS
```

### Problema: "tmux: command not found"
```bash
sudo apt install tmux  # Linux
# o
brew install tmux      # macOS
```

---

## 📲 Después de iniciar

1. **Backend estará en:** `http://localhost:5000`
2. **Desktop** se abrirá automáticamente
3. **APK** está en `mobile/build/app/outputs/apk/release/app-release.apk`

---

## 🐛 Troubleshooting

| Problema | Solución |
|----------|----------|
| Backend no inicia | Verifica PostgreSQL, revisa logs en `/tmp/backend.log` |
| Desktop no abre | Verifica PyQt5 instalado, prueba en otra terminal |
| TMUX no funciona | Intenta modo manual, instala TMUX, o usa otra terminal |
| Permiso denegado | `chmod +x *.sh` |

---

## 📞 Comandos útiles

```bash
# Ver procesos corriendo
ps aux | grep python

# Matar un proceso
kill -9 <PID>

# Ver logs del backend
tail -f /tmp/backend.log

# Probar backend manualmente
curl http://localhost:5000/api/health
```

---

**Última actualización:** 4 de marzo 2026
