import numpy as np

# =====================================================================
# [第一部分：结构与功能说明]
# =====================================================================
"""
功能：
    边缘追踪/查找策略 (Edge Tracing Strategy)。
    该模块负责计算控制点在图像上的移动逻辑，不依赖任何 UI 组件。

原始结构 (Input):
    - image: numpy.ndarray, 灰度图像矩阵 (H, W)
    - curr_x, curr_y: int, 当前点的绝对像素坐标
    - threshold: int, 灰度阈值 (0-255)
    - radius: int, 左右查找半径

目标结构 (Output):
    - (next_x, next_y): tuple(int, int) 
      如果找到符合条件的点，返回新的绝对坐标。
      如果未找到（如上方已越界、或范围内没有超过阈值的点），返回 None。

逻辑描述：
    1. 目标行 = 当前行 - 1 (严格向上)
    2. 在目标行的 [x-radius, x+radius] 范围内查找灰度最大值。
    3. 如果该最大值 > threshold，则认为找到边缘，返回该点坐标。
    4. 否则停止。
"""

# =====================================================================
# [第二部分：配置参数]
# (仅作为算法内部的默认值，UI 传入的参数优先)
# =====================================================================

DEFAULT_RADIUS = 3
DEFAULT_THRESHOLD = 50
SEARCH_DIRECTION_Y = -1  # -1 表示向上移动 (y轴减小)

# =====================================================================
# [第三部分：核心代码实现]
# =====================================================================

def find_next_position_step(image: np.ndarray, 
                            curr_x: int, 
                            curr_y: int, 
                            threshold: int, 
                            radius: int) -> tuple:
    """
    单步查找逻辑。
    """
    if image is None:
        return None

    height, width = image.shape
    
    # 1. 严格向上移动一行
    target_y = curr_y + SEARCH_DIRECTION_Y
    
    # 2. 越界检查 (到了图片顶部或底部)
    if target_y < 0 or target_y >= height:
        return None 
    
    # 3. 确定横向查找范围 (防止数组越界)
    x_start = max(0, curr_x - radius)
    x_end = min(width, curr_x + radius + 1)
    
    if x_start >= x_end:
        return None

    # 4. 获取感兴趣区域 (ROI) 的像素值
    # 注意：numpy 切片是视图，不会复制内存，效率较高
    roi_row = image[target_y, x_start:x_end]
    
    if roi_row.size == 0:
        return None

    # 5. 查找最大值
    max_val = np.max(roi_row)
    
    # 6. 阈值判断
    if max_val > threshold:
        # 找到最大值的索引 (如有多个，argmax 返回第一个)
        local_idx = np.argmax(roi_row)
        
        # 将局部索引转换为全局 X 坐标
        target_x = x_start + local_idx
        
        # 返回绝对坐标
        return (int(target_x), int(target_y))
    
    # 未满足阈值条件
    return None