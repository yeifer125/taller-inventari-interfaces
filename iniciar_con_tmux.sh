#!/bin/bash

# ════════════════════════════════════════════════════════════════════
# Script para iniciar Backend + Desktop usando TMUX
# Mucho más robusto que las terminales gráficas
# ════════════════════════════════════════════════════════════════════

BASE="/run/media/fsociety/9b4a302d-8899-43af-8817-3ab60389ba20/taller_gil"
SESSION="taller_gil"

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     🚀 INICIANDO CON TMUX - BACKEND + DESKTOP                ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Verificar tmux
if ! command -v tmux &> /dev/null; then
    echo -e "${RED}❌ tmux no está instalado${NC}"
    echo -e "${YELLOW}Instala con: sudo apt install tmux${NC}"
    exit 1
fi

# Matar sesión anterior si existe
tmux kill-session -t $SESSION 2>/dev/null || true
sleep 1

# Crear sesión tmux con dos ventanas
echo -e "${YELLOW}⏳ Creando sesión de tmux...${NC}"

# Ventana 1: Backend
tmux new-session -d -s $SESSION -n backend \
    -c $BASE/backend

# Ventana 2: Desktop
tmux new-window -t $SESSION -n desktop \
    -c $BASE/desktop

# Ejecutar backend en la primera ventana
echo -e "${YELLOW}⏳ Iniciando Backend...${NC}"
tmux send-keys -t $SESSION:backend "source venv/bin/activate && python app.py" C-m

# Esperar a que el backend se inicie
sleep 3

# Ejecutar desktop en la segunda ventana
echo -e "${YELLOW}⏳ Iniciando Desktop...${NC}"
tmux send-keys -t $SESSION:desktop "source venv/bin/activate && python main.py" C-m

# Adjuntar a la sesión
echo ""
echo -e "${GREEN}✅ Sistema iniciado correctamente${NC}"
echo ""
echo -e "${BLUE}📌 Comandos útiles:${NC}"
echo -e "  • Ver logs backend:    ${YELLOW}tmux capture-pane -t $SESSION:backend -p${NC}"
echo -e "  • Ver logs desktop:    ${YELLOW}tmux capture-pane -t $SESSION:desktop -p${NC}"
echo -e "  • Detach (Ctrl+B luego D):${YELLOW}Ctrl+B D${NC}"
echo -e "  • Attach:              ${YELLOW}tmux attach-session -t $SESSION${NC}"
echo -e "  • Kill session:        ${YELLOW}tmux kill-session -t $SESSION${NC}"
echo ""
echo -e "${BLUE}🎯 Conectando a la sesión tmux...${NC}"
tmux attach-session -t $SESSION
