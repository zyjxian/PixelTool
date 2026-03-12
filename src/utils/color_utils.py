# src/utils/color_utils.py
import hashlib
from PyQt6.QtGui import QColor

def get_color_for_label(label: str) -> QColor:
    """
    根据 label 字符串生成唯一的、固定的颜色。
    使用 MD5 哈希生成 Hue (色相)，保证颜色鲜艳且唯一。
    """
    if not label:
        return QColor("red")
        
    # 计算字符串的 MD5
    hash_object = hashlib.md5(label.encode())
    hex_dig = hash_object.hexdigest()
    
    # 取前几位转为整数，映射到 0-359 的色相环
    hash_int = int(hex_dig[:4], 16)
    hue = hash_int % 360
    
    # 使用 HSL 模式：Hue(动态), Saturation(饱和度), Lightness(亮度)
    # 饱和度设为 200 (0-255)，亮度设为 150 (0-255)，保证颜色清晰可见
    return QColor.fromHsl(hue, 200, 150)