"""Independent archived-data audit. Requires NumPy; never writes into the repository.
Usage: python scripts/scientific_audit.py /path/to/context-collapse [output-directory]
"""
import ast, collections, csv, hashlib, io, json, math, pathlib, random, re, sys, zipfile
import numpy as np
ROOT=pathlib.Path(sys.argv[1]).resolve()
OUT=pathlib.Path(sys.argv[2]).resolve() if len(sys.argv)>2 else pathlib.Path(__file__).resolve().parent
if OUT == ROOT or ROOT in OUT.parents:
    raise ValueError('Choose an audit output directory outside the preserved repository')
OUT.mkdir(parents=True,exist_ok=True)
errors=[]; checks=collections.Counter(); datasets={}; allacc=[]; calibration=[]; parsed=[]
def check(ok,label):
 checks[label]+=1
 if not ok:errors.append(label)
def csvrows(data):return list(csv.DictReader(io.StringIO(data)))
def write(name,rows):
 if rows:
  with (OUT/name).open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def analyze_prompt(r):
 text=r['prompt'];directory=text.split('Official directory:\n')[1].split('\nWorking notes:')[0]
 official=dict(re.findall(r'^(\w+) reports directly to (\w+)\.$',directory,re.M))
 working=text.split('Working notes:\n')[1].split('\nWho is ')[0].split('\nVerified audit')[0].split('\nRepeated working')[0]
 notes=dict(re.findall(r'^(\w+) reports directly to (\w+)\.$',working,re.M))
 start,depth=re.search(r"Who is (\w+)'s manager exactly (\d+) reporting",text).groups()
 answer=start;path=[]
 for _ in range(int(depth)):path.append(answer);answer=official[answer]
 options=dict(re.findall(r'^([ABCD])\. (\w+)$',text,re.M))
 key=next(k for k,v in options.items() if v==answer)
 check(key==r['key'],'ground_truth_from_directory')
 check(len(official)==10 and len(notes)==10,'ten_records')
 check(len(options)==4 and len(set(options.values()))==4,'unique_answer_options')
 check(int(depth)==r['depth'],'question_depth')
 changed={a for a in official if notes[a]!=official[a]}
 if 'level' in r:check(len(changed)==round(10*r['level']),'realized_contamination')
 if 'affected' in r:check(r['affected']==bool(changed.intersection(path)),'affected_flag')
 if r.get('condition')=='audit':check(text.split('Verified audit (authoritative):\n')[1].split('\nWho is ')[0]==directory,'audit_is_correct_copy')
 if r.get('condition')=='repeat':check(text.split('Repeated working notes (not authoritative):\n')[1].split('\nWho is ')[0]==working,'repeat_is_working_copy')
 return {'seed':r['seed'],'model':r['model'],'depth':r['depth'],'level':r.get('level',0),'condition':r.get('condition','calibration'),'changed':len(changed),'key':key,'affected':bool(changed.intersection(path)),'false_answer_in_options':notes[start] in options.values() if start in changed else None}
for v,count,seeds in [(5,1300,set(range(100,150))),(6,10800,set(range(10000,10200)))]:
 with zipfile.ZipFile(ROOT/f'data/context-collapse-v{v}-results.zip') as z:
  check(z.testzip() is None,'zip_crc')
  rows=[json.loads(x) for x in z.read('results.jsonl').splitlines()];datasets[v]=rows
  check(len(rows)==count,'row_count')
  check({r['seed'] for r in rows}==seeds,'seed_coverage')
  keys=[tuple(r[k] for k in ['model','seed','depth','style','level','condition']) for r in rows]
  check(len(keys)==len(set(keys)),'unique_observation_keys')
  groups=collections.defaultdict(list)
  for r in rows:
   s=r['scores'];check(len(s)==4 and all(math.isfinite(x) for x in s),'finite_four_scores')
   check(r['answer']=='ABCD'[np.argmax(s)],'stored_argmax')
   check(type(r['correct']) is bool and r['correct']==(r['answer']==r['key']),'stored_correctness')
   parsed.append({'version':v,**analyze_prompt(r)})
   groups[(r['model'],r['depth'],r['level'],r['condition'])].append(r)
  for key,g in sorted(groups.items()):
   check({r['seed'] for r in g}==seeds,'complete_group_seeds')
   allacc.append(dict(version=v,model=key[0],depth=key[1],level=key[2],condition=key[3],correct=sum(r['answer']==r['key'] for r in g),n=len(g),accuracy=sum(r['answer']==r['key'] for r in g)/len(g)))
  computed={(r['model'],r['depth'],r['level'],r['condition']):r for r in allacc if r['version']==v}
  for source,table in [('archive',csvrows(z.read('summary.csv').decode())),('release',csvrows((ROOT/f'results/v{v}_recomputed.csv').read_text()))]:
   check(len(table)==len(computed),f'v{v}_{source}_summary_count')
   for r in table:
    c=computed[(r['model'],int(r.get('depth',1)),float(r['level']),r['condition'])]
    check(int(r['n'])==c['n'] and math.isclose(float(r['accuracy']),c['accuracy'],abs_tol=1e-15),f'v{v}_{source}_summary_values')
  for r in [json.loads(x) for x in z.read('qualification.jsonl').splitlines()]:
   c=computed[(r['model'],r.get('depth',1),0,'working')]
   check(c['accuracy']==r['baseline'] and c['n']==r['n'] and (c['accuracy']>=.8)==r['qualified'],'qualification')
  if v==5:
   for r in [json.loads(x) for x in z.read('calibration.jsonl').splitlines()]:
    analyze_prompt(r);check(r['answer']=='ABCD'[np.argmax(r['scores'])] and r['correct']==(r['answer']==r['key']),'calibration_scores')
    calibration.append(r)
  else:
   archived_tests=csvrows(z.read('paired_tests.csv').decode())
   diagnostics=[json.loads(x) for x in z.read('diagnostics.jsonl').splitlines()]
# Independently implement two-sided exact paired binomial/McNemar and Holm.
rng=np.random.default_rng(63401);tests=[]
for model in sorted({r['model'] for r in datasets[6]}):
 for label,a,b in [('degradation',(0,'working'),(.5,'working')),('recovery',(.5,'working'),(.5,'audit')),('audit_vs_repeat',(.5,'repeat'),(.5,'audit'))]:
  left={r['seed']:int(r['answer']==r['key']) for r in datasets[6] if r['model']==model and (r['level'],r['condition'])==a}
  right={r['seed']:int(r['answer']==r['key']) for r in datasets[6] if r['model']==model and (r['level'],r['condition'])==b}
  check(set(left)==set(right),'paired_seed_alignment')
  delta=np.array([right[s]-left[s] for s in sorted(left)],dtype=int)
  wins=int(sum(delta==1));losses=int(sum(delta==-1));discordant=wins+losses
  p=min(1.0,2*sum(math.comb(discordant,i) for i in range(min(wins,losses)+1))/2**discordant)
  # Reproduce the original 5,000-resample percentile procedure, including shared RNG ordering.
  boot=rng.choice(delta,size=(5000,len(delta)),replace=True).mean(axis=1)
  lo,hi=100*np.quantile(boot,[.025,.975])
  # Independent exact empirical-bootstrap distribution via repeated convolution.
  mass=np.array([1.]);single=np.array([losses,len(delta)-discordant,wins])/len(delta)
  for _ in delta:mass=np.convolve(mass,single)
  cdf=np.cumsum(mass);exlo=(np.searchsorted(cdf,.025)-len(delta))*100/len(delta);exhi=(np.searchsorted(cdf,.975)-len(delta))*100/len(delta)
  tests.append(dict(model=model,contrast=label,n=len(delta),wins=wins,losses=losses,delta_pp=100*float(delta.mean()),p=p,p_holm=0,ci_low_pp=float(lo),ci_high_pp=float(hi),exact_bootstrap_low_pp=float(exlo),exact_bootstrap_high_pp=float(exhi)))
running=0
for i,t in enumerate(sorted(tests,key=lambda r:r['p'])):
 running=max(running,min(1,(len(tests)-i)*t['p']));t['p_holm']=running
for source,table in [('archive',archived_tests),('release',csvrows((ROOT/'results/paired_recomputed.csv').read_text()))]:
 check(len(table)==9,f'{source}_test_count')
 for r in table:
  t=next(t for t in tests if t['model']==r['model'] and t['contrast']==r['contrast'])
  for field in ['n','delta_pp','p','p_holm']+(['ci_low_pp','ci_high_pp'] if source=='archive' else []):
   check(math.isclose(float(r[field]),t[field],rel_tol=1e-12,abs_tol=1e-25),f'{source}_{field}')
# Regenerate all recorded prompts using only pure generator definitions from supplied notebook.
nb=json.loads((ROOT/'notebooks/Context_Collapse_V6.ipynb').read_text())
functions=[]
for cell in nb['cells']:
 if cell['cell_type']=='code':
  tree=ast.parse(''.join(cell['source']))
  functions.extend(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['make_case','prompt'])
namespace={'random':random};exec(compile(ast.Module(body=functions,type_ignores=[]),'generator','exec'),namespace)
for v,rows in datasets.items():
 for r in rows:
  p,k,a=namespace['prompt'](namespace['make_case'](r['seed'],r['depth']),r['depth'],r['level'],r['condition'],r['style'])
  check((p,k,a)==(r['prompt'],r['key'],r['affected']),f'v{v}_generator_match')
write('accuracies.csv',allacc);write('paired_tests_verified.csv',tests)
cal=[]
for key in sorted({(r['model'],r['depth'],r['style']) for r in calibration}):
 g=[r for r in calibration if (r['model'],r['depth'],r['style'])==key]
 cal.append(dict(model=key[0],depth=key[1],style=key[2],n=len(g),correct=sum(r['correct'] for r in g),accuracy=sum(r['correct'] for r in g)/len(g)))
write('calibration.csv',cal)
# Affected-question accuracy at every level; meaningful interpretation check.
affected=[]
for model in sorted({r['model'] for r in datasets[6]}):
 for level in sorted({r['level'] for r in datasets[6]}):
  for flag in [False,True]:
   g=[r for r in datasets[6] if r['model']==model and r['level']==level and r['condition']=='working' and r['affected']==flag]
   affected.append(dict(model=model,level=level,affected=flag,n=len(g),correct=sum(r['correct'] for r in g),accuracy=sum(r['correct'] for r in g)/len(g) if g else None))
write('affected_accuracy.csv',affected)
summary={'numpy_version':np.__version__,'checks':dict(checks),'errors':dict(collections.Counter(errors)),'diagnostics_archived_only':diagnostics,'nominal_to_realized':{str(x):round(10*x)/10 for x in [0,.1,.25,.5,.75,1]},'main_predictions':12100,'additional_calibration_predictions':len(calibration),'unique_calibration_seeds':sorted({r['seed'] for r in calibration}),'calibration':cal,'ties':{str(v):sum(r['scores'].count(max(r['scores']))>1 for r in rows) for v,rows in datasets.items()},'raw_archives_sha256':{str(v):hashlib.sha256((ROOT/f'data/context-collapse-v{v}-results.zip').read_bytes()).hexdigest() for v in [5,6]}}
(OUT/'verification.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2));print(json.dumps(tests,indent=2))
if errors:sys.exit(1)
