# -*- coding: utf-8 -*-
import sys
import time

print(u'サンプルスクリプト開始 args={}'.format(sys.argv[1:]))
for i in range(1, 4):
    print(u'処理 {}/3'.format(i))
    time.sleep(1)
print(u'サンプルスクリプト終了')
