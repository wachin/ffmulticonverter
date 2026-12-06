# Copyright (C) 2011-2016 Ilias Stamatis <stamatis.iliass@gmail.com>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

"""
Various useful functions.
"""

import os
import shutil
import re
import sys
import shlex
import subprocess
import time

from PyQt5.QtCore import pyqtSignal, QSize, Qt, QSettings
from PyQt5.QtWidgets import (
    QAction, QLayout, QLineEdit, QListWidget, QListWidgetItem, QMenu,
    QSpacerItem, QWidget, QHBoxLayout, QVBoxLayout, QGridLayout
)


def duration_in_seconds(duration):
    """
    Return the number of seconds of duration, an integer.
    Duration is a string of type hh:mm:ss.ts
    """
    duration = duration.split('.')[0] # get rid of milliseconds
    hours, mins, secs = [int(i) for i in duration.split(':')]
    return secs + (hours * 3600) + (mins * 60)


def is_installed(program):
    """
    Return an absolute path to *program* if it can be executed, else ''.

    If *program* is a path, verify that it exists. Otherwise search PATH using
    the platform rules, including PATHEXT on Windows.
    """
    program = os.path.expanduser(program)
    if os.path.isabs(program) or os.path.dirname(program):
        if os.path.isfile(program):
            return os.path.abspath(program)
        return ''

    return shutil.which(program) or ''


def start_office_listener():
    """
    Start a openoffice/libreoffice listener.
    We need an open office listener in order to make convertions with unoconv.
    """
    if sys.platform.startswith('win'):
        return

    if not is_installed('unoconv'):
        return

    # note: we cannot kill the listener with p.kill() as it is a spawned process
    # the office listener remains open even after program's termination
    p = subprocess.Popen(shlex.split("unoconv --listener"))
    while p.poll() is not None:
        time.sleep(0.1)
    time.sleep(1) # wait for listener to setup correctly


def find_presets_file(fname, lookup_dirs, lookup_virtenv):
    """
    The default presets.xml could be stored in different locations depending on different Linux distributions.
    Search for this file on each possible directory to which user
    specific data files could be stored.

    Keyword arguments:
    fname          -- file name
    lookup_dirs    -- list of the directories to search for fname
    lookup_virtent -- directory to search for fname in virtualenv

    Return the path of the file if found, else an empty string.
    """
    # Windows-specific presets lookup (checked before common dirs)
    if sys.platform.startswith('win'):
        from ffmulticonverter.windows import (
            get_windows_presets_path, is_windows
        )
        if is_windows():
            windows_path = get_windows_presets_path()
            if windows_path and os.path.isfile(windows_path):
                return windows_path

    possible_dirs = os.environ.get(
            "XDG_DATA_DIRS", ":".join(lookup_dirs)
            ).split(":")
    # for virtualenv installations
    posdir = os.path.realpath(
            os.path.join(os.path.dirname(sys.argv[0]), '..', lookup_virtenv))
    if not posdir in possible_dirs:
        possible_dirs.append(posdir)

    for _dir in possible_dirs:
        _file = os.path.join(_dir, 'ffmulticonverter/' + fname)
        if os.path.exists(_file):
            return _file

    # when program is not installed or running from test_dialogs.py
    return os.path.dirname(os.path.realpath(__file__)) + '/../share/' + fname


def create_paths_list(
    files_list, ext_to, prefix, suffix, output, orig_dir,
    overwrite_existing
):
    """
    Create and return a list with dicts.
    Each dict will have only one key and one corresponding value.
    Key will be a file to be converted and it's value will be the name
    of the new converted file.

    Example list:
    [{"/foo/bar.png" : "/foo/bar.bmp"}, {"/f/bar2.png" : "/f/bar2.bmp"}]

    Keyword arguments:
    files_list -- list with files to be converted
    ext_to     -- the extension to which each file must be converted to
    prefix     -- string that will be added as a prefix to all filenames
    suffix     -- string that will be added as a suffix to all filenames
    output     -- the output folder
    orig_dir   -- if True, each file will be saved at its original directory
                  else, files will be saved at output
    overwrite_existing -- if False, a '~' will be added as prefix to
                          filenames
    """
    assert ext_to.startswith('.'), 'ext_to must start with a dot (.)'

    conversion_list = []
    dummy = []

    for _file in files_list:
        _dir, name = os.path.split(_file)
        y = prefix + os.path.splitext(name)[0] + suffix + ext_to

        if orig_dir:
            y = _dir + '/' + y
        else:
            y = output + '/' + y

        if not overwrite_existing:
            while os.path.exists(y) or y in dummy:
                _dir2, _name2 = os.path.split(y)
                y = _dir2 + '/~' + _name2

        dummy.append(y)
        # Add quotations to paths in order to avoid error in special
        # cases such as spaces or special characters.
        _file = '"' + _file + '"'
        y = '"' + y + '"'

        _dict = {}
        _dict[_file] = y
        conversion_list.append(_dict)

    return conversion_list


def update_cmdline_text(command, _filter, regex, add, gindex1, gindex2):
    """
    Update and return the command line text by adding, removing or edditing a
    ffmpeg filter based on the given regular expression.

    Keyword arguments:
    command  -- initial command text (string)
    _filter  -- ffmpeg filter to add or edit in command (string)
    regex    -- regex to search in command
    add      -- if True, add filter to command, else filter must be removed
    gindex1  -- group index of the first group before filter group in regex
    gindex2  -- group index of the first group after filter group in regex
    """
    regex2 = r'(-vf "[^"]*)"'
    regex3 = r'-vf +([^ ]+)'

    search = re.search(regex, command)
    if search:
        if add:
            command = re.sub(
                    regex,
                    r'\{0}{1}\{2}'.format(gindex1+1, _filter, gindex2+1),
                    command
                    )
        else:
            group1 = search.groups()[gindex1].strip()
            group2 = search.groups()[gindex2].strip()
            if group1 and group2:
                # the filter is between 2 other filters
                # remove it and leave a comma
                command = re.sub(regex, ',', command)
            else:
                # remove filter
                command = re.sub(regex, _filter, command)
                # add a space between -vf and filter if needed
                command = re.sub(r'-vf([^ ])', r'-vf \1', command)
                if not group1 and not group2:
                    # remove -vf option
                    command = re.sub(r'-vf *("\s*"){0,1}', '', command)
    elif re.search(regex2, command):
        command = re.sub(regex2, r'\1,{0}"'.format(_filter), command)
    elif re.search(regex3, command):
        command = re.sub(regex3, r'-vf "\1,{0}"'.format(_filter), command)
    elif _filter:
        command += ' -vf "' + _filter + '"'

    return re.sub(' +', ' ', command).strip()


#######################################################################
# Useful pyqt-related functions to automate some parts of ui creation.
#######################################################################

def add_to_layout(layout, *items):
    """Add items to QVBox and QHBox layouts easily.

    Keyword arguments:
    layout -- a layout object (QVBoxLayout or QHBoxLayout) or a string
              if "v" or "h" create a QVBox or QHBox respectively
    *items -- list with items to be added

    Returns the layout (either the input layout or the newly created one)
    """
    if isinstance(layout, str):
        if layout == "v":
            layout = QVBoxLayout()
        elif layout == "h":
            layout = QHBoxLayout()
        else:
            raise TypeError("Invalid layout!")

    for item in items:
        if isinstance(item, QWidget):
            layout.addWidget(item)
        elif isinstance(item, QLayout):
            layout.addLayout(item)
        elif isinstance(item, QSpacerItem):
            layout.addItem(item)
        elif item is None:
            layout.addStretch()
        else:
            raise TypeError("Argument of wrong type!")

    return layout


def add_to_grid(*items):
    """Add items to a QGrid layout easily.

    Keyword arguments:
    *items -- list with lists of items to be added.
              items in the same list will be added to the same line of grid.
    """
    layout = QGridLayout()
    # for now it adds only 1 item per cell.
    for x, _list in enumerate(items):
        for y, item in enumerate(_list):
            if isinstance(item, QWidget):
                layout.addWidget(item, x, y)
            elif isinstance(item, QLayout):
                layout.addLayout(item, x, y)
            elif isinstance(item, QSpacerItem):
                layout.addItem(item, x, y)
            elif item is None:
                pass
            else:
                raise TypeError("Argument of wrong type!")
    return layout


def create_action(parent, text, shortcut=None, icon=None, tip=None,
                  triggered=None, toggled=None, context=Qt.WindowShortcut):
    """Create a QAction with the given attributes."""
    action = QAction(text, parent)
    if triggered is not None:
        action.triggered.connect(triggered)
    if toggled is not None:
        action.toggled.connect(toggled)
        action.setCheckable(True)
    if icon is not None:
        action.setIcon( icon )
    if shortcut is not None:
        action.setShortcut(shortcut)
    if tip is not None:
        action.setToolTip(tip)
        action.setStatusTip(tip)
    action.setShortcutContext(context)
    return action


def add_actions(target, actions, insert_before=None):
    """Add actions to menu.

    Keyword arguments:
    target -- menu to add action
    actions -- list with actions to add
    """
    previous_action = None
    target_actions = list(target.actions())
    if target_actions:
        previous_action = target_actions[-1]
        if previous_action.isSeparator():
            previous_action = None
    for action in actions:
        if (action is None) and (previous_action is not None):
            if insert_before is None:
                target.addSeparator()
            else:
                target.insertSeparator(insert_before)
        elif isinstance(action, QMenu):
            if insert_before is None:
                target.addMenu(action)
            else:
                target.insertMenu(insert_before, action)
        elif isinstance(action, QAction):
            if insert_before is None:
                target.addAction(action)
            else:
                target.insertAction(insert_before, action)
        previous_action = action


def create_LineEdit(maxsize, validator, maxlength):
    """Create a lineEdit with the given attributes.

    Keyword arguments:
    maxsize -- maximum size
    validator -- a QValidator
    maxlength - maximum length

    Returns: QLineEdit
    """
    lineEdit = QLineEdit()
    if maxsize is not None:
        lineEdit.setMaximumSize(QSize(maxsize[0], maxsize[1]))
    if validator is not None:
        lineEdit.setValidator(validator)
    if maxlength is not None:
        lineEdit.setMaxLength(maxlength)
    return lineEdit


######################
# Custom pyqt-related functions to automate some parts of ui creation.
######################

class XmlListItem(QListWidgetItem):
    def __init__(self, text, xml_element, parent=None):
        super(XmlListItem, self).__init__(text, parent)
        self.xml_element = xml_element


class FilesList(QListWidget):
    dropped = pyqtSignal(list)

    def __init__(self, parent=None):
        super(FilesList, self).__init__(parent)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls:
            event.accept()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls:
            event.setDropAction(Qt.CopyAction)
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        if event.mimeData().hasUrls:
            event.setDropAction(Qt.CopyAction)
            event.accept()
            links = []
            for url in event.mimeData().urls():
                links.append(url.toLocalFile())
            self.dropped.emit(links)
        else:
            event.ignore()

#######################################################################
# Remember the last folder used in file dialogs.
#######################################################################

def get_last_folder(key='last_folder'):
    """Get the last folder that was used in a specific file dialog context."""
    settings = QSettings()
    last_folder = settings.value(key, None)
    if last_folder is None:
        from ffmulticonverter import config
        return config.home
    return last_folder


def set_last_folder(folder, key='last_folder'):
    """Save the folder as the last used folder for a specific context."""
    if not folder:
        return
    settings = QSettings()
    settings.setValue(key, folder)


def pdf_pages_to_images(
    pdf_path, out_dir, fmt, dpi, quality, progress_cb=None, cancel_flag=None,
    overwrite_existing=True
):
    """
    Convert multi-page PDF to individual image files using PyMuPDF and Pillow.

    Args:
        pdf_path (str): Input PDF file path.
        out_dir (str): Base destination directory.
        fmt (str): Target image format extension ('png', 'jpg', 'webp', 'tiff', 'bmp', 'gif', 'ppm').
        dpi (int): Rendering DPI resolution (72-600).
        quality (int): Quality value for lossy formats (1-100).
        progress_cb (callable, optional): Callback signature progress_cb(current_page, total_pages).
        cancel_flag (callable or Event, optional): Signal/check if process cancelled.
        overwrite_existing (bool): If False, appends _2, _3 to folder name if exists with files.

    Returns:
        tuple: (ok_count, total_pages, target_dir, errors_list)
    """
    clean_pdf_path = pdf_path.strip('"').strip("'") if isinstance(pdf_path, str) else pdf_path

    if not os.path.isfile(clean_pdf_path):
        return (0, 0, out_dir, ["File does not exist: {0}".format(clean_pdf_path)])

    try:
        import fitz
    except ImportError:
        return (0, 0, out_dir, ["PyMuPDF (fitz) is not installed."])

    try:
        from PIL import Image
    except ImportError:
        Image = None

    try:
        doc = fitz.open(clean_pdf_path)
    except Exception as e:
        return (0, 0, out_dir, ["Could not open PDF: {0}".format(str(e))])

    try:
        if getattr(doc, 'is_encrypted', False) or getattr(doc, 'needs_pass', False):
            return (0, 0, out_dir, ["PDF is password-protected or encrypted."])

        total_pages = len(doc)
        if total_pages == 0:
            return (0, 0, out_dir, ["PDF file contains no pages."])

        pdf_name = os.path.splitext(os.path.basename(clean_pdf_path))[0]
        folder_name = "{0}_pages".format(pdf_name)
        target_dir = os.path.join(out_dir, folder_name)

        if not overwrite_existing:
            candidate = target_dir
            counter = 1
            while os.path.exists(candidate) and os.listdir(candidate):
                counter += 1
                candidate = "{0}_{1}".format(target_dir, counter)
            target_dir = candidate

        os.makedirs(target_dir, exist_ok=True)
        pdf_sub_dir = os.path.join(target_dir, "PDF")
        os.makedirs(pdf_sub_dir, exist_ok=True)

        digits = max(3, len(str(total_pages)))
        fmt_lower = fmt.lower().lstrip('.')
        ok_count = 0
        errors = []

        for page_idx in range(total_pages):
            is_cancelled = False
            if cancel_flag is not None:
                if callable(cancel_flag):
                    is_cancelled = cancel_flag()
                elif hasattr(cancel_flag, 'is_set'):
                    is_cancelled = cancel_flag.is_set()
                elif isinstance(cancel_flag, bool):
                    is_cancelled = cancel_flag
            if is_cancelled:
                errors.append("Conversion cancelled by user")
                break

            try:
                page = doc[page_idx]
                pix = page.get_pixmap(dpi=dpi, alpha=False)

                page_num_str = str(page_idx + 1).zfill(digits)
                filename = "{0}_page_{1}.{2}".format(pdf_name, page_num_str, fmt_lower)
                out_filepath = os.path.join(target_dir, filename)

                if fmt_lower == 'png':
                    pix.save(out_filepath)
                elif fmt_lower in ('jpg', 'jpeg'):
                    saved = False
                    try:
                        pix.save(out_filepath, jpg_quality=quality)
                        saved = True
                    except Exception:
                        pass
                    if not saved:
                        if Image is None:
                            raise RuntimeError("Pillow module is required to save JPG with quality settings.")
                        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                        img.save(out_filepath, format='JPEG', quality=quality)
                else:
                    if Image is None:
                        raise RuntimeError("Pillow module is required to save {0} format.".format(fmt_lower))
                    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                    save_kwargs = {}
                    if fmt_lower == 'webp':
                        save_kwargs['quality'] = quality
                        save_kwargs['format'] = 'WEBP'
                    elif fmt_lower in ('tiff', 'tif'):
                        save_kwargs['format'] = 'TIFF'
                    elif fmt_lower == 'bmp':
                        save_kwargs['format'] = 'BMP'
                    elif fmt_lower == 'gif':
                        save_kwargs['format'] = 'GIF'
                    elif fmt_lower == 'ppm':
                        save_kwargs['format'] = 'PPM'
                    else:
                        save_kwargs['format'] = fmt_lower.upper()
                    img.save(out_filepath, **save_kwargs)

                ok_count += 1

                # Also export each single page as an individual PDF file in the PDF subfolder
                try:
                    single_doc = fitz.open()
                    single_doc.insert_pdf(doc, from_page=page_idx, to_page=page_idx)
                    pdf_page_filename = "{0}_page_{1}.pdf".format(pdf_name, page_num_str)
                    single_pdf_path = os.path.join(pdf_sub_dir, pdf_page_filename)
                    single_doc.save(single_pdf_path)
                    single_doc.close()
                except Exception as pdf_err:
                    errors.append("Page {0} PDF export: {1}".format(page_idx + 1, str(pdf_err)))

            except Exception as err:
                errors.append("Page {0}: {1}".format(page_idx + 1, str(err)))

            if progress_cb:
                progress_cb(page_idx + 1, total_pages)

        return (ok_count, total_pages, target_dir, errors)
    finally:
        doc.close()


