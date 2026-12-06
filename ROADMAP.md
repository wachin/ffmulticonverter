# FF Multi Converter 2.0 - Modernization Roadmap

This file is the single source of truth for the modernization work. Read it completely, together with `CLAUDE.md`, at the start of EVERY session. Work only on the phase the maintainer has told you to work on. Tick the checkboxes of finished steps, and when a phase is finished commit the updated roadmap.

## 0. Goals

1. Port the program from PyQt5 to PyQt6 and current Python tooling, on branch `pyqt6-modernization`.
2. Work on Windows, Linux and macOS through per-OS platform backends chosen at startup.
3. Replace `unoconv` by direct LibreOffice command-line calls, and replace the `threading.Thread` conversion code by a robust worker + one shared progress dialog.
4. Provide a Debian package that follows current Debian Policy, is lintian-clean, and is ready for mentors.debian.net (and installable on Ubuntu).
5. Make every visible text translatable and translated in all supported languages, with a modern translation pipeline.

## 1. Decisions that are already taken (do not ask again, do not reverse)

| Topic | Decision |
|---|---|
| Maintainer | Washington Indacochea Delgado <linuxfrontier@proton.me> |
| Repository | https://github.com/wachin/ffmulticonverter |
| Branch | `pyqt6-modernization` (never commit to `master` directly; the maintainer merges at the end) |
| Tag | `pyqt5-final` marks the last PyQt5 state on `master` (commit `afe1457`). Never move or delete it |
| Version | 2.0.0 unless the maintainer changes this line |
| License | Program GPL-3+. `debian/*` GPL-3+ (c) Washington Indacochea Delgado |
| Package name | `ffmulticonverter`. It does not exist in Debian or Ubuntu, so this is a new package (ITP) |
| unoconv | Removed on all OSes. Documents are converted with LibreOffice (`soffice --headless --convert-to`) |
| Qt translations | Qt Linguist `.ts` files stay the source format. `.qm` files are compiled at build time and are NOT committed and NOT embedded in a generated `qrc_resources.py` |
| lrelease | Comes from `qt6-l10n-tools`. Build-Depends ONLY (never Depends/Recommends) |
| Progress UI | ONE shared `ProgressDialog` + one worker. Per-OS differences live in backend modules, NOT in three separate windows |
| macOS | "Best effort, untested". Write defensive code, document how a Mac user can test and send a Pull Request |
| GPG key | The maintainer will configure it later. Document the steps, do not block on it |
| `source_legacy/` | Old Windows source. Do not modify or port. Exclude from sdist, wheel and `debian/` |

## 2. Working rules

- Run commands yourself and show REAL output. Never say a step is done unless you ran it and saw it succeed. If a tool or OS is not available, write the files and give the exact commands marked **NOT VERIFIED**.
- After every git action show the real output of `git status`, `git branch --show-current` and `git log --oneline -3`.
- No force pushes, no `git reset --hard`, no history rewriting, no deleting branches or tags.
- Commit in small logical steps with conventional commit messages (`feat:`, `fix:`, `refactor:`, `build:`, `docs:`, `test:`, `i18n:`, `ci:`). Push at the end of each phase.
- Never invent facts about Debian packages or versions. Verify on packages.debian.org (trixie and sid) when you have web access; otherwise write `# VERIFY` and list it in the report.
- Do not change user-visible behaviour except where this roadmap says so. Preserve: Windows enhancements, PDF-to-images feature, presets, preferences, logging.
- Line numbers in any inventory are snapshots and go stale. At the start of each phase RE-RUN the relevant searches (`git grep -n`) and work from the fresh output.
- Environment: the maintainer works on Windows 10 / PowerShell with Python 3.11. Use a virtual environment (`python -m venv .venv`), keep helper scripts in Python (not bash-only), and make documentation commands work in PowerShell and in a POSIX shell.
- STOP at the end of every phase. Send the report (section 3) and wait for the maintainer to say "continue".

## 3. Report format (end of every phase)

1. What changed (files and commits, with real `git log --oneline` output).
2. What you verified, with the real command output (tests, builds, runs).
3. What you could NOT verify (**NOT VERIFIED** list).
4. Decisions you took and why.
5. Open risks and questions for the maintainer (max 5).
6. Real output of `git status`, `git branch --show-current`, `git log --oneline -3`.

## 4. Known facts from the inventory (verified by the maintainer with `git grep`)

- `from PyQt5` appears on 29 lines in 16 modules (including `qrc_resources.py` and `test/test_dialogs.py`).
- `exec_(` appears 9 times: about_dlg.py, audiovideotab.py, ffmulticonverter.py (x4), presets_dlgs.py (x2), test_dialogs.py.
- `Qt.*` enums: 7 usages (documenttab.py `Qt.Horizontal`, `Qt.TextSelectableByMouse | Qt.TextSelectableByKeyboard`; ffmulticonverter.py and presets_dlgs.py `Qt.Key_Delete`; utils.py `Qt.WindowShortcut`, `Qt.CopyAction` x2).
- Other class-scoped enums (QMessageBox, QDialog, QFileDialog, QSizePolicy, QAbstractItemView, QFrame, QLineEdit, QHeaderView, QStyle, QPalette, QTextCursor, QEvent): 32 matches that the first inventory did NOT list. They must be found with a fresh search in Phase 2.
- `QRegExp` / `QRegExpValidator`: audiovideotab.py and imagetab.py. `QShortcut`: ffmulticonverter.py, presets_dlgs.py. `QAction`: utils.py.
- `windows.py` uses `AA_UseHighDpiPixmaps` (numeric hack) and hard-coded `C:\FFmpeg`, `C:\Program Files\ImageMagick`, `C:\Program Files\LibreOffice`.
- `config.py` defines `config_dir = ~/.config/ffmulticonverter/`, `log_dir`, `log_file`, `presets_file`, `presets_lookup_dirs`.
- `progress.py` uses `threading.Thread(target=convert)` plus Qt signals; `documenttab.py` already has `PdfSplitWorker(QThread)`.
- Tracked in git but must not be: `PKG-INFO`, `*.qm`, `qrc_resources.py` (to be confirmed with `git ls-files`).
- Existing tests: `test/test_dialogs.py` only; it currently fails (ImportError involving pytest/qt compat). Record the exact error.
- Strings not wrapped in `tr()` exist (for example `QLabel('Video codec:')`, `QLabel('Audio codec:')`, the DPI hint text, preset names, status texts).
- `docs/MODERNIZATION_INVENTORY.md` contains a stray tool-call fragment at its last line (`"file_path":"C:\\Users\\...`). Remove it.
- Ignore `setStyleSheet` hits in the inventory: they are not a PyQt6 migration problem.

## 5. PyQt6 migration cheat sheet (use these rules, they are the correct ones)

- Enums are scoped as `Class.EnumName.Member`:
  `Qt.Horizontal` -> `Qt.Orientation.Horizontal`; `Qt.TextSelectableByMouse` -> `Qt.TextInteractionFlag.TextSelectableByMouse`; `Qt.Key_Delete` -> `Qt.Key.Key_Delete`; `Qt.WindowShortcut` -> `Qt.ShortcutContext.WindowShortcut`; `Qt.CopyAction` -> `Qt.DropAction.CopyAction`; `QMessageBox.Yes` -> `QMessageBox.StandardButton.Yes`; `QMessageBox.Warning` -> `QMessageBox.Icon.Warning`; `QDialog.Accepted` -> `QDialog.DialogCode.Accepted`; `QSizePolicy.Expanding` -> `QSizePolicy.Policy.Expanding`; `QTextCursor.End` -> `QTextCursor.MoveOperation.End`; `QFrame.HLine` -> `QFrame.Shape.HLine`. Verify each one against the installed PyQt6 (`python -c "..."`), do not guess.
- `exec_()` -> `exec()`, including `app.exec()`.
- `QAction`, `QShortcut`, `QActionGroup` live in `PyQt6.QtGui`, not `QtWidgets`.
- `QRegExp` -> `QRegularExpression`; `QRegExpValidator` -> `QRegularExpressionValidator` (in `QtGui`). Check that the patterns still behave the same (anchoring differs).
- `QShortcut.setKey(Qt.Key_Delete)` -> `setKey(QKeySequence(Qt.Key.Key_Delete))`.
- High-DPI attributes (`AA_EnableHighDpiScaling`, `AA_UseHighDpiPixmaps`, the numeric `28` hack): delete them.
- `QLibraryInfo.location(QLibraryInfo.TranslationsPath)` -> `QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)`.
- `QDesktopWidget` / `QApplication.desktop()` -> `QScreen` (`QApplication.primaryScreen()`).
- `setMargin` -> `setContentsMargins`. `QTextCodec` is gone.
- `dialog.exec()` returns an int; `if dialog.exec():` still works.
- Never put `QtCore.Qt.Something` in the code; the enum class always goes in the middle.

## 6. Phases

### Phase 0.5 - Close the inventory gaps (no code changes)

The first inventory is incomplete: sections 5 (paths), 6 (OS-specific), 8 (non-`tr()` strings), 9 (tracked artifacts), 10 (line endings), 11 (licensing) and 13 (tests) are abbreviated or vague.

- [x] 0.5.1 Remove the stray fragment at the end of `docs/MODERNIZATION_INVENTORY.md`.
- [x] 0.5.2 Add the 29 missing class-scoped enum usages, each as `path:line: text` (file: `docs/inventory/0.5.2_class_scoped_enums.txt`).
- [ ] 0.5.3 Section 5 and 6: **MOVED TO PHASE 3.0** — list EVERY hit as `path:line: text` grouped by file. Separate real subprocess calls (`Popen/run/call/check_output`, with `shell=True` flagged) from the rest.
- [x] 0.5.4 Section 8: list every user-visible literal NOT wrapped in `tr()` (`QLabel('...')`, `QPushButton('...')`, `QCheckBox('...')`, `QRadioButton('...')`, `setText('...')`, `setToolTip`, `setStatusTip`, `setWindowTitle`, `addItem(s)` with literals, `QMessageBox` titles/texts) with `path:line`. Files: `docs/inventory/0.5.4_user_visible_literals.txt`, `docs/inventory/0.5.4_user_visible_literals_raw.txt`.
- [x] 0.5.5 Section 9: real output of `git ls-files` filtered for `PKG-INFO`, `*.qm`, `qrc_resources.py`, `*.gz`, `*.pyc`, `build/`, `dist/`, `*.egg-info`. File: `docs/inventory/0.5.5_git_tracked_artifacts.txt`.
- [x] 0.5.6 Section 10: run `git ls-files --eol`; list every text file whose working-tree EOL is not `lf` and every file containing CR CR LF, with counts. File: `docs/inventory/0.5.6_line_endings.txt`.
- [ ] 0.5.7 Section 11: **MOVED TO PHASE 6.0** — per source file: copyright holder + license line; bundled assets (icons, presets.xml, translations) and who is credited; what `debian/copyright` claims vs reality.
- [x] 0.5.8 Section 13: run the existing test and paste the exact error. (Done: `ImportError: DLL load failed while importing QtCore` in pytestqt/qt_compat.py)
- [x] 0.5.9 Verify that `locale/*.ts` files match the `.pro` TRANSLATIONS list and `resources.qrc`. (Done: 22 .ts files match .pro; resources.qrc has 21 .qm refs, missing en.qm; .pro SOURCES missing utils.py and windows.py)
- [x] 0.5.10 Commit, push, report. STOP.

### Phase 1 - Repository and packaging modernization

- [ ] 1.1 `.gitattributes` (`* text=auto eol=lf`, `*.bat` and `*.cmd` `eol=crlf`). Normalize line endings in one dedicated commit with nothing else in it.
- [ ] 1.2 Create `.venv` instructions; add `pyproject.toml` (PEP 621, setuptools backend, `src` layout, `requires-python >= 3.10`, dependencies `PyQt6`, `pymupdf`, `pillow`; extras `dev`/`test`; exclude `source_legacy`, `docs`, `debian`, `tests` as appropriate from the sdist/wheel contents). Remove `setup.py` (it has a distutils fallback that no longer exists in Python 3.12+).
- [ ] 1.3 Single version source in `src/ffmulticonverter/__init__.py` read dynamically by `pyproject.toml`; set it to the version in section 1.
- [ ] 1.4 Replace `bin/ffmulticonverter` and `launcher` with a `gui-scripts` entry point; add `src/ffmulticonverter/__main__.py`.
- [ ] 1.5 Runtime data (presets.xml, icons, translations) become package data located with `importlib.resources`: one mechanism, no `/usr/share` lookup lists.
- [ ] 1.6 `git rm` generated or binary files: `PKG-INFO`, `uninstall.sh`, committed `.qm`, `qrc_resources.py`, `resources.qrc`, `man/*.1.gz`, `README.txt` (fold into README). Man page source must be plain `man/ffmulticonverter.1` (write it properly in Phase 6).
- [ ] 1.6b Replace all `:/` resource paths (icons, translations) with `importlib.resources` / package data lookups. The `qrc_resources.py` module is deleted; no generated resources file is created.
- [ ] 1.7 `share/`: proper `.desktop` file (Categories `AudioVideo;AudioVideoEditing;Utility;Qt`, Keywords, StartupWMClass), icon in SVG and PNG hicolor sizes, AppStream `metainfo.xml` validated with `appstreamcli` (reverse-DNS id based on the repository URL, e.g. `io.github.wachin.ffmulticonverter`; ask the maintainer to confirm).
- [ ] 1.8 User config/log/presets directory: replace `~/.config/ffmulticonverter` on every OS with `QStandardPaths` locations; migrate the old directory on first run if it exists, without deleting it.
- [ ] 1.9 `pip install -e .[dev]` works in a clean venv; `python -m build` produces sdist and wheel without `source_legacy`.
- [ ] 1.10 Commit, push, report. STOP.

### Phase 2 - PyQt6 port and Python modernization

- [ ] 2.1 Re-run all searches from Phase 0.5; work from fresh output.
- [ ] 2.2 Port every module and test to PyQt6 following section 5. Delete `import qrc_resources` (translations and icons come from package data).
- [ ] 2.3 Import PyMuPDF as `import pymupdf`, falling back to `import fitz` for old versions.
- [ ] 2.4 Remove ALL unoconv code: `utils.start_office_listener`, `office_listener_started`, the unoconv preference, the `doc_converter` switch. Migrate the old setting gracefully (ignore it, do not crash).
- [ ] 2.5 Safe modernization covered by tests: `pathlib`, `subprocess` with argument lists (never `shell=True`), f-strings, context managers, `logging`. No functional rewrites.
- [ ] 2.6 `ruff` configuration in `pyproject.toml`; fix findings; put pure formatting in its own commit.
- [ ] 2.7 Dark mode: check whether native Qt6 handling (`QStyleHints.colorScheme`, Fusion) makes the Windows dark-theme code unnecessary; verify on Windows 10 and keep a fallback where native behaviour is inadequate.
- [ ] 2.8 Smoke test: the app starts; all three tabs and every dialog (Preferences, Presets, About/Credits) open. Conversions are reworked in Phase 3, so only non-conversion flows must be complete here.
- [ ] 2.9 Commit, push, report. STOP.

### Phase 3.0 - Regenerate OS-specific/subprocess inventory (from 0.5.3)

- [ ] 3.0.1 Re-run full `git grep` for sections 5 (hard-coded paths) and 6 (OS-specific/subprocess) from Phase 0 inventory.
- [ ] 3.0.2 List EVERY hit as `path:line: text` grouped by file. Separate real subprocess calls (`Popen/run/call/check_output`, with `shell=True` flagged) from the rest.
- [ ] 3.0.3 Save raw output to `docs/inventory/3.0_paths.txt` and `docs/inventory/3.0_os_subprocess.txt`.
- [ ] 3.0.4 Commit, push, report. STOP.

### Phase 3 - Platform backends and conversion engine (core of the redesign)

Design principle: ONE shared Qt UI and per-OS backend modules that own everything that really differs between operating systems. Do NOT create three separate progress windows.

**3.1 Platform backends** (package `ffmulticonverter/platform_support/`)

- [ ] 3.1.1 `base.py` abstract `PlatformBackend`; `windows.py`, `linux.py`, `macos.py`. A factory `get_backend()` chooses ONCE at startup from `sys.platform` (BSD uses the Linux backend). `FFMC_PLATFORM=windows|linux|macos` is allowed only for tests.
- [ ] 3.1.2 Each backend implements: `find_tool(name)` and `tool_versions()`; `libreoffice_command(...)`; `imagemagick_command(...)`; `popen_kwargs()` (Windows `CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP`; POSIX `start_new_session=True`); `terminate_tree(proc)` (Windows `taskkill /T /F` or Job Objects; POSIX `os.killpg` SIGTERM then SIGKILL after a timeout); `open_folder(path)`; config/data dirs; dark-mode hints; the command adaptation now in `windows.py`.
- [ ] 3.1.3 Tool discovery order: path configured in Preferences, then `shutil.which`, then well-known locations. Windows: Program Files and Program Files (x86) for `LibreOffice\program\soffice.exe`, `ImageMagick-7*`, ffmpeg. macOS: `/opt/homebrew/bin`, `/usr/local/bin`, `/Applications/LibreOffice.app/Contents/MacOS/soffice`. Linux: `soffice`, `libreoffice`, and detect snap/flatpak LibreOffice (WARN that sandboxed builds may not read files outside the home folder).
- [ ] 3.1.4 ImageMagick: prefer `magick` (v7); use `convert` only if it really is ImageMagick (on Windows `System32\convert.exe` is a different program).
- [ ] 3.1.5 Startup dependency check on every OS: a "Tool status" dialog/menu action showing ffmpeg, ffprobe, ImageMagick, LibreOffice with version, path and OS-specific install hints (apt / Windows installer or winget / `brew install ffmpeg imagemagick`, `brew install --cask libreoffice`). The program must still start when a tool is missing and only disable what depends on it.

**3.2 LibreOffice conversion**

- [ ] 3.2.1 Command shape (verify real flags on this machine): `soffice --headless --invisible --nologo --norestore --nolockcheck --nodefault -env:UserInstallation=<file URI> --convert-to <format[:filter]> --outdir <dir> <input>`. Build the URI with `pathlib.Path.as_uri()` so drive letters, spaces and Unicode work.
- [ ] 3.2.2 Use a private, persistent LibreOffice profile directory inside the app data dir so conversions never clash with an open LibreOffice window and startup is fast. Never run two `soffice` processes on the same profile; process documents sequentially. Measure whether batching several inputs of the same target format in one call is meaningfully faster; keep per-file result reporting if you batch; report the decision.
- [ ] 3.2.3 `soffice` can return exit code 0 on failure. Success = output file exists, is non-empty and is newer than the start time. Capture stdout/stderr into the log. Per-file timeout (configurable, generous default) with `terminate_tree` on expiry.
- [ ] 3.2.4 Test on Windows whether `soffice.exe` is synchronous in this install or whether `soffice.com` is needed; prefer what you verify. macOS (app bundle) and Linux (`soffice` vs `libreoffice`, snap/flatpak) are handled inside the backends.
- [ ] 3.2.5 Map every format offered by the Documents tab to the right extension/filter; verify at least odt/docx/doc/rtf/txt/html/pdf/xlsx/ods/csv/pptx/odp on Windows.

**3.3 Conversion engine and progress** (replaces `threading.Thread` in `progress.py`)

- [ ] 3.3.1 `ConversionWorker(QObject)` moved to a `QThread`. It owns the queue and runs every job through the backend. Signals only (queued connections): `job_started(index, total, name)`, `job_progress(percent, indeterminate)`, `job_log(text)`, `job_finished(ok, message)`, `all_finished(ok_count, error_count, cancelled)`, and a `cancel()` slot. No widget access from worker threads.
- [ ] 3.3.2 ONE `ProgressDialog`: overall bar (files done/total), current-file bar (determinate when real progress exists, indeterminate otherwise), live log, Cancel button (terminates the whole process tree and marks remaining jobs cancelled), "Open output folder" at the end, clear final summary (N ok, M failed, cancelled). All text via `tr()`.
- [ ] 3.3.3 Real progress only where it exists: ffmpeg through `-progress pipe:1 -nostats` (out_time vs duration from ffprobe); PDF-to-images per page. ImageMagick and LibreOffice show the indeterminate bar plus the overall bar. Do not fake percentages.
- [ ] 3.3.4 Robustness: no zombie processes on cancel or app close (`closeEvent` cancels workers); GUI thread never blocks; errors are per file and do not abort the batch; prefix/suffix/overwrite naming rules preserved; paths with spaces and Unicode work; no `shell=True` anywhere.
- [ ] 3.3.5 `PdfSplitWorker` reuses the same engine and dialog (single progress/cancel mechanism).

**3.4 Tests**

- [ ] 3.4.1 Backend unit tests parametrized for the three OSes (mock `sys.platform` / `FFMC_PLATFORM`): exact command lines, URIs, tool discovery, `terminate_tree` with fake processes.
- [ ] 3.4.2 Engine tests using tiny Python scripts as fake `ffmpeg`/`soffice`/`magick`: signals, determinate vs indeterminate progress, error paths, timeouts, cancellation.
- [ ] 3.4.3 Real end-to-end conversions on Windows with the installed tools; paste the results.

**3.5 macOS and platform documentation**

- [ ] 3.5.1 `docs/PLATFORMS.md`: table (Windows tested, Linux tested, macOS untested), install steps per OS, known limitations, and a "test on a Mac and send a Pull Request" checklist with a report template (macOS version, Qt version, tool paths found, which conversions worked).
- [ ] 3.5.2 macOS code: standard shortcuts via `QKeySequence.StandardKey`, no X11-only features, native file dialogs. No hard-coded POSIX paths or shell commands outside the backends.
- [ ] 3.6 Commit, push, report. STOP.

### Phase 4 - Translations (modern pipeline, all languages)

- [ ] 4.1 Move `.ts` files to `src/ffmulticonverter/translations/` (package data). Do not commit `.qm`. Verify first which tools exist: Qt6 `lupdate`/`lrelease` on PATH, `pyside6-lupdate`/`pyside6-lrelease`, or `pylupdate6`.
- [ ] 4.2 `tools/i18n.py` with subcommands `update` (lupdate, `-noobsolete`), `compile` (ts -> qm), `check` (coverage per language; non-zero exit if anything is missing or unfinished). If no tool is found, print clear install instructions (`pip install pyside6` is acceptable as a build-time-only tool).
- [ ] 4.3 Build integration: wheels compile `.qm` through a setuptools build step; the `.deb` compiles with `lrelease` from `qt6-l10n-tools`.
- [ ] 4.4 Make sure every module with text is in the file list (platform_support, engine, ProgressDialog, PDF worker, utils, about/preferences/presets dialogs).
- [ ] 4.5 Loader in `main()`: `QTranslator.load(QLocale, "ffmulticonverter", "_", translations_dir)` with `uiLanguages()` fallback (es_EC/es_MX -> es, pt_PT -> pt) plus an alias table for languages whose file has a region (de_DE, pl_PL, ms_MY, ro_RO, gl_ES). `FFMC_LANG` environment variable and `--lang` option for testing. Also load Qt's own `qt_` and `qtbase_` translations from `QLibraryInfo.path(TranslationsPath)`.
- [ ] 4.6 Audit and fix EVERY user-visible string not wrapped in `tr()` (use the list from Phase 0.5, plus any double-quoted strings, `.format()` calls, `%`-formatting, and f-strings found by a fresh search). `self.tr()` in `QObject` subclasses, `QCoreApplication.translate("Context", ...)` elsewhere; translatable templates plus `.format()`, never f-strings or concatenation inside `tr()`. Do not translate format names, "DPI", command names, log-file messages or internal values (keep internal values separate from displayed text when combo items are compared in code). Known miss from Phase 0.5: `documenttab.py` uses `setText(... .format(...))` — must be audited.
- [ ] 4.7 Translate every missing/unfinished/new message in ALL languages: en, el, tr, ru, zh_CN, de_DE, hu, pt, pl_PL, cs, pt_BR, fr, bg, it, es, ms_MY, zh_TW, vi, gl, gl_ES, ro_RO, ca. Do not alter existing finished translations except for obvious errors (list them). Spanish is the reference quality: natural neutral Spanish with standard software terminology. Preserve placeholders, HTML, `\n`, `&` accelerators (no duplicate accelerator inside one dialog), trailing colons and ellipses. In the report list which languages were machine-translated so native speakers can review them.
- [ ] 4.8 Tests: for each language, instantiate the three tabs and assert the "Convert to:" label differs from English (except `en`); fallback `es_EC` -> Spanish; unknown language -> English without errors; `tools/i18n.py check` reports 0 missing.
- [ ] 4.9 `CONTRIBUTING.md` section: add string -> update -> translate -> check -> compile. Mention Weblate as a possible future option; do not set it up.
- [ ] 4.10 Commit, push, report. STOP.

### Phase 5 - Tests and CI

- [ ] 5.1 `pytest` + `pytest-qt`, headless with `QT_QPA_PLATFORM=offscreen`: command building, path creation, presets XML, PDF-to-images (all formats), backends, engine/progress/cancel, translation loader, widget smoke tests. Fix the current ImportError of the old test.
- [ ] 5.2 GitHub Actions: matrix `ubuntu-latest`, `windows-latest`, `macos-latest` x Python 3.10 and 3.13: install, `ruff`, `pytest`, build wheel and sdist, check that the wheel contains the `.qm` files and presets.
- [ ] 5.3 Separate job: build the Debian package in a `debian:sid` container and run `lintian`.
- [ ] 5.4 Commit, push, report. STOP.

### Phase 6.0 - Regenerate licensing inventory (from 0.5.7)

- [ ] 6.0.1 Per source file: copyright holder + license line.
- [ ] 6.0.2 Bundled assets (icons, presets.xml, translations) and who is credited.
- [ ] 6.0.3 What `debian/copyright` claims vs reality.
- [ ] 6.0.4 Save raw output to `docs/inventory/6.0_licensing.txt`.
- [ ] 6.0.5 Commit, push, report. STOP.

### Phase 6 - Debian packaging (mentors.debian.net quality)

Rewrite `debian/` from scratch. The current one is from about 2020 (Standards-Version 4.5.0, compat 12, `setup.py install`, another person's maintainer address, inaccurate copyright text).

- [ ] 6.1 `debian/control`: Source `ffmulticonverter`, Section `utils`, Priority `optional`, Maintainer as in section 1, `Standards-Version: 4.7.4` (current Debian Policy; VERIFY), `Rules-Requires-Root: no`, Build-Depends `debhelper-compat (= 13)` (or the newest stable level; VERIFY), `dh-sequence-python3`, `pybuild-plugin-pyproject`, `python3-all`, `python3-setuptools`, `qt6-l10n-tools`, and the test dependencies (`python3-pytest`, `python3-pytestqt`, `python3-pyqt6`, `python3-pymupdf`, `python3-pil`). `Testsuite: autopkgtest-pkg-pybuild`. `Vcs-Git`, `Vcs-Browser`, `Homepage` from the repository URL. Binary: `Architecture: all`; Depends `${python3:Depends}`, `${misc:Depends}`, `python3-pyqt6`, `python3-pymupdf`, `python3-pil`; Recommends/Suggests for ffmpeg, imagemagick and the LibreOffice components that provide `soffice` (justify each choice). NO unoconv anywhere. Good extended description.
- [ ] 6.2 `debian/rules`: `dh $@ --buildsystem=pybuild`; translations compiled at build time; no network; reproducible; no `__pycache__` leftovers.
- [ ] 6.3 `debian/copyright` (DEP-5), accurate per file/directory: Ilias Stamatis (original), coolshou, Washington Indacochea Delgado (Windows port and later work), translators, icons, presets. GPL-3+ with the correct `/usr/share/common-licenses/GPL-3` reference. Run `licensecheck` (or equivalent) and report every file with unknown or incompatible license. Ship nothing that is not DFSG-free.
- [ ] 6.4 `debian/changelog`: one new entry `Initial release. (Closes: #ITP_BUG_NUMBER)`, UNRELEASED -> unstable; drop the old foreign changelog and NEWS.
- [ ] 6.5 `debian/watch` (GitHub releases), `debian/upstream/metadata` (DEP-12), `debian/source/format` `3.0 (quilt)`, `debian/ffmulticonverter.install` (desktop file, icons, metainfo), `debian/ffmulticonverter.manpages`, `debian/salsa-ci.yml`, `debian/tests/control` (autopkgtest running the offscreen smoke tests). No maintainer scripts unless required. Lintian overrides only when justified and commented.
- [ ] 6.6 Man page `man/ffmulticonverter.1`: options, environment variables (`FFMC_LANG`), files, see also.
- [ ] 6.7 `docs/DEBIAN_PACKAGING.md`: exact workflow for the maintainer: gbp layout (`upstream/latest`, `debian/latest`), signed tag and tarball, building in sbuild/cowbuilder (or `docker run debian:sid` on Windows), `lintian -EvIL +pedantic --profile debian`, `lintian-brush`, `uscan --report`, `autopkgtest`, `check-all-the-things`, `reportbug` for the ITP (ready-to-use ITP text), GPG key creation/upload steps (to do later), mentors.debian.net upload with `dput`, and an RFS bug text template in English.
- [ ] 6.8 If Debian tools are not available in the agent's environment, write everything and list the commands marked **NOT VERIFIED**; the maintainer will report the results.
- [ ] 6.9 Commit, push, report. STOP.

### Phase 7 - Documentation and final report

- [ ] 7.1 `README.md` (English) and a Spanish version consistent with the existing ES docs: install on Windows/Linux/macOS, requirements, run from source, build translations, supported-platform table, contributing, license.
- [ ] 7.2 CHANGELOG/NEWS entry: PyQt6 port, unoconv removal, config-directory migration.
- [ ] 7.3 Final report: per phase what changed, open risks, everything NOT VERIFIED, exact next steps for the maintainer (GPG key, ITP, mentors upload, sponsor search, call for a macOS tester, merge of `pyqt6-modernization` into `master`).

## 7. Global acceptance checklist (the project is done when all are true)

- [ ] No `PyQt5` reference remains outside `source_legacy/`.
- [ ] The program starts and converts audio/video, images, documents and PDF-to-images on Windows 10, with real output shown.
- [ ] No `unoconv` reference remains; LibreOffice conversion works through the platform backend.
- [ ] One `ProgressDialog`; cancel kills the whole process tree; no zombie processes.
- [ ] `tools/i18n.py check` reports 0 missing in all 22 languages; "Convert to:" is translated in the Documents tab.
- [ ] CI is green on Ubuntu, Windows and macOS.
- [ ] `debian/` is lintian-clean (verified, or listed as NOT VERIFIED with commands).
- [ ] `docs/PLATFORMS.md` and `docs/DEBIAN_PACKAGING.md` exist and are accurate.

## 8. Progress log

The agent appends one line per finished phase here (date, phase, commit hash, short note).

- Phase 0 - inventory written (needs completion in Phase 0.5).
