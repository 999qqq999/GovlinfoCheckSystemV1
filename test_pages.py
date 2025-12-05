#!/usr/bin/env python
# -*- coding: utf-8 -*-

import http.client
import re

def test_page(url, name):
    """测试页面是否可以正常访问"""
    print(f"\n=== 测试页面：{name} ===")
    conn = http.client.HTTPConnection('localhost', 5000)
    conn.request('GET', url)
    response = conn.getresponse()
    print(f"状态码: {response.status} {response.reason}")
    print(f"Content-Type: {response.getheader('Content-Type')}")
    
    # 读取页面内容
    content = response.read().decode('utf-8')
    conn.close()
    
    # 检查页面中是否包含关键元素
    if 'layui' in content:
        print("✓ 页面包含layui引用")
    else:
        print("✗ 页面不包含layui引用")
    
    return content

# 测试登录页面
login_content = test_page('/login', '登录页')

# 测试首页
index_content = test_page('/', '首页')

print("\n=== 测试完成 ===")