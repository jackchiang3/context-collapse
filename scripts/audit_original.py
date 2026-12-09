"""Recompute archived scores and paired comparisons; no model inference."""
import json, zipfile, pathlib, math, csv
from collections import defaultdict
from statistics import mean
ROOT=pathlib.Path(__file__).parent
for v in (5,6):
    with zipfile.ZipFile(ROOT/'data'/f'context-collapse-v{v}-results.zip') as z:
        rows=[json.loads(x) for x in z.read('results.jsonl').splitlines()]
    groups=defaultdict(dict)
    for r in rows:
        assert r['correct']==(r['answer']==r['key'])
        assert r['answer']=='ABCD'[max(range(4),key=lambda i:r['scores'][i])]
        k=(r['model'],r['depth'],r['level'],r['condition'])
        assert r['seed'] not in groups[k]
        groups[k][r['seed']]=int(r['correct'])
    print(f'V{v}: {len(rows)} validated records')
    with open(ROOT/f'v{v}_recomputed.csv','w') as f:
        w=csv.writer(f); w.writerow(['model','depth','level','condition','accuracy','n'])
        for k,g in sorted(groups.items()): w.writerow([*k,mean(g.values()),len(g)])
    if v==6:
        tests=[]
        for m in sorted({r['model'] for r in rows}):
            for label,a,b in [('degradation',(.5,'working'),(0,'working')),('recovery',(.5,'audit'),(.5,'working')),('audit_vs_repeat',(.5,'audit'),(.5,'repeat'))]:
                x,y=groups[(m,1,*a)],groups[(m,1,*b)]; assert x.keys()==y.keys()
                d=[x[s]-y[s] for s in x]; p1=d.count(1); p0=d.count(-1); n=p1+p0
                p=min(1,2*sum(math.comb(n,i) for i in range(min(p1,p0)+1))/2**n)
                tests.append([m,label,len(d),100*mean(d),p])
        adj=0
        for i,t in enumerate(sorted(tests,key=lambda t:t[-1])):
            adj=max(adj,min(1,(len(tests)-i)*t[-1])); t.append(adj)
        with open(ROOT/'paired_recomputed.csv','w') as f:
            w=csv.writer(f);w.writerow(['model','contrast','n','delta_pp','p','p_holm']);w.writerows(tests)
