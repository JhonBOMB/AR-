"""
OCR服务模块 - 百度OCR文字识别
"""

import requests
import hashlib
import time

try:
    from config import (
        BAIDU_OCR_APP_ID,
        BAIDU_OCR_API_KEY,
        BAIDU_OCR_SECRET_KEY,
    )
except ImportError:
    BAIDU_OCR_APP_ID = None
    BAIDU_OCR_API_KEY = None
    BAIDU_OCR_SECRET_KEY = None


def get_access_token():
    """
    获取百度OCR的access_token
    文档: https://cloud.baidu.com/doc/OCR/s/dk3iqnq51
    """
    if not all([BAIDU_OCR_API_KEY, BAIDU_OCR_SECRET_KEY]):
        raise ValueError("请先配置百度OCR的API_KEY和SECRET_KEY")
    
    url = "https://aip.baidubce.com/oauth/2.0/token"
    params = {
        "grant_type": "client_credentials",
        "client_id": BAIDU_OCR_API_KEY,
        "client_secret": BAIDU_OCR_SECRET_KEY,
    }
    
    response = requests.post(url, params=params)
    result = response.json()
    
    if "access_token" in result:
        return result["access_token"]
    else:
        raise Exception(f"获取access_token失败: {result}")


def recognize_text(image_base64):
    """
    百度OCR通用文字识别（高精度版）
    
    参数:
        image_base64: 图片的base64编码字符串（不包含data:image前缀）
    
    返回:
        dict: {
            "words_result": [
                {"words": "文字内容"},
                ...
            ]
        }
    """
    if not BAIDU_OCR_APP_ID:
        raise ValueError("请先配置百度OCR的APP_ID")
    
    # 获取access_token（带重试）
    max_retries = 3
    for attempt in range(max_retries):
        try:
            access_token = get_access_token()
            break
        except Exception as e:
            if attempt == max_retries - 1:
                raise Exception(f"获取access_token失败（已重试{max_retries}次）: {str(e)}")
            time.sleep(1)  # 重试前等待1秒
    
    # 调用OCR接口（带重试）
    # 使用 general 接口以获取位置信息（高度），用于判断标题
    url = f"https://aip.baidubce.com/rest/2.0/ocr/v1/general?access_token={access_token}"
    
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = {
        "image": image_base64,
    }
    
    for attempt in range(max_retries):
        try:
            response = requests.post(url, headers=headers, data=data, timeout=10)
            result = response.json()
            
            if "error_code" in result:
                error_msg = result.get('error_msg', '未知错误')
                # 特殊错误处理
                if result.get('error_code') == 216201:
                    raise Exception("图片格式错误或图片损坏，请重新拍照")
                elif result.get('error_code') == 216630:
                    raise Exception("识别错误，请确保图片包含文字内容")
                else:
                    raise Exception(f"OCR识别失败: {error_msg}")
            
            return result
            
        except requests.exceptions.Timeout:
            if attempt == max_retries - 1:
                raise Exception(f"OCR请求超时（已重试{max_retries}次），请检查网络连接")
            time.sleep(2)
        except requests.exceptions.ConnectionError:
            if attempt == max_retries - 1:
                raise Exception(f"无法连接到百度OCR服务器（已重试{max_retries}次），请检查网络或稍后再试")
            time.sleep(2)
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            time.sleep(2)


def extract_book_info(ocr_result):
    """
    从OCR识别结果中智能提取书名和作者
    
    优化策略:
    1. 使用文本位置信息（高度max），标题通常是字号最大的
    2. 过滤无关信息（出版社、ISBN、价格等）
    3. 智能识别作者信息
    """
    words_result = ocr_result.get("words_result", [])
    
    if not words_result:
        return None, None
    
    # 预处理：过滤掉空行
    # item 结构: {"words": "...", "location": {"top": 0, "left": 0, "width": 0, "height": 0}}
    valid_items = []
    
    # 过滤关键词
    filter_keywords = [
        "出版社", "Press", "press", "出版",
        "ISBN", "isbn",
        "定价", "价格", "元", "￥", "$",
        "版次", "印次", "CIP", "图书在版编目",
        "www", "http", "条形码", "扫码"
    ]
    series_keywords = ["系列", "丛书", "Series", "卷", "Volume", "册"]
    
    for item in words_result:
        text = item.get("words", "").strip()
        if not text:
            continue
            
        # 简单过滤
        if len(text) < 2:
            continue
        if any(kw in text for kw in filter_keywords):
            continue
        if text.isdigit():
            continue
            
        valid_items.append(item)
        
    if not valid_items:
        return None, None
        
    lines = [item["words"] for item in valid_items]

    # === 第一步：识别作者 ===
    author = None
    author_keywords = ["作者", "著", "编著", "主编", "Author", "author", "by", "By", "译", "Translated"]
    
    for item in valid_items:
        text = item["words"]
        for keyword in author_keywords:
            if keyword in text:
                # 提取逻辑
                # ... (保持原有的作者提取逻辑简化版)
                clean_text = text
                for prefix in ["作者：", "作者:", "Author:", "author:", "著：", "著:", "编著：", "by ", "By "]:
                    if prefix in clean_text:
                        clean_text = clean_text.split(prefix, 1)[-1].strip()
                        break
                clean_text = clean_text.replace("[]", "").replace("()", "").strip()
                author = clean_text
                # 将该行标记为已使用（不参与标题竞选，除非只有一行）
                item["is_author"] = True
                break
        if author:
            break
            
    # === 第二步：根据字号（高度）和位置评分选标题 ===
    # 找出最大高度
    max_height = 0
    if valid_items:
        max_height = max(item.get("location", {}).get("height", 0) for item in valid_items)
    
    scored_items = []
    for index, item in enumerate(valid_items):
        if item.get("is_author"):
            continue
            
        text = item["words"]
        loc = item.get("location", {})
        height = loc.get("height", 0)
        
        score = 0
        
        # 1. 高度权重 (核心优化)
        # 如果高度接近最大高度 (>90%)，给予极高权重
        if max_height > 0 and height >= max_height * 0.9:
            score += 50
        elif max_height > 0 and height >= max_height * 0.7:
            score += 30
            
        # 2. 位置权重 (越靠上越可能是标题)
        if index == 0:
            score += 20
        elif index == 1:
            score += 15
        elif index == 2:
            score += 10
            
        # 3. 长度适中
        if 2 <= len(text) <= 15:
            score += 10
            
        # 4. 中文加分
        if any('\u4e00' <= c <= '\u9fff' for c in text):
            score += 5
            
        # 5. 书名号
        if "《" in text:
            score += 20
            
        # 6. 减分项
        if any(kw in text for kw in series_keywords):
            score -= 20
            
        scored_items.append((text, score))
        
    # === 第三步：选择/组合标题 ===
    # 策略优化：
    # 1. 找到得分最高的一组数据
    # 2. 如果前几名的得分都很高且高度接近（说明可能是多行标题），则组合它们
    
    if not scored_items:
        return None, author
        
    scored_items.sort(key=lambda x: x[1], reverse=True)
    
    # 获取最高分和对应的字体高度
    best_item = scored_items[0]
    best_score = best_item[1]
    best_text = best_item[0]
    
    # 寻找其他可能的标题部分 (得分接近最高分，且在列表中靠前通常意味着高度大)
    # 我们重新回溯原始 valid_items 来按顺序组合，因为 scored_items 已经乱序了
    
    # 找出所有"大字"(高度 > max_height * 0.8)
    title_parts = []
    if max_height > 0:
        # 按页面位置排序 (top)
        valid_items.sort(key=lambda x: x.get("location", {}).get("top", 0))
        
        for item in valid_items:
            if item.get("is_author"):
                continue
            
            h = item.get("location", {}).get("height", 0)
            t = item.get("words", "").strip()
            
            # 如果高度足够大，且不是干扰词
            if h >= max_height * 0.75:
                 title_parts.append(t)
    
    if title_parts:
        title = " ".join(title_parts)
    else:
        # 降级：使用得分最高的那个
        title = best_text
    
    if title:
        title = title.replace("《", "").replace("》", "").strip()
    
    return title, author
