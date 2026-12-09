#!/usr/bin/env python3
"""Tạo bản HTML mới từ template v0.3, không ghi đè baseline."""
import argparse,json,re,html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TEMPLATE=ROOT/'viewer/Script_DNA_v0.3_9_kich_ban.html'
ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--version',required=True);a=ap.parse_args()
if a.output.resolve()==TEMPLATE.resolve():ap.error('Không ghi đè baseline')
d=json.loads(a.data.read_text(encoding='utf-8'));n=len(d['stories']);k=len(d['labels'])-1
if n<2:ap.error('Viewer cần ít nhất 2 bài')
s=TEMPLATE.read_text(encoding='utf-8');v=html.escape(a.version)
# Thay giao diện tĩnh trước khi nhúng JSON mới; giữ nguyên lời kể.
m=re.search(r'(<script[^>]*id="payload"[^>]*>)(.*?)(</script>)',s,re.S)
assert m,'Template thiếu payload'
s=s[:m.start(2)]+'__DNA_PAYLOAD_PLACEHOLDER__'+s[m.end(2):]
s=s.replace('v0.3',v).replace('9 cây',f'{n} cây').replace('9 kịch bản',f'{n} kịch bản').replace('repeat(9,minmax',f'repeat({n},minmax').replace('${f}/9','${f}/${S.length}').replace('13 chức năng',f'{k} chức năng').replace("$('a').value=2;$('b').value=3;","$('a').value=0;$('b').value=1;")
s=s.replace('avg(d/1000/f)','(f?avg(d/1000/f):"—")').replace('avg(q/f)','(f?avg(q/f):"—")').replace('avg(d/1000/q)','(q?avg(d/1000/q):"—")')
s=s.replace('__DNA_PAYLOAD_PLACEHOLDER__',json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'),1)
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(s,encoding='utf-8');print(a.output)
