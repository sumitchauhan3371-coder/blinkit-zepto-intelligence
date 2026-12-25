"""Verify the packaged snapshot offline. Full mode also needs the original snapshots."""
import csv
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
out=ROOT/'outputs'
data=json.loads((out/'dashboard.json').read_text(encoding='utf8'))
db=sqlite3.connect((out/'basketwatch.sqlite').as_uri()+'?mode=ro',uri=True)
assert db.execute('pragma integrity_check').fetchone()[0]=='ok'
assert db.execute('select count(*) from reviews').fetchone()[0]==data['clean']==12897
assert dict(db.execute('select role,count(*) from reviews group by role'))=={'Train':7771,'Compare':5123,'After window':3}
assert 'text' not in [v[1] for v in db.execute('pragma table_info(reviews)')]
weeks=data['weeks']
assert len(weeks)==22 and sum(w['Reviews'] for w in weeks)==5123
for b,item in data['evaluation'].items():
    matrix=[[0]*3 for i in range(3)]
    for a,p,n in db.execute("select label,pred,count(*) from reviews where role='Compare' and (brand=? or ?='Overall') group by label,pred",(b,b)):
        matrix[a][p]=n
    assert matrix==item['matrix']
    assert sum(matrix[i][i] for i in range(3))/item['n']==item['accuracy']
    assert item['macro']>item['naiveMacro']
for r in data['signals']:
    prev=[w for w in weeks if w['Brand']==r['brand'] and w['Week']<r['week']]
    assert len(prev)>=4
    weights=[.72**j for j in range(len(prev))][::-1]
    expected=sum(w[r['topic']]*v for w,v in zip(prev,weights))/sum(w['Low']*v for w,v in zip(prev,weights))
    assert abs(expected-r['estimate'])<1e-12
    assert abs(r['reference']-sum(w[r['topic']] for w in prev[-4:])/sum(w['Low'] for w in prev[-4:]))<1e-12
    if r['actual'] is not None:
        assert r['q']>=r['p'] and r['q']>.05
assert sum(r['flag'] for r in data['signals'])==8
assert len(data['signals'])==144
assert db.execute('select count(*) from weekly_changes').fetchone()[0]==198
print('SQL, confusion matrices, 126 backtests, 18 forecasts passed.')
subprocess.run([sys.executable,'bi/verify_bi.py'],cwd=ROOT,check=True)
if '--full' in sys.argv:
    sys.path.insert(0,str(ROOT/'src'))
    from prepare import TOPICS, load_data
    raw=Path(sys.argv[sys.argv.index('--full')+1]) if sys.argv.index('--full')+1<len(sys.argv) else ROOT/'data/raw'
    d=load_data(raw)
    predictions=dict(db.execute("select id,pred from reviews where role='Compare'"))
    samples=[[d.at[i,'text'],pred,[k for k in TOPICS if d.at[i,k]]] for i,pred in predictions.items()]
    from reviews import classify, load_model
    model=load_model()
    perf={k:[0,0,0] for k in TOPICS}
    for text,label,matched in samples:
        result=classify(text,model)
        assert result['guess']==label and result['tags']==matched
        for key,(tp,fp,fn) in perf.items():
            expected=key in matched
            got=key in result['suggestions']
            perf[key]=[tp+int(got and expected),fp+int(got and not expected),fn+int(expected and not got)]
    for topic,(tp,fp,fn) in perf.items():
        assert abs(2*tp/(2*tp+fp+fn)-model['agreement'][topic])<1e-10
    print('Scorer, topic tags and agreement verified on',len(samples),'records.')
db.close()
