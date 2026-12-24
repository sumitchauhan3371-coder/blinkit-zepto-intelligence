"""Load pinned review snapshots. Raw user text is never exported."""
import hashlib
import json
import re
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RULES = json.loads((ROOT/'src/rules.json').read_text(encoding='utf8'))
START, END = '2026-05-11', '2026-07-26'
SOURCES = {
    'reviews.csv': (
        'https://raw.githubusercontent.com/mdaniq45/E-Commerce-BlinkIt-vs-Zepto-vs-JioMart-Reviews-Analysia/6254c450c478d7ff92664a46b0b0cbfb1b07d585/reviews.csv',
        '5d3bb24ee7185612e66f57cf2e21d99e9d628a15d3d68989b8cf560996e9f138'),
    'reviews_export.json': (
        'https://raw.githubusercontent.com/ShaheenBsyed/Zepto-Reviews-Engine/9cbe047d5f056cfc676f8f8a2ae8163cc5be9cde/frontend/public/outputs/reviews_export.json',
        '824577c38ba1a5a0f8fdad90f457b73654c726f0e9b175dee6a1f0766189dc76')
}
TOPICS = [row[0] for row in RULES['topics']]
aliases = {word: k for k, words in RULES['aliases'].items() for word in words}
known = re.compile(r'(?<![a-z\u0900-\u097f])(?:' + '|'.join(map(re.escape, sorted(aliases,key=len,reverse=True))) + r')(?![a-z\u0900-\u097f])')
words = re.compile('[a-z]{2,}')
compiled = [re.compile('(?:^|[^a-z])(?:'+pattern+')(?![a-z])') for _,pattern,_ in RULES['topics']]

def normalize(text):
    return known.sub(lambda m: aliases[m.group()],text.lower())

def tokenize(text):
    return words.findall(normalize(text))

def load_data(raw):
    raw.mkdir(exist_ok=True,parents=True)
    for file,(url,sha) in SOURCES.items():
        path=raw/file
        data=path.read_bytes() if path.exists() else urlopen(url,timeout=90).read()
        if hashlib.sha256(data).hexdigest()!=sha:
            raise ValueError(f'Unexpected file contents for {file}. Verify the source and revision.')
        if not path.exists():
            path.write_bytes(data)
    a=pd.read_csv(raw/'reviews.csv').rename(columns={'platform':'app','review':'text'})
    a=a[a.app.isin(['blinkit','zepto'])].copy()
    # English month names are independent of the host locale.
    for i,month in enumerate('January February March April May June July August September October November December'.split(),1):
        a.date=a.date.str.replace(month,str(i),regex=False)
    a.date=pd.to_datetime(a.date,format='%d %m %Y')
    z=pd.read_json(raw/'reviews_export.json')
    z=z[(z.source=='play_store') & z.app.isin(['blinkit','zepto'])]
    d=pd.concat([a,z])[['date','app','text','rating']].copy().dropna()
    d['text']=d.text.str.replace(r'\s+',' ',regex=True).str.strip().str.lower()
    d=d[d.rating.between(1,5)&(d.text!='')].sort_values('date',kind='stable')
    d=d.drop_duplicates('text',keep='first').reset_index(drop=True)
    d['brand']=d.app.str.title()
    d['low']=(d.rating<=2).astype(int)
    d['label']=d.rating.map({1:0,2:0,3:1,4:2,5:2})
    d['week']=(d.date-pd.to_timedelta(d.date.dt.weekday,unit='d')).dt.strftime('%Y-%m-%d')
    d['role']='After window'
    d.loc[d.date<START,'role']='Train'
    d.loc[d.date.between(START,END),'role']='Compare'
    d['alias']=d.text.map(lambda t:int(known.search(t) is not None))
    d['rival']=[int(('zepto' if a=='blinkit' else 'blinkit') in t) for a,t in zip(d.app,d.text)]
    d['switch']=d.rival * d.text.map(lambda t:int(bool(re.search(RULES['switch'],t))))
    cleaned=d.text.map(normalize)
    for key,rx in zip(TOPICS,compiled):
        d[key]=[int(bool(rx.search(s) or rx.search(t))) for s,t in zip(cleaned,d.text)]
    return d

