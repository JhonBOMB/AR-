"""
AR实体书阅读助手 - Python 后端主应用
使用第三方API：百度OCR、豆瓣图书API、百度翻译
"""

from flask import Flask, jsonify
from flask_cors import CORS
from api import api_bp

app = Flask(__name__)
CORS(app)

# 注册API蓝图
# 注册API蓝图
app.register_blueprint(api_bp, url_prefix='/api')

from api.auth import auth_bp
from api.notes import notes_bp
from api.history import history_bp
from api.highlights import highlights_bp
from database import init_db, close_connection

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(notes_bp, url_prefix='/api/notes')
app.register_blueprint(history_bp, url_prefix='/api/history')
app.register_blueprint(highlights_bp, url_prefix='/api/highlights')

# 注册数据库连接关闭钩子
app.teardown_appcontext(close_connection)

# 初始化数据库
with app.app_context():
    init_db()


@app.route("/")
def index():
    """根路径"""
    return jsonify({
        "name": "AR实体书阅读助手",
        "version": "1.0.0",
        "status": "running"
    })


if __name__ == "__main__":
    import socket
    import os
    import re

    def get_host_ip():
        """
        获取本机局域网IP (终极修正版)
        优先使用路由探测，排除代理IP
        """
        try:
            # 方案A: 优先尝试 UDP 连接探测 (最准确，因为走系统路由)
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(('223.5.5.5', 80))
                ip = s.getsockname()[0]
                s.close()
                # 只要不是代理IP和回环，就是最佳选择
                if not ip.startswith("127.") and not ip.startswith("198.18"):
                    return ip
            except:
                pass

            # 方案B: 遍历网卡 (如果方案A被代理劫持)
            hostname = socket.gethostname()
            _, _, ips = socket.gethostbyname_ex(hostname)
            
            valid_ips = []
            for ip in ips:
                if ip.startswith("127."): continue
                if ip.startswith("169.254"): continue
                if ip.startswith("198.18"): continue 
                valid_ips.append(ip)
            
            # 排序策略：移动热点(172.20) > 普通局域网(192.168) > 其他(10.)
            # 注意：VMware通常也是192.168，所以把172.20放前面
            for ip in valid_ips:
                if ip.startswith("172.20."): return ip
            for ip in valid_ips:
                if ip.startswith("192.168."): return ip
            for ip in valid_ips:
                if ip.startswith("10."): return ip
                
            if valid_ips:
                return valid_ips[0]
                
            return '127.0.0.1'
        except:
            return '127.0.0.1'

    def update_frontend_config(ip):
        """
        自动更新前端 config.js
        """
        try:
            # 定位 config.js 路径 (相对路径)
            current_dir = os.path.dirname(os.path.abspath(__file__))
            config_path = os.path.join(current_dir, '..', '前端uni-app', 'AR实体书阅读助手', 'config.js')
            
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 正则替换 BASE_URL
                new_url = f"http://{ip}:5000"
                # 匹配 export const BASE_URL = '...';
                new_content = re.sub(
                    r"export const BASE_URL = 'http://[^']+';", 
                    f"export const BASE_URL = '{new_url}';", 
                    content
                )
                
                # 仅当内容变化时写入
                if new_content != content:
                    with open(config_path, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    print(f"[Auto-Config] 已自动更新前端配置 IP 为: {ip}")
                else:
                    print(f"[Auto-Config] 前端配置已是最新 IP: {ip}")
            else:
                print(f"[Auto-Config] 未找到前端配置文件: {config_path}")
        except Exception as e:
            print(f"[Auto-Config] 更新前端配置失败: {e}")

    # 获取真实IP
    host_ip = get_host_ip()
    
    # 自动更新前端配置
    # update_frontend_config(host_ip)

    print("=" * 50)
    print("AR实体书阅读助手 - 后端服务")
    print("=" * 50)
    print(f"服务运行地址: http://{host_ip}:5000")
    print(f"健康检查接口: http://{host_ip}:5000/api/health")
    print("=" * 50)
    print("提示: 前端 config.js 已自动更新为上述IP")
    print("=" * 50)
    
    app.run(host="0.0.0.0", port=5000, debug=True)

