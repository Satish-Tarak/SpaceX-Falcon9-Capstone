from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd,numpy as np,json
from matplotlib.ticker import PercentFormatter
d=pd.read_csv('dataset_part_2.csv')
plt.rcParams.update({'font.size':13,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#b2c2cd','text.color':'#153553','axes.labelcolor':'#153553','xtick.color':'#153553','ytick.color':'#153553'})
def plot(name):
    fig,ax=plt.subplots(figsize=(10,4.6),layout='constrained')
    ax.set_axisbelow(True)
    ax.grid(alpha=.25)
    return ax
def save(name):
    plt.savefig(name+'.png',dpi=155)
    plt.show()
    plt.close()
for key in ['LaunchSite','Orbit']:
    for col in ['FlightNumber','PayloadMass']:
        name=key+col
        ax=plot(name)
        cats=sorted(d[key].unique())
        for k,color,label in [(0,'#cc5428','Other'),(1,'#008478','Success')]:
            v=d[d.Class==k]
            ax.scatter(v[col],v[key].map(cats.index)+(.11 if k else -.11),s=49,alpha=.8,color=color,label=label)
        ax.set_yticks(range(len(cats)),cats)
        ax.set_xlabel('Flight number' if col=='FlightNumber' else 'Payload mass (kg)')
        ax.legend(loc='lower right',bbox_to_anchor=(1,1),ncol=2,frameon=False)
        save(name)
ax=plot('orbit')
o=d.groupby('Orbit').Class.agg(['sum','size','mean']).sort_values('mean')
bars=ax.bar(o.index,o['mean'],color='#007f76')
ax.bar_label(bars,labels=[f'{a}/{b}' for a,b in zip(o['sum'],o['size'])],padding=4,fontsize=11)
ax.set_ylim(0,1.16)
ax.yaxis.set_major_formatter(PercentFormatter(1))
save('orbit')
ax=plot('year')
t=d.groupby(d.Date.str[:4].astype(int)).Class.mean()
ax.plot(t.index,t,marker='o',lw=3,color='#007f76')
ax.set_xticks(t.index)
ax.set_ylim(-.05,1)
ax.yaxis.set_major_formatter(PercentFormatter(1))
save('year')
# Geographic overview of the same points used by Folium
g=pd.read_csv('spacex_launch_geo.csv')
ax=plot('map')
for x in json.load(open('states.json'))['features']:
    geom=x['geometry']
    for part in ([geom['coordinates']] if geom['type']=='Polygon' else geom['coordinates']):
        ax.fill(*zip(*part[0]),color='#e2edf1',ec='white')
for site,r in g.groupby('Launch Site'):
    p=r.iloc[0]
    ax.scatter(p.Long,p.Lat,s=85,color='#ca5429')
    if site.startswith('VAFB'): ax.text(-120,31,'Vandenberg • 10',weight='bold')
ax.text(-99,26,'Florida • 46',weight='bold')
ax.set(xlim=(-126,-66),ylim=(23,50))
ax.set_aspect(1.15)
ax.axis('off')
save('map')
