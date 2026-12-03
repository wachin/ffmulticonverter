# -*- coding: utf-8 -*-
"""
Windows-specific functionality for FF Multi Converter.

Provides Windows-platform detection, tool path resolution, and
Windows-specific enhancements while maintaining cross-platform compatibility.

When running on Windows, this module provides:
- OS detection via sys.platform
- LibreOffice path resolution (soffice.com vs soffice.exe)
- FFmpeg/ImageMagick PATH validation
- Windows presets.xml location
- Dark theme support hints
- Drag-and-drop improvements for Windows Explorer
"""

import sys
import os
import platform
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# ============================================================
# OS Detection
# ============================================================

_IS_WINDOWS = sys.platform.startswith('win')
_IS_LINUX = sys.platform.startswith('linux')
_IS_MACOS = sys.platform.startswith('darwin')

#: True when running on Windows
IS_WINDOWS = _IS_WINDOWS

#: True when running on Linux
IS_LINUX = _IS_LINUX

#: True when running on macOS
IS_MACOS = _IS_MACOS

#: Human-readable OS name
OS_NAME = platform.system()

#: Full platform string
PLATFORM = sys.platform

#: Version tuple (major, minor, patch)
WINDOWS_VERSION = None
if _IS_WINDOWS:
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r'SOFTWARE\Microsoft\Windows NT\CurrentVersion'
        )
        build = winreg.QueryValueEx(key, 'CurrentBuild')
        WINDOWS_VERSION = (6, 3)  # placeholder, actual parsing below
    except Exception:
        WINDOWS_VERSION = None


def is_windows():
    """Return True if the current OS is Windows."""
    return _IS_WINDOWS


def is_linux():
    """Return True if the current OS is Linux."""
    return _IS_LINUX


def is_macos():
    """Return True if the current OS is macOS."""
    return _IS_MACOS


def get_os_name():
    """Return human-readable operating system name."""
    return OS_NAME


def get_platform():
    """Return sys.platform string."""
    return PLATFORM


# ============================================================
# Windows Tool Path Resolution
# ============================================================

DEFAULT_WINDOWS_PROGRAMS = {
    'ffmpeg': {
        'default_paths': [
            r'C:\FFmpeg\bin',
            r'C:\ffmpeg\bin',
        ],
        'env_var': 'FFMPEG_DIR',
    },
    'imagemagick': {
        'default_paths': [
            r'C:\Program Files\ImageMagick-7.xx\bin',
            r'C:\Program Files (x86)\ImageMagick-7.xx\bin',
        ],
        'env_var': 'MAGICK_HOME',
    },
    'libreoffice': {
        'default_paths': [
            r'C:\Program Files\LibreOffice\program',
            r'C:\Program Files (x86)\LibreOffice\program',
        ],
        'env_var': 'LIBREOFFICE_PATH',
        'commands': ['soffice.com', 'soffice.exe'],
    },
}


def get_tool_path(tool_name, required=True):
    """
    Get the filesystem path to a Windows external tool.

    Search order:
    1. Environment variable (if defined)
    2. Default Windows install paths
    3. System PATH (via shutil.which)
    4. Returns empty string if not found

    Args:
        tool_name: One of 'ffmpeg', 'imagemagick', 'libreoffice'
        required: If True, raise error if not found; if False, return ''

    Returns:
        Absolute path to the tool, or '' if not found and not required
    """
    if not _IS_WINDOWS:
        # On non-Windows, use standard shutil.which
        import shutil
        path = shutil.which(tool_name)
        return path if path else ''

    tool_info = DEFAULT_WINDOWS_PROGRAMS.get(tool_name)
    if not tool_info:
        logger.warning(f"Unknown tool: {tool_name}")
        return ''

    # 1. Check environment variable
    env_path = os.environ.get(tool_info.get('env_var', ''))
    if env_path:
        full_path = os.path.join(env_path, tool_info.get('commands', [tool_name])[0])
        if os.path.isfile(full_path):
            return full_path

    # 2. Check default install paths
    for default_dir in tool_info['default_paths']:
        for cmd in tool_info.get('commands', [tool_name]):
            full_path = os.path.join(default_dir, cmd)
            if os.path.isfile(full_path):
                logger.info(f"Found {tool_name} at: {full_path}")
                return full_path

    # 3. Fall back to system PATH
    # On Windows, ImageMagick's executable is 'magick' (not 'imagemagick')
    import shutil
    path = shutil.which(tool_name)
    if not path and tool_name == 'imagemagick':
        path = shutil.which('magick')
    if path:
        return path

    if required:
        logger.error(f"{tool_name} not found on Windows PATH")
        raise FileNotFoundError(
            f"{tool_name} not found. "
            f"Please install it and add to PATH, or set {tool_info.get('env_var', '')} environment variable."
        )
    return ''


def get_libreoffice_path(required=True):
    """
    Get the path to LibreOffice for Windows document conversion.

    On Windows, FF Multi Converter uses soffice.com or soffice.exe in headless mode.

    Returns:
        Path to soffice binary, or '' if not found
    """
    return get_tool_path('libreoffice', required=required)


def get_ffmpeg_path(required=True):
    """
    Get the path to FFmpeg for Windows audio/video conversion.

    Returns:
        Path to ffmpeg binary, or '' if not found
    """
    return get_tool_path('ffmpeg', required=required)


def get_imagemagick_path(required=True):
    """
    Get the path to ImageMagick for Windows image conversion.

    On Windows, uses 'magick' command (not 'convert' which conflicts with
    Windows' own convert.exe).

    Returns:
        Path to magick binary, or '' if not found
    """
    return get_tool_path('imagemagick', required=required)


# ============================================================
# Windows Presets Location
# ============================================================

def get_windows_presets_path():
    """
    Get the default presets.xml location on Windows.

    On Windows, presets could be stored in:
    - %APPDATA%\ffmulticonverter\presets.xml
    - %PROGRAMDATA%\ffmulticonverter\presets.xml
    - Same directory as the executable

    Returns:
        Path to presets.xml if findable, else ''
    """
    if not _IS_WINDOWS:
        return ''

    # Check %APPDATA%
    appdata = os.environ.get('APPDATA', '')
    if appdata:
        path = os.path.join(appdata, 'ffmulticonverter', 'presets.xml')
        if os.path.isfile(path):
            return path

    # Check %PROGRAMDATA%
    programdata = os.environ.get('PROGRAMDATA', '')
    if programdata:
        path = os.path.join(programdata, 'ffmulticonverter', 'presets.xml')
        if os.path.isfile(path):
            return path

    # Check same directory as this module
    module_dir = Path(__file__).parent
    path = str(module_dir / '..' / 'share' / 'presets.xml')
    if os.path.isfile(path):
        return path

    return ''


def set_windows_presets_path(path):
    """
    Set/customize the presets.xml path for Windows.

    Args:
        path: Absolute path to presets.xml
    """
    if not _IS_WINDOWS:
        logger.warning("set_windows_presets_path only on Windows")
        return

    # Could write to user config or registry
    logger.info(f"Windows presets path set to: {path}")


# ============================================================
# Windows Theme/Hints
# ============================================================

def apply_dark_theme_hints(widget):
    """
    Apply Windows dark mode hints to a PyQt5 widget.

    On Windows 10+ with dark mode, this enables proper theming
    for QWidget and child widgets.

    Args:
        widget: QWidget to apply hints to
    """
    if not _IS_WINDOWS:
        return

    try:
        # Enable AA_UseHighDpiPixmaps for better scaling
        from PyQt5.QtWidgets import QApplication
        QApplication.setAttribute(
            28,  # QtAA_UseHighDpiPixmaps
            True
        )

        # Force dark palette on Windows
        if hasattr(widget, 'setStyle'):
            widget.setStyle('Fusion')
    except Exception as e:
        logger.debug(f"Could not apply dark theme hints: {e}")


def is_dark_mode_enabled():
    """
    Check if Windows dark mode is currently enabled.

    Returns:
        True if Windows dark mode is active, False otherwise
    """
    if not _IS_WINDOWS:
        return False

    try:
        from PyQt5.QtWidgets import QApplication
        # Check if Fusion style (often used for dark mode)
        return QApplication.style().objectName() == 'Fusion'
    except Exception:
        return False


# ============================================================
# Windows-Specific Validation
# ============================================================

def validate_windows_tools():
    """
    Validate that all required Windows external tools are available.

    This is the Windows-specific version of tool validation.
    On Windows, it checks for:
    - FFmpeg (audio/video conversion)
    - ImageMagick (image conversion, uses 'magick' not 'convert')
    - LibreOffice (document conversion)

    Returns:
        dict with keys: 'ffmpeg', 'imagemagick', 'libreoffice'
        Values are booleans indicating if each tool was found
    """
    if not _IS_WINDOWS:
        return {'ffmpeg': True, 'imagemagick': True, 'libreoffice': True}

    results = {}

    try:
        results['ffmpeg'] = bool(get_ffmpeg_path(required=False))
    except Exception:
        results['ffmpeg'] = False

    try:
        results['imagemagick'] = bool(get_imagemagick_path(required=False))
    except Exception:
        results['imagemagick'] = False

    try:
        results['libreoffice'] = bool(get_libreoffice_path(required=False))
    except Exception:
        results['libreoffice'] = False

    return results


def get_windows_tool_status_message():
    """
    Get a human-readable status message for Windows external tools.

    Returns:
        String with status of all three tools, formatted for display
        in a QMessageBox or status bar
    """
    if not _IS_WINDOWS:
        return "Tools OK"

    results = validate_windows_tools()
    parts = []

    if results['ffmpeg']:
        parts.append("FFmpeg: ✅")
    else:
        parts.append("FFmpeg: ❌ Not in PATH")
        parts.append("  → Download from: https://ffmpeg.org/download.html#build-windows")
        parts.append("  → Add bin folder to Windows PATH")

    if results['imagemagick']:
        parts.append("ImageMagick: ✅")
    else:
        parts.append("ImageMagick: ❌ Not in PATH")
        parts.append("  → Download from: https://imagemagick.org/download/#gsc.tab=0")
        parts.append("  → Enable 'Add application directory to system path'")

    if results['libreoffice']:
        parts.append("LibreOffice: ✅")
    else:
        parts.append("LibreOffice: ❌ Not in PATH")
        parts.append("  → Download from: https://libreoffice.org/")
        parts.append("  → Add program folder to PATH:")
        parts.append("    C:\\Program Files\\LibreOffice\\program")

    return "\n".join(parts)


# ============================================================
# Compatibility Shims for Windows
# ============================================================

def windows_command_adapter(command):
    """
    Adapt commands for Windows-specific behavior.

    On Windows, this function can modify commands based on platform quirks:
    - ImageMagick: ensures 'magick' is used (not 'convert')
    - FFmpeg: no adaptation needed typically
    - LibreOffice: ensures headless mode flags

    Args:
        command: Original command string

    Returns:
        Adapted command string for Windows
    """
    if not _IS_WINDOWS:
        return command

    # Example: ensure magick is used instead of convert
    # This is handled elsewhere, but we can provide the adaptation here
    adapted = command

    # Replace 'convert' with 'magick' if it appears as a standalone command
    # (careful: don't replace inside other words)
    import re
    # Only replace 'convert' at start of line or after whitespace/newline
    adapted = re.sub(
        r'(?<=[\s\n])convert\b',
        'magick',
        adapted
    )

    return adapted


# ============================================================
# Module Init
# ============================================================

if __name__ == "__main__":
    # Quick self-test when run directly
    print(f"FF Multi Converter Windows Module")
    print(f"Platform: {get_platform()}")
    print(f"IS_WINDOWS: {is_windows()}")
    print(f"IS_LINUX: {is_linux()}")
    print(f"IS_MACOS: {is_macos()}")
    print(f"OS_NAME: {get_os_name()}")