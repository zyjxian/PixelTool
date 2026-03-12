# src/ui/draggable_point.py
from PyQt6.QtWidgets import QGraphicsObject, QGraphicsItem
from PyQt6.QtCore import Qt, QRectF, pyqtSignal, QPointF
from PyQt6.QtGui import QPen, QBrush, QColor

class DraggablePoint(QGraphicsObject):
    """
    可拖拽、忽略缩放、带颜色的点。
    继承 QGraphicsObject 是为了能发射信号 (pyqtSignal)。
    """
    # 信号：(self, old_pos, new_pos)
    point_moved = pyqtSignal(object, QPointF, QPointF)

    def __init__(self, x, y, color, radius=3.0, parent=None):
        super().__init__(parent)
        
        # 视觉属性
        self.radius = radius
        self.brush = QBrush(color)
        self.pen = QPen(Qt.GlobalColor.white)
        self.pen.setWidth(1)

        # 核心交互标志位
        self.setFlags(
            QGraphicsItem.GraphicsItemFlag.ItemIsMovable |          # 可移动
            QGraphicsItem.GraphicsItemFlag.ItemIsSelectable |       # 可选中
            QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges | # 位置改变发送通知
            QGraphicsItem.GraphicsItemFlag.ItemIgnoresTransformations # 忽略缩放
        )
        
        self.setPos(x, y)
        self.setZValue(1) # 保证在图片上层
        
        # 记录拖拽开始时的位置，用于计算 Undo
        self._drag_start_pos = None

    def boundingRect(self):
        # 定义点击判定区域
        r = self.radius
        return QRectF(-r, -r, r * 2, r * 2)

    def paint(self, painter, option, widget):
        # 绘制圆形
        painter.setPen(self.pen)
        painter.setBrush(self.brush)
        r = self.radius
        painter.drawEllipse(QRectF(-r, -r, r * 2, r * 2))

    def mousePressEvent(self, event):
        # 记录按下时的位置
        self._drag_start_pos = self.pos()
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        # 拖拽结束，如果位置变了，发射信号
        if self._drag_start_pos is not None and self.pos() != self._drag_start_pos:
            self.point_moved.emit(self, self._drag_start_pos, self.pos())
            self._drag_start_pos = None