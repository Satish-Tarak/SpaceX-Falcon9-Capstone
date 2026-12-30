import folium,json,pandas as pd
from folium.plugins import MarkerCluster
from math import radians,sin,cos,asin,sqrt
d=pd.read_csv('spacex_launch_geo.csv')
m=folium.Map([36,-99],zoom_start=4,tiles=None)
folium.TileLayer('OpenStreetMap').add_to(m)
folium.GeoJson(json.load(open('states.json')),name='State boundaries',style_function=lambda x:dict(color='#95afc3',weight=1,fillColor='#dbe9ef',fillOpacity=.6)).add_to(m)
cluster=MarkerCluster(name='Flight records').add_to(m)
points={}
for site,g in d.groupby('Launch Site'):
    p=g[['Lat','Long']].iloc[0].tolist()
    points[site]=p
    folium.CircleMarker(p,radius=9,color='#093455',fill=True,fill_opacity=1,tooltip=site,popup=f"{site}: {g['class'].sum()} of {len(g)} successful").add_to(m)
    for _,r in g.iterrows():
        folium.Marker(p,tooltip=f"{site} | {r.Date} | {r['Landing Outcome']}",icon=folium.Icon(color='green' if r['class'] else 'red')).add_to(cluster)
def distance(a,b):
    x,y=map(radians,a)
    u,v=map(radians,b)
    return 12742*asin(sqrt(sin((u-x)/2)**2+cos(x)*cos(u)*sin((v-y)/2)**2))
start=points['CCAFS SLC-40']
for name,end in [('Coastline',[28.56367,-80.56794]),('NASA Johnson Space Center',[29.5596848885,-95.0830971931]),('KSC LC-39A',points['KSC LC-39A'])]:
    label=f'{name} • {distance(start,end):.2f} km'
    print(label)
    folium.Marker(end,tooltip=label).add_to(m)
    folium.PolyLine([start,end],tooltip=label,color='#c24d2c').add_to(m)
folium.LayerControl().add_to(m)
m.save('launch_map.html')
