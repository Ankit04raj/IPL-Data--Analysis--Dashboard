"""Generate editable PBIP/PBIR + TMSL semantic model with embedded CSVs.
Power BI Desktop is required to render and save PBIX. No external paths required.
"""
import base64,json,uuid,shutil
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).parent/'powerbi'; BASE='https://developer.microsoft.com/json-schemas/fabric/'
def write(path,content):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(content,indent=2,ensure_ascii=False)+'\n')
def schema(path):return BASE+path+'/schema.json'
def uid():return uuid.uuid4().hex[:20]
REPORT=ROOT/'IPL.Report';MODEL=ROOT/'IPL.SemanticModel';D=REPORT/'definition'
if D.exists():shutil.rmtree(D)
write(ROOT/'IPL.pbip',{'$schema':schema('pbip/pbipProperties/1.0.0'),'version':'1.0','artifacts':[{'report':{'path':'IPL.Report'}}],'settings':{'enableAutoRecovery':True}})
write(REPORT/'definition.pbir',{'$schema':schema('item/report/definitionProperties/2.0.0'),'version':'4.0','datasetReference':{'byPath':{'path':'../IPL.SemanticModel'}}})
write(MODEL/'definition.pbism',{'$schema':schema('item/semanticModel/definitionProperties/1.0.0'),'version':'1.0'})
tables=[]; types={'match_id':'int64','season':'int64','month':'int64','win':'int64','loss':'int64','no_result':'int64','margin':'double'}
measures={'Matches':{'Match Count':'COUNTROWS(Matches)','Decisive Matches':'CALCULATE([Match Count], FILTER(Matches, NOT ISBLANK(Matches[winner])))','No Results':'[Match Count] - [Decisive Matches]','Total Seasons':'DISTINCTCOUNT(Matches[season])','Total Venues':'DISTINCTCOUNT(Matches[venue])','Total Franchises':'DISTINCTCOUNT(TeamMatches[team])','Toss Winner Wins':'CALCULATE([Match Count], FILTER(Matches, NOT ISBLANK(Matches[winner]) && NOT ISBLANK(Matches[toss_winner]) && Matches[winner] = Matches[toss_winner]))','Toss Win %':'DIVIDE([Toss Winner Wins], CALCULATE([Match Count], FILTER(Matches, NOT ISBLANK(Matches[winner]) && NOT ISBLANK(Matches[toss_winner]))))','Average Runs Margin':'CALCULATE(AVERAGE(Matches[margin]), Matches[win_type] = "runs")','Average Wickets Margin':'CALCULATE(AVERAGE(Matches[margin]), Matches[win_type] = "wickets")'},'TeamMatches':{'Played':'COUNTROWS(TeamMatches)','Wins':'SUM(TeamMatches[win])','Losses':'SUM(TeamMatches[loss])','Team No Results':'SUM(TeamMatches[no_result])','Win %':'DIVIDE([Wins], [Wins] + [Losses])'},'Awards':{'Award Count':'COUNTROWS(Awards)'}}
for name,file in [('Matches','matches'),('TeamMatches','team_matches'),('Awards','awards')]:
    path=ROOT/'data'/f'{file}.csv'; cols=list(pd.read_csv(path,nrows=0).columns); data=base64.b64encode(path.read_bytes()).decode()
    # M supports text chunks joined with &; embedded CSV means paths are portable.
    chunks=[data[i:i+12000] for i in range(0,len(data),12000)]; binary=' & '.join('"'+c+'"' for c in chunks)
    mtypes={'int64':'Int64.Type','double':'type number','string':'type text','dateTime':'type date'}
    coltypes={c:('dateTime' if c=='date' else types.get(c,'string')) for c in cols}
    transforms=', '.join('{"'+c+'", '+mtypes[coltypes[c]]+'}' for c in cols)
    expr=['let','    Raw = Binary.FromText('+binary+', BinaryEncoding.Base64),','    CSV = Csv.Document(Raw, [Delimiter=",", Columns='+str(len(cols))+', Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','    Headers = Table.PromoteHeaders(CSV, [PromoteAllScalars=true]),','    Types = Table.TransformColumnTypes(Headers, {'+transforms+'}, "en-US")','in','    Types']
    columns=[{'name':c,'sourceColumn':c,'dataType':coltypes[c],'summarizeBy':'none',**({'formatString':'yyyy-MM-dd'} if c=='date' else {})} for c in cols]
    mm=[{'name':n,'expression':e,'formatString':'0.0%' if n.endswith('%') else ('0.0' if n.startswith('Average') else '0')} for n,e in measures[name].items()]
    tables.append({'name':name,'columns':columns,'measures':mm,'partitions':[{'name':name,'mode':'import','source':{'type':'m','expression':expr}}]})
write(MODEL/'model.bim',{'name':'IPL','compatibilityLevel':1600,'model':{'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','tables':tables,'relationships':[{'name':str(uuid.uuid4()),'fromTable':t,'fromColumn':'match_id','toTable':'Matches','toColumn':'match_id','crossFilteringBehavior':'oneDirection'} for t in ('TeamMatches','Awards')]}})
write(D/'version.json',{'$schema':schema('item/report/definition/versionMetadata/1.0.0'),'version':'2.0.0'})
write(REPORT/'StaticResources'/'RegisteredResources'/'IPLTheme.json',{'name':'IPL Intelligence','dataColors':['#176B87','#14A3A0','#EAA63B','#7D8DB4','#326AF1','#B86CE2'],'background':'#F6F8FC','foreground':'#15243A','tableAccent':'#176B87'})
write(D/'report.json',{'$schema':schema('item/report/definition/report/3.1.0'),'themeCollection':{'customTheme':{'name':'IPLTheme.json','reportVersionAtImport':{'visual':'2.9.0','report':'3.1.0','page':'2.1.0'},'type':'RegisteredResources'}},'resourcePackages':[{'name':'RegisteredResources','type':'RegisteredResources','items':[{'name':'IPLTheme.json','path':'IPLTheme.json','type':'CustomTheme'}]}],'settings':{'useStylableVisualContainerHeader':True,'defaultDrillFilterOtherVisuals':True}})
pages=[]
def page(title):
    name=uid();pages.append(name); p=D/'pages'/name;write(p/'page.json',{'$schema':schema('item/report/definition/page/2.1.0'),'name':name,'displayName':title,'displayOption':'FitToPage','height':720,'width':1280});return p
def proj(table,field,measure=False):
    return {'field':{('Measure' if measure else 'Column'):{'Expression':{'SourceRef':{'Entity':table}},'Property':field}},'queryRef':table+'.'+field,'nativeQueryRef':field,**({} if measure else {'active':True})}
def visual(p,typ,x,y,w,h,roles):
    n=uid();write(p/'visuals'/n/'visual.json',{'$schema':schema('item/report/definition/visualContainer/2.9.0'),'name':n,'position':{'x':x,'y':y,'z':int(y*10+x),'width':w,'height':h,'tabOrder':int(y*10+x)},'visual':{'visualType':typ,'query':{'queryState':{k:{'projections':v} for k,v in roles.items()}}}})
def bar(p,x,y,w,h,cat,met): visual(p,'clusteredBarChart',x,y,w,h,{'Category':[proj(*cat)],'Y':[proj(*met,True)]})
def slicer(p):visual(p,'slicer',24,20,230,95,{'Values':[proj('Matches','season')]})
p=page('Season overview')
for i,field in enumerate(('season','city','venue','toss_decision','win_type','super_over')):
    visual(p,'slicer',20+i*210,16,198,75,{'Values':[proj('Matches',field)]})
visual(p,'cardVisual',20,102,1236,100,{'Data':[proj('Matches',m,True) for m in ('Match Count','Total Seasons','Total Franchises','Total Venues','Average Runs Margin','Average Wickets Margin')]})
bar(p,24,215,600,228,('Matches','season'),('Matches','Match Count'));bar(p,644,215,612,228,('Matches','weekday'),('Matches','Match Count'));bar(p,24,455,600,240,('Matches','city'),('Matches','Match Count'));bar(p,644,455,612,240,('Matches','win_type'),('Matches','Match Count'))
p=page('Teams and venues');slicer(p)
visual(p,'slicer',24,120,230,120,{'Values':[proj('TeamMatches','team')]})
visual(p,'tableEx',274,20,982,220,{'Values':[proj('TeamMatches','team'),*[proj('TeamMatches',m,True) for m in ('Played','Wins','Losses','Team No Results','Win %')]]})
bar(p,24,260,600,435,('TeamMatches','team'),('TeamMatches','Wins'));bar(p,644,260,612,435,('Matches','venue'),('Matches','Match Count'))
p=page('Toss and players');slicer(p)
bar(p,24,135,600,270,('Matches','toss_decision'),('Matches','Toss Win %'));bar(p,644,135,612,270,('Awards','player'),('Awards','Award Count'))
bar(p,24,425,600,270,('Matches','season'),('Matches','Average Runs Margin'));bar(p,644,425,612,270,('Matches','season'),('Matches','Average Wickets Margin'))
p=page('Head to head');slicer(p)
visual(p,'slicer',274,20,400,95,{'Values':[proj('TeamMatches','team')]})
visual(p,'tableEx',24,135,1232,560,{'Values':[proj('TeamMatches','team'),proj('TeamMatches','opponent'),*[proj('TeamMatches',m,True) for m in ('Played','Wins','Losses','Win %')]]})
write(D/'pages'/'pages.json',{'$schema':schema('item/report/definition/pagesMetadata/1.0.0'),'pageOrder':pages,'activePageName':pages[0]})
print('Built',len(pages),'PBIR pages')
