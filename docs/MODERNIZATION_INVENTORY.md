# Modernization Inventory

## 1. Qt Imports from PyQt5
*Command: `git grep -n "from PyQt5" src/ffmulticonverter/ test/ setup.py`*
*Count: 16*

- src/ffmulticonverter/about_dlg.py:16:from PyQt5.QtCore import QSize
- src/ffmulticonverter/about_dlg.py:17:from PyQt5.QtGui import QPixmap
- src/ffmulticonverter/about_dlg.py:18:from PyQt5.QtWidgets import (...
- src/ffmulticonverter/audiovideotab.py:18:from PyQt5.QtGui import QRegExpValidator
- src/ffmulticonverter/audiovideotab.py:19:from PyQt5.QtCore import QRegExp, QSize, QTimer
- src/ffmulticonverter/audiovideotab.py:20:from PyQt5.QtWidgets import (...
- src/ffmulticonverter/documenttab.py:20:from PyQt5.QtWidgets import (...
- src/ffmulticonverter/documenttab.py:24:from PyQt5.QtCore import Qt, QThread, pyqtSignal
- src/ffmulticonverter/ffmulticonverter.py:23:from PyQt5.QtGui import QIcon, QKeySequence
- src/ffmulticonverter/ffmulticonverter.py:24:from PyQt5.QtCore import (...
- src/ffmulticonverter/ffmulticonverter.py:28:from PyQt5.QtWidgets import (...
- src/ffmulticonverter/ffmulticonverter.py:101:        from PyQt5.QtCore import QTimer
- src/ffmulticonverter/ffmulticonverter.py:572:            from PyQt5.QtCore import QSettings
- src/ffmulticonverter/imagetab.py:16:from PyQt5.QtCore import QRegExp
- src/ffmulticonverter/imagetab.py:17:from PyQt5.QtGui import QRegExpValidator
- src/ffmulticonverter/imagetab.py:18:from PyQt5.QtWidgets import (...
- src/ffmulticonverter/preferences_dlg.py:18:from PyQt5.QtCore import QSettings, QTimer
- src/ffmulticonverter/preferences_dlg.py:19:from PyQt5.QtWidgets import (...
- src/ffmulticonverter/presets_dlgs.py:21:from PyQt5.QtCore import Qt, QTimer
- src/ffmulticonverter/presets_dlgs.py:22:from PyQt5.QtWidgets import (...
- src/ffmulticonverter/progress.py:27:from PyQt5.QtCore import pyqtSignal, QTimer
- src/ffmulticonverter/progress.py:28:from PyQt5.QtGui import QTextCursor
- src/ffmulticonverter/progress.py:29:from PyQt5.QtWidgets import (...
- src/ffmulticonverter/qrc_resources.py:9:from PyQt5 import QtCore
- src/ffmulticonverter/utils.py:28:from PyQt5.QtCore import pyqtSignal, QSize, Qt, QSettings
- src/ffmulticonverter/utils.py:29:from PyQt5.QtWidgets import (...
- src/ffmulticonverter/windows.py:290:        from PyQt5.QtWidgets import QApplication
- src/ffmulticonverter/windows.py:314:        from PyQt5.QtWidgets import QApplication
- test/test_dialogs.py:6:from PyQt5.QtWidgets import QApplication

## 2. Enum usages (Need full qualification EnumClass.Member)

### 2.1 Qt.* namespace enums
*Command: `git grep -n "\bQt\." src/ffmulticonverter/ test/`*
*Count: 7*

- src/ffmulticonverter/documenttab.py:175: `QSlider(Qt.Horizontal)`
- src/ffmulticonverter/documenttab.py:210: `Qt.TextSelectableByMouse | Qt.TextSelectableByKeyboard`
- src/ffmulticonverter/ffmulticonverter.py:223: `del_shortcut.setKey(Qt.Key_Delete)`
- src/ffmulticonverter/presets_dlgs.py:91: `del_shortcut.setKey(Qt.Key_Delete)`
- src/ffmulticonverter/utils.py:288: `context=Qt.WindowShortcut`
- src/ffmulticonverter/utils.py:384: `event.setDropAction(Qt.CopyAction)`
- src/ffmulticonverter/utils.py:391: `event.setDropAction(Qt.CopyAction)`

### 2.2 Class-scoped enums (QSizePolicy, QFrame, QMessageBox, QAbstractItemView, QTextCursor, QFileDialog)
*Command: `git grep -n -E "QSizePolicy\.|QFrame\.|QMessageBox\.|QAbstractItemView\.|QTextCursor\.|QFileDialog\." src/ffmulticonverter/ test/`*
*Count: 32* (see `docs/inventory/0.5.2_class_scoped_enums.txt`)

## 3. exec_() occurrences
*Command: `git grep -n "exec_" src/ffmulticonverter/ test/`*
*Count: 9*

- src/ffmulticonverter/about_dlg.py:58: `dialog.exec_()`
- src/ffmulticonverter/audiovideotab.py:310: `if dialog.exec_() and dialog.the_command is not None:`
- src/ffmulticonverter/ffmulticonverter.py:566: `if dialog.exec_():`
- src/ffmulticonverter/ffmulticonverter.py:580: `dialog.exec_()`
- src/ffmulticonverter/ffmulticonverter.py:611: `dialog.exec_()`
- src/ffmulticonverter/ffmulticonverter.py:645: `return app.exec_()`
- src/ffmulticonverter/presets_dlgs.py:149: `if dialog.exec_():`
- src/ffmulticonverter/presets_dlgs.py:206: `if dialog.exec_():`
- test/test_dialogs.py:29: `app.exec_()`

## 4. Module Moves, Deprecated APIs, etc.
*Command: `git grep -n -E "QAction|QShortcut|QActionGroup|QUndo|QRegExp|QRegExpValidator|QDesktopWidget|desktop|AA_EnableHighDpiScaling|AA_UseHighDpiPixmaps|QLibraryInfo|QTextCodec|QMouseEvent|setMargin|setStyle" src/ffmulticonverter/ test/`*
*Count: 22*

- src/ffmulticonverter/audiovideotab.py:18: `from PyQt5.QtGui import QRegExpValidator`
- src/ffmulticonverter/audiovideotab.py:19: `from PyQt5.QtCore import QRegExp`
- src/ffmulticonverter/audiovideotab.py:58, 59, 60, 61, 62: `QRegExpValidator` and `QRegExp` usage.
- src/ffmulticonverter/documenttab.py:274, 277, 507, 539, 552, 555, 572, 584, 605, 606, 615: `setStyleSheet` (not strictly module move but needs audit).
- src/ffmulticonverter/ffmulticonverter.py:30: `QShortcut`
- src/ffmulticonverter/ffmulticonverter.py:222: `QShortcut`
- src/ffmulticonverter/ffmulticonverter.py:249, 250, 258, 259, 262, 263, 431, 432: `setStyleSheet`
- src/ffmulticonverter/imagetab.py:16, 17, 37: `QRegExp`/`QRegExpValidator`
- src/ffmulticonverter/presets_dlgs.py:24, 90: `QShortcut`
- src/ffmulticonverter/utils.py:30, 290, 331: `QAction`
- src/ffmulticonverter/windows.py:292, 297, 298: `AA_UseHighDpiPixmaps`, `setStyle`

## 5. Hard-coded paths and configuration
*Command: `git grep -n -E "~/.config|\.config|/usr/share|/usr/local|XDG|os\.path\.expanduser|share|presets|log_dir|log_file|C:|Program Files" src/ffmulticonverter/ test/`*
*Count: 56*

(Abbreviated due to count; see `grep` output in conversation logs).
- Key locations: `src/ffmulticonverter/config.py` (home, config_dir, log_dir, log_file, presets_file), `src/ffmulticonverter/windows.py` (C:\FFmpeg, C:\Program Files\ImageMagick, C:\Program Files\LibreOffice).

## 6. OS-specific code & Subprocess calls
*Command: `git grep -n -E "sys\.platform|platform\.system|is_windows|os\.name|windows\.py|creationflags|startupinfo|convert|magick|soffice|unoconv|office_listener|doc_converter|taskkill|os\.startfile|xdg-open|Popen|run|call|check_output|shell=True" src/ffmulticonverter/ test/`*
*Count: 153*

(Abbreviated due to count; see `grep` output in conversation logs).
- Key logic in `src/ffmulticonverter/windows.py`, `src/ffmulticonverter/progress.py` (subprocess/Popen), `src/ffmulticonverter/utils.py` (unoconv/listener).

## 7. Threading, Timers, Signals
*Command: `git grep -n -E "threading\.Thread|QThread|Timer|QTimer|signal" src/ffmulticonverter/ test/`*
*Count: 39*

- `PdfSplitWorker(QThread)` in `documenttab.py`.
- `threading.Thread(target=convert)` in `progress.py`.
- `QTimer` usage throughout `ffmulticonverter.py`, `presets_dlgs.py`, `progress.py`.

## 8. Translatability (tr() calls count)
*Command: `git grep -c "\.tr(" src/ffmulticonverter/*.py`*

- src/ffmulticonverter/about_dlg.py: 6
- src/ffmulticonverter/audiovideotab.py: 31
- src/ffmulticonverter/config.py: 0
- src/ffmulticonverter/documenttab.py: 41
- src/ffmulticonverter/ffmulticonverter.py: 62
- src/ffmulticonverter/imagetab.py: 14
- src/ffmulticonverter/preferences_dlg.py: 26
- src/ffmulticonverter/presets_dlgs.py: 46
- src/ffmulticonverter/progress.py: 15
- src/ffmulticonverter/qrc_resources.py: 0
- src/ffmulticonverter/utils.py: 0
- src/ffmulticonverter/windows.py: 0

*Non-tr() literals audit (Phase 0.5.4)*: Direct widget constructor strings and QMessageBox/setWindowTitle/setToolTip calls not wrapped in `tr()`. See `docs/inventory/0.5.4_user_visible_literals.txt` (full list) and `docs/inventory/0.5.4_user_visible_literals_raw.txt` (direct widget constructors only, 8 items).

## 9. Artifacts tracked by git
*Command: `git ls-files | grep -E "PKG-INFO|\.qm$|qrc_resources\.py|\.gz$|\.pyc$|build/|dist/|\.egg-info$"`*
*Output: see `docs/inventory/0.5.5_git_tracked_artifacts.txt`*

- `PKG-INFO`: Yes (should be removed)
- `*.qm`: No — `.qm` files are NOT tracked by git (only `.ts` files exist in `locale/`). The 21 `.qm` entries in `resources.qrc` are build-time references, not tracked files.
- `qrc_resources.py`: Yes (PyQt5-era generated file, should be removed)
- `man/ffmulticonverter.1.gz`: Yes (compressed man page, should be replaced with source)
- `__pycache__/`: No (ignored)
- `build/`, `dist/`, `*.egg-info`: No (ignored)

## 10. Translation Verification (Phase 0.5.9)
*Verification: `locale/*.ts` files match `locale/ffmulticonverter.pro` TRANSLATIONS list and `resources.qrc`*

### `.pro` TRANSLATIONS list (22 languages):
en, el, tr, ru, zh_CN, de_DE, hu, pt, pl_PL, cs, pt_BR, fr, bg, it, es, ms_MY, zh_TW, vi, gl, gl_ES, ro_RO, ca

### `locale/` directory `.ts` files present (22):
All 22 languages from `.pro` have corresponding `.ts` files ✅

### `resources.qrc` `.qm` references (21):
el, tr, ru, zh_CN, de_DE, hu, pt, pt_BR, pl_PL, cs, fr, bg, it, es, ms_MY, zh_TW, vi, gl, gl_ES, ro_RO, ca
(Note: NO `en.qm` entry; NO duplicate `gl_ES`)

**Discrepancies:**
1. `resources.qrc` has 21 `.qm` entries (missing `en.qm`), but `.pro` TRANSLATIONS lists 22 languages (including `en`)
2. `.pro` SOURCES lists only 8 modules: `ffmulticonverter.py`, `preferences_dlg.py`, `progress.py`, `presets_dlgs.py`, `about_dlg.py`, `audiovideotab.py`, `documenttab.py`, `imagetab.py` — missing `utils.py` and `windows.py`
3. No `.qm` files exist in repo (only `.ts`); `.qm` are build artifacts generated by `lrelease`

## 11. Line Endings
*Command: `git ls-files --eol`*
*Output: see `docs/inventory/0.5.6_line_endings.txt`*

- 1 file with CRLF in working tree: `src/ffmulticonverter/ffmulticonverter.py`
- 1 file with no line endings (binary): `test_files/video/test_pattern_1080p_5s.webm`
- All other text files: LF (correct)
- Fix needed in Phase 1.1: `.gitattributes` with `* text=auto eol=lf`

## 0.5.2 Class-scoped enum usages (complete)
*Command: `git grep -n -E "QSizePolicy\.|QFrame\.|QMessageBox\.|QAbstractItemView\.|QTextCursor\.|QFileDialog\." src/ffmulticonverter/ test/`*
*Count: 32*
*File: `docs/inventory/0.5.2_class_scoped_enums.txt`*

| Class | Members | Files |
|-------|---------|-------|
| QSizePolicy | Preferred, Minimum, Fixed, Expanding | audiovideotab.py (4), presets_dlgs.py (3), progress.py (1) |
| QFrame | HLine, Sunken | audiovideotab.py (2), progress.py (2) |
| QMessageBox | Yes, No, Cancel, Ok, Warning | documenttab.py (2), presets_dlgs.py (8), progress.py (4) |
| QAbstractItemView | ExtendedSelection | ffmulticonverter.py (1) |
| QTextCursor | End | progress.py (1) |
| QFileDialog | HideNameFilterDetails | ffmulticonverter.py (1) |

## 0.5.4 User-visible literals NOT wrapped in tr()
*Command: `git grep -n -E "QLabel\(|QPushButton\(|QRadioButton\(|QCheckBox\(|setWindowTitle\(|setToolTip\(|setStatusTip\(|QMessageBox\." src/ffmulticonverter/ test/ | grep -v "\.tr("`*
*Count: 36 non-tr() literals (8 direct widget constructors + 28 QMessageBox/setWindowTitle/setToolTip/setStatusTip)*
*Files: `docs/inventory/0.5.4_user_visible_literals.txt` (full), `docs/inventory/0.5.4_user_visible_literals_raw.txt` (direct constructors)*

Breakdown:
- Direct widget constructors with literal strings (8): `QLabel` (4), `QRadioButton` (2), `QLabel` with HTML (2)
- `setWindowTitle` with literal (2): ffmulticonverter.py:226, presets_dlgs.py:424
- `QMessageBox` calls with literal title/text (22): warning, information, question
- `setToolTip`/`setStatusTip` with variables (6): documenttab.py (4), utils.py (2)

All must be wrapped in `tr()` in Phase 4.

## 0.5.5 Git-tracked artifacts that must not be tracked
*Command: `git ls-files | grep -E "PKG-INFO|\.qm$|qrc_resources\.py|\.gz$|\.pyc$|build/|dist/|\.egg-info$"`*
*File: `docs/inventory/0.5.5_git_tracked_artifacts.txt`*

Tracked (to be removed with `git rm` in Phase 1.6):
- `PKG-INFO`
- `man/ffmulticonverter.1.gz`
- `src/ffmulticonverter/qrc_resources.py`

NOT tracked (correct):
- `*.qm` files — only `.ts` files exist in `locale/`
- `__pycache__/`, `build/`, `dist/`, `*.egg-info` — all ignored

## 0.5.6 Line endings audit
*Command: `git ls-files --eol`*
*File: `docs/inventory/0.5.6_line_endings.txt`*

- CRLF in working tree: `src/ffmulticonverter/ffmulticonverter.py` (1 file)
- No EOL (binary): `test_files/video/test_pattern_1080p_5s.webm` (1 file)
- All other text files: LF

Fix in Phase 1.1: `.gitattributes` with `* text=auto eol=lf` and normalize the one CRLF file.

## 12. Licensing
- Files contain GPL-3+ header.
- Need DEP-5 cleanup (some mixed attribution).

## 13. Legacy Source
- `source_legacy/` exists (size ~2.5MB). To be excluded from all packaging/build tools.

## 14. Existing Tests
- Files: `test/test_dialogs.py`.
- Coverage: Very minimal, tests basic dialog init (AboutDialog, ShowPresets, Preferences, Progress).
- Current Status: Fails.
  - **pytest error (exact):**
    ```
    INTERNALERROR> ImportError: DLL load failed while importing QtCore: No se puede encontrar el módulo especificado.
    ```
    Occurs in `pytestqt/qt_compat.py` during `pytest_configure` hook, trying to guess Qt API. Root cause: pytest-qt cannot find PyQt5/PyQt6 QtCore DLL on this Windows environment.
  - **Manual execution:** `python test/test_dialogs.py` starts app but no dialogs shown (all `.show()` calls commented except Preferences).

## Summary Table

| Category | Real Count |
| :--- | :--- |
| PyQt5 Imports | 16 |
| Enum Qualification Needed (Qt.*) | 7 |
| Enum Qualification Needed (class-scoped) | 32 |
| **Total Enum Qualification Needed** | **39** |
| exec_() Calls | 9 |
| Module Moves/Deprecated | 22 |
| Hard-coded Paths | 56 |
| OS-specific/Subprocess | 153 |
| Threading/Signals | 39 |

## Top Risks
1. `progress.py`: Subprocess/threading coupling (file:323, 377, 470).
2. `windows.py`: Hard-coded registry/bin lookups (file:95, 102, 109).
3. `documenttab.py`: `QThread` migration (file:34).
4. `ffmulticonverter.py`: Global config usage in `utils.py` / `config.py` (file:7).
5. Localization: Widespread non-`tr()` literals (file:various).

---
Co-Authored-By: Claude Code <noreply@anthropic.com>
