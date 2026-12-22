#!/usr/bin/env python3
"""
HTML按钮控制Python后端输出示例
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse
import json
import threading
import time
import os


class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):
    """简单的HTTP请求处理器"""

    def do_GET(self):
        """处理GET请求"""
        parsed_path = urllib.parse.urlparse(self.path)

        if parsed_path.path == '/':
            # 返回HTML页面
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()

            with open('index.html', 'rb') as f:
                self.wfile.write(f.read())

        elif parsed_path.path == '/api/button-click':
            # 处理按钮点击API
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()

            # 输出 "111" 到控制台
            print("\n" + "=" * 50)
            print("111" * 10)  # 输出10个111，更明显
            print("按钮被点击了！")
            print("=" * 50 + "\n")

            # 返回成功响应
            response = {
                'status': 'success',
                'message': '按钮点击已接收，Python后端已输出111',
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
            }
            self.wfile.write(json.dumps(response).encode('utf-8'))

        elif parsed_path.path == '/api/status':
            # 状态检查接口
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()

            response = {
                'status': 'running',
                'server': 'Python HTTP Server',
                'time': time.strftime('%Y-%m-%d %H:%M:%S')
            }
            self.wfile.write(json.dumps(response).encode('utf-8'))

        elif parsed_path.path == '/favicon.ico':
            # 忽略favicon请求
            self.send_response(204)
            self.end_headers()

        else:
            # 404 页面
            self.send_response(404)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(b'<h1>404 Not Found</h1>')

    def do_POST(self):
        """处理POST请求"""
        if self.path == '/api/button-click':
            # 获取POST数据
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length).decode('utf-8')

            # 解析JSON数据
            try:
                data = json.loads(post_data)
                click_count = data.get('count', 1)
            except:
                click_count = 1

            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()

            # 输出 "111" 到控制台
            print("\n" + "=" * 50)
            print("111" * 10)  # 输出10个111
            print(f"按钮被点击了！这是第 {click_count} 次点击")
            print("=" * 50 + "\n")

            # 返回成功响应
            response = {
                'status': 'success',
                'message': f'按钮点击已接收，Python后端已输出111（第{click_count}次）',
                'count': click_count,
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
            }
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        """自定义日志输出，避免每次都输出访问日志"""
        # 只输出重要的请求
        if '/api/button-click' in self.path:
            print(f"[{self.log_date_time_string()}] 按钮点击请求来自: {self.client_address[0]}")
        # 其他请求静默处理


def start_server(port=8000):
    """启动HTTP服务器"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, SimpleHTTPRequestHandler)

    print(f"""
    ========================================
    Python HTTP 服务器已启动！

    访问地址: http://localhost:{port}

    服务器信息:
    - 端口: {port}
    - 时间: {time.strftime('%Y-%m-%d %H:%M:%S')}

    点击页面上的按钮，Python控制台会输出 "111"
    ========================================
    """)

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\n服务器正在关闭...")
        httpd.server_close()
        print("服务器已关闭")


if __name__ == '__main__':
    import sys

    # 设置端口
    port = 8000
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print(f"警告: 无效的端口号 '{sys.argv[1]}'，使用默认端口 8000")

    # 检查HTML文件是否存在
    if not os.path.exists('index.html'):
        print("警告: index.html 文件不存在，正在创建...")
        create_html_file()

    # 启动服务器
    start_server(port)