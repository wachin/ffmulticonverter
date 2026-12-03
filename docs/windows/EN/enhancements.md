# FF Multi Converter - Windows Enhancements Documentation

This document describes the Windows-specific improvements and how they are detected at runtime.

## 🎯 Overview

FF Multi Converter is a cross-platform application. When running on Windows, it provides enhanced tool detection, configuration, and UI features. On Linux and macOS, behavior remains unchanged.

## 🔍 Runtime OS Detection

The application detects the operating system at startup using `sys.platform`:

- **Windows**: `sys.platform.startswith('win')` → `is_windows()` returns `True`
- **Linux**: `sys.platform.startswith('linux')` → `is_linux()` returns `True`
- **macOS**: `sys.platform.startswith('darwin')` → `is_macos()` returns `True`

All Windows-specific code is gated behind `is_windows()` checks in `ffmulticonverter/windows.py`.

## 🛠️ Windows External Tools

### FFmpeg

- **Detection**: Uses `get_ffmpeg_path()` from `ffmulticonverter/windows.py`
- **Search order**: Environment variable `FFMPEG_DIR` → Default paths (`C:\FFmpeg\bin`, `C:\ffmpeg\bin`) → System PATH
- **On Windows**: The `ffmpeg.EXE` binary is expected in the `bin` subdirectory
- **Fallback**: If not found, the conversion features requiring FFmpeg will be disabled with a clear error message

### ImageMagick

- **Detection**: Uses `get_imagemagick_path()` from `ffmulticonverter/windows.py`
- **Important**: On Windows, the executable is `magick` (not `convert`, which conflicts with Windows' own `convert.exe`)
- **Search order**: Environment variable `MAGICK_HOME` → Default paths → System PATH (checks both `imagemagick` and `magick`)
- **Recommendation**: Install ImageMagick 7 with "Add application directory to your system path" checked

### LibreOffice

- **Detection**: Uses `get_libreoffice_path()` from `ffmulticonverter/windows.py`
- **Windows commands**: `soffice.com` or `soffice.exe` (not `unoconv`)
- **Search order**: Environment variable `LIBREOFFICE_PATH` → Default paths (`C:\Program Files\LibreOffice\program`) → System PATH
- **Headless mode**: Uses `soffice --headless --convert-to` for document conversion
- **On non-Windows**: Falls back to `unoconv` if available

## 📋 Validation UI

When the application starts, it calls `validate_windows_tools()` which checks all three tools and displays a status message in the UI:

```
FFmpeg: ✅
ImageMagick: ✅
LibreOffice: ✅
```

If any tool is missing, the user sees a message with download links and PATH setup instructions.

## 🌓 Dark Mode Support

On Windows 10+, the application can apply dark mode hints:

- `apply_dark_theme_hints(widget)` sets the Fusion style and enables high-DPI pixmaps
- `is_dark_mode_enabled()` checks if Windows dark mode is active
- These are called from the main window initialization when `is_windows()` returns `True`

## 📁 Windows Presets Location

On Windows, presets.xml can be stored in:

1. `%APPDATA%\ffmulticonverter\presets.xml`
2. `%PROGRAMDATA%\ffmulticonverter\presets.xml`
3. Same directory as the executable

The application searches these locations automatically. You can customize the path using `set_windows_presets_path()`.

## 💡 Drag-and-Drop from Windows Explorer

The `FilesList` widget supports drag-and-drop from Windows Explorer. When files are dropped onto the application, they are added to the conversion queue. This works natively on Windows without additional configuration.

## 🛡️ Command Adaptation

On Windows, command strings are adapted for platform-specific behavior:

- `convert` → `magick` (to avoid conflict with Windows `convert.exe`)
- LibreOffice commands include headless mode flags (`--headless --convert-to`)
- All adaptations are handled by `windows_command_adapter()` and are active only when `is_windows()` is `True`

## 🛠️ Troubleshooting

### Common Issues

1. **Tool not found**: Run the application and check the "Dependencies" section in the status bar. It will indicate which tools are missing and provide links.

2. **PATH not recognized**: Close and reopen all terminal windows after modifying PATH. Windows does not reload environment variables for already-open sessions.

3. **Dark mode not applying**: Ensure you're running on Windows 10+ with the latest updates. The Fusion style is applied automatically.

4. **Presets not loading**: Check that `presets.xml` exists in one of the Windows config locations (%APPDATA% or %PROGRAMDATA%).

### Manual Tool Installation

If a tool is not detected:

1. Install the tool following the official documentation
2. Add the tool's `bin` directory to your Windows PATH
3. Restart the application
4. Or set the environment variable (`FFMPEG_DIR`, `MAGICK_HOME`, `LIBREOFFICE_PATH`)

## 📄 Related Documentation

- `docs/windows/EN/ffmpeg.md` - Detailed FFmpeg installation guide for Windows
- `docs/windows/EN/imagemagick.md` - Detailed ImageMagick installation guide for Windows
- `docs/windows/EN/libreoffice-path.md` - LibreOffice PATH setup for Windows
- `README.md` - General application documentation and run commands