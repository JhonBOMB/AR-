
from flask import Blueprint, request, jsonify
from database import get_db
import hashlib

auth_bp = Blueprint('auth', __name__)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    
    if not username or not password:
        return jsonify({"code": 400, "msg": "用户名和密码不能为空"}), 400
        
    db = get_db()
    try:
        cursor = db.cursor()
        cursor.execute('INSERT INTO users (username, password) VALUES (?, ?)', 
                       (username, hash_password(password)))
        db.commit()
        return jsonify({"code": 0, "msg": "注册成功", "data": {"username": username}})
    except Exception as e:
        return jsonify({"code": 500, "msg": "用户名已存在或注册失败"}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    
    if not username or not password:
        return jsonify({"code": 400, "msg": "用户名和密码不能为空"}), 400
        
    db = get_db()
    cursor = db.cursor()
    cursor.execute('SELECT id, username FROM users WHERE username = ? AND password = ?', 
                   (username, hash_password(password)))
    user = cursor.fetchone()
    
    if user:
        return jsonify({
            "code": 0, 
            "msg": "登录成功", 
            "data": {
                "id": user['id'],
                "username": user['username']
            }
        })
    return jsonify({"code": 401, "msg": "用户名或密码错误"}), 401


@auth_bp.route('/change-password', methods=['POST'])
def change_password():
    """
    修改密码接口
    """
    try:
        data = request.get_json() or {}
        username = data.get('username', '').strip()
        old_password = data.get('oldPassword', '').strip()
        new_password = data.get('newPassword', '').strip()
        
        # 参数验证
        if not all([username, old_password, new_password]):
            return jsonify({
                "code": 400,
                "msg": "参数不完整"
            }), 400
        
        #密码长度验证
        if len(new_password) < 6:
            return jsonify({
                "code": 400,
                "msg": "新密码长度至少6位"
            }), 400
        
        # 获取数据库连接
        db = get_db()
        cursor = db.cursor()
        
        # 查询用户并验证旧密码
        cursor.execute('SELECT id, username, password FROM users WHERE username = ? AND password = ?', 
                      (username, hash_password(old_password)))
        user = cursor.fetchone()
        
        if not user:
            return jsonify({
                "code": 401,
                "msg": "旧密码错误"
            }), 401
        
        # 更新密码
        new_password_hash = hash_password(new_password)
        cursor.execute('UPDATE users SET password = ? WHERE id = ?', (new_password_hash, user[0]))
        db.commit()
        
        return jsonify({
            "code": 0,
            "msg": "密码修改成功"
        }), 200
        
    except Exception as e:
        return jsonify({
            "code": 500,
            "msg": f"服务器错误: {str(e)}"
        }), 500
