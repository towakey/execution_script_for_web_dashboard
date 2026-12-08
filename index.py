#!/usr/bin/env python
# -*- coding: utf-8 -*-
import datetime
import os
import subprocess
import sys
import traceback
import urllib.parse

from dashboard_common import (
    LOG_DIR,
    esc,
    find_script,
    load_scripts,
    log_path,
    redirect,
    script_args,
    script_path,
    send_html,
)


def render_dashboard(scripts):
    cards = []
    for item in scripts:
        sid = urllib.parse.quote(item['id'], safe='')
        args = ' '.join(script_args(item)) or '(なし)'
        cards.append(u'''<section class="card">
<div class="card-main">
<h2>{name}</h2>
<div class="meta">{script}<br>引き数: {args} / ログ: logs/{log}</div>
</div>
<form method="post" action="index.py">
<input type="hidden" name="id" value="{id_attr}">
<button type="submit">実行</button>
</form>
<a class="button secondary" href="log.py?id={id_url}">ログ</a>
</section>'''.format(
            name=esc(item['name']),
            script=esc(script_path(item)),
            args=esc(args),
            log=esc(item['log']),
            id_attr=esc(item['id']),
            id_url=sid,
        ))
    if cards:
        content = '<h1>Pythonスクリプト実行ダッシュボード</h1>' + '\n'.join(cards)
    else:
        content = '<h1>Pythonスクリプト実行ダッシュボード</h1><p class="muted">setting.jsonに実行対象がありません。</p>'
    send_html('200 OK', 'Pythonスクリプト実行ダッシュボード', content)


def start_script(item):
    if not os.path.isdir(LOG_DIR):
        os.makedirs(LOG_DIR)
    path = script_path(item)
    log_file = log_path(item)
    cmd = [sys.executable, '-u', path] + script_args(item)
    env = os.environ.copy()
    env['PYTHONIOENCODING'] = 'utf-8'
    creationflags = 0
    if os.name == 'nt':
        creationflags = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS

    with open(log_file, 'ab') as log:
        start = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log.write(('\n--- 実行開始 {} ---\n'.format(start)).encode('utf-8'))
        log.flush()
        try:
            subprocess.Popen(
                cmd,
                cwd=os.path.dirname(path),
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=subprocess.STDOUT,
                env=env,
                close_fds=True,
                creationflags=creationflags,
            )
        except Exception:
            log.write(('実行開始に失敗しました\n{}\n'.format(traceback.format_exc())).encode('utf-8'))


def read_post_id():
    try:
        length = int(os.environ.get('CONTENT_LENGTH') or '0')
    except ValueError:
        length = 0
    body = sys.stdin.buffer.read(length).decode('utf-8', 'replace')
    values = urllib.parse.parse_qs(body)
    return values.get('id', [''])[0]


def main():
    try:
        scripts = load_scripts()
    except Exception as e:
        send_html('500 Internal Server Error', '設定エラー', '<h1>設定エラー</h1><div class="error">{}</div>'.format(esc(e)))
        return

    if os.environ.get('REQUEST_METHOD', 'GET').upper() == 'POST':
        script_id = read_post_id()
        item = find_script(scripts, script_id)
        if item is None:
            send_html('404 Not Found', '対象なし', '<h1>対象なし</h1><div class="error">指定されたidはsetting.jsonにありません。</div>')
            return
        try:
            start_script(item)
        except Exception as e:
            send_html('500 Internal Server Error', '実行エラー', '<h1>実行エラー</h1><div class="error">{}</div>'.format(esc(e)))
            return
        redirect('log.py?id={}'.format(urllib.parse.quote(script_id, safe='')))
        return

    render_dashboard(scripts)


if __name__ == '__main__':
    main()
