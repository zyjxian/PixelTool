# src/ui/pixel_renderer.py
from PyQt6.QtCore import QRectF
from PyQt6.QtGui import QFont, QColor, QPainterPath

class PixelRenderer:
    def __init__(self):
        self.image_data = None
        self.show = False
        self.x_min = 0
        self.x_max = 0
        self.y_min = 0
        self.y_max = 0
        
        # 预加载字体配置，避免在 paint 循环中重复创建
        self.font = QFont("Arial")
        self.font.setWeight(QFont.Weight.Bold)
        self.font.setPixelSize(100) # 基准大字号

    def set_data(self, image_data):
        self.image_data = image_data

    def set_config(self, x_min, x_max, y_min, y_max, show):
        self.x_min = x_min
        self.x_max = x_max
        self.y_min = y_min
        self.y_max = y_max
        self.show = show

    def paint(self, painter, view_rect, scale_factor):
        """
        :param painter: QPainter 对象
        :param view_rect: 当前视野在场景中的矩形范围 (QRectF)
        :param scale_factor: 当前视图的缩放比例 (用于 LOD 判断)
        """
        # 1. 基础检查
        if not self.show or self.image_data is None:
            return

        # 2. 性能检查 (LOD): 只有放大到一定程度才显示
        if scale_factor < 5.0:
            return

        # 3. 计算 视野 和 用户设定范围 的交集
        h, w = self.image_data.shape
        
        # 限制在图片范围内，且取交集
        x1 = max(0, int(view_rect.left()), self.x_min)
        x2 = min(w, int(view_rect.right()) + 1, self.x_max + 1)
        y1 = max(0, int(view_rect.top()), self.y_min)
        y2 = min(h, int(view_rect.bottom()) + 1, self.y_max + 1)

        # 如果无交集
        if x1 >= x2 or y1 >= y2:
            return

        # 4. 绘制逻辑 (矢量路径法)
        painter.save()
        
        for y in range(y1, y2):
            for x in range(x1, x2):
                val = self.image_data[y, x]
                
                # 智能配色
                if val < 128:
                    c = QColor(255, 255, 0) # 黄
                else:
                    c = QColor(0, 150, 255) # 蓝

                path = QPainterPath()
                path.addText(0, 0, self.font, str(val))
                br = path.boundingRect()
                
                if br.width() > 0:
                    painter.save()
                    
                    # 移动到像素中心
                    painter.translate(x + 0.5, y + 0.5)
                    
                    # 缩放适配 (占 0.5 格)
                    s = 0.5 / max(br.width(), br.height())
                    painter.scale(s, s)
                    
                    # 居中修正
                    painter.translate(-br.center().x(), -br.center().y())
                    
                    painter.fillPath(path, c)
                    painter.restore()
                    
        painter.restore()