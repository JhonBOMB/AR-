#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库初始化脚本
用于创建 AR实体书阅读助手 的数据库和表结构
"""

import sqlite3
import os
from database import DATABASE, init_db

# Use the path defined in database.py (relative to cwd usually, but let's be safe)
# database.py defines DATABASE = 'app.db'

def run_init():
    print(f"正在初始化数据库: {DATABASE}")
    
    if os.path.exists(DATABASE):
        print(f"⚠️  数据库文件已存在: {DATABASE}")
        choice = input("是否重新初始化？这将删除所有现有数据！(yes/no): ")
        if choice.lower() != 'yes':
            print("已取消操作")
            return
        os.remove(DATABASE)
        print("已删除旧数据库")
    
    init_db()
    print(f"\n🎉 数据库初始化完成！")

if __name__ == "__main__":
    run_init()
