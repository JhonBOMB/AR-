"""
API路由定义
"""

from flask import request, jsonify
import os
import json
from . import api_bp
from services.ocr_service import recognize_text, extract_book_info
from services.book_service import get_book_info, get_recommendations
from services.translate_service import translate
from utils.image_utils import image_to_base64, validate_image_size

# 配置
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5MB


@api_bp.route("/health", methods=["GET"])
def health():
    """健康检查接口"""
    return jsonify({"status": "ok"})


@api_bp.route("/ocr", methods=["POST"])
def ocr_text():
    """
    OCR文字识别接口（用于生词查询）
    
    流程:
    1. 接收前端上传的图片
    2. 转换为base64
    3. 调用百度OCR识别文字
    4. 返回识别的完整文本和单词列表
    """
    try:
        # 1. 检查是否有上传文件
        if "image" not in request.files:
            return jsonify({"code": 400, "msg": "请上传图片文件"}), 400
        
        image_file = request.files["image"]
        
        if image_file.filename == "":
            return jsonify({"code": 400, "msg": "文件名为空"}), 400
        
        # 2. 检查文件大小
        is_valid, file_size = validate_image_size(image_file, MAX_IMAGE_SIZE)
        if not is_valid:
            return jsonify({"code": 400, "msg": "图片文件过大，请上传小于5MB的图片"}), 400
        
        # 3. 转换为base64
        try:
            image_base64 = image_to_base64(image_file)
        except Exception as e:
            return jsonify({"code": 500, "msg": f"图片处理失败: {str(e)}"}), 500
        
        # 4. 调用百度OCR
        try:
            ocr_result = recognize_text(image_base64)
        except ValueError as e:
            return jsonify({
                "code": 500,
                "msg": "OCR服务未配置，请先配置百度OCR API密钥",
                "hint": str(e)
            }), 500
        except Exception as e:
            return jsonify({"code": 500, "msg": f"OCR识别失败: {str(e)}"}), 500
        
        # 5. 提取文本内容
        words_result = ocr_result.get("words_result", [])
        if not words_result:
            return jsonify({"code": 400, "msg": "未能识别出文字，请确保图片清晰且包含文字内容"}), 400
        
        # 合并所有行的文本
        full_text = " ".join([item["words"].strip() for item in words_result])
        
        # 简单的单词分割（按空格和标点符号）
        import re
        words = re.findall(r'\b[a-zA-Z]+\b', full_text)
        
        # 去重单词列表用于点击查询（保持首次出现顺序）
        unique_words = []
        seen = set()
        for word in words:
            word_lower = word.lower()
            if word_lower not in seen and len(word) > 1:  # 过滤单字母
                seen.add(word_lower)
                unique_words.append(word)
        
        return jsonify({
            "code": 0,
            "msg": "success",
            "data": {
                "text": full_text,
                "words": unique_words[:50]  # 最多返回50个单词
            }
        })
    
    except Exception as e:
        return jsonify({"code": 500, "msg": f"服务器错误: {str(e)}"}), 500



@api_bp.route("/recognize", methods=["POST"])
def recognize_book():
    """
    书籍封面识别接口
    
    流程:
    1. 接收前端上传的图片
    2. 转换为base64
    3. 调用百度OCR识别文字
    4. 从OCR结果提取书名和作者
    5. 用书名搜索豆瓣图书API
    6. 返回书籍信息
    """
    try:
        # 1. 检查是否有上传文件
        if "image" not in request.files:
            return jsonify({"code": 400, "msg": "请上传图片文件"}), 400
        
        image_file = request.files["image"]
        
        if image_file.filename == "":
            return jsonify({"code": 400, "msg": "文件名为空"}), 400
        
        # 2. 检查文件大小
        is_valid, file_size = validate_image_size(image_file, MAX_IMAGE_SIZE)
        if not is_valid:
            return jsonify({"code": 400, "msg": "图片文件过大，请上传小于5MB的图片"}), 400
        
        # 3. 转换为base64
        try:
            image_base64 = image_to_base64(image_file)
        except Exception as e:
            return jsonify({"code": 500, "msg": f"图片处理失败: {str(e)}"}), 500
        
        # 4. 调用百度OCR
        try:
            ocr_result = recognize_text(image_base64)
        except ValueError as e:
            # 配置未完成，返回提示
            return jsonify({
                "code": 500,
                "msg": "OCR服务未配置，请先配置百度OCR API密钥",
                "hint": str(e)
            }), 500
        except Exception as e:
            return jsonify({"code": 500, "msg": f"OCR识别失败: {str(e)}"}), 500
        
        # 5. 提取书名和作者
        title, author = extract_book_info(ocr_result)
        
        if not title:
            return jsonify({"code": 400, "msg": "未能识别出书名，请确保图片清晰且包含书名"}), 400
        
        # 6. 搜索豆瓣图书
        try:
            # 优先用书名搜索，如果找不到再用作者+书名
            search_query = title
            if author:
                search_query = f"{title} {author}"
            
            book_info = get_book_info(search_query)
            
            if not book_info:
                # 如果豆瓣搜索失败，返回OCR识别到的信息
                return jsonify({
                    "code": 0,
                    "msg": "success",
                    "data": {
                        "title": title,
                        "author": author or "未知",
                        "rating": 0.0,
                        "summary": "未能从豆瓣获取详细信息",
                        "tags": [],
                    }
                })
            
            return jsonify({"code": 0, "msg": "success", "data": book_info})
            
        except Exception as e:
            # 豆瓣API失败，返回OCR识别到的信息
            return jsonify({
                "code": 0,
                "msg": "success",
                "data": {
                    "title": title,
                    "author": author or "未知",
                    "rating": 0.0,
                    "summary": f"豆瓣API查询失败: {str(e)}",
                    "tags": [],
                }
            })
    
    except Exception as e:
        return jsonify({"code": 500, "msg": f"服务器错误: {str(e)}"}), 500


@api_bp.route("/translate", methods=["POST"])
def translate_word():
    """
    生词翻译接口
    
    流程:
    1. 接收前端传来的单词
    2. 调用百度翻译API
    3. 返回翻译结果
    """
    try:
        data = request.get_json(silent=True) or {}
        word = data.get("word", "").strip()
        
        if not word:
            return jsonify({"code": 400, "msg": "word 字段不能为空"}), 400
        
        # 调用翻译API
        try:
            result = translate(word)
            return jsonify({"code": 0, "msg": "success", "data": result})
        except ValueError as e:
            # 配置未完成
            return jsonify({
                "code": 500,
                "msg": "翻译服务未配置，请先配置百度翻译API密钥",
                "hint": str(e)
            }), 500
        except Exception as e:
            return jsonify({"code": 500, "msg": f"翻译失败: {str(e)}"}), 500
    
    except Exception as e:
        return jsonify({"code": 500, "msg": f"服务器错误: {str(e)}"}), 500

@api_bp.route("/recommend", methods=["POST"])
def recommend_books():
    """
    书籍推荐接口
    """
    try:
        data = request.get_json(silent=True) or {}
        query = data.get("query", "").strip()
        
        if not query:
            return jsonify({"code": 400, "msg": "query 字段不能为空"}), 400
        
        recommendations = get_recommendations(query)
        return jsonify({"code": 0, "msg": "success", "data": recommendations})
        
    except Exception as e:
        return jsonify({"code": 500, "msg": f"推荐失败: {str(e)}"}), 500


from services.ai_service import chat_with_book
from flask import Response, stream_with_context

@api_bp.route("/chat", methods=["POST"])
def chat():
    """
    AI 伴读对话接口 (流式响应)
    """
    try:
        data = request.get_json(silent=True) or {}
        book_info = data.get("book", {})
        messages = data.get("messages", [])
        
        if not messages:
            return jsonify({"code": 400, "msg": "messages 不能为空"}), 400
            
        # 非流式响应
        reply_content = chat_with_book(book_info, messages)
        return jsonify({"code": 0, "msg": "success", "data": reply_content})
        
    except Exception as e:
        return jsonify({"code": 500, "msg": f"对话失败: {str(e)}"}), 500
