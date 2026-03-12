import os
from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QCheckBox,
    QSplitter,
    QSpinBox,
)
from PyQt6.QtCore import Qt, QSettings, QTimer
from PyQt6.QtGui import QKeySequence, QAction

from .canvas import ImageCanvas
from ..utils.image_loader import load_grayscale_image


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GrayPixel Viewer (Windows)")
        self.resize(1150, 800)

        self.settings = QSettings("MyPersonalTools", "GrayPixelTool")
        self.setAcceptDrops(True)

        self.folder_path = ""
        self.image_files = []
        self.current_index = 0
        self.current_image_data = None

        self.init_ui()
        self.init_shortcuts()
        QTimer.singleShot(0, self.load_last_session)

    def init_ui(self):
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.setCentralWidget(self.splitter)

        self.canvas = ImageCanvas()
        self.canvas.file_dropped.connect(self.handle_dropped_path)
        self.canvas.pixel_clicked.connect(self.on_pixel_selected)
        self.splitter.addWidget(self.canvas)

        side_panel = QWidget()
        side_layout = QVBoxLayout(side_panel)
        side_layout.setContentsMargins(10, 10, 10, 10)
        self.splitter.addWidget(side_panel)

        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 0)
        self.splitter.setSizes([850, 300])

        self.lbl_status = QLabel("Ready")
        self.lbl_status.setWordWrap(True)
        self.lbl_status.setStyleSheet("color: #666;")
        side_layout.addWidget(self.lbl_status)

        btn_open = QPushButton("打开文件夹")
        btn_open.clicked.connect(self.open_folder_dialog)
        side_layout.addWidget(btn_open)

        side_layout.addSpacing(15)

        side_layout.addWidget(QLabel("当前像素:"))
        self.lbl_coord = QLabel("X: -   Y: -")
        self.lbl_gray_val = QLabel("灰度: -")
        self.lbl_gray_val.setStyleSheet("font-size: 16px; font-weight: bold; color: #007AFF;")
        side_layout.addWidget(self.lbl_coord)
        side_layout.addWidget(self.lbl_gray_val)

        side_layout.addStretch()

        self.btn_prev = QPushButton("上一张 (A)")
        self.btn_prev.clicked.connect(self.prev_image)
        self.btn_next = QPushButton("下一张 (D)")
        self.btn_next.clicked.connect(self.next_image)
        side_layout.addWidget(self.btn_prev)
        side_layout.addWidget(self.btn_next)

        self.status_bar = self.statusBar()
        pixel_ctrl_widget = QWidget()
        pc_layout = QHBoxLayout(pixel_ctrl_widget)
        pc_layout.setContentsMargins(0, 0, 0, 0)

        lbl_style = "margin-left: 10px; font-weight: bold;"

        pc_layout.addWidget(QLabel("Overlay X:", styleSheet=lbl_style))
        self.sp_x_min = self._create_spinbox()
        self.sp_x_max = self._create_spinbox()
        pc_layout.addWidget(self.sp_x_min)
        pc_layout.addWidget(QLabel("-"))
        pc_layout.addWidget(self.sp_x_max)

        pc_layout.addWidget(QLabel("Y:", styleSheet=lbl_style))
        self.sp_y_min = self._create_spinbox()
        self.sp_y_max = self._create_spinbox()
        pc_layout.addWidget(self.sp_y_min)
        pc_layout.addWidget(QLabel("-"))
        pc_layout.addWidget(self.sp_y_max)

        self.chk_show_pixels = QCheckBox("显示数值")
        self.chk_show_pixels.setStyleSheet("margin-left: 15px; font-weight: bold; color: #007AFF;")
        self.chk_show_pixels.stateChanged.connect(self.update_pixel_overlay)
        pc_layout.addWidget(self.chk_show_pixels)

        for sp in [self.sp_x_min, self.sp_x_max, self.sp_y_min, self.sp_y_max]:
            sp.valueChanged.connect(self.update_pixel_overlay)

        self.status_bar.addPermanentWidget(pixel_ctrl_widget)
        self.status_bar.showMessage("Ready")

    def _create_spinbox(self, max_val=99999):
        sp = QSpinBox()
        sp.setRange(0, max_val)
        sp.setFixedWidth(60)
        sp.setValue(0)
        return sp

    def on_pixel_selected(self, x, y):
        if self.current_image_data is None:
            return

        h, w = self.current_image_data.shape
        if 0 <= x < w and 0 <= y < h:
            val = self.current_image_data[y, x]
            self.lbl_coord.setText(f"X: {x}   Y: {y}")
            self.lbl_gray_val.setText(f"灰度: {val}")
        else:
            self.lbl_coord.setText("越界")
            self.lbl_gray_val.setText("-")

    def update_pixel_overlay(self):
        x_min = self.sp_x_min.value()
        x_max = self.sp_x_max.value()
        y_min = self.sp_y_min.value()
        y_max = self.sp_y_max.value()
        show = self.chk_show_pixels.isChecked()

        if x_min > x_max:
            x_max = x_min
        if y_min > y_max:
            y_max = y_min

        self.canvas.set_pixel_overlay_config(x_min, x_max, y_min, y_max, show)

    def load_current_image(self):
        if not self.image_files:
            return

        filename = self.image_files[self.current_index]
        image_path = os.path.join(self.folder_path, filename)
        img_data = load_grayscale_image(image_path)

        if img_data is None:
            self.lbl_status.setText(f"无法读取: {filename}")
            return

        self.current_image_data = img_data
        h, w = img_data.shape

        self.sp_x_min.setRange(0, w - 1)
        self.sp_x_max.setRange(0, w - 1)
        self.sp_x_max.setValue(w - 1)
        self.sp_y_min.setRange(0, h - 1)
        self.sp_y_max.setRange(0, h - 1)
        self.sp_y_max.setValue(h - 1)

        self.canvas.update_image(img_data)
        self.update_pixel_overlay()

        self.setWindowTitle(f"GrayPixel Viewer (Windows) - {filename}")
        self.lbl_status.setText(f"File: {filename}")

    def init_shortcuts(self):
        act_fit = QAction("Fit Window", self)
        act_fit.setShortcut(QKeySequence("Ctrl+F"))
        act_fit.triggered.connect(self.canvas.zoom_to_fit)
        self.addAction(act_fit)

        act_prev = QAction("Prev", self)
        act_prev.setShortcut("A")
        act_prev.triggered.connect(self.prev_image)
        self.addAction(act_prev)

        act_next = QAction("Next", self)
        act_next.setShortcut("D")
        act_next.triggered.connect(self.next_image)
        self.addAction(act_next)

    def open_folder_dialog(self):
        last_dir = self.settings.value("last_folder", os.path.expanduser("~"))
        folder = QFileDialog.getExistingDirectory(self, "选择文件夹", last_dir)
        if folder:
            self.process_folder_path(folder)

    def process_folder_path(self, folder_path):
        self.folder_path = folder_path
        self.settings.setValue("last_folder", folder_path)

        exts = (".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff")
        try:
            self.image_files = [
                f for f in os.listdir(folder_path) if f.lower().endswith(exts) and not f.startswith(".")
            ]
            self.image_files.sort()
            if self.image_files:
                self.current_index = 0
                self.load_current_image()
            else:
                self.lbl_status.setText("文件夹内无有效图片")
                self.canvas.scene.clear()
                self.current_image_data = None
        except Exception as e:
            self.lbl_status.setText(f"读取错误: {e}")

    def load_last_session(self):
        last = self.settings.value("last_folder", "")
        if last and os.path.exists(last):
            self.process_folder_path(last)

    def prev_image(self):
        if self.image_files and self.current_index > 0:
            self.current_index -= 1
            self.load_current_image()

    def next_image(self):
        if self.image_files and self.current_index < len(self.image_files) - 1:
            self.current_index += 1
            self.load_current_image()

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.accept()
        else:
            e.ignore()

    def dropEvent(self, e):
        urls = e.mimeData().urls()
        if urls:
            self.handle_dropped_path(urls[0].toLocalFile())

    def handle_dropped_path(self, path):
        if os.path.isdir(path):
            self.process_folder_path(path)
            return

        if os.path.isfile(path):
            self.process_folder_path(os.path.dirname(path))
            fname = os.path.basename(path)
            if fname in self.image_files:
                self.current_index = self.image_files.index(fname)
                self.load_current_image()
