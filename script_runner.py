# -*- coding: utf-8 -*-
import datetime
import os
import subprocess
import sys
import traceback


def write_text(log, text):
    log.write(text.encode('utf-8'))
    log.flush()


def main():
    if len(sys.argv) < 3:
        return 2
    script = os.path.abspath(sys.argv[1])
    log_file = sys.argv[2]
    args = sys.argv[3:]
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    env = os.environ.copy()
    env['PYTHONIOENCODING'] = 'utf-8'
    with open(log_file, 'ab', buffering=0) as log:
        start = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        write_text(log, '\n--- 実行開始 {} ---\n'.format(start))
        try:
            proc = subprocess.Popen(
                [sys.executable, '-u', script] + args,
                cwd=os.path.dirname(script),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                env=env,
                close_fds=True,
            )
        except Exception:
            write_text(log, '実行開始に失敗しました\n{}\n'.format(traceback.format_exc()))
            return 1

        while True:
            chunk = proc.stdout.read1(4096)
            if not chunk:
                break
            log.write(chunk)
            log.flush()
        result = proc.wait()
        end = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        write_text(log, '--- 実行終了 {} (終了コード: {}) ---\n'.format(end, result))
        return result


if __name__ == '__main__':
    sys.exit(main())
