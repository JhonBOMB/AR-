"""
书籍识别服务模块 - Google Books API
"""

import requests
from utils.cache import cached

try:
    from config import GOOGLE_BOOKS_API_KEY
except ImportError:
    GOOGLE_BOOKS_API_KEY = ""


def search_book(query):
    """
    搜索 Google Books
    
    参数:
        query: 搜索关键词（书名或ISBN）
    
    返回:
        dict: Google Books API返回的JSON数据
    """
    url = "https://www.googleapis.com/books/v1/volumes"
    params = {
        "q": query,
        "q": query,
        "maxResults": 10,  # 获取更多结果以进行筛选
        "printType": "books",
        "printType": "books",
        "langRestrict": "zh",  # 偏好中文结果
    }
    
    if GOOGLE_BOOKS_API_KEY:
        params["key"] = GOOGLE_BOOKS_API_KEY
    
    try:
        # 增加重试机制
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = requests.get(url, params=params, timeout=30)
                response.raise_for_status()
                break
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
                if attempt == max_retries - 1:
                    raise e
                import time
                time.sleep(1)
                
        return response.json()
    except requests.RequestException as e:
        print(f"Warning: Google Books API error: {e}")
        return {}


@cached(ttl=86400)  # 缓存24小时
def get_book_info(isbn_or_title):
    """
    获取图书详细信息
    
    参数:
        isbn_or_title: ISBN号或书名
    
    返回:
        dict: {
            "title": "书名",
            "author": "作者",
            "rating": 0.0,
            "summary": "简介",
            "tags": ["标签1", "标签2"],
            "cover_url": "..."
        }
    """
    # 搜索
    search_result = search_book(isbn_or_title)
    
    if not search_result or "items" not in search_result:
        return None
    
    items = search_result["items"]
    if not items:
        return None
    
    search_result = search_book(isbn_or_title)
    
    if not search_result or "items" not in search_result:
        return None
    
    items = search_result["items"]
    if not items:
        return None
    
    # === 智能匹配逻辑 ===
    from difflib import SequenceMatcher
    
    def similarity(a, b):
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()

    best_match = None
    highest_score = 0
    
    # 遍历搜索结果寻找最佳匹配
    for item in items:
        vol = item.get("volumeInfo", {})
        res_title = vol.get("title", "")
        
        # 计算相似度
        score = similarity(isbn_or_title, res_title)
        
        # 如果包含完整书名，给予高分
        if isbn_or_title in res_title or res_title in isbn_or_title:
            score += 0.3
            
        if score > highest_score:
            highest_score = score
            best_match = item
            
    # 设定匹配阈值 (如果最高分太低，可能搜索结果不相关)
    # 但如果是ISBN搜索（纯数字），通常只要有结果就是对的
    is_isbn = isbn_or_title.replace("-", "").isdigit()
    
    if not best_match or (not is_isbn and highest_score < 0.2):
        print(f"No good match found for {isbn_or_title}, highest score: {highest_score}")
        return None
        
    book = best_match
    # ===================

    volume_info = book.get("volumeInfo", {})
    
    # 提取字段
    title = volume_info.get("title", "")
    authors = volume_info.get("authors", [])
    author = ", ".join(authors) if authors else "未知作者"
    
    # 评分 (Google Books 只有部分书有 averageRating)
    rating = float(volume_info.get("averageRating", 0))
    
    summary = volume_info.get("description", "").strip()
    
    # 标签 (categories)
    tags = volume_info.get("categories", [])
    # 处理可能的嵌套或过长标签
    formatted_tags = []
    for tag in tags:
        # 有时category是 "Fiction / Science Fiction / General"
        parts = tag.split(" / ")
        formatted_tags.extend(parts)
    
    # 图片
    image_links = volume_info.get("imageLinks", {})
    # 优先用大图，但这里通常只有 thumbnail，如果有则使用 https
    cover_url = image_links.get("thumbnail", "")
    if cover_url.startswith("http:"):
        cover_url = cover_url.replace("http:", "https:", 1)
    
    return {
        "title": title,
        "author": author,
        "rating": rating,
        "summary": summary,
        "tags": list(set(formatted_tags))[:5],  # 去重并只取前5个
        "cover_url": cover_url
    }


@cached(ttl=86400)
def get_recommendations(isbn_or_title):
    """
    获取推荐书籍
    根据输入书籍的作者或类别，搜索相似书籍
    """
    # 1. 先获取该书的详细信息，以拿到作者或标签
    book_info = get_book_info(isbn_or_title)
    if not book_info:
        return []

    # 2. 也是优先用类别(subject)搜索，如果没有则用作者(inauthor)
    tags = book_info.get("tags", [])
    author = book_info.get("author", "")
    
    query = ""
    if tags:
        # 取第一个标签作为分类搜索
        subject = tags[0]
        query = f"subject:{subject}"
    elif author and author != "未知作者":
        query = f"inauthor:{author}"
    else:
        # 如果都没有，就搜标题相关的
        query = book_info.get("title", "")

    if not query:
        return []

    url = "https://www.googleapis.com/books/v1/volumes"
    params = {
        "q": query,
        "maxResults": 6,  # 获取6本推荐
        "printType": "books",
        "langRestrict": "zh",
    }
    
    if GOOGLE_BOOKS_API_KEY:
        params["key"] = GOOGLE_BOOKS_API_KEY
    
    try:
        # 增加重试机制
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = requests.get(url, params=params, timeout=30)
                response.raise_for_status()
                break
            except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
                if attempt == max_retries - 1:
                    raise e
                time.sleep(1)

        data = response.json()
        
        recommendations = []
        if "items" in data:
            for item in data.get("items", []):
                # 排除自己 (简单的通过标题判断)
                vol = item.get("volumeInfo", {})
                if vol.get("title") == book_info["title"]:
                    continue
                    
                # 提取简要信息
                img_links = vol.get("imageLinks", {})
                cover = img_links.get("thumbnail", "")
                if cover.startswith("http:"):
                    cover = cover.replace("http:", "https:", 1)
                
                rec_book = {
                    "title": vol.get("title", "未知"),
                    "author": ", ".join(vol.get("authors", ["未知"])),
                    "cover_url": cover,
                    "id": item.get("id")
                }
                recommendations.append(rec_book)
        
        return recommendations[:5]  # 返回前5本
        
    except Exception as e:
        print(f"Error getting recommendations: {e}")
        return []
