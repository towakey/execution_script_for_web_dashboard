#!/usr/bin/env python
# -*- coding: utf-8 -*-
import os
import urllib.parse

from dashboard_common import esc, find_script, load_scripts, log_path, send_html


def read_log(path):
    if not os.path.exists(path):
        return None
    with open(path, 'rb') as f:
        return f.read().decode('utf-8', 'replace')


def main():
    query = urllib.parse.parse_qs(os.environ.get('QUERY_STRING', ''))
    script_id = query.get('id', [''])[0]
    try:
        scripts = load_scripts()
    except Exception as e:
        send_html('500 Internal Server Error', '設定エラー', '<h1>設定エラー</h1><div class="error">{}</div>'.format(esc(e)))
        return

    item = find_script(scripts, script_id)
    if item is None:
        send_html('404 Not Found', '対象なし', '<h1>対象なし</h1><div class="error">指定されたidはsetting.jsonにありません。</div>')
        return

    try:
        text = read_log(log_path(item))
    except Exception as e:
        send_html('500 Internal Server Error', 'ログ表示エラー', '<h1>ログ表示エラー</h1><div class="error">{}</div>'.format(esc(e)))
        return

    if text is None:
        text = '(ログファイルはまだありません)'
    elif text == '':
        text = '(ログは空です)'
    sid = urllib.parse.quote(script_id, safe='')
    body = u'''<h1>{name} のログ</h1>
<div class="toolbar">
<a class="button secondary" href="index.py">戻る</a>
<a class="button secondary" href="log.py?id={sid}">更新</a>
</div>
<pre>{log}</pre>'''.format(name=esc(item['name']), sid=sid, log=esc(text))
    send_html('200 OK', '{} のログ'.format(item['name']), body)


if __name__ == '__main__':
    main()
