#!/bin/bash

# ============================================================================
# INICIO RÁPIDO - COMPILAR Y USAR EL APK CORREGIDO
# ============================================================================

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║  📱 TALLER GIL - APK CORREGIDO - GUÍA RÁPIDA                  ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# ============================================================================
# MENÚ PRINCIPAL
# ============================================================================

echo -e "${BLUE}¿Qué deseas hacer?${NC}"
echo ""
echo "1️⃣  Compilar el APK (primera vez)"
echo "2️⃣  Configurar el servidor"
echo "3️⃣  Ver instrucciones completas"
echo "0️⃣  Salir"
echo ""

read -p "Selecciona una opción [0-3]: " option

case $option in
    
    1)
        echo ""
        echo -e "${BLUE}Compilando APK...${NC}"
        echo ""
        ./build_apk.sh
        ;;
    
    2)
        echo ""
        echo -e "${BLUE}📋 CONFIGURACIÓN DEL SERVIDOR${NC}"
        echo ""
        echo "1. Vuelve a tu terminal del backend y nota la IP:"
        echo -e "   ${YELLOW}Tu IP (Windows): ipconfig${NC}"
        echo -e "   ${YELLOW}Tu IP (Mac/Linux): ifconfig${NC}"
        echo ""
        echo "2. En la app:"
        echo "   a) Toca el botón ⚙️ en la esquina superior derecha"
        echo "   b) Ingresa tu URL:"
        echo ""
        echo -e "   ${GREEN}Para Emulador:${NC}"
        echo "   http://10.0.2.2:5000"
        echo ""
        echo -e "   ${GREEN}Para Dispositivo Físico:${NC}"
        echo "   http://192.168.1.100:5000"
        echo "   (Reemplaza 192.168.1.100 con tu IP real)"
        echo ""
        echo "   c) Toca 'Probar' para verificar"
        echo ""
        ;;
    
    3)
        echo ""
        echo -e "${BLUE}📖 DOCUMENTACIÓN DISPONIBLE${NC}"
        echo ""
        echo "📄 SOLUCION_APK.md"
        echo "   → Problemas identificados y soluciones"
        echo "   → Cambios de código realizados"
        echo "   → Guía paso a paso"
        echo ""
        echo "📄 CAMBIOS_APK.md"
        echo "   → Resumen visual de cambios"
        echo "   → Archivos modificados/creados"
        echo "   → Beneficios de la solución"
        echo ""
        echo "📄 TROUBLESHOOTING_APK.md"
        echo "   → Diagnóstico de problemas"
        echo "   → Comandos de verificación"
        echo "   → Soluciones a errores comunes"
        echo ""
        echo "🔨 build_apk.sh"
        echo "   → Script automatizado de compilación"
        echo ""
        echo -e "${YELLOW}Abre uno de estos archivos con un editor de texto${NC}"
        echo ""
        ;;
    
    0)
        echo ""
        echo -e "${GREEN}¡Hasta luego!${NC}"
        exit 0
        ;;
    
    *)
        echo ""
        echo -e "${RED}Opción inválida${NC}"
        exit 1
        ;;
esac

echo ""
echo -e "${GREEN}✅ Completado${NC}"
echo ""
