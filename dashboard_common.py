# -*- coding: utf-8 -*-
import html as html_lib
import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETTING_FILE = os.path.join(BASE_DIR, 'setting.json')
LOG_DIR = os.path.join(BASE_DIR, 'logs')


def esc(value):
    return html_lib.escape(str(value), quote=True)


def load_scripts():
    with open(SETTING_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    scripts = data.get('scripts', [])
    if not isinstance(scripts, list):
        raise ValueError('setting.jsonのscriptsは配列にしてください')
    ids = set()
    for i, item in enumerate(scripts, 1):
        if not isinstance(item, dict):
            raise ValueError('scriptsの{}件目が不正です'.format(i))
        for key in ('id', 'name', 'script', 'log'):
            if not item.get(key):
                raise ValueError('scriptsの{}件目に{}がありません'.format(i, key))
        if item['id'] in ids:
            raise ValueError('idが重複しています: {}'.format(item['id']))
        ids.add(item['id'])
        if not isinstance(item.get('args', []), list):
            raise ValueError('{}のargsは配列にしてください'.format(item['id']))
    return scripts


def find_script(scripts, script_id):
    for item in scripts:
        if item['id'] == script_id:
            return item
    return None


def script_path(item):
    path = str(item['script'])
    if not os.path.isabs(path):
        path = os.path.join(BASE_DIR, path)
    return os.path.abspath(path)


def script_args(item):
    return [str(x) for x in item.get('args', [])]


def log_path(item):
    root = os.path.abspath(LOG_DIR)
    path = os.path.abspath(os.path.join(root, str(item['log'])))
    try:
        inside = os.path.commonpath([root, path]) == root
    except ValueError:
        inside = False
    if not inside:
        raise ValueError('logはlogsフォルダ内のファイル名にしてください')
    return path


def send_response(status, body, content_type='text/html; charset=utf-8', extra_headers=None):
    if isinstance(body, str):
        body = body.encode('utf-8')
    headers = [
        'Status: {}'.format(status),
        'Content-Type: {}'.format(content_type),
        'Cache-Control: no-store',
    ]
    if extra_headers:
        headers.extend(extra_headers)
    headers.append('Content-Length: {}'.format(len(body)))
    head = '\r\n'.join(headers).encode('ascii') + b'\r\n\r\n'
    sys.stdout.buffer.write(head + body)


def redirect(location):
    send_response('302 Found', b'', extra_headers=['Location: {}'.format(location)])


def html_page(title, body):
    page = u'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
body{margin:0;background:#f4f6f8;color:#222;font-family:"Segoe UI","Yu Gothic UI","Meiryo",sans-serif}
main{max-width:980px;margin:32px auto;padding:0 16px}
h1{font-size:24px;margin:0 0 20px}
.card{display:flex;align-items:center;gap:16px;background:#fff;border:1px solid #ddd;border-radius:8px;padding:16px;margin:12px 0;box-shadow:0 1px 2px rgba(0,0,0,.05)}
.card-main{flex:1;min-width:0}
h2{font-size:18px;margin:0 0 6px}
.meta{color:#666;font-size:13px;overflow-wrap:anywhere}
button,.button{display:inline-block;border:1px solid #0b5cad;border-radius:5px;background:#0f6cbd;color:#fff;padding:9px 18px;font-size:14px;text-decoration:none;cursor:pointer;white-space:nowrap}
.button.secondary{background:#fff;color:#0b5cad}
button:hover,.button:hover{filter:brightness(.95)}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#1e1e1e;color:#eee;border-radius:8px;padding:16px;line-height:1.45}
.error{background:#fff3f3;border:1px solid #e5a3a3;border-radius:8px;padding:14px;color:#9b1c1c}
.muted{color:#666}
.toolbar{display:flex;gap:10px;margin:14px 0}
@media(max-width:650px){.card{align-items:flex-start;flex-direction:column}}
</style>
</head>
<body><main>__BODY__</main></body>
</html>'''
    return page.replace('__TITLE__', esc(title)).replace('__BODY__', body)


def send_html(status, title, body, extra_headers=None):
    send_response(status, html_page(title, body), extra_headers=extra_headers)
