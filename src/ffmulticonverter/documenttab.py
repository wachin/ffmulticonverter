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

import os
import sys
import shutil

from PyQt5.QtWidgets import (
    QWidget, QLabel, QComboBox, QMessageBox, QCheckBox, QSpinBox,
    QSlider, QPushButton, QProgressBar, QVBoxLayout, QHBoxLayout
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal

from ffmulticonverter import utils
from ffmulticonverter import config


class ValidationError(Exception):
    pass


class PdfSplitWorker(QThread):
    progress_signal = pyqtSignal(int, int)  # (done, total)
    finished_signal = pyqtSignal(int, int, str, list, int)  # (ok_count, total_count, target_folder, errors, skipped)

    def __init__(self, pdf_files, output_dir, orig_dir, fmt, dpi, quality, overwrite_existing, non_pdf_count=0):
        super(PdfSplitWorker, self).__init__()
        self.pdf_files = pdf_files
        self.output_dir = output_dir
        self.orig_dir = orig_dir
        self.fmt = fmt
        self.dpi = dpi
        self.quality = quality
        self.overwrite_existing = overwrite_existing
        self.non_pdf_count = non_pdf_count
        self.cancel_requested = False

    def cancel(self):
        self.cancel_requested = True

    def run(self):
        total_ok = 0
        total_pages_all = 0
        all_errors = []
        last_folder = ''

        for pdf_file in self.pdf_files:
            if self.cancel_requested:
                all_errors.append("Cancelled by user")
                break

            clean_pdf = pdf_file.strip('"').strip("'")
            if self.orig_dir:
                out_dir = os.path.dirname(clean_pdf) or os.getcwd()
            else:
                out_dir = self.output_dir

            def cb(done, total):
                self.progress_signal.emit(total_ok + done, total_pages_all + total)

            ok_count, total_count, target_folder, errors = utils.pdf_pages_to_images(
                clean_pdf, out_dir, self.fmt, self.dpi, self.quality,
                progress_cb=cb, cancel_flag=lambda: self.cancel_requested,
                overwrite_existing=self.overwrite_existing
            )

            total_ok += ok_count
            total_pages_all += total_count
            if target_folder:
                last_folder = target_folder
            all_errors.extend(errors)

            # Also copy/save the source PDF into the target output folder if not using original dir
            if not self.orig_dir and os.path.exists(clean_pdf) and os.path.exists(target_folder):
                try:
                    pdf_basename = os.path.basename(clean_pdf)
                    dest_pdf_path = os.path.join(target_folder, pdf_basename)
                    if os.path.abspath(clean_pdf) != os.path.abspath(dest_pdf_path):
                        shutil.copy2(clean_pdf, dest_pdf_path)
                except Exception as e:
                    all_errors.append("Could not copy source PDF: {0}".format(str(e)))

        self.finished_signal.emit(total_ok, total_pages_all, last_folder, all_errors, self.non_pdf_count)


class DocumentTab(QWidget):
    def __init__(self, parent):
        self.parent = parent
        super(DocumentTab, self).__init__(parent)
        self.name = 'Documents'
        self.formats = config.document_formats
        self.input_formats = config.document_formats
        self.cached_pdf_files = []
        self.total_pdf_pages = 0
        self.last_output_folder = None
        self.worker = None
        self.pdf_split_completed = False
        self.extracted_pages_folder = None

        # Standard document conversion controls (Row 1)
        self.convertQL = QLabel(self.tr('Convert to:'))
        self.extQCB = QComboBox()

        standard_layout = QHBoxLayout()
        standard_layout.addWidget(self.convertQL)
        standard_layout.addWidget(self.extQCB, 1)

        # Multi-page PDF to image conversion controls (Row 2)
        self.pdf_split_chb = QCheckBox(self.tr('Convert multi-page PDF to:'))
        self.pdf_split_chb.setEnabled(False)

        self.pdf_split_extQCB = QComboBox()
        pdf_formats = getattr(config, 'pdf_split_formats', ['png', 'jpg', 'webp', 'tiff', 'bmp', 'gif', 'ppm'])
        self.pdf_split_extQCB.addItems(pdf_formats)
        self.pdf_split_extQCB.setEnabled(False)

        row2_layout = QHBoxLayout()
        row2_layout.addWidget(self.pdf_split_chb)
        row2_layout.addWidget(self.pdf_split_extQCB, 1)

        # Sub-options container widget
        self.pdf_container = QWidget()
        self.pdf_container.setVisible(False)

        container_layout = QVBoxLayout()
        container_layout.setContentsMargins(0, 0, 0, 0)

        # PDF info label
        self.pdf_pages_label = QLabel('')
        container_layout.addWidget(self.pdf_pages_label)

        # Resolution row: Preset combo + SpinBox + unit + live pixel hint
        res_layout = QHBoxLayout()
        dpi_preset_label = QLabel(self.tr('Resolution:'))
        self.dpi_combo = QComboBox()
        self.dpi_combo.addItem(self.tr('Screen - 72 DPI'), 72)
        self.dpi_combo.addItem(self.tr('Low - 100 DPI'), 100)
        self.dpi_combo.addItem(self.tr('Medium - 150 DPI'), 150)
        self.dpi_combo.addItem(self.tr('High - 300 DPI (default)'), 300)
        self.dpi_combo.addItem(self.tr('Very high - 600 DPI'), 600)
        self.dpi_combo.addItem(self.tr('Custom'), None)
        self.dpi_combo.setCurrentIndex(3)

        self.dpiQSB = QSpinBox()
        self.dpiQSB.setRange(72, 600)
        self.dpiQSB.setValue(300)
        self.dpiQSB.setSingleStep(25)
        dpi_unit_label = QLabel('DPI')

        self.dpi_hint_label = QLabel('')

        res_layout.addWidget(dpi_preset_label)
        res_layout.addWidget(self.dpi_combo)
        res_layout.addWidget(self.dpiQSB)
        res_layout.addWidget(dpi_unit_label)
        res_layout.addWidget(self.dpi_hint_label, 1)

        container_layout.addLayout(res_layout)

        # Quality row: slider + value display
        quality_layout = QHBoxLayout()
        self.quality_label = QLabel(self.tr('Quality:'))
        self.quality_slider = QSlider(Qt.Horizontal)
        self.quality_slider.setRange(1, 100)
        self.quality_slider.setValue(95)
        self.quality_val_label = QLabel('95')

        quality_layout.addWidget(self.quality_label)
        quality_layout.addWidget(self.quality_slider, 1)
        quality_layout.addWidget(self.quality_val_label)

        container_layout.addLayout(quality_layout)

        # Separate pages row: button + progress bar
        sep_layout = QHBoxLayout()
        self.separate_btn = QPushButton(self.tr('Separate pages'))
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)

        sep_layout.addWidget(self.separate_btn)
        sep_layout.addWidget(self.progress_bar, 1)

        container_layout.addLayout(sep_layout)

        # Convert all pages row
        convert_all_layout = QHBoxLayout()
        self.convert_all_btn = QPushButton(self.tr('Convert all {0} PDF pages').format(self.total_pdf_pages))
        self.convert_all_btn.setEnabled(False)
        self.convert_all_btn.setVisible(False)
        convert_all_layout.addWidget(self.convert_all_btn)
        convert_all_layout.addStretch()
        container_layout.addLayout(convert_all_layout)

        # Status line + Open output folder button
        status_layout = QHBoxLayout()
        self.status_label = QLabel(self.tr('Ready'))
        self.status_label.setTextInteractionFlags(Qt.TextSelectableByMouse | Qt.TextSelectableByKeyboard)
        self.open_folder_btn = QPushButton(self.tr('Open output folder'))
        self.open_folder_btn.setVisible(False)

        status_layout.addWidget(self.status_label, 1)
        status_layout.addWidget(self.open_folder_btn)

        container_layout.addLayout(status_layout)

        self.pdf_container.setLayout(container_layout)

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.addLayout(standard_layout)
        main_layout.addSpacing(5)
        main_layout.addLayout(row2_layout)
        main_layout.addWidget(self.pdf_container)
        main_layout.addStretch()

        self.setLayout(main_layout)

        # Set tooltips
        tip_dpi = self.tr('Higher DPI = sharper but larger files and slower conversion')
        self.dpi_combo.setToolTip(tip_dpi)
        self.dpiQSB.setToolTip(tip_dpi)
        self.pdf_split_extQCB.setToolTip(self.tr('PNG is lossless; JPG and WebP support quality adjustment'))
        self.quality_slider.setToolTip(self.tr('Quality setting only affects lossy formats (JPG, WebP)'))

        # Connect signals
        self.pdf_split_chb.toggled.connect(self._on_pdf_split_toggled)
        self.pdf_split_extQCB.currentIndexChanged.connect(self._on_pdf_split_format_changed)
        self.dpi_combo.currentIndexChanged.connect(self._on_dpi_combo_changed)
        self.dpiQSB.valueChanged.connect(self._on_dpi_spinbox_changed)
        self.quality_slider.valueChanged.connect(lambda v: self.quality_val_label.setText(str(v)))
        self.separate_btn.clicked.connect(self.start_pdf_split)
        self.convert_all_btn.clicked.connect(self.convert_all_pages)
        self.open_folder_btn.clicked.connect(self._on_open_folder_clicked)

        self._on_pdf_split_format_changed(self.pdf_split_extQCB.currentIndex())

    def _on_pdf_split_toggled(self, checked):
        """Enable/disable PDF split controls and greys out standard convert row when checked."""
        self.convertQL.setEnabled(not checked)
        self.extQCB.setEnabled(not checked)

        self.pdf_split_extQCB.setEnabled(checked)
        self.pdf_container.setVisible(checked)

        self.pdf_split_completed = False

        if checked:
            self.separate_btn.setEnabled(True)
            self.convert_all_btn.setVisible(True)
            self.convert_all_btn.setEnabled(False)
            self.convert_all_btn.setText(
                self.tr('Convert all {0} PDF pages').format(self.total_pdf_pages)
            )
            # Phase 1: Separate pages button blinks, convert_all_btn disabled
            if hasattr(self.parent, 'pdf_blink_timer'):
                if not self.parent.pdf_blink_timer.isActive():
                    self.parent.pdf_blink_timer.start()
        else:
            # Reset the two-step PDF workflow
            self.separate_btn.setEnabled(True)
            self.separate_btn.setStyleSheet('')
            self.convert_all_btn.setVisible(False)
            self.convert_all_btn.setEnabled(False)
            self.convert_all_btn.setStyleSheet('')
            if hasattr(self.parent, 'pdf_blink_timer'):
                self.parent.pdf_blink_timer.stop()
                self.parent.pdf_blink_state = False

        if hasattr(self.parent, 'update_pdf_split_button_state'):
            self.parent.update_pdf_split_button_state()

    def _on_pdf_split_format_changed(self, index=0):
        """Enable quality slider only for lossy image formats (jpg, webp)."""
        fmt = self.pdf_split_extQCB.currentText().lower()
        is_lossy = fmt in ('jpg', 'jpeg', 'webp')
        self.quality_label.setEnabled(is_lossy)
        self.quality_slider.setEnabled(is_lossy)
        self.quality_val_label.setEnabled(is_lossy)

    def _on_dpi_combo_changed(self, index):
        dpi_val = self.dpi_combo.itemData(index)
        if dpi_val is not None:
            self.dpiQSB.blockSignals(True)
            self.dpiQSB.setValue(dpi_val)
            self.dpiQSB.blockSignals(False)
            self._update_dpi_hint()

    def _on_dpi_spinbox_changed(self, val):
        found_idx = -1
        for i in range(self.dpi_combo.count()):
            if self.dpi_combo.itemData(i) == val:
                found_idx = i
                break
        if found_idx != -1:
            self.dpi_combo.blockSignals(True)
            self.dpi_combo.setCurrentIndex(found_idx)
            self.dpi_combo.blockSignals(False)
        else:
            self.dpi_combo.blockSignals(True)
            self.dpi_combo.setCurrentIndex(5)  # Custom
            self.dpi_combo.blockSignals(False)

        self._update_dpi_hint()

    def _update_dpi_hint(self):
        dpi = self.dpiQSB.value()
        if self.cached_pdf_files:
            first_pdf = self.cached_pdf_files[0]
            try:
                import fitz
                with fitz.open(first_pdf) as doc:
                    if not doc.is_encrypted and len(doc) > 0:
                        rect = doc[0].rect
                        w_px = int(rect.width / 72.0 * dpi)
                        h_px = int(rect.height / 72.0 * dpi)
                        self.dpi_hint_label.setText("~ {0} x {1} px (first page)".format(w_px, h_px))
                        return
            except Exception:
                pass
        self.dpi_hint_label.setText("")

    def fill_extension_combobox(self, extraformats):
        self.extQCB.clear()
        self.extQCB.addItems(sorted(self.formats + extraformats))

        pdf_formats = getattr(config, 'pdf_split_formats', ['png', 'jpg', 'webp', 'tiff', 'bmp', 'gif', 'ppm'])
        self.pdf_split_extQCB.clear()
        self.pdf_split_extQCB.addItems(pdf_formats)

    def update_for_pdf(self, pdf_files):
        """Update UI state when PDF files are loaded or cleared."""
        self.cached_pdf_files = pdf_files
        self.pdf_split_completed = False
        self.extracted_pages_folder = None

        if not pdf_files:
            self.total_pdf_pages = 0
            self.pdf_split_chb.setEnabled(False)
            if self.pdf_split_chb.isChecked():
                self.pdf_split_chb.setChecked(False)
            self.pdf_pages_label.setText('')
            self._update_dpi_hint()
            if hasattr(self.parent, 'update_pdf_split_button_state'):
                self.parent.update_pdf_split_button_state()
            return

        self.pdf_split_chb.setEnabled(True)

        total_pages = 0
        readable_pdfs = 0
        unreadable_pdfs = 0
        first_pdf_info = ""

        for pdf_file in pdf_files:
            try:
                import fitz
                with fitz.open(pdf_file) as doc:
                    if doc.is_encrypted or doc.needs_pass:
                        unreadable_pdfs += 1
                    else:
                        pages = len(doc)
                        total_pages += pages
                        readable_pdfs += 1
                        if not first_pdf_info:
                            first_pdf_info = "{0} - {1} pages".format(os.path.basename(pdf_file), pages)
            except Exception:
                unreadable_pdfs += 1

        self.total_pdf_pages = total_pages

        if len(pdf_files) == 1:
            if readable_pdfs == 1:
                self.pdf_pages_label.setText(self.tr('PDF info: {0}').format(first_pdf_info))
            else:
                self.pdf_pages_label.setText(
                    self.tr('PDF info: {0} - password protected / cannot be read').format(os.path.basename(pdf_files[0]))
                )
        else:
            if unreadable_pdfs == 0:
                self.pdf_pages_label.setText(
                    self.tr('PDF info: {0} PDFs - {1} pages in total').format(len(pdf_files), total_pages)
                )
            else:
                self.pdf_pages_label.setText(
                    self.tr('PDF info: {0} PDFs ({1} unreadable) - {2} pages in total').format(
                        len(pdf_files), unreadable_pdfs, total_pages
                    )
                )

        self._update_dpi_hint()
        if hasattr(self.parent, 'update_pdf_split_button_state'):
            self.parent.update_pdf_split_button_state()

    def get_pdf_split_options(self):
        """Get current PDF split options."""
        is_active = self.pdf_split_chb.isChecked() and self.pdf_split_chb.isEnabled()
        return {
            'enabled': is_active,
            'format': self.pdf_split_extQCB.currentText() if is_active else 'png',
            'dpi': self.dpiQSB.value() if is_active else 300,
            'quality': self.quality_slider.value() if is_active else 95
        }

    def ok_to_continue(self):
        """Check requirements before starting conversion."""
        if self.pdf_split_chb.isChecked() and self.pdf_split_chb.isEnabled():
            try:
                import fitz
            except ImportError:
                QMessageBox.warning(
                    self, 'FF Multi Converter - ' + self.tr('Error!'),
                    self.tr('PyMuPDF (pymupdf) is not installed! Please install it to convert multi-page PDFs to images.')
                )
                return False
            try:
                from PIL import Image
            except ImportError:
                QMessageBox.warning(
                    self, 'FF Multi Converter - ' + self.tr('Error!'),
                    self.tr('Pillow is not installed! Please install it to convert multi-page PDFs to images.')
                )
                return False

            # High resolution megapixel warning check (>100 megapixels per page)
            dpi = self.dpiQSB.value()
            if self.cached_pdf_files:
                first_pdf = self.cached_pdf_files[0]
                try:
                    import fitz
                    with fitz.open(first_pdf) as doc:
                        if not doc.is_encrypted and len(doc) > 0:
                            rect = doc[0].rect
                            w_px = int(rect.width / 72.0 * dpi)
                            h_px = int(rect.height / 72.0 * dpi)
                            megapixels = (w_px * h_px) / 1000000.0
                            if megapixels > 100.0:
                                reply = QMessageBox.question(
                                    self,
                                    'FF Multi Converter - ' + self.tr('High Resolution Warning'),
                                    self.tr('The chosen DPI will result in ~{0:.1f} megapixels per page ({1}x{2} px).\n'
                                            'This may take a long time or use significant memory. Continue?').format(megapixels, w_px, h_px),
                                    QMessageBox.Yes | QMessageBox.No
                                )
                                if reply != QMessageBox.Yes:
                                    return False
                except Exception:
                    pass
            return True

        # Standard document converter checks
        if getattr(self.parent, 'doc_converter', 'unoconv') == 'unoconv':
            if not getattr(self.parent, 'unoconv', None):
                QMessageBox.warning(self, 'FF Multi Converter - ' + self.tr('Error!'),
                        self.tr('unoconv is not installed!'))
                return False
        elif not getattr(self.parent, 'soffice', None):
            QMessageBox.warning(self, 'FF Multi Converter - ' + self.tr('Error!'),
                    self.tr('LibreOffice (soffice) is not available in PATH!'))
            return False

        return True

    def start_pdf_split(self):
        """Start multi-page PDF page separation in worker QThread."""
        if not self.ok_to_continue():
            return

        if hasattr(self.parent, 'origQCB') and hasattr(self.parent, 'toQLE'):
            orig_dir = self.parent.origQCB.isChecked()
            out_dir = self.parent.toQLE.text()
            if not orig_dir and not out_dir:
                QMessageBox.warning(self, 'FF Multi Converter - ' + self.tr('Error!'),
                                    self.tr('You must choose an output folder!'))
                return
            if not orig_dir and not os.path.exists(out_dir):
                QMessageBox.warning(self, 'FF Multi Converter - ' + self.tr('Error!'),
                                    self.tr('Output folder does not exists!'))
                return
        else:
            orig_dir = False
            out_dir = os.getcwd()

        pdf_files = [f for f in getattr(self.parent, 'fnames', []) if f.lower().endswith('.pdf')]
        if not pdf_files:
            QMessageBox.warning(self, 'FF Multi Converter - ' + self.tr('Error!'),
                                self.tr('No PDF files found in conversion list!'))
            return

        non_pdf_count = len(getattr(self.parent, 'fnames', [])) - len(pdf_files)

        self.separate_btn.setEnabled(False)
        self.progress_bar.setValue(0)
        self.status_label.setText(self.tr('Separating pages...'))
        self.status_label.setStyleSheet('')

        # Blink the separate button while separating pages
        if hasattr(self.parent, '_toggle_pdf_button_blink'):
            if not self.parent.pdf_blink_timer.isActive():
                self.parent.pdf_blink_timer.start()
        if not self.parent.pdf_blink_timer.isActive():
            pass

        fmt = self.pdf_split_extQCB.currentText()
        dpi = self.dpiQSB.value()
        quality = self.quality_slider.value()
        overwrite = getattr(self.parent, 'overwrite_existing', True)

        self.worker = PdfSplitWorker(pdf_files, out_dir, orig_dir, fmt, dpi, quality, overwrite, non_pdf_count)
        self.worker.progress_signal.connect(self._on_split_progress)
        self.worker.finished_signal.connect(self._on_split_finished)
        self.worker.start()

    def _on_split_progress(self, done, total):
        if total > 0:
            val = int((done / float(total)) * 100)
            self.progress_bar.setValue(val)
            self.status_label.setText(self.tr('Separating {0}/{1}...').format(done, total))

    def _on_split_finished(self, ok_count, total_count, target_folder, errors, non_pdf_skipped=0):
        self.progress_bar.setValue(100)
        self.update_split_results(ok_count, total_count, target_folder, errors, non_pdf_skipped)

        # After separation is done, enable the convert-all button and start its blinking
        if ok_count == total_count and total_count > 0 and len(errors) == 0:
            self.separate_btn.setEnabled(True)
            self.separate_btn.setStyleSheet('')
            self.convert_all_btn.setVisible(True)
            self.convert_all_btn.setEnabled(True)
            self.pdf_split_completed = True
            self.extracted_pages_folder = target_folder

            # Update convert all button label
            self.convert_all_btn.setText(self.tr('Convert all {0} PDF pages').format(total_count))
            if hasattr(self.parent, '_toggle_pdf_button_blink'):
                if not self.parent.pdf_blink_timer.isActive():
                    self.parent.pdf_blink_timer.start()
        else:
            self.separate_btn.setEnabled(True)
            self.separate_btn.setStyleSheet('')
            self.convert_all_btn.setVisible(False)
            self.convert_all_btn.setEnabled(False)
            self.convert_all_btn.setStyleSheet('')
            if hasattr(self.parent, 'pdf_blink_timer'):
                self.parent.pdf_blink_timer.stop()
                self.parent.pdf_blink_state = False

    def update_split_results(self, ok_count, total_count, target_folder, errors, non_pdf_skipped=0):
        skipped_str = self.tr(' ({0} non-PDF files skipped)').format(non_pdf_skipped) if non_pdf_skipped > 0 else ''

        if ok_count == total_count and total_count > 0 and len(errors) == 0:
            self.last_output_folder = target_folder
            self.open_folder_btn.setVisible(True)
            self.open_folder_btn.setEnabled(True)
            display_path = self._shorten_path_for_display(target_folder)
            self.status_label.setText(
                self.tr('OK: {0} of {1} pages saved in: {2}{3}').format(ok_count, total_count, display_path, skipped_str)
            )
            self.status_label.setToolTip(target_folder)
            self.status_label.setStyleSheet('color: green; font-weight: bold;')
        else:
            err_msg = errors[0] if errors else self.tr('Unknown error')
            if target_folder:
                self.last_output_folder = target_folder
                self.open_folder_btn.setVisible(True)
                self.open_folder_btn.setEnabled(True)
            display_path = self._shorten_path_for_display(target_folder) if target_folder else ''
            self.status_label.setText(
                self.tr('Error: {0} of {1} pages saved. {2}{3}').format(ok_count, total_count, err_msg, skipped_str)
            )
            self.status_label.setToolTip(target_folder if target_folder else '')
            self.status_label.setStyleSheet('color: red; font-weight: bold;')

    def _shorten_path_for_display(self, path, max_len=70):
        """Truncate a long file path for display, keeping start and end."""
        if not path or len(path) <= max_len:
            return path
        half = (max_len - 3) // 2
        return '{0}...{1}'.format(path[:half], path[-half:])

    def convert_all_pages(self):
        """Final step of PDF multi-page conversion."""
        if not self.pdf_split_completed:
            # If separation hasn't run yet, run it
            self.start_pdf_split()
            return

        # Stop blinking timers and clear styles
        if hasattr(self.parent, 'pdf_blink_timer'):
            self.parent.pdf_blink_timer.stop()
            self.parent.pdf_blink_state = False

        self.separate_btn.setStyleSheet('')
        self.convert_all_btn.setStyleSheet('')

        total = self.total_pdf_pages
        folder = self.extracted_pages_folder or self.last_output_folder
        display_folder = self._shorten_path_for_display(folder)
        self.status_label.setText(
            self.tr('Successfully converted all {0} PDF pages! Saved in: {1}').format(total, display_folder)
        )
        self.status_label.setToolTip(folder)
        self.status_label.setStyleSheet('color: green; font-weight: bold;')
        self.open_folder_btn.setVisible(True)
        self.open_folder_btn.setEnabled(True)

        QMessageBox.information(
            self,
            'FF Multi Converter',
            self.tr('Successfully converted all {0} PDF pages to images!\nSaved in:\n{1}').format(total, folder)
        )

    def _on_open_folder_clicked(self):
        if self.last_output_folder and os.path.exists(self.last_output_folder):
            folder = self.last_output_folder
            if sys.platform.startswith('win'):
                os.startfile(folder)
            elif sys.platform.startswith('darwin'):
                import subprocess
                subprocess.Popen(['open', folder])
            else:
                import subprocess
                subprocess.Popen(['xdg-open', folder])
