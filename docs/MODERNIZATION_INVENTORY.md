# Modernization Inventory

## 1. PyQt5 to PyQt6 API Migration
- **Enums**: Numerous uses of `Qt.Something` (needs full qualification `QtCore.Qt.Something`).
- **Exec calls**: `dialog.exec_()` -> `dialog.exec()`
- **QAction/QShortcut**: Modules moved from `QtWidgets` to `QtGui`.
- **QRegExp**: Needs replacement with `QRegularExpression`.
- **High-DPI**: `AA_UseHighDpiPixmaps` (remove, as Qt6 handles this natively).
- **QLibraryInfo**: `QLibraryInfo.location(QLibraryInfo.TranslationsPath)` -> `QLibraryInfo.path(QLibraryInfo.TranslationsPath)`.

## 2. Paths & Configuration
- **Hard-coded config**: `~/.config/ffmulticonverter` found in `utils.py`.
- **Preset lookup**: Logic in `utils.py:103-118` searches `/usr/share`, `XDG_DATA_DIRS`, and virtualenv relative paths.
- **Data/Preset files**: Needs migration to `QStandardPaths`.

## 3. OS-Specific Behaviors
- **windows.py**: Contains native theme hints and dark-mode detection.
- **command adapters**: `magick` vs `convert` logic (need to verify `ImageMagick` v7 presence).
- **LibreOffice/soffice**: Startup and listener logic; `unoconv` removal required.

## 4. Threading Model
- **progress.py**: Uses `threading.Thread` and `PyQt` signals. Needs complete replacement with `QThread` and queued `pyqtSignal` architecture (or `QThreadPool`).

## 5. Artifacts & Cleanup
- **Generated/Committed**: `PKG-INFO`, `qrc_resources.py`, `.qm` files (currently committed in some dirs).
- **Line Endings**: Multiple files identified with mixed/wrong line endings.

## 6. Legacy Source
- **source_legacy/**: Exists in the tree. Should be excluded from `sdist` and `.deb`.

## 7. Licensing/Copyright
- Headers contain GPL-3+, but some files have mixed attribution (Ilias Stamatis vs others). Needs unified DEP-5 cleanup.
