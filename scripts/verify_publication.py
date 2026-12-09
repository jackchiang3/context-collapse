"""Recompute science and check the revised manuscript/metadata without changing files."""
from pathlib import Path
import csv,json,math,re,subprocess,sys,tempfile
from markdown_it import MarkdownIt
from pypdf import PdfReader
from scipy.stats import binomtest
import yaml
ROOT=Path(__file__).resolve().parents[1]

def need(ok,message):
    if not ok:raise ValueError(message)

def equal_number(actual,expected):
    return math.isclose(float(actual),float(expected),rel_tol=1e-5,abs_tol=1e-12)

subprocess.run([sys.executable,str(ROOT/'scripts/verify.py')],check=True)
with tempfile.TemporaryDirectory(prefix='context-collapse-audit-') as tmp:
    run=subprocess.run([sys.executable,str(ROOT/'scripts/scientific_audit.py'),str(ROOT),tmp],check=True,capture_output=True,text=True)
    report=json.loads((Path(tmp)/'verification.json').read_text())
    need(not report['errors'],'Scientific verification failures')
    for name in ['accuracies.csv','paired_tests_verified.csv','calibration.csv','affected_accuracy.csv']:
        with (Path(tmp)/name).open(newline='') as f,(ROOT/'results/audit-v1.1'/name).open(newline='') as g:
            need(list(csv.reader(f))==list(csv.reader(g)),f'Audit output differs: {name}')
    accuracies=list(csv.DictReader((Path(tmp)/'accuracies.csv').open()))
    tests=list(csv.DictReader((Path(tmp)/'paired_tests_verified.csv').open()))
for r in tests:
    wins,losses=int(r['wins']),int(r['losses'])
    need(math.isclose(binomtest(wins,wins+losses).pvalue,float(r['p']),rel_tol=1e-12),'SciPy exact-test disagreement')

def acc(version,model,level,condition='working'):
    return 100*float(next(r['accuracy'] for r in accuracies if r['version']==str(version) and r['model']==model and float(r['level'])==level and r['condition']==condition and r['depth']=='1'))
models=['Qwen/Qwen2.5-7B-Instruct','Qwen/Qwen2.5-3B-Instruct','HuggingFaceTB/SmolLM2-1.7B-Instruct']
md=(ROOT/'manuscript.md').read_text();tokens=MarkdownIt().enable('table').parse(md)
tables=[];table=None;row=None
for token in tokens:
    if token.type=='table_open':table=[]
    elif token.type=='table_close':tables.append(table);table=None
    elif table is not None:
        if token.type=='tr_open':row=[]
        elif token.type=='inline':row.append(token.content)
        elif token.type=='tr_close':table.append(row)
need(len(tables)==5,'Expected five rendered manuscript tables')
need([len(t) for t in tables]==[5,7,4,4,10],'Manuscript table coverage mismatch')
need(all(len(row)==columns for table,columns in zip(tables,[3,4,4,3,4]) for row in table),'Manuscript table column mismatch')
need(tables[0][1:]==[['Models','2','3'],['Environments','50','200'],['Contamination levels','4','6'],['Scored predictions','1,300','10,800']],'Design table mismatch')
for row,level in zip(tables[1][1:],[0,.1,.25,.5,.75,1]):
    need(equal_number(row[0].strip('%'),100*level),'Exposure label mismatch')
    for value,model in zip(row[1:],models):need(equal_number(value.strip('%'),acc(6,model,level)),'Degradation table mismatch')
for row,model in zip(tables[2][1:],models):
    for value,condition in zip(row[1:],['working','repeat','audit']):need(equal_number(value.strip('%'),acc(6,model,1,condition)),'Recovery table mismatch')
for row,(level,condition) in zip(tables[3][1:],[(0,'working'),(.5,'working'),(.5,'audit')]):
    for value,version in zip(row[1:],[5,6]):need(equal_number(value.strip('%'),acc(version,models[0],level,condition)),'Replication table mismatch')
ordered=[r for model in [models[1],models[0],models[2]] for r in tests if r['model']==model]
need(len(tables[4])==10,'Expected nine paired contrasts')
for row,r in zip(tables[4][1:],ordered):
    low,high=[float(x) for x in row[2].strip('[]').split(',')]
    for a,b in [(row[1],r['delta_pp']),(low,r['ci_low_pp']),(high,r['ci_high_pp']),(row[3],r['p_holm'])]:need(equal_number(a,b),'Paired table mismatch')
for phrase in ['5,000','63401','20%','80%','unadjusted','Not peer reviewed','CC BY 4.0']:
    need(phrase in md,f'Missing disclosure: {phrase}')
for target in re.findall(r'\]\(([^)]+)\)',md):
    if not target.startswith(('http://','https://')):need((ROOT/target).is_file(),f'Missing manuscript asset: {target}')
reader=PdfReader(ROOT/'manuscript/Context_Collapse_Preprint_v1.1.pdf')
pdf='\n'.join(page.extract_text() for page in reader.pages)
need(len(reader.pages)>=4 and not reader.attachments,'PDF shape/attachment check failed')
# Every text-level numeric token in the Markdown must survive PDF rendering.
from collections import Counter
pdf=re.sub(r'Context Collapse \| Preliminary preprint v1.1.0 \| CC BY 4.0 \| Not peer reviewed\n\d+\n','',pdf)
# Images and their alt captions are separately rendered; compare token counts after stripping paths and markup URLs.
clean=re.sub(r'!\[([^]]+)\]\([^)]+\)',r'\1',md)
pattern=r'(?<![\w])[-+]?\d+(?:[,\.]\d+)*(?:e-\d+)?%?'
need(Counter(re.findall(pattern,clean))==Counter(re.findall(pattern,pdf)),'PDF/Markdown numeric-token mismatch')
cff=yaml.safe_load((ROOT/'CITATION.cff').read_text());meta=json.loads((ROOT/'.zenodo.json').read_text())
need(cff['version']==meta['version']=='1.1.0','Version mismatch')
need(cff['preferred-citation']['title']==meta['title'],'Title mismatch')
need(meta['upload_type']=='publication' and meta['publication_type']=='preprint','Zenodo resource type mismatch')
need(meta['license']=='cc-by-4.0' and 'MIT' in cff['license'],'License metadata mismatch')
need('doi' not in meta and 'doi' not in cff,'Unexpected unassigned DOI')
print('PASS: original preservation, raw-data science, SciPy tests, 5 manuscript tables, all 9 CIs, PDF numerical consistency and preprint metadata')
