import pandas as pd
from dash import Dash,dcc,html,Input,Output
import plotly.express as px
d=pd.read_csv('spacex_launch_dash.csv')
app=Dash(__name__)
app.layout=html.Div([html.H2('Falcon 9 landing outcomes'),dcc.Dropdown(['All']+sorted(d['Launch Site'].unique()),'All',id='site',clearable=False),dcc.Graph(id='pie'),html.P('Payload range (kg)'),dcc.RangeSlider(0,10000,500,value=[0,10000],id='mass'),dcc.Graph(id='scatter')],style={'fontFamily':'Arial','maxWidth':'1060px','margin':'auto'})
@app.callback(Output('pie','figure'),Input('site','value'))
def pie(site):
    if site=='All':
        v=d.groupby('Launch Site',as_index=False)['class'].sum()
        return px.pie(v,names='Launch Site',values='class',title='Share of successful landings by site',color_discrete_sequence=['#13395b','#008674','#df7841','#7295b6'])
    v=d[d['Launch Site']==site]['class'].map({1:'Success',0:'Other'}).value_counts().rename_axis('Result').reset_index(name='Count')
    return px.pie(v,names='Result',values='Count',color='Result',color_discrete_map={'Success':'#008674','Other':'#df7841'},title=site+' landing outcomes')
@app.callback(Output('scatter','figure'),Input('site','value'),Input('mass','value'))
def scatter(site,mass):
    v=d[d['Payload Mass (kg)'].between(*mass)]
    if site!='All':v=v[v['Launch Site']==site]
    fig=px.scatter(v,x='Payload Mass (kg)',y='class',color='Booster Version Category',hover_data=['Flight Number'],template='plotly_white',color_discrete_sequence=['#13395b','#008674','#df7841','#8650a5','#7295b6'])
    fig.update_traces(marker_size=13)
    fig.update_yaxes(tickvals=[0,1],ticktext=['Other','Success'],range=[-.3,1.3],title='')
    return fig
if __name__=='__main__':app.run(debug=False)
