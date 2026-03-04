#!/bin/bash

# ============================================================================
# SCRIPT DE COMPILACIÓN Y PRUEBA - TALLER GIL APK
# ============================================================================

set -e

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║      🚀 COMPILAR Y PROBAR APK - TALLER GIL                    ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Colores para output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# ============================================================================
# PASO 1: Verificar requisitos
# ============================================================================

echo -e "${BLUE}1️⃣  Verificando requisitos...${NC}"
echo ""

if ! command -v flutter &> /dev/null; then
    echo -e "${RED}❌ Flutter no está instalado${NC}"
    exit 1
fi

if ! command -v java &> /dev/null; then
    echo -e "${RED}❌ Java no está instalado${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Flutter disponible: $(flutter --version | head -n 1)${NC}"
echo -e "${GREEN}✅ Java disponible: $(java -version 2>&1 | head -n 1)${NC}"
echo ""

# ============================================================================
# PASO 2: Preparar el proyecto
# ============================================================================

echo -e "${BLUE}2️⃣  Preparando el proyecto Flutter...${NC}"
echo ""

cd mobile

echo "Limpiando build previos..."
flutter clean

echo "Obteniendo dependencias..."
flutter pub get

echo ""
echo -e "${GREEN}✅ Proyecto preparado${NC}"
echo ""

# ============================================================================
# PASO 3: Compilar APK
# ============================================================================

echo -e "${BLUE}3️⃣  Compilando APK en modo RELEASE...${NC}"
echo ""

echo "Esto puede tomar varios minutos (2-5 min)..."
flutter build apk --release

echo ""
echo -e "${GREEN}✅ APK compilado exitosamente${NC}"
echo ""

# ============================================================================
# PASO 4: Información de resultado
# ============================================================================

APK_PATH="build/app/outputs/apk/release/app-release.apk"

if [ -f "$APK_PATH" ]; then
    APK_SIZE=$(du -h "$APK_PATH" | cut -f1)
    echo -e "${BLUE}📱 APK GENERADO${NC}"
    echo "───────────────────────────────────────────────────"
    echo "Ruta: $APK_PATH"
    echo "Tamaño: $APK_SIZE"
    echo ""
    echo "Para instalar en dispositivo:"
    echo -e "${YELLOW}adb install -r $APK_PATH${NC}"
    echo ""
else
    echo -e "${RED}❌ No se encontró el APK compilado${NC}"
    exit 1
fi

echo ""
echo -e "${BLUE}📋 CONFIGURACIÓN REQUERIDA ANTES DE USAR${NC}"
echo "───────────────────────────────────────────────────"
echo "1. Asegúrate que el backend está corriendo:"
echo -e "   ${YELLOW}cd backend && python app.py${NC}"
echo ""
echo "2. Abre la app en tu dispositivo/emulador"
echo ""
echo "3. Toca el ícono ⚙️ (Configuración)"
echo ""
echo "4. Ingresa la URL del servidor:"
echo "   • Emulador: http://10.0.2.2:5000"
echo "   • Dispositivo: http://[TU_IP]:5000"
echo ""
echo "5. Toca 'Probar' para verificar conexión"
echo ""

echo -e "${GREEN}✅ Script completado${NC}"
echo ""
echo "¿Preguntas? Lee SOLUCION_APK.md para más detalles."
