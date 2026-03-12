# src/utils/label_loader.py
import json
import os

def load_control_points(json_path: str):
    """
    解析 LabelMe JSON 文件，提取 shape_type 为 'point' 的坐标。
    返回格式: [{'label': 'name', 'x': 100.5, 'y': 200.5}, ...]
    """
    if not os.path.exists(json_path):
        return []

    points_data = []
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        shapes = data.get('shapes', [])
        for shape in shapes:
            shape_type = shape.get('shape_type')
            label = shape.get('label', '')
            coords = shape.get('points', [])

            if shape_type == 'point':
                # LabelMe 的 point 存储在 points[0]
                if coords:
                    x, y = coords[0]
                    points_data.append({
                        'type': 'point',
                        'label': label, 
                        'x': x, 
                        'y': y
                    })
            
            elif shape_type == 'rectangle':
                # LabelMe 的 rectangle 存储在 points[0] 和 points[1]
                if len(coords) >= 2:
                    p1, p2 = coords[0], coords[1]
                    points_data.append({
                        'type': 'rectangle',
                        'label': label,
                        'x1': p1[0], 'y1': p1[1],
                        'x2': p2[0], 'y2': p2[1]
                    })
                    
    except Exception as e:
        print(f"Error parsing JSON {json_path}: {e}")
        
    return points_data