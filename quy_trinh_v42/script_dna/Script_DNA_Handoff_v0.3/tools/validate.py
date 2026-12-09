#!/usr/bin/env python3
"""Kiểm tra SRT, dữ liệu và phân nhánh. Python 3, không cần thư viện ngoài."""
import argparse, json, re, hashlib, statistics, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def ms(t):
    h,m,s,k=map(int,re.split('[:,]',t));return ((h*60+m)*60+s)*1000+k

def parse_srt(p):
    raw=p.read_text(encoding='utf-8-sig').strip()
    cues=[]
    for block in re.split(r'\n\s*\n',raw):
        lines=block.splitlines(); a,b=lines[1].split(' --> ')
        cues.append(dict(id=int(lines[0]),start=ms(a),end=ms(b),text='\n'.join(lines[2:])))
    return cues

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--data',type=Path,default=ROOT/'data/script_dna_data.json');ap.add_argument('--sources',type=Path,default=ROOT/'sources');ap.add_argument('--output',type=Path,default=ROOT/'reports/validation.json');ap.add_argument('--viewer',type=Path);args=ap.parse_args()
    d=json.loads(args.data.read_text(encoding='utf-8')); errors=[]; stories=[]; all_groups=[]; used=set()
    files=list(args.sources.glob('*.srt'))
    for s in d['stories']:
        name=s['name']; matches=[f for f in files if f.name.split(' [')[0]==name]; cs=s['cues']; gs=s['groups']; ids=[c['id'] for c in cs]; gid=[i for g in gs for i in range(g['first'],g['last']+1)]; err=[]
        if len(matches)!=1:err.append('Không tìm được đúng 1 SRT gốc')
        else:
            f=matches[0]; used.add(f); orig=parse_srt(f)
            if orig!=cs:err.append('SRT khác dữ liệu JSON (ID, chữ hoặc timestamp)')
        if ids!=list(range(1,len(cs)+1)):err.append('ID không liên tục từ 1')
        if gid!=ids:err.append('Nhánh thiếu, trùng hoặc đảo ID')
        if any(c['end']<=c['start'] for c in cs):err.append('Cue có độ dài không dương')
        if any(c['start']<cs[i-1]['start'] for i,c in enumerate(cs) if i):err.append('Cue đảo timeline')
        if s['duration']!=cs[-1]['end']:err.append('Mốc cuối sai')
        if [g['phase'] for g in gs]!=sorted(g['phase'] for g in gs):err.append('Phase đảo thứ tự')
        metrics=[]
        for g in gs:
            subset=cs[g['first']-1:g['last']]
            if not subset or g['start']!=subset[0]['start'] or g['end']!=subset[-1]['end']:err.append('Ranh giới group sai: '+str(g));continue
            if not 1<=g['code']<len(d['labels']) or g['phase'] not in (0,1,2):err.append('Code/phase sai')
            lengths=[c['end']-c['start'] for c in subset]
            m={**g,'count':len(subset),'span_ms':g['end']-g['start'],'cue_sum_ms':sum(lengths),'cue_mean_ms':statistics.mean(lengths),'cue_min_ms':min(lengths),'cue_max_ms':max(lengths)};metrics.append(m);all_groups.append((name,m))
        cue_sum=sum(c['end']-c['start'] for c in cs)
        stories.append(dict(name=name,count=len(cs),duration_ms=s['duration'],first_start_ms=cs[0]['start'],cue_sum_ms=cue_sum,gap_net_ms=s['duration']-cue_sum,group_span_sum_ms=sum(m['span_ms'] for m in metrics),phase_span_ms=[sum(m['span_ms'] for m in metrics if m['phase']==p) for p in range(3)],phase_count=[sum(m['count'] for m in metrics if m['phase']==p) for p in range(3)],source=matches[0].name if len(matches)==1 else None,sha256=hashlib.sha256(matches[0].read_bytes()).hexdigest() if len(matches)==1 else None,errors=err,groups=metrics))
        errors.extend(f'{name}: {e}' for e in err)
    unused=[f.name for f in files if f not in used]
    if unused:errors.append('SRT chưa nhập: '+', '.join(unused))
    branches=[]
    for i in range(1,len(d['labels'])):
        g=[(n,m) for n,m in all_groups if m['code']==i]; present=len(set(n for n,m in g)); span=sum(m['span_ms'] for n,m in g); q=sum(m['count'] for n,m in g); spoken=sum(m['cue_sum_ms'] for n,m in g)
        branches.append(dict(code=i,label=d['labels'][i],present=present,sample_count=len(stories),occurrences=len(g),count=q,span_ms=span,mean_span_per_present_story_ms=span/present if present else None,mean_count_per_present_story=q/present if present else None,mean_cue_ms=spoken/q if q else None))
    if args.viewer:
        h=args.viewer.read_text(encoding='utf-8'); m=re.search(r'<script[^>]*id="payload"[^>]*>(.*?)</script>',h,re.S)
        if not m or json.loads(m.group(1))!=d:errors.append('HTML payload khác JSON')
    result=dict(status='PASS' if not errors else 'FAIL',story_count=len(stories),cue_count=sum(s['count'] for s in stories),errors=errors,stories=stories,branches=branches)
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(result['status'],result['story_count'],'stories',result['cue_count'],'cues',errors);return bool(errors)
if __name__=='__main__':sys.exit(main())
