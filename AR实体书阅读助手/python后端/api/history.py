
from flask import Blueprint, request, jsonify
from database import get_db
import json

history_bp = Blueprint('history', __name__)

@history_bp.route('', methods=['GET'])
def get_history():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"code": 400, "msg": "缺少 user_id"}), 400
        
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM reading_history WHERE user_id = ? ORDER BY timestamp DESC', (user_id,))
    records = cursor.fetchall()
    
    history_list = []
    for record in records:
        item = {
            "id": record['id'],
            "type": record['type'],
            "timestamp": record['timestamp']
        }
        
        if record['type'] == 'book':
            item.update({
                "title": record['title'],
                "author": record['author'],
                "cover_url": record['cover_url'],
                "data": record['data']  # JSON string of full book info
            })
        else:  # word
            item.update({
                "word": record['word'],
                "translation": record['translation']
            })
            
        history_list.append(item)
        
    return jsonify({"code": 0, "msg": "success", "data": history_list})

@history_bp.route('', methods=['POST'])
def save_history():
    data = request.get_json() or {}
    user_id = data.get('user_id')
    item_type = data.get('type')
    
    if not user_id or not item_type:
        return jsonify({"code": 400, "msg": "缺少必要参数"}), 400
        
    try:
        db = get_db()
        cursor = db.cursor()
        
        if item_type == 'book':
            cursor.execute('''
                INSERT INTO reading_history (user_id, type, title, author, cover_url, data)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                item_type,
                data.get('title', ''),
                data.get('author', ''),
                data.get('cover_url', ''),
                json.dumps(data, ensure_ascii=False)
            ))
        else:  # word
            cursor.execute('''
                INSERT INTO reading_history (user_id, type, word, translation)
                VALUES (?, ?, ?, ?)
            ''', (
                user_id,
                item_type,
                data.get('word', ''),
                data.get('translation', '')
            ))
            
        db.commit()
        return jsonify({"code": 0, "msg": "保存成功", "data": {"id": cursor.lastrowid}})
    except Exception as e:
        return jsonify({"code": 500, "msg": f"保存失败: {str(e)}"}), 500

@history_bp.route('/<int:history_id>', methods=['DELETE'])
def delete_history(history_id):
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('DELETE FROM reading_history WHERE id = ?', (history_id,))
        db.commit()
        return jsonify({"code": 0, "msg": "删除成功"})
    except Exception as e:
        return jsonify({"code": 500, "msg": f"删除失败: {str(e)}"}), 500

@history_bp.route('/clear', methods=['POST'])
def clear_history():
    data = request.get_json() or {}
    user_id = data.get('user_id')
    
    if not user_id:
        return jsonify({"code": 400, "msg": "缺少 user_id"}), 400
        
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('DELETE FROM reading_history WHERE user_id = ?', (user_id,))
        db.commit()
        return jsonify({"code": 0, "msg": "清空成功"})
    except Exception as e:
        return jsonify({"code": 500, "msg": f"清空失败: {str(e)}"}), 500
