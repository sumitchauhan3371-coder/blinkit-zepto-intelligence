"""Run with Python 3.11 or 3.12. See README for Windows instructions."""
from pathlib import Path
from src.dataset import DATA, ROOT
import argparse
import sqlite3
import pandas as pd

from src.prepare import TOPICS, load_data
from src.analysis import dump, summary, classify, monitor


def run(raw):
    d=load_data(raw)
    evaluation=classify(d)
    test=d[d.role=='Compare']
    w=summary(test)
    scans,errors=monitor(w)
    result=dict(weeks=w.to_dict('records'),errors=errors,evaluation=evaluation,
                raw=13120,clean=len(d),train=int((d.role=='Train').sum()),alias=int(test.alias.sum()))
    dump(DATA/'dashboard.json',result)
    db=DATA/'basketwatch.sqlite'
    temp=db.with_suffix('.tmp')
    if temp.exists():
        temp.unlink()
    con=sqlite3.connect(temp)
    try:
        keep=d[['role','brand','week','rating','low','label','pred','rival','switch','alias']].copy()
        keep.index.name='id'
        keep.to_sql('reviews',con)
        pd.DataFrame({'topic':TOPICS}).to_sql('topics',con,index=False)
        pairs=[(i,k) for k in TOPICS for i in d.index[d[k].eq(1)]]
        pd.DataFrame(pairs,columns=['id','topic']).to_sql('mentions',con,index=False)
        pd.DataFrame(scans).to_sql('signals',con,index=False)
        con.executescript((ROOT/'sql/analysis.sql').read_text(encoding='utf8'))
        for view in ['brand_summary','topic_gap']:
            table=pd.read_sql_query('select * from '+view,con)
            print(table.round(4).to_string(index=False))
        con.commit()
    finally:
        con.close()
    temp.replace(db)
    print('Deduplicated',len(d),'test',len(test),'aliases',result['alias'])
    print('Alerts',sum(r['flag'] for r in scans), 'MAE',errors)
    print('Evaluation', {key:val for key,val in evaluation['Overall'].items() if key!='report'})

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--raw',type=Path,default=ROOT/'data/raw')
    cli.add_argument('--render-only',action='store_true')
    cli.add_argument('--analysis-only',action='store_true')
    args=cli.parse_args()
    if args.render_only and args.analysis_only:
        cli.error('Choose one build mode')
    if not args.render_only:
        run(args.raw)
    if not args.analysis_only:
        from bi.build import build
        build()

