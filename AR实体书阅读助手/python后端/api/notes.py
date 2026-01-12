
from flask import Blueprint, request, jsonify
from database import get_db

notes_bp = Blueprint('notes', __name__)

@notes_bp.route('', methods=['GET'])
def get_notes():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({"code": 400, "msg": "缺少 user_id"}), 400
        
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT * FROM notes WHERE user_id = ? ORDER BY created_at DESC', (user_id,))
    notes = cursor.fetchall()
    
    notes_list = []
    for note in notes:
        notes_list.append({
            "id": note['id'],
            "book_title": note['book_title'],
            "content": note['content'],
            "created_at": note['created_at']
        })
        
    return jsonify({"code": 0, "msg": "success", "data": notes_list})

@notes_bp.route('', methods=['POST'])
def save_note():
    data = request.get_json() or {}
    user_id = data.get('user_id')
    book_title = data.get('book_title', '').strip()
    content = data.get('content', '').strip()
    
    if not user_id or not book_title:
        return jsonify({"code": 400, "msg": "缺少必要参数"}), 400
        
    try:
        db = get_db()
        cursor = db.cursor()
        
        # Check if exists
        cursor.execute('SELECT id FROM notes WHERE user_id = ? AND book_title = ?', (user_id, book_title))
        existing = cursor.fetchone()
        
        if existing:
            # Update
            cursor.execute('UPDATE notes SET content = ?, created_at = CURRENT_TIMESTAMP WHERE id = ?', (content, existing['id']))
            note_id = existing['id']
            msg = "笔记已更新"
        else:
            # Insert
            cursor.execute('INSERT INTO notes (user_id, book_title, content) VALUES (?, ?, ?)',
                           (user_id, book_title, content))
            note_id = cursor.lastrowid
            msg = "笔记已创建"
            
        db.commit()
        return jsonify({"code": 0, "msg": msg, "data": {"id": note_id}})
    except Exception as e:
        return jsonify({"code": 500, "msg": f"保存失败: {str(e)}"}), 500

@notes_bp.route('/<int:note_id>', methods=['DELETE'])
def delete_note(note_id):
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute('DELETE FROM notes WHERE id = ?', (note_id,))
        db.commit()
        return jsonify({"code": 0, "msg": "删除成功"})
    except Exception as e:
        return jsonify({"code": 500, "msg": f"删除失败: {str(e)}"}), 500
