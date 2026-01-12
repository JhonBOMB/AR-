
from flask import Blueprint, request, jsonify
from database import get_db

highlights_bp = Blueprint('highlights', __name__)

@highlights_bp.route('', methods=['GET'])
def get_highlights():
    user_id = request.args.get('user_id')
    book_title = request.args.get('book_title')  # Optional filter
    
    if not user_id:
        return jsonify({"code": 400, "msg": "缺少 user_id"}), 400
        
    db = get_db()
    cursor = db.cursor()
    
    if book_title:
        cursor.execute(
            'SELECT * FROM highlights WHERE user_id = ? AND book_title = ? ORDER BY created_at DESC',
            (user_id, book_title)
        )
    else:
        cursor.execute(
            'SELECT * FROM highlights WHERE user_id = ? ORDER BY created_at DESC',
            (user_id,)
        )
    
    records = cursor.fetchall()
    
    highlights_list = []
    for record in records:
        highlights_list.append({
            "id": record['id'],
            "book_title": record['book_title'],
            "content": record['content'],
            "page_number": record['page_number'],
            "created_at": record['created_at']
        })
        
    return jsonify({"code": 0, "msg": "success", "data": highlights_list})

@highlights_bp.route('', methods=['POST'])
def save_highlight():
    data = request.get_json() or {}
    user_id = data.get('user_id')
    book_title = data.get('book_title')
    content = data.get('content')
    page_number = data.get('page_number', '')
    
    if not user_id or not book_title or not content:
        return jsonify({"code": 400, "msg": "缺少必要参数"}), 400
        
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('''
            INSERT INTO highlights (user_id, book_title, content, page_number)
            VALUES (?, ?, ?, ?)
        ''', (user_id, book_title, content, page_number))
        db.commit()
        return jsonify({"code": 0, "msg": "保存成功", "data": {"id": cursor.lastrowid}})
    except Exception as e:
        return jsonify({"code": 500, "msg": f"保存失败: {str(e)}"}), 500

@highlights_bp.route('/<int:highlight_id>', methods=['DELETE'])
def delete_highlight(highlight_id):
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('DELETE FROM highlights WHERE id = ?', (highlight_id,))
        db.commit()
        return jsonify({"code": 0, "msg": "删除成功"})
    except Exception as e:
        return jsonify({"code": 500, "msg": f"删除失败: {str(e)}"}), 500
