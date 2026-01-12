#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库查看工具
用于查看 AR实体书阅读助手 项目的数据库数据
"""

import sqlite3
import os
from datetime import datetime
from prettytable import PrettyTable

DB_PATH = os.path.join(os.path.dirname(__file__), 'app.db')

def get_connection():
    """获取数据库连接"""
    if not os.path.exists(DB_PATH):
        print(f"❌ 数据库文件不存在: {DB_PATH}")
        return None
    return sqlite3.connect(DB_PATH)

def view_users():
    """查看所有用户"""
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, created_at FROM users")
    users = cursor.fetchall()
    
    if not users:
        print("\n📝 暂无用户数据")
        conn.close()
        return
    
    table = PrettyTable()
    table.field_names = ["ID", "用户名", "注册时间"]
    
    for user in users:
        user_id, username, created_at = user
        table.add_row([user_id, username, created_at or "未知"])
    
    print("\n👥 用户列表：")
    print(table)
    print(f"\n总计: {len(users)} 个用户")
    conn.close()

def view_history():
    """查看历史记录"""
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT h.id, u.username, h.type, h.title, h.word, h.timestamp 
        FROM history h
        LEFT JOIN users u ON h.user_id = u.id
        ORDER BY h.timestamp DESC
        LIMIT 50
    """)
    records = cursor.fetchall()
    
    if not records:
        print("\n📝 暂无历史记录")
        conn.close()
        return
    
    table = PrettyTable()
    table.field_names = ["ID", "用户", "类型", "内容", "时间"]
    table.max_width["内容"] = 40
    
    for record in records:
        rec_id, username, rec_type, title, word, timestamp = record
        content = title if rec_type == 'book' else word
        type_emoji = "📚" if rec_type == 'book' else "📖"
        
        # 格式化时间戳
        if timestamp:
            try:
                dt = datetime.fromtimestamp(timestamp / 1000)
                time_str = dt.strftime('%Y-%m-%d %H:%M')
            except:
                time_str = str(timestamp)
        else:
            time_str = "未知"
        
        table.add_row([
            rec_id, 
            username or "未登录", 
            f"{type_emoji} {rec_type}",
            content or "无",
            time_str
        ])
    
    print("\n📜 历史记录（最近50条）：")
    print(table)
    print(f"\n总计: {len(records)} 条记录")
    conn.close()

def view_highlights():
    """查看书摘收藏"""
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT h.id, u.username, h.book_title, h.content, h.created_at 
        FROM highlights h
        LEFT JOIN users u ON h.user_id = u.id
        ORDER BY h.created_at DESC
        LIMIT 20
    """)
    highlights = cursor.fetchall()
    
    if not highlights:
        print("\n📝 暂无书摘数据")
        conn.close()
        return
    
    table = PrettyTable()
    table.field_names = ["ID", "用户", "书名", "摘录内容", "创建时间"]
    table.max_width["摘录内容"] = 50
    
    for hl in highlights:
        hl_id, username, book_title, content, created_at = hl
        table.add_row([
            hl_id,
            username or "未知",
            book_title or "无",
            content[:50] + "..." if content and len(content) > 50 else content or "无",
            created_at or "未知"
        ])
    
    print("\n✨ 书摘收藏（最近20条）：")
    print(table)
    print(f"\n总计: {len(highlights)} 条书摘")
    conn.close()

def view_notes():
    """查看读书笔记"""
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor()
    cursor.execute("""
        SELECT n.id, u.username, n.book_title, n.content, n.created_at 
        FROM notes n
        LEFT JOIN users u ON n.user_id = u.id
        ORDER BY n.created_at DESC
        LIMIT 20
    """)
    notes = cursor.fetchall()
    
    if not notes:
        print("\n📝 暂无笔记数据")
        conn.close()
        return
    
    table = PrettyTable()
    table.field_names = ["ID", "用户", "书名", "笔记内容", "创建时间"]
    table.max_width["笔记内容"] = 50
    
    for note in notes:
        note_id, username, book_title, content, created_at = note
        table.add_row([
            note_id,
            username or "未知",
            book_title or "无",
            content[:50] + "..." if content and len(content) > 50 else content or "无",
            created_at or "未知"
        ])
    
    print("\n📝 读书笔记（最近20条）：")
    print(table)
    print(f"\n总计: {len(notes)} 条笔记")
    conn.close()

def show_statistics():
    """显示统计信息"""
    conn = get_connection()
    if not conn:
        return
    
    cursor = conn.cursor()
    
    # 统计各类数据数量
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM history WHERE type='book'")
    book_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM history WHERE type='word'")
    word_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM highlights")
    highlight_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM notes")
    note_count = cursor.fetchone()[0]
    
    print("\n📊 数据统计：")
    print("=" * 40)
    print(f"👥 注册用户数：{user_count}")
    print(f"📚 识别书籍数：{book_count}")
    print(f"📖 查询生词数：{word_count}")
    print(f"✨ 书摘收藏数：{highlight_count}")
    print(f"📝 读书笔记数：{note_count}")
    print("=" * 40)
    
    conn.close()

def main_menu():
    """主菜单"""
    print("\n" + "=" * 50)
    print("📚 AR实体书阅读助手 - 数据查看工具")
    print("=" * 50)
    print("\n请选择操作：")
    print("1. 查看所有用户")
    print("2. 查看历史记录")
    print("3. 查看书摘收藏")
    print("4. 查看读书笔记")
    print("5. 查看数据统计")
    print("6. 查看全部")
    print("0. 退出")
    print("-" * 50)

def main():
    """主函数"""
    try:
        # 尝试导入 prettytable
        global PrettyTable
        from prettytable import PrettyTable
    except ImportError:
        print("❌ 缺少依赖库 prettytable")
        print("请运行: pip install prettytable")
        return
    
    while True:
        main_menu()
        choice = input("\n请输入选项 (0-6): ").strip()
        
        if choice == '0':
            print("\n👋 再见！")
            break
        elif choice == '1':
            view_users()
        elif choice == '2':
            view_history()
        elif choice == '3':
            view_highlights()
        elif choice == '4':
            view_notes()
        elif choice == '5':
            show_statistics()
        elif choice == '6':
            show_statistics()
            view_users()
            view_history()
            view_highlights()
            view_notes()
        else:
            print("❌ 无效选项，请重新选择")
        
        input("\n按 Enter 键继续...")

if __name__ == "__main__":
    main()
