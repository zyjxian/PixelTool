import cv2
import numpy as np
import os

def load_grayscale_image(path: str) -> np.ndarray:
    """
    读取路径图像，强制转换为单通道灰度图。
    如果读取失败，返回 None。
    """
    if not os.path.exists(path):
        return None
    
    try:
        # cv2.IMREAD_GRAYSCALE 确保读入就是 (H, W) 的二维数组
        img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        return img
    except Exception as e:
        print(f"Error loading image {path}: {e}")
        return None