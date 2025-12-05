#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
初始化脚本 - 创建管理员用户
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    # 检查是否已有用户
    if User.query.count() == 0:
        # 创建管理员用户
        admin = User(
            username='admin',
            email='admin@example.com',
            role=1  # 1表示管理员角色
        )
        admin.set_password('admin123')  # 设置密码
        db.session.add(admin)
        db.session.commit()
        print("管理员用户创建成功：")
        print(f"用户名：admin")
        print(f"密码：admin123")
    else:
        print("系统已有用户，无法创建默认管理员。")
        print("已有用户列表：")
        users = User.query.all()
        for user in users:
            print(f"用户名：{user.username}，角色：{'管理员' if user.role == 1 else '普通用户'}")