"""Power BI project with a portable import model and native PBIR visuals."""
import base64
import json
from textwrap import wrap
from uuid import uuid5, NAMESPACE_URL

SCHEMA = 'https://developer.microsoft.com/json-schemas/fabric/'
INK, PURPLE, TEAL, MUTE = '#17213C', '#05836A', '#7751D4', '#53617B'
PCT, INT = '0.0%', '#,0'
DAX = {
    'Review count': ('DIVIDE(SUM(Feedback[ReviewsN]), DISTINCTCOUNT(Feedback[Topic]))', INT),
    'Low ratings': ('DIVIDE(SUM(Feedback[LowN]), DISTINCTCOUNT(Feedback[Topic]))', INT),
    'Low share': ('DIVIDE(SUM(Feedback[LowN]), SUM(Feedback[ReviewsN]))', PCT),
    'High share': ('DIVIDE(SUM(Feedback[HighN]), SUM(Feedback[ReviewsN]))', PCT),
    'Avg stars': ('DIVIDE(SUM(Feedback[StarsN]), SUM(Feedback[ReviewsN]))', '0.00'),
    'Rival mentions': ('DIVIDE(SUM(Feedback[RivalN]), DISTINCTCOUNT(Feedback[Topic]))', INT),
    'Preference cues': ('DIVIDE(SUM(Feedback[PreferenceN]), DISTINCTCOUNT(Feedback[Topic]))', INT),
    'Tag coverage': ('DIVIDE(SUM(Feedback[TaggedN]), SUM(Feedback[LowN]))', PCT),
    'Accuracy': ('DIVIDE(SUM(Feedback[MatchedN]), SUM(Feedback[ReviewsN]))', PCT),
    'Mentions': ('SUM(Feedback[Hits])', INT),
    'Topic share': ('IF(HASONEVALUE(Feedback[Topic]), DIVIDE([Mentions], [Low ratings]))', PCT),
    'Potential spikes': ('SUM(Feedback[AlertN])', INT),
    'Blinkit share': ('CALCULATE([Topic share], Feedback[Brand] = "Blinkit")', PCT),
    'Zepto share': ('CALCULATE([Topic share], Feedback[Brand] = "Zepto")', PCT),
    'Gap in pp': ('100 * ([Blinkit share] - [Zepto share])', '+0.0;-0.0;0.0'),
}


def save(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(doc, indent=2, ensure_ascii=False)+'\n').encode())


def identity(label):
    return str(uuid5(NAMESPACE_URL, 'basketwatch/bi/'+label))


def schema(name, v='1.0.0'):
    return {'$schema': SCHEMA+'item/report/definition/'+name+'/'+v+'/schema.json'}


def model_file(data, types):
    # Base64 keeps arbitrary CSV punctuation out of the Power Query program.
    # Small chunks are used for compatibility with desktop text literal limits.
    parts = wrap(base64.b64encode(data).decode('ascii'), 8000)
    conversions = {'int64':'Int64.Type','string':'type text','double':'type number'}
    mtypes = ', '.join('{"'+k+'", '+conversions[v]+'}' for k,v in types.items())
    expr = ['let', '    Encoded = Text.Combine({'+', '.join('"'+s+'"' for s in parts)+'}),',
            '    Raw = Binary.FromText(Encoded, BinaryEncoding.Base64),',
            '    Source = Csv.Document(Raw, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
            '    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
            '    Typed = Table.TransformColumnTypes(Headers, {'+mtypes+'}, "en-US")',
            'in', '    Typed']

    def table(name, fields, expression):
        cols=[]
        for col, dtype in fields.items():
            c = {'name':col, 'dataType':dtype, 'sourceColumn':col,
                 'lineageTag':identity(name+'.'+col),'summarizeBy':'none'}
            if dtype=='int64':
                c['formatString']='0'
            elif dtype=='double':
                c['formatString']='0.00%'
            if dtype=='int64':
                c['isHidden']=True
            cols.append(c)
        return {'name':name,'lineageTag':identity(name),'columns':cols,
                'partitions':[{'name':name,'mode':'import','source':{'type':'m','expression':expression}}]}
    feedback = table('Feedback',types,expr)
    feedback['measures']=[{'name':k,'expression':d,'formatString':fmt,'lineageTag':identity('dax.'+k)}
                          for k,(d,fmt) in DAX.items()]
    return {'name':'BasketWatch','compatibilityLevel':1600,
            'model':{'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3',
                     'sourceQueryCulture':'en-US','tables':[feedback],
                     'annotations':[{'name':'PBI_QueryOrder','value':'["Feedback"]'}]}}


def lit(v):
    if isinstance(v,bool):
        text=str(v).lower()
    elif isinstance(v,str):
        text="'"+v.replace("'","''")+"'"
    else:
        text=str(v)+'D'
    return {'expr':{'Literal':{'Value':text}}}


def color(v):
    return {'solid':{'color':lit(v)}}


def props(**values):
    return [{'properties':{k:(v if isinstance(v,dict) else lit(v)) for k,v in values.items()}}]


def default(**values):
    result=props(**values)
    result[0]['selector']={'id':'default'}
    return result


def projection(name):
    src='Feedback'
    kind='Measure' if name in DAX else 'Column'
    return {'field':{kind:{'Expression':{'SourceRef':{'Entity':src}},'Property':name}},
            'queryRef':src+'.'+name,'nativeQueryRef':name}


class Page:
    def __init__(self,folder,label):
        self.key=identity(label).replace('-','')[:20]
        self.path=folder/self.key
        self.doc={**schema('page','2.0.0'),'name':self.key,'displayName':label,'width':1280,
                  'height':800,'displayOption':'FitToPage',
                  'objects':{'background':props(color=color('#F3F7F6'),transparency=0)}}
        self.items=[]

    def visual(self,kind,pos,title='',sort=None,objects=None,**roles):
        i=len(self.items)+1
        key=identity(self.key+str(i)).replace('-','')[:20]
        x,y,w,h=pos
        text=kind=='textbox'
        container={'background':props(show=not text,color=color('#FFFFFF'),transparency=0),
                   'border':props(show=not text,color=color('#E0E4EE'),radius=12),
                   'padding':props(top=8,bottom=8,left=12,right=12)}
        if title:
            container['title']=props(show=True,text=title,fontSize=13,bold=True,fontColor=color(INK))
        v={'visualType':kind,'visualContainerObjects':container}
        if roles:
            state={}
            for role,fields in roles.items():
                arr=[projection(c) for c in fields]
                if role=='Category':
                    arr[0]['active']=True
                state[role]={'projections':arr}
            v['query']={'queryState':state}
            if sort:
                v['query']['sortDefinition']={'sort':[{'field':projection(sort[0])['field'],'direction':sort[1]}]}
        if objects:
            v['objects']=objects
        self.items.append((key,kind))
        save(self.path/'visuals'/key/'visual.json',{**schema('visualContainer','2.1.0'),
             'name':key,'position':dict(x=x,y=y,z=i*1000,tabOrder=i*1000,width=w,height=h),'visual':v})

    def text(self,pos,*lines):
        pp=[{'textRuns':[{'value':s,'textStyle':{'fontFamily':'Segoe UI Semibold' if sz>15 else 'Segoe UI',
             'fontSize':str(sz)+'px','color':tone}}],'horizontalTextAlignment':'left'} for s,sz,tone in lines]
        self.visual('textbox',pos,objects={'general':[{'properties':{'paragraphs':pp}}]})

    def cards(self,fields):
        self.visual('cardVisual',(24,108,1232,108),Data=fields,objects={
            'value':default(fontSize=23,fontColor=color(PURPLE)),
            'label':default(fontSize=11),
            'padding':default(paddingUniform=6),'layout':default(paddingUniform=0)})

    def slicer(self,pos,field,label):
        self.visual('slicer',pos,Values=[field],objects={'data':props(mode='Dropdown'),
            'header':props(show=True,text=label),'selection':props(selectAllCheckboxEnabled=False)})

    def table(self,pos,title,fields,sort):
        self.visual('tableEx',pos,title,Values=fields,sort=sort,
                    objects={'grid':props(rowPadding=5),'columnHeaders':props(fontSize=11,bold=True),
                             'values':props(fontSize=11),'total':props(totals=False)})

    def finish(self,fixed=False):
        if fixed:
            self.doc['visualInteractions']=[{'source':s,'target':t,'type':'NoFilter'}
                for s,k in self.items if k in ('tableEx','lineChart','clusteredBarChart')
                for t,v in self.items if t!=s and v!='textbox']
        save(self.path/'page.json',self.doc)

def make_powerbi(root,data,types):
    report=root/'BasketWatch.Report'
    folder=report/'definition'
    semantic=root/'BasketWatch.SemanticModel'
    save(root/'BasketWatch.pbip',{'$schema':SCHEMA+'pbip/pbipProperties/1.0.0/schema.json',
         'version':'1.0','artifacts':[{'report':{'path':report.name}}],'settings':{'enableAutoRecovery':True}})
    save(report/'definition.pbir',{'$schema':SCHEMA+'item/report/definitionProperties/2.0.0/schema.json',
         'version':'4.0','datasetReference':{'byPath':{'path':'../'+semantic.name}}})
    save(semantic/'definition.pbism',{'$schema':SCHEMA+'item/semanticModel/definitionProperties/1.0.0/schema.json',
         'version':'1.0','settings':{'qnaEnabled':False}})
    save(semantic/'model.bim',model_file(data,types))
    save(folder/'version.json',{**schema('versionMetadata'),'version':'2.0.0'})
    theme='BasketWatch.json'
    save(report/'StaticResources'/'RegisteredResources'/theme,
        {'name':'BasketWatch','dataColors':[PURPLE,TEAL,'#EF765D','#5285D7','#D59926','#9172CC','#009DB7','#637198'],
         'background':'#FFFFFF','foreground':INK,'tableAccent':PURPLE,
         'good':TEAL,'neutral':'#DC961A','bad':'#CE4F49'})
    save(folder/'report.json',{**schema('report','3.0.0'),
         'themeCollection':{'customTheme':{'name':theme,'type':'RegisteredResources',
                'reportVersionAtImport':{'visual':'2.1.0','page':'2.0.0','report':'3.0.0'}}},
         'resourcePackages':[{'name':'RegisteredResources','type':'RegisteredResources',
                'items':[{'name':theme,'path':theme,'type':'CustomTheme'}]}]})
    a=Page(folder/'pages','Brand comparison')
    a.text((22,12,753,86),('BasketWatch   /   Brand comparison',27,INK),
           ('Sampled Play Store reviews   •   11 May – 26 July 2026   •   Weeks start on Monday',15,MUTE))
    a.slicer((788,14,207,80),'Brand','Brand')
    a.slicer((1008,14,248,80),'Week','Week starting')
    a.cards(['Review count','Low ratings','Low share','Avg stars','Accuracy'])
    a.visual('lineChart',(24,232,747,288),'Share of 1–2 star reviews by week',
             Category=['Week'],Series=['Brand'],Y=['Low share'],sort=('Week','Ascending'),
             objects={'legend':props(show=True,position='Top'),'categoryAxis':props(axisType='Categorical'),
                      'valueAxis':props(start=0,end=1,showAxisTitle=False)})
    a.visual('clusteredBarChart',(788,232,468,288),'Rating mix by brand',
             Category=['Brand'],Y=['Low share','High share'],sort=('Brand','Ascending'),
             objects={'legend':props(show=True,position='Top'),'labels':props(show=True)})
    a.table((24,536,1232,198),'Brand results   /   Model accuracy uses star bands',
            ['Brand','Review count','Low ratings','Low share','High share','Avg stars','Rival mentions','Preference cues','Accuracy'],
            ('Brand','Ascending'))
    a.text((18,744,1244,50),('Low = 1–2 stars   •   High = 4–5 stars   •   Unequal review samples cannot establish per-order complaint rates or confirm switching.',14,MUTE))
    a.finish(fixed=True)
    b=Page(folder/'pages','Complaint mix')
    b.text((22,12,710,86),('BasketWatch   /   Complaint mix',26,INK),
           ('Mentions in low ratings. One review can contain multiple topics.',15,MUTE))
    b.slicer((748,14,260,80),'Topic','Complaint topic')
    b.slicer((1022,14,234,80),'Week','Week starting')
    b.cards(['Low ratings','Mentions','Tag coverage','Potential spikes'])
    b.visual('clusteredBarChart',(24,232,618,502),'Mentions as a share of low ratings',
             Category=['Topic'],Y=['Blinkit share','Zepto share'],sort=('Blinkit share','Descending'),
             objects={'legend':props(show=True,position='Top'),'labels':props(show=True)})
    b.table((658,232,598,502),'Gap in percentage points   /   Blinkit minus Zepto',
            ['Topic','Blinkit share','Zepto share','Gap in pp','Potential spikes'],('Gap in pp','Descending'))
    b.text((18,744,1244,50),('Spikes use a fixed four-week baseline and are exploratory. Tag coverage measures whether any of the nine topics matched.',14,MUTE))
    b.finish(fixed=True)
    save(folder/'pages'/'pages.json',{**schema('pagesMetadata'),'pageOrder':[a.key,b.key],'activePageName':a.key})
