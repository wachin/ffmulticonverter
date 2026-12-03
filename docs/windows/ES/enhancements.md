# FF Multi Converter - Documentación de Mejoras para Windows

Este documento describe las mejoras específicas para Windows y cómo se detectan en tiempo de ejecución.

## 🎯 Resumen

FF Multi Converter es una aplicación multiplataforma. Cuando se ejecuta en Windows, proporciona detección mejorada de herramientas, configuración y características de interfaz. En Linux y macOS, el comportamiento permanece sin cambios.

## 🔍 Detección de Sistema Operativo en Tiempo de Ejecución

La aplicación detecta el sistema operativo al inicio usando `sys.platform`:

- **Windows**: `sys.platform.startswith('win')` → `is_windows()` devuelve `True`
- **Linux**: `sys.platform.startswith('linux')` → `is_linux()` devuelve `True`
- **macOS**: `sys.platform.startswith('darwin')` → `is_macos()` devuelve `True`

Todo el código específico de Windows está protegido detrás de comprobaciones `is_windows()` en `ffmulticonverter/windows.py`.

## 🛠️ Herramientas Externas en Windows

### FFmpeg

- **Detección**: Usa `get_ffmpeg_path()` desde `ffmulticonverter/windows.py`
- **Orden de búsqueda**: Variable de entorno `FFMPEG_DIR` → Rutas por defecto (`C:\FFmpeg\bin`, `C:\ffmpeg\bin`) → PATH del sistema
- **En Windows**: Se espera el binario `ffmpeg.EXE` en el subdirectorio `bin`
- **Respaldo**: Si no se encuentra, las características de conversión que requieren FFmpeg se desactivarán con un mensaje de error claro

### ImageMagick

- **Detección**: Usa `get_imagemagick_path()` desde `ffmulticonverter/windows.py`
- **Importante**: En Windows, el ejecutable es `magick` (no `convert`, que entra en conflicto con `convert.exe` de Windows)
- **Orden de búsqueda**: Variable de entorno `MAGICK_HOME` → Rutas por defecto → PATH del sistema (comprueba tanto `imagemagick` como `magick`)
- **Recomendación**: Instalar ImageMagick 7 con "Add application directory to your system path" marcado

### LibreOffice

- **Detección**: Usa `get_libreoffice_path()` desde `ffmulticonverter/windows.py`
- **Comandos en Windows**: `soffice.com` o `soffice.exe` (no `unoconv`)
- **Orden de búsqueda**: Variable de entorno `LIBREOFFICE_PATH` → Rutas por defecto (`C:\Program Files\LibreOffice\program`) → PATH del sistema
- **Modo headless**: Usa `soffice --headless --convert-to` para conversión de documentos
- **En no-Windows**: Recurre a `unoconv` si está disponible

## 📋 Validación de Interfaz

Cuando la aplicación inicia, llama a `validate_windows_tools()` que verifica las tres herramientas y muestra un mensaje de estado en la interfaz:

```
FFmpeg: ✅
ImageMagick: ✅
LibreOffice: ✅
```

Si falta alguna herramienta, el usuario ve un mensaje con enlaces de descarga e instrucciones de configuración de PATH.

## 🌓 Soporte de Modo Oscuro

En Windows 10+, la aplicación puede aplicar sugerencias de modo oscuro:

- `apply_dark_theme_hints(widget)` establece el estilo Fusion y habilita pixmaps de alta densidad de píxeles
- `is_dark_mode_enabled()` verifica si el modo oscuro de Windows está activo
- Estas se llaman desde la inicialización de la ventana principal cuando `is_windows()` devuelve `True`

## 📁 Ubicación de Presets en Windows

En Windows, presets.xml puede almacenarse en:

1. `%APPDATA%\ffmulticonverter\presets.xml`
2. `%PROGRAMDATA%\ffmulticonverter\presets.xml`
3. El mismo directorio que el ejecutable

La aplicación busca estas ubicaciones automáticamente. Puede personalizar la ruta usando `set_windows_presets_path()`.

## 💡 Arrastrar y Soltar desde el Explorador de Windows

El widget `FilesList` soporta arrastrar y soltar desde el Explorador de Windows. Cuando se sueltan archivos en la aplicación, se añaden a la cola de conversión. Esto funciona nativamente en Windows sin configuración adicional.

## 🛡️ Adaptación de Comandos

En Windows, las cadenas de comando se adaptan para comportamiento específico de la plataforma:

- `convert` → `magick` (para evitar conflicto con `convert.exe` de Windows)
- Los comandos de LibreOffice incluyen flags de modo headless (`--headless --convert-to`)
- Todas las adaptaciones son manejadas por `windows_command_adapter()` y solo están activas cuando `is_windows()` es `True`

## 🛠️ Solución de Problemas

### Problemas Comunes

1. **Herramienta no encontrada**: Ejecute la aplicación y revise la sección "Dependencies" en la barra de estado. Indicará qué herramientas faltan y proporcionará enlaces.

2. **PATH no reconocido**: Cierre y reabra todas las ventanas de terminal después de modificar el PATH. Windows no recarga las variables de entorno para sesiones ya abiertas.

3. **Modo oscuro no se aplica**: Asegúrese de estar ejecutando en Windows 10+ con las últimas actualizaciones. El estilo Fusion se aplica automáticamente.

4. **Presets no se cargan**: Verifique que `presets.xml` existe en una de las ubicaciones de configuración de Windows (%APPDATA% o %PROGRAMDATA%).

### Instalación Manual de Herramientas

Si una herramienta no se detecta:

1. Instale la herramienta siguiendo la documentación oficial
2. Añada el directorio `bin` de la herramienta a su PATH de Windows
3. Reinicie la aplicación
4. O establezca la variable de entorno (`FFMPEG_DIR`, `MAGICK_HOME`, `LIBREOFFICE_PATH`)

## 📄 Documentación Relacionada

- `docs/windows/ES/ffmpeg.md` - Guía detallada de instalación de FFmpeg para Windows
- `docs/windows/ES/imagemagick.md` - Guía detallada de instalación de ImageMagick para Windows
- `docs/windows/ES/libreoffice-path.md` - Configuración de PATH de LibreOffice para Windows
- `README.md` - Documentación general de la aplicación y comandos de ejecución