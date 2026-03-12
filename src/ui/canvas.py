from PyQt6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsPixmapItem
from PyQt6.QtCore import Qt, pyqtSignal, QPointF
from PyQt6.QtGui import QPixmap, QImage, QPainter

from .pixel_renderer import PixelRenderer


class ImageCanvas(QGraphicsView):
    pixel_clicked = pyqtSignal(int, int)
    file_dropped = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)

        self.pixmap_item = None
        self.pixel_renderer = PixelRenderer()

        self._is_panning = False
        self._last_pan_pos = QPointF()

        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setAcceptDrops(True)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)

    def zoom_to_fit(self):
        if self.pixmap_item:
            self.fitInView(self.pixmap_item, Qt.AspectRatioMode.KeepAspectRatio)

    def update_image(self, numpy_img):
        self.scene.clear()
        self.pixel_renderer.set_data(numpy_img)

        if numpy_img is None:
            self.pixmap_item = None
            return

        height, width = numpy_img.shape
        q_img = QImage(numpy_img.data, width, height, width, QImage.Format.Format_Grayscale8)
        self.pixmap_item = QGraphicsPixmapItem(QPixmap.fromImage(q_img))
        self.pixmap_item.setZValue(0)
        self.scene.addItem(self.pixmap_item)

        if self.transform().isIdentity():
            self.fitInView(self.pixmap_item, Qt.AspectRatioMode.KeepAspectRatio)

    def set_pixel_overlay_config(self, x_min, x_max, y_min, y_max, show):
        self.pixel_renderer.set_config(x_min, x_max, y_min, y_max, show)
        self.viewport().update()

    def drawForeground(self, painter, rect):
        super().drawForeground(painter, rect)
        scale = self.transform().m11()
        view_rect = self.mapToScene(self.viewport().rect()).boundingRect()
        self.pixel_renderer.paint(painter, view_rect, scale)

    def mousePressEvent(self, event):
        if self.pixmap_item:
            scene_pos = self.mapToScene(event.pos())
            item_pos = self.pixmap_item.mapFromScene(scene_pos)
            self.pixel_clicked.emit(int(item_pos.x()), int(item_pos.y()))

        is_alt = event.modifiers() & Qt.KeyboardModifier.AltModifier
        is_left = event.button() == Qt.MouseButton.LeftButton
        is_middle = event.button() == Qt.MouseButton.MiddleButton

        if is_middle or (is_left and is_alt):
            self._is_panning = True
            self._last_pan_pos = event.position()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            event.accept()
            return

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._is_panning:
            delta = event.position() - self._last_pan_pos
            self._last_pan_pos = event.position()
            self.horizontalScrollBar().setValue(int(self.horizontalScrollBar().value() - delta.x()))
            self.verticalScrollBar().setValue(int(self.verticalScrollBar().value() - delta.y()))
            event.accept()
            return

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._is_panning:
            self._is_panning = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
            event.accept()
            return

        super().mouseReleaseEvent(event)

    def wheelEvent(self, event):
        zoom_in = 1.25
        if event.angleDelta().y() > 0:
            self.scale(zoom_in, zoom_in)
        else:
            self.scale(1 / zoom_in, 1 / zoom_in)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        urls = event.mimeData().urls()
        if urls:
            self.file_dropped.emit(urls[0].toLocalFile())
