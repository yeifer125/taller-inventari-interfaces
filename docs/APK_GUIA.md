# 📱 Tutorial Compile a APK para Android

## ✅ Requisitos Previos

1. **Tener Flutter instalado**
   ```bash
   flutter --version
   ```

2. **Tener Java JDK instalado**
   ```bash
   sudo apt install openjdk-11-jdk -y
   java -version
   ```

3. **Tener Android SDK instalado**
   ```bash
   flutter doctor
   ```

## 🔧 Pasos para Compilar APK

### 1. Actualizar dependencias de Flutter

```bash
cd mobile
flutter clean
flutter pub get
```

### 2. Configurar información de la app

Editar `mobile/android/app/build.gradle`:

```gradle
defaultConfig {
    applicationId "com.tallerinventario.app"
    minSdkVersion 21
    targetSdkVersion 33
    versionCode 1
    versionName "1.0"
}
```

### 3. Generar el APK de RELEASE

```bash
flutter build apk --release
```

**Salida esperada:**
```
✓ Built build/app/outputs/apk/release/app-release.apk (45.1MB).
```

### 4. (Opcional) Generar Bundle de Google Play

```bash
flutter build appbundle --release
```

### 5. (Opcional) Firmar APK con certificado

Para distribuir en Google Play necesitas firmar el APK. Crear keystore:

```bash
# Generar keystore
keytool -genkey -v -keystore ~/taller.jks -keyalg RSA -keysize 2048 -validity 10000 -alias taller_key

# Preguntas:
# - Key store password: [tu contraseña]
# - First and last name: Tu Taller
# - Organizational unit: IT
# - Organization: Tu Empresa
# - Locality: Tu Ciudad
# - State/Province: MX
# - Country code: MX
```

Luego editar `mobile/android/gradle.properties`:

```properties
STORE_FILE=/ruta/a/taller.jks
STORE_PASSWORD=tu_password
KEY_ALIAS=taller_key
KEY_PASSWORD=tu_password
```

And `mobile/android/app/build.gradle`:

```gradle
signingConfigs {
    release {
        keyAlias keystoreProperties['KEY_ALIAS']
        keyPassword keystoreProperties['KEY_PASSWORD']
        storeFile keystoreProperties['STORE_FILE'] ? new File(keystoreProperties['STORE_FILE']) : null
        storePassword keystoreProperties['STORE_PASSWORD']
    }
}

buildTypes {
    release {
        signingConfig signingConfigs.release
    }
}
```

## 📦 Dónde se encuentra el APK

**Ruta del APK generado:**
```
mobile/build/app/outputs/apk/release/app-release.apk
```

## 📲 Instalar en dispositivo Android

### Opción 1: Desde conexión USB

```bash
# Conectar dispositivo
flutter devices

# Instalar la app
flutter install

# O manualmente con adb
adb install -r build/app/outputs/apk/release/app-release.apk
```

### Opción 2: Transferir APK de forma manual

1. Copiar el APK a una carpeta compartida
2. Transferir a dispositivo vía:
   - Email
   - Google Drive
   - Telegram
   - AirDrop

3. Abrir desde el gestor de archivos del móvil
4. Instalar (permitir instalación desde fuentes desconocidas si es necesario)

## 🚀 Publicar en Google Play Store

1. **Crear cuenta de Google Play Developer** (~$25 USD one-time)
2. **Generar APK/Bundle firmado** (pasos anteriores)
3. **Crear ficha de la aplicación** en Google Play Console
4. **Subir APK/Bundle** 
5. **Completar store listing** (descripciones, capturas, etc.)
6. **Revisar políticas** de privacidad e contenido
7. **Enviar para review** (2-24 horas)

## 🔍 Verificar APK Compilado

```bash
# Ver información del APK
aapt dump badging build/app/outputs/apk/release/app-release.apk

# Instalar y depurar
flutter run --release

# Ver logs
adb logcat
```

## 🐛 Solución de problemas

### Error: "jarsigner.exe not found"
```bash
# En Windows, agregar Java a PATH
setx PATH "%PATH%;C:\Program Files\Java\jdk-11\bin"
```

### Error: "Could not find Build tools"
```bash
# Instalar build tools
flutter doctor --android-licenses
# Aceptar todas las licencias
```

### La app se vuelve muy pesada
```bash
# Habilitar proguard
# En android/app/build.gradle
buildTypes {
    release {
        minifyEnabled true
        shrinkResources true
        proguardFiles getDefaultProguardFile('proguard-android-optimize.txt')
    }
}
```

## 📊 Tamaño esperado de APK

- **Debug APK**: ~50-100 MB
- **Release APK**: ~30-50 MB
- **App Bundle**: ~20 MB (Google Play lo separa por dispositivo)

¡Tu APK está listo para distribuir! 🎉
