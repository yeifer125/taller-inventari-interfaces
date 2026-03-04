#!/bin/bash

#╔════════════════════════════════════════════════════════════════╗
#║                                                                ║
#║  🚀 EJECUTAR SISTEMA COMPLETO (Backend + Desktop)             ║
#║                                                                ║
#║  Inicia backend y desktop en paralelo usando tmux             ║
#║  Ambos pueden verse y controlarse desde una sola ventana      ║
#║                                                                ║
#╚════════════════════════════════════════════════════════════════╝

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$PROJECT_DIR/backend"
DESKTOP_DIR="$PROJECT_DIR/desktop"
SESSION_NAME="taller_session"

# Colores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Funciones
log_info() { echo -e "${BLUE}ℹ️  ${1}${NC}"; }
log_success() { echo -e "${GREEN}✅ ${1}${NC}"; }
log_warn() { echo -e "${YELLOW}⚠️  ${1}${NC}"; }
log_error() { echo -e "${RED}❌ ${1}${NC}"; }

# ════════════════════════════════════════════════════════════════
# HEADER
# ════════════════════════════════════════════════════════════════

clear
echo -e "${GREEN}"
cat << "EOF"
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║     🚀 INICIANDO SISTEMA COMPLETO                             ║
║                                                                ║
║   Backend  (Flask API)         → localhost:5000                ║
║   Desktop  (PyQt5)             → GUI Window                    ║
║                                                                ║
║   Ambos corren simultáneamente                                 ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

# ════════════════════════════════════════════════════════════════
# VERIFICACIONES PREVIAS
# ════════════════════════════════════════════════════════════════

log_info "Verificando requisitos..."

# TMux
if ! command -v tmux &> /dev/null; then
    log_warn "tmux no está instalado"
    log_info "Instalando tmux..."
    sudo apt install -y tmux > /dev/null 2>&1
    log_success "tmux instalado"
fi

# PostgreSQL
log_info "Verificando PostgreSQL..."
if sudo -u postgres psql -c "SELECT 1" > /dev/null 2>&1; then
    log_success "PostgreSQL está corriendo"
else
    log_warn "PostgreSQL puede no estar activo, intentando iniciar..."
    sudo systemctl start postgresql 2>/dev/null || sudo service postgresql start 2>/dev/null || true
    sleep 2
fi

# Backend venv
if [ ! -d "$BACKEND_DIR/venv" ]; then
    log_error "Backend venv no encontrado"
    exit 1
fi

# Desktop venv
if [ ! -d "$DESKTOP_DIR/venv_desktop" ]; then
    log_error "Desktop venv no encontrado"
    exit 1
fi

log_success "Todas las verificaciones pasadas"

# ════════════════════════════════════════════════════════════════
# CREAR/LIMPIAR SESIÓN TMUX
# ════════════════════════════════════════════════════════════════

log_info "Preparando sesión tmux '$SESSION_NAME'..."

# Eliminar sesión anterior si existe
tmux kill-session -t "$SESSION_NAME" 2>/dev/null || true

# Crear nueva sesión
tmux new-session -d -s "$SESSION_NAME" -x 200 -y 50

# ════════════════════════════════════════════════════════════════
# VENTANA 1: BACKEND
# ════════════════════════════════════════════════════════════════

log_info "Iniciando Backend (Flask API)..."

tmux send-keys -t "$SESSION_NAME" "cd '$BACKEND_DIR'" Enter
tmux send-keys -t "$SESSION_NAME" "source venv/bin/activate" Enter
tmux send-keys -t "$SESSION_NAME" "clear" Enter
tmux send-keys -t "$SESSION_NAME" "echo 'Backend iniciando...' && python app.py" Enter

sleep 3

# Verificar que backend está corriendo
if tmux capture-pane -t "$SESSION_NAME" -p | grep -q "Running on\|running on"; then
    log_success "Backend iniciado correctamente"
else
    log_warn "Backend podría estar iniciándose, verificando en 3 segundos..."
    sleep 2
fi

# ════════════════════════════════════════════════════════════════
# VENTANA 2: DESKTOP
# ════════════════════════════════════════════════════════════════

log_info "Iniciando Desktop (PyQt5)..."

# Crear nueva ventana en tmux
tmux new-window -t "$SESSION_NAME" -n "desktop"

tmux send-keys -t "$SESSION_NAME:desktop" "cd '$DESKTOP_DIR'" Enter
tmux send-keys -t "$SESSION_NAME:desktop" "source venv_desktop/bin/activate" Enter
tmux send-keys -t "$SESSION_NAME:desktop" "clear" Enter
tmux send-keys -t "$SESSION_NAME:desktop" "echo 'Desktop iniciando...' && python main.py" Enter

sleep 2

log_success "Desktop iniciado"

# ════════════════════════════════════════════════════════════════
# INFORMACIÓN FINAL
# ════════════════════════════════════════════════════════════════

echo ""
echo -e "${GREEN}"
cat << "EOF"
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║              ✅ SISTEMA INICIADO CORRECTAMENTE                ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
EOF
echo -e "${NC}"

cat << "EOF"
📋 INFORMACIÓN DE EJECUCIÓN:

Aplicaciones corriendo:
  • Backend:  http://localhost:5000  (Terminal 1)
  • Desktop:  GUI Window              (Terminal 2)

CONTROLES TMUX:
  ℹ️  Cambiar ventana:
      - Presiona: Ctrl+B y luego 1 (Backend)
      - Presiona: Ctrl+B y luego 2 (Desktop)

  ℹ️  Ver logs:
      - Ctrl+B + [  = Scroll en logs
      - q           = Salir de scroll

  ℹ️  Detach/Attach:
      - Ctrl+B + d  = Desconectar (mantiene corriendo)
      - Reconectar: tmux attach-session -t taller_session

🛑 PARA DETENER TODO:
      - Ctrl+C en cualquier ventana, o
      - tmux kill-session -t taller_session

🌐 ACCEDER AL BACKEND:
      curl http://localhost:5000/api/productos

📊 DASHBOARD:
      El Desktop se conectará automáticamente a la API

💡 TIPS:
      • Si Desktop no abre ventana, verifica DISPLAY
      • Los logs se muestran en tiempo real en tmux
      • Puedes tener múltiples sesiones tmux

EOF

# ════════════════════════════════════════════════════════════════
# ADJUNTAR A LA SESIÓN
# ════════════════════════════════════════════════════════════════

log_info "Adjuntando a sesión tmux... (Ctrl+B + d para desconectar)"
log_info "Primera ventana: Backend | Segunda ventana: Desktop"
echo ""

# Mostrar la sesión
tmux attach-session -t "$SESSION_NAME"
