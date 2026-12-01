#!/usr/bin/env python3
"""GPX 軌跡檢視器 — 極簡零依賴靜態伺服器。

用法:
    python3 server.py           # http://127.0.0.1:8000/
    python3 server.py 8080      # 指定埠號
    python3 server.py --lan     # 綁定所有介面（供手機等區域網路裝置使用）

提供:
    /             index.html（單頁式網頁應用）
    /api/gpx      gpx/ 資料夾中的檔案清單（JSON）
    /gpx/<file>   原始 GPX 檔案
"""
import json
import os
import re
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
GPX_DIR = os.path.join(ROOT, 'gpx')
FILE_RE = re.compile(r'\.gpx$', re.IGNORECASE)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def do_GET(self):
        if self.path.startswith('/api/gpx'):
            files = []
            if os.path.isdir(GPX_DIR):
                for name in sorted(os.listdir(GPX_DIR)):
                    if FILE_RE.search(name):
                        path = os.path.join(GPX_DIR, name)
                        files.append({
                            'name': name,
                            'size': os.path.getsize(path),
                            'mtime': os.path.getmtime(path),
                        })
            body = json.dumps(files).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().do_GET()

    def end_headers(self):
        # 開發用途：不讓瀏覽器快取，確保「重新載入清單」能看到最新檔案
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


def main():
    host = '127.0.0.1'
    port = 8000
    args = [a for a in sys.argv[1:]]
    if '--lan' in args:
        args.remove('--lan')
        host = '0.0.0.0'
    if args:
        try:
            port = int(args[0])
        except ValueError:
            print(f'無效的埠號: {args[0]}')
            sys.exit(1)
    server = ThreadingHTTPServer((host, port), Handler)
    print(f'GPX 軌跡檢視器已啟動 → http://{"localhost" if host == "127.0.0.1" else host}:{port}/')
    print('按 Ctrl+C 結束')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\n已停止')


if __name__ == '__main__':
    main()
