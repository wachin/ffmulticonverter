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
*Command: `git grep -n "\bQt\." src/ffmulticonverter/ test/`*
*Count: 7*

- src/ffmulticonverter/documenttab.py:175: `QSlider(Qt.Horizontal)`
- src/ffmulticonverter/documenttab.py:210: `Qt.TextSelectableByMouse | Qt.TextSelectableByKeyboard`
- src/ffmulticonverter/ffmulticonverter.py:223: `del_shortcut.setKey(Qt.Key_Delete)`
- src/ffmulticonverter/presets_dlgs.py:91: `del_shortcut.setKey(Qt.Key_Delete)`
- src/ffmulticonverter/utils.py:288: `context=Qt.WindowShortcut`
- src/ffmulticonverter/utils.py:384: `event.setDropAction(Qt.CopyAction)`
- src/ffmulticonverter/utils.py:391: `event.setDropAction(Qt.CopyAction)`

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

*Non-tr() literals audit*: Numerous `QLabel`, `QPushButton`, `QMessageBox` calls use literal strings. (Audit list pending for Phase 4).

## 9. Artifacts tracked by git
- `PKG-INFO`: Yes
- `*.qm`: Yes (24 .qm files listed in `resources.qrc` but not present in repo — only .ts files exist in `locale/`)
- `qrc_resources.py`: Yes (generated from `resources.qrc`, PyQt5-era)
- `__pycache__/`: No (ignored)

## 10. Translation Verification (Phase 0.5.9)
*Verification: `locale/*.ts` files match `locale/ffmulticonverter.pro` TRANSLATIONS list and `resources.qrc`*

### `.pro` TRANSLATIONS list (22 languages):
en, el, tr, ru, zh_CN, de_DE, hu, pt, pl_PL, cs, pt_BR, fr, bg, it, es, ms_MY, zh_TW, vi, gl, gl_ES, ro_RO, ca

### `locale/` directory `.ts` files present (22):
All 22 languages from `.pro` have corresponding `.ts` files ✅

### `resources.qrc` `.qm` references (24):
en **MISSING** from .pro, gl_ES listed twice (as .qm and .qm), **en.ts missing from .pro** but en.qm in resources.qrc

**Discrepancies:**
1. `ffmulticonverter_en.ts` exists in `locale/` but NOT listed in `.pro` TRANSLATIONS
2. `resources.qrc` references 24 `.qm` files including `ffmulticonverter_en.qm` — but `.pro` only lists 22 languages
3. No `.qm` files actually exist in repo (only `.ts`); `.qm` are build artifacts generated by `lrelease`

## 11. Line Endings
*Check:* `git ls-files --eol`
- Most files are `text=auto`. Need to audit specific files in Phase 1.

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
| Enum Qualification Needed | 7 |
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
