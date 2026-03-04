#!/bin/bash

# ════════════════════════════════════════════════════════════════════
# Guía Interactiva para Iniciar el Sistema
# ════════════════════════════════════════════════════════════════════

BASE="/run/media/fsociety/9b4a302d-8899-43af-8817-3ab60389ba20/taller_gil"

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

clear

echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║        🚀 INICIAR SISTEMA TALLER GIL - GUÍA INTERACTIVA      ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"
echo ""

echo -e "${CYAN}Selecciona cómo deseas iniciar el sistema:${NC}"
echo ""
echo -e "${GREEN}1)${NC} Modo TMUX (Recomendado - más control)"
echo -e "${GREEN}2)${NC} Modo Manual (ejecutar comandos por separado)"
echo -e "${GREEN}3)${NC} Verificar Requisitos"
echo -e "${GREEN}4)${NC} Salir"
echo ""
read -p "Opción (1-4): " opcion

case $opcion in
    1)
        echo ""
        echo -e "${YELLOW}⏳ Iniciando con TMUX...${NC}"
        echo ""
        
        # Verificar tmux
        if ! command -v tmux &> /dev/null; then
            echo -e "${RED}❌ tmux no está instalado${NC}"
            echo -e "${YELLOW}Instala con: sudo apt install tmux${NC}"
            exit 1
        fi
        
        # Ejecutar script de tmux
        bash "$BASE/iniciar_con_tmux.sh"
        ;;
    
    2)
        echo ""
        echo -e "${YELLOW}📋 Abre DOS terminales y ejecuta en cada una:${NC}"
        echo ""
        echo -e "${CYAN}TERMINAL 1 (Backend):${NC}"
        echo -e "${BLUE}cd $BASE/backend${NC}"
        echo -e "${BLUE}source venv/bin/activate${NC}"
        echo -e "${BLUE}python app.py${NC}"
        echo ""
        echo -e "${CYAN}TERMINAL 2 (Desktop):${NC}"
        echo -e "${BLUE}cd $BASE/desktop${NC}"
        echo -e "${BLUE}source venv/bin/activate${NC}"
        echo -e "${BLUE}python main.py${NC}"
        echo ""
        echo -e "${GREEN}✅ Abre dos terminales y copia los comandos anteriores${NC}"
        ;;
    
    3)
        echo ""
        echo -e "${YELLOW}🔍 Verificando requisitos...${NC}"
        echo ""
        
        # Python
        if command -v python3 &> /dev/null; then
            echo -e "${GREEN}✅ Python:${NC} $(python3 --version)"
        else
            echo -e "${RED}❌ Python no instalado${NC}"
        fi
        
        # PostgreSQL
        if command -v psql &> /dev/null; then
            echo -e "${GREEN}✅ PostgreSQL:${NC} Instalado"
        else
            echo -e "${RED}❌ PostgreSQL no instalado${NC}"
        fi
        
        # Flask
        echo -n -e "${YELLOW}Verificando Flask en backend...${NC} "
        if [ -d "$BASE/backend/venv" ]; then
            if $BASE/backend/venv/bin/python -c "import flask" 2>/dev/null; then
                echo -e "${GREEN}✅${NC}"
            else
                echo -e "${RED}❌ (venv sin dependencias)${NC}"
            fi
        else
            echo -e "${YELLOW}⚠️ (venv no existe)${NC}"
        fi
        
        # PyQt5
        echo -n -e "${YELLOW}Verificando PyQt5 en desktop...${NC} "
        if [ -d "$BASE/desktop/venv" ]; then
            if $BASE/desktop/venv/bin/python -c "import PyQt5" 2>/dev/null; then
                echo -e "${GREEN}✅${NC}"
            else
                echo -e "${RED}❌ (venv sin dependencias)${NC}"
            fi
        else
            echo -e "${YELLOW}⚠️ (venv no existe)${NC}"
        fi
        
        # TMUX
        if command -v tmux &> /dev/null; then
            echo -e "${GREEN}✅ TMUX:${NC} Instalado"
        else
            echo -e "${YELLOW}⚠️ TMUX:${NC} No instalado (recomendado: sudo apt install tmux)"
        fi
        
        echo ""
        read -p "Presiona Enter para volver al menú..."
        bash "$0"
        ;;
    
    4)
        echo -e "${GREEN}👋 ¡Hasta luego!${NC}"
        exit 0
        ;;
    
    *)
        echo -e "${RED}❌ Opción no válida${NC}"
        sleep 1
        bash "$0"
        ;;
esac
