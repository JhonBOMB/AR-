"""
图片处理工具模块
"""

import base64


def image_to_base64(image_file):
    """
    将图片文件转换为base64编码（不包含data:image前缀）
    
    参数:
        image_file: 文件对象（如 request.files['image']）
    
    返回:
        str: base64编码的字符串
    """
    image_bytes = image_file.read()
    base64_str = base64.b64encode(image_bytes).decode("utf-8")
    return base64_str


def validate_image_size(image_file, max_size=5 * 1024 * 1024):
    """
    验证图片文件大小
    
    参数:
        image_file: 文件对象
        max_size: 最大文件大小（字节），默认5MB
    
    返回:
        tuple: (is_valid, file_size)
    """
    image_file.seek(0, 2)  # 移动到文件末尾
    file_size = image_file.tell()
    image_file.seek(0)  # 重置到文件开头
    
    return file_size <= max_size, file_size

