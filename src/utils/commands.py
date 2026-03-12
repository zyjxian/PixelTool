# src/utils/commands.py
from PyQt6.QtGui import QUndoCommand
from PyQt6.QtCore import QPointF

class MovePointCommand(QUndoCommand):
    def __init__(self, point_item, old_pos, new_pos, data_dict, update_callback):
        """
        :param point_item: 画布上的图形项 (DraggablePoint)
        :param old_pos: 移动前的坐标 (QPointF)
        :param new_pos: 移动后的坐标 (QPointF)
        :param data_dict: 对应 JSON 里的那个字典对象 (引用传递)
        :param update_callback: 通知主界面数据变动的回调函数
        """
        super().__init__()
        self.point_item = point_item
        self.old_pos = old_pos
        self.new_pos = new_pos
        self.data_dict = data_dict
        self.update_callback = update_callback

    def undo(self):
        # 1. 视觉还原
        self.point_item.setPos(self.old_pos)
        # 2. 数据还原
        self.data_dict['x'] = self.old_pos.x()
        self.data_dict['y'] = self.old_pos.y()
        # 3. 触发保存逻辑（如果开启了自动保存）
        self.update_callback()

    def redo(self):
        # 1. 视觉移动
        self.point_item.setPos(self.new_pos)
        # 2. 数据更新
        self.data_dict['x'] = self.new_pos.x()
        self.data_dict['y'] = self.new_pos.y()
        # 3. 触发保存逻辑
        self.update_callback()

class MoveRectCommand(QUndoCommand):
    def __init__(self, rect_item, old_pos, new_pos, data_dict, update_callback):
        """
        :param rect_item: 画布上的图形项 (DraggableRect)
        :param old_pos: 移动前的坐标 (QPointF) - 对应矩形的左上角
        :param new_pos: 移动后的坐标 (QPointF) - 对应矩形的左上角
        :param data_dict: 对应 JSON 里的那个字典对象 (引用传递)
        :param update_callback: 通知主界面数据变动的回调函数
        """
        super().__init__()
        self.rect_item = rect_item
        self.old_pos = old_pos
        self.new_pos = new_pos
        self.data_dict = data_dict
        self.update_callback = update_callback

    def undo(self):
        # 1. 视觉还原
        self.rect_item.setPos(self.old_pos)
        # 2. 数据还原
        self._update_data(self.old_pos)
        # 3. 触发保存逻辑
        self.update_callback()

    def redo(self):
        # 1. 视觉移动
        self.rect_item.setPos(self.new_pos)
        # 2. 数据更新
        self._update_data(self.new_pos)
        # 3. 触发保存逻辑
        self.update_callback()

    def _update_data(self, pos_point):
        # 数据字典中存储的是 x1, y1, x2, y2
        # 我们需要根据当前的左上角 (pos_point) 和宽度高度来更新这些值
        x1 = pos_point.x()
        y1 = pos_point.y()
        # 计算原始宽/高
        w = abs(self.data_dict['x2'] - self.data_dict['x1'])
        h = abs(self.data_dict['y2'] - self.data_dict['y1'])
        
        # 更新
        self.data_dict['x1'] = x1
        self.data_dict['y1'] = y1
        self.data_dict['x2'] = x1 + w
        self.data_dict['y2'] = y1 + h
