#!/usr/bin/env python
# -*- coding: utf-8 -*-

import http.client

def test_static_file(url):
    """测试静态文件是否可以访问"""
    conn = http.client.HTTPConnection('localhost', 5000)
    conn.request('GET', url)
    response = conn.getresponse()
    print(f"URL: {url}")
    print(f"状态码: {response.status} {response.reason}")
    print(f"Content-Type: {response.getheader('Content-Type')}")
    print()
    conn.close()

# 测试几个关键静态文件
print("测试静态资源访问情况：")
print("=" * 50)
test_static_file('/static/layui/css/layui.css')
test_static_file('/static/layui/layui.js')
test_static_file('/static/layui/font/iconfont.woff2')
