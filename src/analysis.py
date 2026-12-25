"""Classification, weekly topic monitoring and walk-forward forecasting."""
import json
import numpy as np
import pandas as pd
from scipy.stats import fisher_exact
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.metrics import confusion_matrix, f1_score, accuracy_score, classification_report
from src.prepare import ROOT, TOPICS, tokenize

def dump(file,data):
    file.write_text(json.dumps(data,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8')

def classify(d):
    tr=d.role.eq('Train')
    te=d.role.eq('Compare')
    v=TfidfVectorizer(tokenizer=tokenize,token_pattern=None,lowercase=False,ngram_range=(1,2),
                      min_df=8,max_features=4600,sublinear_tf=True)
    x=v.fit_transform(d.text[tr])
    clf=LogisticRegression(C=3.0,max_iter=600,class_weight='balanced',random_state=42)
    clf.fit(x,d.loc[tr,'label'])
    predictions=clf.predict(v.transform(d.text))
    d['pred']=predictions
    model={'bias':clf.intercept_.tolist(),'words':{name:[v.idf_[i],*clf.coef_[:,i]]
           for i,name in enumerate(v.get_feature_names_out())}}
    # Use a compact vocabulary with the same floating-point values during inference.
    # Weak supervision: earlier dictionary hits are training targets. Independent
    # linear classifiers can suggest topics without an exact keyword match.
    # Agreement with these weak labels is not an independent accuracy estimate.
    test_x=v.transform(d.text[te])
    learners=[]
    agreement={}
    for topic in TOPICS:
        svm=LinearSVC(C=2,penalty='l1',dual=False,class_weight='balanced',
                      random_state=42,max_iter=5000)
        svm.fit(x,d.loc[tr,topic])
        agreement[topic]=float(f1_score(d.loc[te,topic],svm.predict(test_x)))
        learners.append({'b':float(svm.intercept_[0]),
                         'w':{str(i):float(svm.coef_[0,i]) for i in np.flatnonzero(svm.coef_[0])}})
    model['topics']=learners
    model['agreement']=agreement
    dump(ROOT/'data/model.json',model)
    def result(mask):
        y=d.label[mask]
        p=d.pred[mask]
        base=[d.label[tr].mode().iat[0]]*len(y)
        return {'n':len(y),'matrix':confusion_matrix(y,p,labels=[0,1,2]).tolist(),
                'accuracy':accuracy_score(y,p),'macro':f1_score(y,p,average='macro'),
                'naiveAccuracy':accuracy_score(y,base),'naiveMacro':f1_score(y,base,average='macro'),
                'report':classification_report(y,p,output_dict=True,zero_division=0)}
    evaluation={brand:result(te & d.brand.eq(brand)) for brand in ['Blinkit','Zepto']}
    evaluation['Overall']=result(te)
    return evaluation

def summary(d):
    rows=[]
    for (week,brand),g in d.groupby(['week','brand']):
        low=g[g.low==1]
        rows.append(dict(Week=week,Brand=brand,Reviews=len(g),Low=len(low),
                         Mixed=int((g.rating==3).sum()),High=int((g.rating>=4).sum()),
                         Stars=int(g.rating.sum()),Rival=int(g.rival.sum()),Preference=int(g['switch'].sum()),
                         Matched=int((g.pred==g.label).sum()),Tagged=int(low[TOPICS].any(axis=1).sum()),
                         **{k:int(low[k].sum()) for k in TOPICS}))
    return pd.DataFrame(rows)

def forecast(counts,totals):
    # Recency weighted pooled prevalence. Most recent observation gets weight 1.
    weights=0.72**np.arange(len(totals)-1,-1,-1)
    return float(np.dot(counts,weights)/np.dot(totals,weights))

def monitor(weekly):
    rows=[]
    for brand,g in weekly.groupby('Brand'):
        for topic in TOPICS:
            n=g.Low.to_numpy()
            x=g[topic].to_numpy()
            for i in range(4,len(n)+1):
                b=int(x[i-4:i].sum())
                size=int(n[i-4:i].sum())
                future=i==len(n)
                rate=x[i]/n[i] if not future else None
                p=fisher_exact([[x[i],n[i]-x[i]],[b,size-b]],alternative='greater').pvalue if not future else None
                rows.append(dict(brand=brand,topic=topic,week='2026-07-27' if future else g.Week.iloc[i],
                     hits=None if future else int(x[i]),total=None if future else int(n[i]),actual=rate,
                     reference=b/size,previous=x[i-1]/n[i-1],estimate=forecast(x[:i],n[:i]),
                     p=p,flag=bool(not future and n[i]>=20 and x[i]>=5 and rate-b/size>=.05 and p<.05)))
    observed=[r for r in rows if r['actual'] is not None]
    # All tests are screened, including the ones not displayed as alerts.
    adjusted=1.
    for i,r in reversed(list(enumerate(sorted(observed,key=lambda a:a['p'])))):
        adjusted=min(adjusted,len(observed)*r['p']/(i+1))
        r['q']=adjusted
    err={field:float(np.mean([abs(r['actual']-r[field]) for r in observed]))
         for field in ['previous','estimate','reference']}
    return rows,err

