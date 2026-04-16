# @author Cursor
from __future__ import annotations

import os
import shutil
import sys

import cv2
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from .core import ExtractionOptions, extract_signature_image, save_signature_image


def _cv_to_pixmap(image) -> QPixmap:
    if image is None:
        return QPixmap()

    if len(image.shape) == 2:
        h, w = image.shape
        bytes_per_line = w
        q_image = QImage(image.data, w, h, bytes_per_line, QImage.Format_Grayscale8)
        return QPixmap.fromImage(q_image.copy())

    if image.shape[2] == 4:
        rgba = cv2.cvtColor(image, cv2.COLOR_BGRA2RGBA)
        h, w, ch = rgba.shape
        bytes_per_line = ch * w
        q_image = QImage(rgba.data, w, h, bytes_per_line, QImage.Format_RGBA8888)
        return QPixmap.fromImage(q_image.copy())

    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    h, w, ch = rgb.shape
    bytes_per_line = ch * w
    q_image = QImage(rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)
    return QPixmap.fromImage(q_image.copy())


class SignatureExtractorWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Signature Extractor")
        self.resize(1000, 680)

        self.input_path: str | None = None
        self.output_path: str | None = None
        self.temp_output_path: str | None = None
        self.input_preview_source = None
        self.output_preview_source = None

        central = QWidget(self)
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)

        file_row = QHBoxLayout()
        self.path_edit = QLineEdit(self)
        self.path_edit.setPlaceholderText("画像ファイルを選択してください")
        self.path_edit.setReadOnly(True)
        select_button = QPushButton("入力画像を選択", self)
        select_button.clicked.connect(self.select_input_file)
        file_row.addWidget(self.path_edit)
        file_row.addWidget(select_button)
        root_layout.addLayout(file_row)

        options_row = QHBoxLayout()
        self.margin_spin = QSpinBox(self)
        self.margin_spin.setRange(0, 200)
        self.margin_spin.setValue(20)
        self.area_spin = QSpinBox(self)
        self.area_spin.setRange(1, 5000)
        self.area_spin.setValue(30)
        options_row.addWidget(QLabel("余白(px):", self))
        options_row.addWidget(self.margin_spin)
        options_row.addWidget(QLabel("最小ノイズ面積:", self))
        options_row.addWidget(self.area_spin)
        options_row.addStretch(1)

        run_button = QPushButton("透過画像を生成", self)
        run_button.clicked.connect(self.process_image)
        options_row.addWidget(run_button)

        self.save_button = QPushButton("保存", self)
        self.save_button.clicked.connect(self.save_image)
        self.save_button.setEnabled(False)
        options_row.addWidget(self.save_button)
        root_layout.addLayout(options_row)

        preview_row = QHBoxLayout()
        self.input_preview = QLabel("入力プレビュー", self)
        self.output_preview = QLabel("出力プレビュー", self)
        for label in (self.input_preview, self.output_preview):
            label.setAlignment(Qt.AlignCenter)
            label.setMinimumSize(420, 500)
            label.setStyleSheet("border: 1px solid #999; background: #f5f5f5;")
            preview_row.addWidget(label, 1)
        root_layout.addLayout(preview_row)

        self.status_label = QLabel("画像を選択してください。生成画像は一時的に temp フォルダへ保存されます。", self)
        root_layout.addWidget(self.status_label)

    def select_input_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "画像を選択",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.tif *.tiff)",
        )
        if not file_path:
            return

        image = cv2.imread(file_path, cv2.IMREAD_COLOR)
        if image is None:
            QMessageBox.critical(self, "エラー", "画像を読み込めませんでした。")
            return

        self._clear_temp_folder()
        self.input_path = file_path
        self.output_path = None
        self.temp_output_path = None
        self.path_edit.setText(file_path)
        self.input_preview_source = image
        self.output_preview_source = None
        self.save_button.setEnabled(False)
        self._render_previews()
        self.status_label.setText("画像の準備ができました。透過画像を生成してください。")

    def process_image(self):
        if not self.input_path:
            QMessageBox.information(self, "未選択", "先に入力画像を選択してください。")
            return

        options = ExtractionOptions(
            margin=self.margin_spin.value(),
            min_component_area=self.area_spin.value(),
        )

        try:
            self._clear_temp_folder()
            result = extract_signature_image(self.input_path, options=options)
            self.output_preview_source = result
            self.temp_output_path = self._build_temp_output_path(self.input_path)
            save_signature_image(result, self.temp_output_path)
            self.save_button.setEnabled(True)
            self.status_label.setText("生成完了: 保存ボタンから保存先を選択してください。")
            self._render_previews()
        except Exception as exc:
            QMessageBox.critical(self, "処理エラー", str(exc))

    def save_image(self):
        if not self.temp_output_path or not os.path.exists(self.temp_output_path):
            QMessageBox.information(self, "未生成", "先に透過画像を生成してください。")
            return

        suggested_name = os.path.basename(self.temp_output_path)
        save_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存先を選択",
            suggested_name,
            "PNG Images (*.png)",
        )
        if not save_path:
            return

        if not save_path.lower().endswith(".png"):
            save_path += ".png"

        try:
            save_dir = os.path.dirname(save_path)
            if save_dir:
                os.makedirs(save_dir, exist_ok=True)

            shutil.move(self.temp_output_path, save_path)
            self.output_path = save_path
            self.temp_output_path = None
            self.save_button.setEnabled(False)
            self.status_label.setText(f"保存完了: {save_path}")
            self._clear_temp_folder()
        except Exception as exc:
            QMessageBox.critical(self, "保存エラー", str(exc))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._render_previews()

    def _render_previews(self):
        self._set_label_pixmap(self.input_preview, self.input_preview_source)
        self._set_label_pixmap(self.output_preview, self.output_preview_source)

    def _set_label_pixmap(self, label: QLabel, cv_image):
        if cv_image is None:
            label.setPixmap(QPixmap())
            return

        pixmap = _cv_to_pixmap(cv_image)
        if pixmap.isNull():
            return

        label.setPixmap(
            pixmap.scaled(
                label.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation,
            )
        )

    def _build_temp_output_path(self, input_path: str) -> str:
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        return os.path.join("temp", f"{base_name}.png")

    def _clear_temp_folder(self):
        temp_dir = "temp"
        if not os.path.isdir(temp_dir):
            return

        for entry in os.listdir(temp_dir):
            file_path = os.path.join(temp_dir, entry)
            if os.path.isfile(file_path):
                os.remove(file_path)


def run_gui():
    app = QApplication(sys.argv)
    window = SignatureExtractorWindow()
    window.show()
    sys.exit(app.exec())
