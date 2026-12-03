# FF Multi Converter - Windows Enhancements Implementation Guide

This document provides a step-by-step implementation plan for all Windows-specific enhancements, with code references and testing instructions.

---

## Phase 1: Core Windows Module (✅ COMPLETED)

### 1.1 `ffmulticonverter/windows.py` - Created

**Location**: `ffmulticonverter/windows.py`

**Features implemented**:
- OS detection: `is_windows()`, `is_linux()`, `is_macos()`, `get_os_name()`, `get_platform()`
- Tool path resolution: `get_ffmpeg_path()`, `get_imagemagick_path()`, `get_libreoffice_path()`
- Windows presets location: `get_windows_presets_path()`, `set_windows_presets_path()`
- Tool validation: `validate_windows_tools()`, `get_windows_tool_status_message()`
- Dark theme hints: `apply_dark_theme_hints()`, `is_dark_mode_enabled()`
- Command adapter: `windows_command_adapter()` (convert → magick)

**Key design decision**: All functions check `_IS_WINDOWS` at start and return sensible defaults on non-Windows platforms, ensuring cross-platform compatibility.

---

## Phase 2: Integration with Main Application (IN PROGRESS)

### 2.1 Update `check_for_dependencies()` in `ffmulticonverter/ffmulticonverter.py`

**Current code** (lines ~245-280):
```python
def check_for_dependencies(self):
    if not utils.is_installed(self.ffmpeg_path):
        self.ffmpeg_path = utils.is_installed('ffmpeg')
        QSettings().setValue('ffmpeg_path', self.ffmpeg_path)

    self.unoconv = utils.is_installed('unoconv')
    self.soffice = utils.is_installed('soffice.com') or utils.is_installed('soffice')

    if sys.platform.startswith('win'):
        self.doc_converter = 'soffice'
        self.imagemagick = utils.is_installed('magick')
    else:
        self.doc_converter = 'unoconv' if self.unoconv else 'soffice'
        self.imagemagick = utils.is_installed('convert') or utils.is_installed('magick')
    # ... validation logic
```

**Proposed enhancement**: Use the Windows module for cleaner detection:

```python
def check_for_dependencies(self):
    from ffmulticonverter.windows import (
        is_windows, get_ffmpeg_path, get_imagemagick_path,
        get_libreoffice_path, validate_windows_tools,
        get_windows_tool_status_message
    )

    # FFmpeg detection (cross-platform via Windows module)
    if not utils.is_installed(self.ffmpeg_path):
        self.ffmpeg_path = get_ffmpeg_path(required=False) or utils.is_installed('ffmpeg')
        QSettings().setValue('ffmpeg_path', self.ffmpeg_path)

    # LibreOffice / unoconv detection
    self.unoconv = utils.is_installed('unoconv')
    self.soffice = get_libreoffice_path(required=False) or utils.is_installed('soffice.com') or utils.is_installed('soffice')

    # Document converter selection
    if is_windows():
        self.doc_converter = 'soffice'
        self.imagemagick = bool(get_imagemagick_path(required=False))
    else:
        self.doc_converter = 'unoconv' if self.unoconv else 'soffice'
        self.imagemagick = utils.is_installed('convert') or utils.is_installed('magick')

    # Validation with detailed Windows messaging
    missing = []
    if not self.ffmpeg_path:
        missing.append('ffmpeg')

    if self.doc_converter == 'unoconv':
        if not self.unoconv:
            missing.append('unoconv')
    elif not self.soffice:
        missing.append('LibreOffice (soffice)')

    if not self.imagemagick:
        missing.append('ImageMagick')

    if missing:
        if is_windows():
            # Show detailed Windows-specific message
            from PyQt5.QtWidgets import QMessageBox
            msg = get_windows_tool_status_message()
            self.dependenciesQL.setText(self.tr('Missing dependencies: ') + ', '.join(missing))
            # Could show QMessageBox with details on first run
        else:
            self.dependenciesQL.setText(self.tr('Missing dependencies: ') + ', '.join(missing))
    else:
        self.dependenciesQL.setText(self.tr('All dependencies are installed.'))
```

### 2.2 Add Windows Tool Status Menu Action

Add a "Check Windows Tools" action to the Help menu:

```python
# In __init__ after other help actions:
checkToolsAction = utils.create_action(
    self, self.tr('Check Windows Tools'), None, None,
    self.tr('Validate external tools on Windows'),
    self.show_windows_tool_status
)
utils.add_actions(helpMenu, [..., None, checkToolsAction, None, aboutAction])

def show_windows_tool_status(self):
    """Show detailed Windows tool validation dialog."""
    from ffmulticonverter.windows import is_windows, get_windows_tool_status_message
    from PyQt5.QtWidgets import QMessageBox

    if not is_windows():
        QMessageBox.information(self, self.tr('Platform'),
            self.tr('This feature is only available on Windows.'))
        return

    msg = get_windows_tool_status_message()
    QMessageBox.information(self, self.tr('Windows Tool Status'), msg)
```

---

## Phase 3: Dark Mode Support (TODO)

### 3.1 Apply Dark Theme in MainWindow

```python
# In MainWindow.__init__ after super().__init__(parent):
from ffmulticonverter.windows import is_windows, apply_dark_theme_hints, is_dark_mode_enabled

if is_windows() and is_dark_mode_enabled():
    apply_dark_theme_hints(self)
    # Also apply to child widgets that may need it
```

### 3.2 Add Dark Mode Toggle to Preferences

In `preferences_dlg.py`, add a checkbox to force dark mode on Windows.

---

## Phase 4: Windows Presets Location (TODO)

### 4.1 Update `find_presets_file()` in `utils.py`

Add Windows-specific lookup paths:

```python
def find_presets_file(fname, lookup_dirs, lookup_virtenv):
    # ... existing Linux logic ...

    # Windows additions
    if sys.platform.startswith('win'):
        from ffmulticonverter.windows import get_windows_presets_path
        windows_path = get_windows_presets_path()
        if windows_path:
            return windows_path
```

---

## Phase 5: Command Adapter Integration (TODO)

### 5.1 Apply Command Adaptation in Conversion Commands

Where commands are constructed (e.g., in `audiovideotab.py`, `imagetab.py`):

```python
from ffmulticonverter.windows import windows_command_adapter, is_windows

# Before executing command:
command = windows_command_adapter(command) if is_windows() else command
```

---

## Phase 6: Testing Checklist

### 6.1 Windows Tests (Current Platform)
- [ ] Launch application: `python -m ffmulticonverter.ffmulticonverter`
- [ ] Verify status bar shows "All dependencies are installed" (or correct missing list)
- [ ] Verify `get_windows_tool_status_message()` shows all ✅ for FFmpeg, ImageMagick, LibreOffice
- [ ] Test drag-and-drop from Windows Explorer
- [ ] Test document conversion (odt → pdf)
- [ ] Test image conversion
- [ ] Test audio/video conversion
- [ ] Verify dark mode applies if Windows dark mode enabled

### 6.2 Cross-Platform Tests (Verify No Regression)
- [ ] Run on Linux/macOS (if available) or simulate with `sys.platform` patch
- [ ] Verify Linux still uses `unoconv` for documents
- [ ] Verify Linux still uses `convert` for ImageMagick
- [ ] Verify presets lookup works on Linux

---

## Phase 7: Documentation Updates

### 7.1 Update README.md
- Add reference to `docs/windows/EN/enhancements.md`
- Document Windows-specific environment variables (`FFMPEG_DIR`, `MAGICK_HOME`, `LIBREOFFICE_PATH`)

### 7.2 Create Spanish Version
- `docs/windows/ES/enhancements.md` (✅ Created)

---

## Code Files Modified/Created

| File | Status | Description |
|------|--------|-------------|
| `ffmulticonverter/windows.py` | ✅ Created | Core Windows module |
| `docs/windows/EN/enhancements.md` | ✅ Created | English documentation |
| `docs/windows/ES/enhancements.md` | ✅ Created | Spanish documentation |
| `WINDOWS_ENHANCEMENTS_IMPLEMENTATION.md` | ✅ Created | This guide |
| `ffmulticonverter/ffmulticonverter.py` | ✅ Completed | Integration of Windows module & check Tools menu |
| `ffmulticonverter/utils.py` | ✅ Completed | Windows presets lookup precedence |
| `ffmulticonverter/preferences_dlg.py` | ✅ Completed | Dark mode toggle (Windows) |
| `ffmulticonverter/audiovideotab.py` | ✅ Completed | Command adaptation for Windows |
| `ffmulticonverter/imagetab.py` | ✅ Completed | Command adaptation for Windows |
| `ffmulticonverter/progress.py` | ✅ Completed | Windows progress runner, command adapters, LibreOffice headless flags |
| `README.md` | ✅ Completed | Updated with Windows docs and environment variables |

---

## Next Steps

All implementation phases (Core module, Main integration, Dark mode support, Windows presets lookup, Command adapters, Progress/document/image execution, and Documentation) are fully complete!

---

## Running the Application

```bash
cd C:\Users\wachi\Documents\Dev-D\ffmulticonverter-dev\ffmulticonverter
python -m ffmulticonverter.ffmulticonverter
```

Or via the launcher:
```bash
./launcher
```