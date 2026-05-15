import dash
from dash import dcc, html, Input, Output
import plotly.graph_objects as go
import random
import numpy as np

app = dash.Dash(__name__, title="Financial Markets Analytics", suppress_callback_exceptions=True)

random.seed(42)
np.random.seed(42)

tickers  = ['AAPL','GOOGL','MSFT','AMZN','NVDA','META','TSLA','NFLX']
sectors  = ['Technology','Technology','Technology','Consumer','Technology','Social Media','Automotive','Entertainment']
months   = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
quarters = ['Q1 2023','Q2 2023','Q3 2023','Q4 2023','Q1 2024','Q2 2024','Q3 2024','Q4 2024']
all_months = [f'{m} {y}' for y in ['2023','2024'] for m in months]

base_prices = {'AAPL':150,'GOOGL':100,'MSFT':260,'AMZN':95,'NVDA':180,'META':140,'TSLA':180,'NFLX':310}
prices = {}
for t,base in base_prices.items():
    p=[base]
    for _ in range(23): p.append(round(p[-1]*(1+np.random.normal(0.015,0.06)),2))
    prices[t]=p

def ohlc(ticker):
    closes=prices[ticker]; data=[]
    for i,c in enumerate(closes):
        o=round(closes[i-1] if i>0 else c*0.99,2)
        h=round(max(o,c)*(1+abs(np.random.normal(0,0.015))),2)
        l=round(min(o,c)*(1-abs(np.random.normal(0,0.015))),2)
        data.append({'date':all_months[i],'open':o,'high':h,'low':l,'close':c})
    return data

volume       = {t:[random.randint(20,120) for _ in range(24)] for t in tickers}
market_cap   = {t:round(prices[t][-1]*random.randint(800,3200)/100,1) for t in tickers}
revenue      = {t:[round(random.uniform(8,120)+i*2+random.uniform(-3,3),1) for i in range(8)] for t in tickers}
returns_ytd  = {t:round((prices[t][-1]/prices[t][12]-1)*100,2) for t in tickers}
returns_1y   = {t:round((prices[t][-1]/prices[t][0]-1)*100,2) for t in tickers}

volatility={}
for t in tickers:
    rets=[(prices[t][i]/prices[t][i-1]-1)*100 for i in range(1,24)]
    volatility[t]=round(float(np.std(rets)),2)

sector_names=list(set(sectors))
sector_caps={sec:sum(market_cap[tickers[i]] for i,s in enumerate(sectors) if s==sec) for sec in sector_names}

risk=[volatility[t] for t in tickers]
ret =[returns_1y[t] for t in tickers]
caps=[market_cap[t] for t in tickers]

ret_matrix=[]
for t in tickers:
    row=[]
    for t2 in tickers:
        r1=[(prices[t][i]/prices[t][i-1]-1) for i in range(1,24)]
        r2=[(prices[t2][i]/prices[t2][i-1]-1) for i in range(1,24)]
        row.append(round(float(np.corrcoef(r1,r2)[0,1]),2))
    ret_matrix.append(row)

def drawdown(ticker):
    p=prices[ticker]; peak=p[0]; dd=[]
    for x in p:
        peak=max(peak,x)
        dd.append(round((x-peak)/peak*100,2))
    return dd

# --- NEW STYLING SYSTEM ---
BLUE='#3B82F6'; GREEN='#10B981'; GRAY='#6B7280'; ORANGE='#F59E0B'; PURPLE='#8B5CF6'; RED='#EF4444'
PALETTE=['#3B82F6', '#10B981', '#F59E0B', '#8B5CF6', '#EC4899', '#06B6D4', '#F43F5E', '#14B8A6']
BG_COLOR = '#0F172A' # Slate 900
CARD_BG = 'rgba(30, 41, 59, 0.6)' # Slate 800 semi-transparent
TEXT_MAIN = '#F8FAFC'
TEXT_MUTED = '#94A3B8'
GRID_COLOR = 'rgba(255,255,255,0.05)'

BASE=dict(
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(0,0,0,0)',
    font=dict(family='Inter,system-ui,sans-serif',size=11,color=TEXT_MUTED),
    margin=dict(t=20,r=20,b=40,l=55),
    hoverlabel=dict(bgcolor='#1E293B', font_size=12, font_family='Inter', bordercolor='rgba(255,255,255,0.1)')
)
def ax(**kw): return dict(gridcolor=GRID_COLOR,showline=False,zeroline=False,**kw)

def card(children,mb=16):
    return html.Div(style={
        'background':CARD_BG,
        'border':f'1px solid rgba(255,255,255,0.05)',
        'borderRadius':'16px',
        'padding':'24px',
        'marginBottom':f'{mb}px',
        'boxShadow':'0 10px 15px -3px rgba(0, 0, 0, 0.3), 0 4px 6px -2px rgba(0, 0, 0, 0.15)',
        'backdropFilter':'blur(12px)'
    },children=children)

def hdr(t,s):
    return [
        html.P(t,style={'margin':'0 0 6px','fontSize':'15px','fontWeight':'600','color':TEXT_MAIN}),
        html.P(s,style={'margin':'0 0 16px','fontSize':'12px','color':TEXT_MUTED})
    ]

def met(label,val,delta,up=True):
    return html.Div(style={
        'background':'rgba(255,255,255,0.02)',
        'border':f'1px solid rgba(255,255,255,0.04)',
        'borderRadius':'12px',
        'padding':'16px',
        'flex':'1',
        'minWidth':'140px',
        'transition': 'transform 0.2s ease',
    },children=[
        html.P(label,style={'margin':'0 0 6px','fontSize':'12px','color':TEXT_MUTED,'textTransform':'uppercase','letterSpacing':'0.5px'}),
        html.P(val,style={'margin':'0','fontSize':'26px','fontWeight':'700','color':TEXT_MAIN,'letterSpacing':'-0.5px'}),
        html.P(delta,style={'margin':'6px 0 0','fontSize':'13px','color':GREEN if up else RED,'fontWeight':'500'}),
    ])

def build_candle(ticker='AAPL'):
    data=ohlc(ticker)
    fig=go.Figure(go.Candlestick(x=[d['date'] for d in data],open=[d['open'] for d in data],high=[d['high'] for d in data],low=[d['low'] for d in data],close=[d['close'] for d in data],name=ticker,increasing=dict(line=dict(color=GREEN),fillcolor=GREEN),decreasing=dict(line=dict(color=RED),fillcolor=RED)))
    fig.update_layout(**BASE); fig.update_layout(showlegend=False,xaxis=dict(tickangle=-45,rangeslider=dict(visible=False),**ax()),yaxis=ax(title=f'{ticker} price ($)'),xaxis_rangeslider_visible=False)
    return fig

def build_volume(ticker='AAPL'):
    vols=volume[ticker]
    fig=go.Figure(go.Bar(x=all_months,y=vols,marker_color=[GREEN if i%2==0 else BLUE for i in range(len(vols))],hovertemplate='%{x}: %{y}M shares<extra></extra>'))
    fig.update_layout(**BASE); fig.update_layout(showlegend=False,margin=dict(t=16,r=16,b=55,l=55),xaxis=ax(tickangle=-45),yaxis=ax(title='Volume (M shares)'))
    return fig

def build_multi(sel=None):
    if not sel: sel=['AAPL','MSFT','NVDA']
    fig=go.Figure()
    for i,t in enumerate(sel):
        base=prices[t][0]; norm=[round(p/base*100,2) for p in prices[t]]
        fig.add_trace(go.Scatter(x=all_months,y=norm,name=t,mode='lines',line=dict(color=PALETTE[i%len(PALETTE)],width=3),hovertemplate=f'{t}: %{{y:.1f}}<extra></extra>'))
    fig.update_layout(**BASE); fig.update_layout(showlegend=True,legend=dict(orientation='h',y=-0.3,font=dict(size=11,color=TEXT_MAIN)),xaxis=ax(tickangle=-45),yaxis=ax(title='Indexed price (base=100)'))
    return fig

def build_returns():
    colors=[GREEN if returns_1y[t]>0 else RED for t in tickers]
    fig=go.Figure(go.Bar(x=tickers,y=[returns_1y[t] for t in tickers],marker_color=colors,text=[f'{returns_1y[t]}%' for t in tickers],textposition='outside',textfont=dict(color=TEXT_MAIN),hovertemplate='%{x}: %{y:.1f}%<extra></extra>'))
    fig.update_layout(**BASE); fig.update_layout(showlegend=False,xaxis=ax(),yaxis=ax(title='1-year return (%)'))
    return fig

def build_sector_pie():
    labels=list(sector_caps.keys()); vals=[round(v,1) for v in sector_caps.values()]
    fig=go.Figure(go.Pie(labels=labels,values=vals,hole=0.55,marker=dict(colors=PALETTE[:len(labels)], line=dict(color=BG_COLOR, width=2)),textinfo='label+percent',textfont=dict(size=12,color='white'),hovertemplate='%{label}: $%{value}B<extra></extra>'))
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font=dict(family='Inter,system-ui,sans-serif',size=11,color=TEXT_MUTED),showlegend=False,margin=dict(t=16,r=8,b=8,l=8))
    return fig

def build_risk_return():
    fig=go.Figure()
    for i,t in enumerate(tickers):
        fig.add_trace(go.Scatter(x=[risk[i]],y=[ret[i]],mode='markers+text',name=t,text=[t],textposition='top center',textfont=dict(color=TEXT_MAIN, size=10),marker=dict(size=max(12,caps[i]/60),color=PALETTE[i],opacity=0.8,line=dict(width=1.5,color=BG_COLOR)),hovertemplate=f'{t}<br>Risk: %{{x:.1f}}%<br>Return: %{{y:.1f}}%<extra></extra>'))
    fig.update_layout(**BASE); fig.update_layout(showlegend=False,xaxis=ax(title='Volatility / risk (%)'),yaxis=ax(title='1-year return (%)'),shapes=[dict(type='line',x0=min(risk)-0.5,x1=max(risk)+0.5,y0=0,y1=0,line=dict(color=GRID_COLOR,dash='dot',width=1))])
    return fig

def build_corr():
    fig=go.Figure(go.Heatmap(z=ret_matrix,x=tickers,y=tickers,colorscale=[[0,RED],[0.5,CARD_BG],[1,BLUE]],zmin=-1,zmax=1,text=[[f'{v:.2f}' for v in row] for row in ret_matrix],texttemplate='%{text}',textfont=dict(size=10, color=TEXT_MAIN),showscale=True,colorbar=dict(thickness=10,tickfont=dict(size=9,color=TEXT_MUTED)),hovertemplate='%{y} × %{x}: %{z:.2f}<extra></extra>'))
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font=dict(family='Inter,system-ui,sans-serif',size=10,color=TEXT_MUTED),margin=dict(t=16,r=80,b=40,l=60))
    return fig

def build_drawdown(ticker='AAPL'):
    dd=drawdown(ticker)
    fig=go.Figure()
    fig.add_trace(go.Scatter(x=all_months,y=dd,fill='tozeroy',fillcolor='rgba(239, 68, 68, 0.2)',line=dict(color=RED,width=2),hovertemplate='%{x}: %{y:.1f}%<extra>drawdown</extra>'))
    fig.update_layout(**BASE); fig.update_layout(showlegend=False,margin=dict(t=16,r=16,b=55,l=55),xaxis=ax(tickangle=-45),yaxis=ax(title='Drawdown (%)'))
    return fig

def build_revenue(ticker='AAPL'):
    rev=revenue[ticker]
    colors=[GREEN if i==0 or rev[i]>rev[i-1] else ORANGE for i,v in enumerate(rev)]
    fig=go.Figure(go.Bar(x=quarters,y=rev,marker_color=colors,text=[f'${v}B' for v in rev],textposition='outside',textfont=dict(color=TEXT_MAIN),hovertemplate='%{x}: $%{y}B<extra></extra>'))
    fig.update_layout(**BASE); fig.update_layout(showlegend=False,margin=dict(t=16,r=16,b=55,l=55),xaxis=ax(tickangle=-20),yaxis=ax(title='Revenue ($B)'))
    return fig

def build_mcap():
    sorted_t=sorted(tickers,key=lambda t:market_cap[t],reverse=True)
    fig=go.Figure(go.Bar(y=sorted_t,x=[market_cap[t] for t in sorted_t],orientation='h',marker=dict(color=PALETTE[:len(tickers)]),text=[f'${market_cap[t]}B' for t in sorted_t],textposition='outside',textfont=dict(color=TEXT_MAIN),hovertemplate='%{y}: $%{x}B<extra></extra>'))
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font=dict(family='Inter,system-ui,sans-serif',size=11,color=TEXT_MUTED),margin=dict(t=16,r=80,b=40,l=60),showlegend=False,xaxis=ax(title='Market cap ($B)'),yaxis=ax())
    return fig

def nav_bar(active):
    def btn(label,href,is_active, icon=''):
        bg = 'linear-gradient(90deg, rgba(59,130,246,0.1) 0%, rgba(59,130,246,0) 100%)' if is_active else 'transparent'
        bl = f'3px solid {BLUE}' if is_active else '3px solid transparent'
        color = TEXT_MAIN if is_active else TEXT_MUTED
        fw = '600' if is_active else '400'
        return dcc.Link(
            html.Span([icon, html.Span(label, style={'marginLeft':'12px'})]), 
            href=href, 
            style={'display':'block','fontSize':'14px','padding':'14px 24px','textDecoration':'none','background':bg,'borderLeft':bl,'color':color,'fontWeight':fw,'transition':'all 0.2s ease','marginBottom':'4px'}
        )
    
    return html.Div(style={'width':'260px','background':'rgba(15, 23, 42, 0.95)','borderRight':f'1px solid {GRID_COLOR}','height':'100vh','position':'fixed','top':0,'left':0,'paddingTop':'32px','zIndex':10},children=[
        html.Div(style={'padding':'0 24px','marginBottom':'48px'},children=[
            html.Div(style={'display':'flex','alignItems':'center','gap':'12px'},children=[
                html.Div(style={'width':'44px','height':'44px','background':f'linear-gradient(135deg, {BLUE}, {PURPLE})','borderRadius':'12px','display':'flex','alignItems':'center','justifyContent':'center','color':'white','fontWeight':'bold','fontSize':'22px','boxShadow':f'0 4px 12px rgba(59,130,246,0.3)'},children='M'),
                html.Div([
                    html.H1('MarketPro',style={'margin':'0','fontSize':'22px','fontWeight':'700','color':TEXT_MAIN,'letterSpacing':'-0.5px'}),
                    html.P('Analytics Engine',style={'margin':'2px 0 0','fontSize':'12px','color':TEXT_MUTED,'fontWeight':'500'}),
                ])
            ])
        ]),
        html.Div([
            html.P('DASHBOARDS',style={'fontSize':'11px','fontWeight':'700','color':TEXT_MUTED,'letterSpacing':'1.5px','padding':'0 24px','marginBottom':'16px'}),
            btn('Market Overview','/',active=='/', '📊'),
            btn('Risk Analysis','/risk',active=='/risk', '⚡'),
        ])
    ])

# CSS moved to assets/style.css

app.layout = html.Div(
    style={'fontFamily':'Inter,system-ui,sans-serif','background':BG_COLOR,'minHeight':'100vh','color':TEXT_MAIN,'display':'flex'},
    children=[
        dcc.Location(id='url',refresh=False),
        html.Div(id='nav-container'),
        html.Div(id='page-root', style={'marginLeft':'260px','flex':'1','padding':'40px','maxWidth':'1500px'}),
    ]
)

@app.callback(Output('nav-container','children'), Output('page-root','children'), Input('url','pathname'))
def render(path):
    is_risk = path == '/risk'
    nav = nav_bar('/risk' if is_risk else '/')
    top = max(tickers,key=lambda t:returns_ytd[t])

    if not is_risk:
        content = html.Div(className='fade-in', children=[
            html.Div(style={'display':'flex','justifyContent':'space-between','alignItems':'flex-end','marginBottom':'32px'},children=[
                html.Div([
                    html.H2('Market Overview',style={'margin':'0 0 8px','fontSize':'28px','fontWeight':'700','letterSpacing':'-0.5px'}),
                    html.P('Real-time portfolio performance and tech sector trends.',style={'margin':'0','fontSize':'14px','color':TEXT_MUTED}),
                ]),
                html.Div(style={'background':'rgba(16, 185, 129, 0.1)','color':GREEN,'padding':'6px 16px','borderRadius':'20px','fontSize':'13px','fontWeight':'600','border':f'1px solid rgba(16,185,129,0.2)'}, children='System Online')
            ]),
            html.Div(style={'display':'flex','gap':'16px','marginBottom':'24px','flexWrap':'wrap'},children=[
                met('Portfolio Cap',f'${round(sum(market_cap.values()),0):,.0f}B','↑ 18.4% YTD'),
                met('Top Performer',top,f'↑ {returns_ytd[top]}% YTD'),
                met('Avg Volatility',f'{round(sum(volatility.values())/len(volatility),1)}%','↓ 0.8% vs Q3',False),
                met('Assets Tracked',str(len(sector_caps)),'8 companies'),
            ]),
            html.Div(style={'display':'flex','gap':'16px','alignItems':'center','marginBottom':'24px','background':CARD_BG,'padding':'16px 24px','borderRadius':'16px','border':f'1px solid rgba(255,255,255,0.05)'},children=[
                html.Div([
                    html.Label('Focus Stock',style={'fontSize':'12px','color':TEXT_MUTED,'display':'block','marginBottom':'6px','fontWeight':'500'}),
                    dcc.Dropdown(id='ticker-sel',options=[{'label':t,'value':t} for t in tickers],value='AAPL',clearable=False,style={'width':'140px','fontSize':'14px'}),
                ]),
                html.Div([
                    html.Label('Compare Index (Multi)',style={'fontSize':'12px','color':TEXT_MUTED,'display':'block','marginBottom':'6px','fontWeight':'500'}),
                    dcc.Dropdown(id='compare-sel',options=[{'label':t,'value':t} for t in tickers],value=['AAPL','MSFT','NVDA'],multi=True,style={'width':'320px','fontSize':'14px'}),
                ]),
            ]),
            card(hdr('Price Action (OHLC)','Historical candlestick data for selected asset')+[dcc.Graph(id='p1-candle',figure=build_candle(),config={'displayModeBar':False},style={'height':'320px'})]),
            html.Div(style={'display':'grid','gridTemplateColumns':'1.2fr 1fr','gap':'24px','marginBottom':'24px'},children=[
                card(hdr('Trading Volume Profile','Monthly shares traded (Millions)')+[dcc.Graph(id='p1-volume',figure=build_volume(),config={'displayModeBar':False},style={'height':'260px'})],mb=0),
                card(hdr('Sector Allocation','Market cap distribution across segments')+[dcc.Graph(figure=build_sector_pie(),config={'displayModeBar':False},style={'height':'260px'})],mb=0),
            ]),
            html.Div(style={'display':'grid','gridTemplateColumns':'1fr 1fr','gap':'24px','marginBottom':'24px'},children=[
                card(hdr('Relative Performance','Indexed comparison (Base=100)')+[dcc.Graph(id='p1-multi',figure=build_multi(),config={'displayModeBar':False},style={'height':'280px'})],mb=0),
                card(hdr('Trailing 1-Year Returns','Absolute percentage growth')+[dcc.Graph(figure=build_returns(),config={'displayModeBar':False},style={'height':'280px'})],mb=0),
            ]),
        ])
    else:
        content = html.Div(className='fade-in', children=[
            html.Div(style={'display':'flex','justifyContent':'space-between','alignItems':'flex-end','marginBottom':'32px'},children=[
                html.Div([
                    html.H2('Risk & Fundamentals',style={'margin':'0 0 8px','fontSize':'28px','fontWeight':'700','letterSpacing':'-0.5px'}),
                    html.P('Deep dive into volatility, drawdowns, and revenue metrics.',style={'margin':'0','fontSize':'14px','color':TEXT_MUTED}),
                ])
            ]),
            html.Div(style={'display':'flex','gap':'16px','marginBottom':'24px','flexWrap':'wrap'},children=[
                met('Sharpe Ratio (Avg)','1.42','↑ 0.18 vs FY23'),
                met('Max Drawdown','-28.4%','TSLA Sep 2023',False),
                met('Beta (Avg)','1.21','vs S&P 500'),
                met('Peak Revenue','AMZN','$119.4B Q4 24'),
            ]),
            html.Div(style={'display':'flex','gap':'16px','alignItems':'center','marginBottom':'24px','background':CARD_BG,'padding':'16px 24px','borderRadius':'16px','border':f'1px solid rgba(255,255,255,0.05)'},children=[
                html.Div([
                    html.Label('Asset Selection',style={'fontSize':'12px','color':TEXT_MUTED,'display':'block','marginBottom':'6px','fontWeight':'500'}),
                    dcc.Dropdown(id='p2-ticker',options=[{'label':t,'value':t} for t in tickers],value='AAPL',clearable=False,style={'width':'140px','fontSize':'14px'}),
                ]),
            ]),
            html.Div(style={'display':'grid','gridTemplateColumns':'1fr 1fr','gap':'24px','marginBottom':'24px'},children=[
                card(hdr('Risk vs Return Matrix','Bubble size represents market capitalization')+[dcc.Graph(figure=build_risk_return(),config={'displayModeBar':False},style={'height':'300px'})],mb=0),
                card(hdr('Correlation Heatmap','Asset price movement correlation coefficient')+[dcc.Graph(figure=build_corr(),config={'displayModeBar':False},style={'height':'300px'})],mb=0),
            ]),
            html.Div(style={'display':'grid','gridTemplateColumns':'1fr 1fr','gap':'24px','marginBottom':'24px'},children=[
                card(hdr('Historical Drawdown','Percentage decline from previous peak')+[dcc.Graph(id='p2-drawdown',figure=build_drawdown(),config={'displayModeBar':False},style={'height':'260px'})],mb=0),
                card(hdr('Quarterly Revenue Trend','Top-line growth trajectory ($B)')+[dcc.Graph(id='p2-revenue',figure=build_revenue(),config={'displayModeBar':False},style={'height':'260px'})],mb=0),
            ]),
            card(hdr('Market Capitalization Ranking','Current valuation hierarchy ($B)')+[dcc.Graph(figure=build_mcap(),config={'displayModeBar':False},style={'height':'300px'})],mb=0),
        ])

    return [nav, content]

@app.callback(Output('p1-candle','figure'), Output('p1-volume','figure'), Input('ticker-sel','value'))
def update_ticker(t): return build_candle(t), build_volume(t)

@app.callback(Output('p1-multi','figure'), Input('compare-sel','value'))
def update_compare(sel): return build_multi(sel if sel else ['AAPL'])

@app.callback(Output('p2-drawdown','figure'), Output('p2-revenue','figure'), Input('p2-ticker','value'))
def update_p2(t): return build_drawdown(t), build_revenue(t)

if __name__ == '__main__':
    app.run(debug=True, port=8051)
