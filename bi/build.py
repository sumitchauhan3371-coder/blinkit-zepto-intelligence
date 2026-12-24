"""Embed one aggregate extract in both desktop reports."""
import csv
import io
import json
from pathlib import Path
from .powerbi import make_powerbi
from .tableau import make_tableau

BI=Path(__file__).resolve().parent
def build():
    data=json.loads((BI.parent/'outputs/dashboard.json').read_text(encoding='utf8'))
    topics=[k[0] for k in json.loads((BI.parent/'src/rules.json').read_text(encoding='utf8'))['topics']]
    types={'Week':'string','Brand':'string','Topic':'string'}
    keys=['Reviews','Low','Mixed','High','Stars','Rival','Preference','Matched','Tagged']
    types.update({k+'N':'int64' for k in keys})
    types.update(Age="int64",Hits='int64',AlertN='int64')
    flags={(r['week'],r['brand'],r['topic']) for r in data['signals'] if r['flag']}
    stream=io.StringIO()
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(types)
    for i,w in enumerate(data['weeks']):
        for topic in topics:
            key=(w['Week'],w['Brand'],topic)
            writer.writerow([*key,*(w[k] for k in keys),11-i//2,w[topic],int(key in flags)])
    raw=stream.getvalue().encode('utf8')
    make_powerbi(BI/'PowerBI',raw,types)
    make_tableau(BI/'Tableau',raw,types,topics)
    print('Packaged weekly topic counts for both BI clients.')

