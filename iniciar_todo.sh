#!/bin/bash

# ════════════════════════════════════════════════════════════════════
# Script para iniciar Backend + Desktop automáticamente
# Soporta múltiples tipos de terminales (xterm, konsole, gnome-terminal)
# ════════════════════════════════════════════════════════════════════

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Ruta base del proyecto
BASE="/run/media/fsociety/9b4a302d-8899-43af-8817-3ab60389ba20/taller_gil"

echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║           🚀 INICIANDO SISTEMA COMPLETO                       ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Verificar que el directorio existe
if [ ! -d "$BASE" ]; then
    echo -e "${RED}❌ Error: Directorio $BASE no existe${NC}"
    exit 1
fi

# Función para iniciar backend en terminal separada
start_backend() {
    echo -e "${YELLOW}⏳ Iniciando Backend...${NC}"
    
    # Intentar con diferentes terminales
    if command -v xterm &> /dev/null; then
        xterm -e "cd $BASE/backend && source venv/bin/activate && python app.py" &
        BACKEND_PID=$!
    elif command -v konsole &> /dev/null; then
        konsole --nofork -e bash -c "cd $BASE/backend && source venv/bin/activate && python app.py" &
        BACKEND_PID=$!
    elif command -v gnome-terminal &> /dev/null; then
        gnome-terminal -- bash -c "cd $BASE/backend && source venv/bin/activate && python app.py; exec bash" &
        BACKEND_PID=$!
    elif command -v tilix &> /dev/null; then
        tilix -c "cd $BASE/backend && source venv/bin/activate && python app.py" &
        BACKEND_PID=$!
    else
        # Fallback: iniciar en background sin terminal gráfica
        echo -e "${YELLOW}⚠️  No se encontró terminal gráfica, iniciando Backend en background${NC}"
        cd $BASE/backend
        source venv/bin/activate
        python app.py > /tmp/backend.log 2>&1 &
        BACKEND_PID=$!
    fi
    
    echo -e "${GREEN}✅ Backend iniciado (PID: $BACKEND_PID)${NC}"
}

# Función para iniciar desktop
start_desktop() {
    echo -e "${BLUE}⏳ Backend iniciando... esperando 5 segundos${NC}"
    sleep 5
    
    echo -e "${YELLOW}⏳ Iniciando Aplicación de Escritorio...${NC}"
    cd $BASE/desktop
    
    # Verificar que el venv existe
    if [ ! -d "venv" ]; then
        echo -e "${RED}❌ Error: venv no existe en desktop${NC}"
        echo -e "${YELLOW}Ejecuta primero: cd desktop && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt${NC}"
        exit 1
    fi
    
    # Verificar que requirements están instalados
    source venv/bin/activate
    if ! python -c "import PyQt5" &> /dev/null; then
        echo -e "${RED}❌ Error: Dependencias no instaladas${NC}"
        echo -e "${YELLOW}Ejecuta: pip install -r requirements.txt${NC}"
        exit 1
    fi
    
    python main.py
}

# Ejecutar
start_backend
start_desktop

# Limpiar al salir
trap "kill $BACKEND_PID 2>/dev/null" EXIT
