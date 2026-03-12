# src/ui/draggable_rect.py
from PyQt6.QtWidgets import QGraphicsObject, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF, pyqtSignal, QPointF
from PyQt6.QtGui import QPen, QBrush, QColor

class DraggableRect(QGraphicsObject):
    """
    可拖拽、忽略缩放的矩形框。
    对应 LabelMe 的 rectangle 类型。
    """
    # 信号：(self, old_pos, new_pos)
    # 注意：这里的 pos 指的是图元的场景坐标(scenePos)
    # 对于矩形，其实际位置由 pos() + 内部 rect 共同决定，
    # 但为了简化移动逻辑，我们通常固定内部 rect 为 (0, 0, w, h) 或 (-w/2, -h/2, ...)，
    # 然后主要通过 setPos 来移动。
    # 这里我们采用：图元的 pos 对应矩形的左上角 (x_min, y_min)。
    rect_moved = pyqtSignal(object, QPointF, QPointF)

    def __init__(self, x1, y1, x2, y2, color, parent=None):
        super().__init__(parent)
        
        # 规范化坐标：确保 (x1, y1) 是左上角，(x2, y2) 是右下角
        self._x = min(x1, x2)
        self._y = min(y1, y2)
        self._w = abs(x2 - x1)
        self._h = abs(y2 - y1)
        
        # 视觉属性
        self.pen = QPen(color)
        self.pen.setWidth(2)
        self.pen.setCosmetic(True) # 线条宽度不随缩放改变
        # 内部不填充 (NoBrush)
        self.brush = QBrush(Qt.BrushStyle.NoBrush)

        # 核心交互标志位
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |          # 可移动
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |       # 可选中
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges   # 位置改变发送通知
            # [修改] 移除 ItemIgnoresTransformations，让矩形随图片缩放
        )
        
        # 设置图元在场景中的位置为左上角
        self.setPos(self._x, self._y)
        self.setZValue(1) # 保证在图片上层
        
        self._drag_start_pos = None

    def boundingRect(self):
        # 内部坐标系，从 (0,0) 开始
        # 考虑到笔触宽度 (Cosmetic)，在缩放比例较小时，屏幕上的线宽可能超出
        # 逻辑坐标系下的边界，导致渲染残留。因此适当增大 margin。
        margin = 10
        return QRectF(-margin, -margin, self._w + 2*margin, self._h + 2*margin)

    def paint(self, painter, option, widget):
        painter.setPen(self.pen)
        painter.setBrush(self.brush)
        # 绘制矩形 (在本地坐标系中，左上角是 0,0)
        # 使用 QRectF 避免 float/int 类型不匹配错误
        painter.drawRect(QRectF(0, 0, self._w, self._h))

    def mousePressEvent(self, event):
        self._drag_start_pos = self.pos()
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        if self._drag_start_pos is not None and self.pos() != self._drag_start_pos:
            self.rect_moved.emit(self, self._drag_start_pos, self.pos())
            self._drag_start_pos = None

    def get_current_coords(self):
        """返回当前的 (x1, y1, x2, y2)"""
        pos = self.pos()
        x1 = pos.x()
        y1 = pos.y()
        x2 = x1 + self._w
        y2 = y1 + self._h
        return x1, y1, x2, y2
