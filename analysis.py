# %% Source files and API snapshot
import json,sqlite3
from pathlib import Path
import numpy as np
import pandas as pd
import requests
from bs4 import BeautifulSoup
from IPython.display import display
base='https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/'
def download(name,url):
    path=Path(name)
    if not path.exists():
        r=requests.get(url,timeout=120)
        r.raise_for_status()
        path.write_bytes(r.content)
    return path
for name in ['API_call_spacex_api.json','dataset_part_1.csv','dataset_part_2.csv','spacex_launch_geo.csv','spacex_launch_dash.csv']:
    download(name,base+name)
raw=pd.json_normalize(json.loads(Path('API_call_spacex_api.json').read_text()))
print(len(raw),raw.static_fire_date_utc.iloc[0])
single=raw[(raw.cores.str.len()==1)&(raw.payloads.str.len()==1)&(raw.date_utc.str[:10]<='2020-11-13')]
f9=single[single.rocket=='5e9d0d95eda69973a809d1ec']
print(len(single),len(f9))
# %% Historical launch tables
wiki='https://en.wikipedia.org/w/index.php?title=List_of_Falcon_9_and_Falcon_Heavy_launches&oldid=1027686922'
if not Path('wiki_rows.csv').exists():
    soup=BeautifulSoup(download('history.html',wiki).read_bytes(),'lxml')
    print(soup.title)
    rows=[]
    for table in soup.select('table.wikitable'):
        for sup in table.select('sup'): sup.decompose()
        for tr in table.select('tr'):
            fields=[c.get_text(' ',strip=True) for c in tr.find_all(['th','td'],recursive=False)]
            if len(fields)==10 and fields[0].isdigit(): rows.append(fields)
    pd.DataFrame(rows,columns=['Flight','UTC','Version','Site','Payload','Mass','Orbit','Customer','Mission','Landing']).to_csv('wiki_rows.csv',index=False)
w=pd.read_csv('wiki_rows.csv')
print(len(w))
display(w.head(2))
# %% Validate IBM's enriched records and build the target
d=pd.read_csv('dataset_part_1.csv')
print('Dates match API',sorted(f9.date_utc.str[:10])==sorted(d.Date))
d=d[d.BoosterVersion=='Falcon 9'].copy()
d.PayloadMass=d.PayloadMass.fillna(d.PayloadMass.mean())
d['Class']=d.Outcome.str.startswith('True').astype(int)
assert d.Class.equals(pd.read_csv('dataset_part_2.csv').Class)
print(d.LandingPad.isna().sum())
display(pd.crosstab(d.Orbit,d.Outcome))
display(d.groupby('LaunchSite').Class.agg(['size','sum','mean']))
# %% SQLite analysis of the 56 geospatial records
g=pd.read_csv('spacex_launch_geo.csv')
g.columns=['flight','date','time','booster','site','payload','mass','orbit','customer','landing','class','lat','lon']
g.landing=g.landing.str.replace(r'\s+',' ',regex=True)
db=sqlite3.connect(':memory:')
g.to_sql('SPACEXTBL',db,index=False,if_exists='replace')
queries=[
"SELECT DISTINCT site FROM SPACEXTBL",
"SELECT * FROM SPACEXTBL WHERE site LIKE 'CCA%' ORDER BY date LIMIT 5",
"SELECT SUM(mass) FROM SPACEXTBL WHERE customer='NASA (CRS)'",
"SELECT AVG(mass) FROM SPACEXTBL WHERE booster LIKE 'F9 v1.1%'",
"SELECT MIN(date) FROM SPACEXTBL WHERE landing='Success (ground pad)'",
"SELECT DISTINCT booster FROM SPACEXTBL WHERE landing='Success (drone ship)' AND mass>4000 AND mass<6000",
"SELECT site, COUNT(*) n,SUM(class) successes,ROUND(100*AVG(class),1) rate,SUM(mass) kg FROM SPACEXTBL GROUP BY site ORDER BY rate DESC",
"SELECT booster,mass FROM SPACEXTBL WHERE mass=(SELECT MAX(mass) FROM SPACEXTBL)",
"SELECT strftime('%m',date) month,booster,site FROM SPACEXTBL WHERE date LIKE '2015%' AND landing='Failure (drone ship)'",
"SELECT landing,COUNT(*) n FROM SPACEXTBL WHERE date BETWEEN '2010-06-04' AND '2017-03-20' GROUP BY landing ORDER BY n DESC"]
for q in queries:
    print(q)
    display(pd.read_sql(q,db))
w.to_sql('history',db,index=False,if_exists='replace')
display(pd.read_sql('SELECT Mission,COUNT(*) n FROM history GROUP BY Mission ORDER BY n DESC',db))
# %% Compare four models with training-only scaling
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.metrics import confusion_matrix
X=pd.get_dummies(d.drop(columns=['Class','Date','Longitude','Latitude','Outcome','BoosterVersion']),columns=['Orbit','LaunchSite','LandingPad','Serial'],dtype=float)
print(X.shape)
a,b,y,z=train_test_split(X,d.Class,test_size=.2,random_state=2)
results={}
for name,model,grid in [
('Logistic regression',LogisticRegression(max_iter=2000),{'C':[.01,.1,1,10]}),
('SVM',SVC(),{'C':[.1,1,10],'kernel':['linear','sigmoid','rbf'],'gamma':[.001,.01,.03162,.1]}),
('Decision tree',DecisionTreeClassifier(random_state=42),{'max_depth':[2,3,4,6,None],'min_samples_leaf':[1,2,4],'criterion':['entropy','gini']}),
('KNN',KNeighborsClassifier(),{'n_neighbors':[3,5,7,9,11],'p':[1,2]})]:
    pipe=make_pipeline(StandardScaler(),model)
    search=GridSearchCV(pipe,{pipe.steps[-1][0]+'__'+k:v for k,v in grid.items()},cv=10).fit(a,y)
    results[name]=[search.best_score_,search.score(b,z),confusion_matrix(z,search.predict(b)).tolist()]
    print(name,search.best_params_,results[name])
Path('scores.json').write_text(json.dumps(results,indent=2))
