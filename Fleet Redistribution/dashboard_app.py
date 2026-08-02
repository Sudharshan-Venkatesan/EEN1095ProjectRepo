# ─────────────────────────────────────────────────────────────────────────────
# CitiBike Fleet Redistribution — Interactive Dashboard
# Run: python dashboard_app.py  →  open http://127.0.0.1:8050 in your browser
# ─────────────────────────────────────────────────────────────────────────────

import os
import pandas as pd
import numpy as np
import dash
from dash import dcc, html, Input, Output
import plotly.graph_objects as go

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE = r'E:\sudharshan\Fleet-Redistribution'
stations  = pd.read_csv(os.path.join(BASE, 'station_flow_data.csv'),
                        usecols=['station', 'lat', 'lng', 'status', 'net_flow'])
res_dist  = pd.read_csv(os.path.join(BASE, 'milp_results_distance.csv'),
                        usecols=['surplus_station', 'deficit_station', 'bikes_moved', 'distance_km'])
res_cov   = pd.read_csv(os.path.join(BASE, 'milp_results_coverage.csv'),
                        usecols=['surplus_station', 'deficit_station', 'bikes_moved', 'distance_km'])
summary   = pd.read_csv(os.path.join(BASE, 'milp_summary.csv'))

# ── Baseline constants ────────────────────────────────────────────────────────
GREEDY_BIKES  = 20_406
GREEDY_DIST   = 12_117.63
GREEDY_COV    = 506
TOTAL_DEFICIT = 744

NN_BIKES      = 26_844
NN_DIST       = 16_821.16
NN_COV        = 599

# ── Black and white colour map ────────────────────────────────────────────────
STATUS_COLOUR = {'surplus': '#4472C4', 'deficit': '#E74C3C', 'balanced': '#95A5A6'}

# ── Build coordinate lookup for assignment lines ──────────────────────────────
coord = stations.set_index('station')[['lat', 'lng']].to_dict('index')

def add_coords(df):
    df = df.copy()
    df['s_lat'] = df['surplus_station'].map(lambda s: coord.get(s, {}).get('lat', np.nan))
    df['s_lng'] = df['surplus_station'].map(lambda s: coord.get(s, {}).get('lng', np.nan))
    df['d_lat'] = df['deficit_station'].map(lambda s: coord.get(s, {}).get('lat', np.nan))
    df['d_lng'] = df['deficit_station'].map(lambda s: coord.get(s, {}).get('lng', np.nan))
    return df

rd = add_coords(res_dist)
rc = add_coords(res_cov)

# ── Metric cards ──────────────────────────────────────────────────────────────
def metric_card(label, value, sub=None):
    return html.Div([
        html.P(label, style={'margin': '0', 'fontSize': '12px', 'color': '#666'}),
        html.H3(value, style={'margin': '4px 0', 'color': '#111', 'fontSize': '22px'}),
        html.P(sub or '', style={'margin': '0', 'fontSize': '11px', 'color': '#999'}),
    ], style={
        'background': 'white', 'borderRadius': '6px', 'padding': '14px 18px',
        'border': '1px solid #DDD', 'flex': '1', 'minWidth': '140px',
    })

r_dist = summary[summary['label'] == 'minimize_distance'].iloc[0]
r_cov  = summary[summary['label'] == 'maximize_coverage'].iloc[0]

# ── App ───────────────────────────────────────────────────────────────────────
app = dash.Dash(__name__, title='CitiBike Redistribution Dashboard')

app.layout = html.Div(style={'fontFamily': 'Arial, sans-serif',
                              'background': '#F5F5F5', 'minHeight': '100vh'}, children=[

    # ── Header ────────────────────────────────────────────────────────────────
    html.Div([
        html.H2('CitiBike Fleet Redistribution Dashboard',
                style={'margin': '0', 'color': 'white', 'fontSize': '20px'}),
        html.P('',
               style={'margin': '4px 0 0', 'color': '#CCC', 'fontSize': '13px'}),
    ], style={'background': '#111', 'padding': '18px 28px'}),

    # ── Metric cards row ──────────────────────────────────────────────────────
    html.Div([
        metric_card('Greedy — Bikes', f'{GREEDY_BIKES:,}',       f'{GREEDY_DIST:,.0f} km | 68.0% coverage'),
        metric_card('Nearest Neighbour', f'{NN_BIKES:,}',         f'{NN_DIST:,.0f} km | 80.5% coverage'),
        metric_card('MILP Run 1 — Min Distance', f'{int(r_dist["bikes"]):,}',
                    f'{r_dist["distance_km"]:,.0f} km | 68% coverage  (−75.1% km)'),
        metric_card('MILP Run 2 — Max Coverage', f'{int(r_cov["bikes"]):,}',
                    f'{r_cov["distance_km"]:,.0f} km | 100% coverage'),
        metric_card('Demand Stations', f'{TOTAL_DEFICIT}',
                    f'NN: {NN_COV} | Run 1: {int(r_dist["covered"])} | Run 2: {int(r_cov["covered"])} served'),
    ], style={'display': 'flex', 'gap': '14px', 'padding': '18px 28px', 'flexWrap': 'wrap'}),

    # ── Tabs ─────────────────────────────────────────────────────────────────
    dcc.Tabs(id='tabs', value='map', style={'padding': '0 28px'}, children=[

        # ── Tab 1: Station Map ────────────────────────────────────────────────
        dcc.Tab(label='Station Map', value='map', children=[
            html.Div([
                html.Div([
                    html.Label('Show assignments for:', style={'fontWeight': 'bold', 'fontSize': '13px'}),
                    dcc.RadioItems(
                        id='map-mode',
                        options=[
                            {'label': '  No assignments (stations only)', 'value': 'none'},
                            {'label': '  Run 1 — Minimise Distance',      'value': 'dist'},
                            {'label': '  Run 2 — Maximise Coverage',      'value': 'cov'},
                        ],
                        value='none',
                        style={'marginTop': '8px', 'fontSize': '13px'},
                        labelStyle={'display': 'block', 'marginBottom': '6px'}
                    ),
                    html.Hr(),
                    html.Label('Filter by status:', style={'fontWeight': 'bold', 'fontSize': '13px'}),
                    dcc.Checklist(
                        id='status-filter',
                        options=[
                            {'label': '  Surplus stations', 'value': 'surplus'},
                            {'label': '  Demand stations', 'value': 'deficit'},
                            {'label': '  Balanced stations', 'value': 'balanced'},
                        ],
                        value=['surplus', 'deficit', 'balanced'],
                        style={'marginTop': '8px', 'fontSize': '13px'},
                        labelStyle={'display': 'block', 'marginBottom': '6px'}
                    ),
                ], style={'width': '220px', 'background': 'white', 'padding': '16px',
                          'borderRadius': '6px', 'border': '1px solid #DDD',
                          'height': 'fit-content'}),

                dcc.Graph(id='station-map',
                          style={'flex': '1', 'height': '560px'},
                          config={
                              'scrollZoom': True,
                              'modeBarButtonsToRemove': [
                                  'select2d', 'lasso2d', 'zoomIn2d', 'zoomOut2d',
                                  'autoScale2d', 'hoverCompareCartesian',
                                  'hoverClosestCartesian', 'toggleSpikelines',
                              ],
                              'displaylogo': False,
                          }),
            ], style={'display': 'flex', 'gap': '16px', 'padding': '16px 28px'}),
        ]),

        # ── Tab 2: Comparison Charts ──────────────────────────────────────────
        dcc.Tab(label='MILP vs Greedy', value='compare', children=[
            html.Div([
                dcc.Graph(id='bar-chart', style={'flex': '1'},
                          config={'modeBarButtonsToRemove': ['select2d','lasso2d','autoScale2d'], 'displaylogo': False}),
                dcc.Graph(id='dist-hist', style={'flex': '1'},
                          config={'modeBarButtonsToRemove': ['select2d','lasso2d','autoScale2d'], 'displaylogo': False}),
            ], style={'display': 'flex', 'gap': '16px', 'padding': '16px 28px'}),
        ]),

    ]),
])


# ── Callback: Station Map ─────────────────────────────────────────────────────
@app.callback(
    Output('station-map', 'figure'),
    Input('map-mode', 'value'),
    Input('status-filter', 'value'),
)
def update_map(mode, statuses):
    filtered = stations[stations['status'].isin(statuses)] if statuses else stations.iloc[:0]

    fig = go.Figure()

    for status, grp in filtered.groupby('status'):
        fig.add_trace(go.Scattermapbox(
            lat=grp['lat'], lon=grp['lng'],
            mode='markers',
            marker=dict(size=6, color=STATUS_COLOUR.get(status, '#888'), opacity=0.75),
            name=f'{status.capitalize()} ({len(grp)})',
            hovertemplate='<b>%{customdata[0]}</b><br>Net flow: %{customdata[1]}<extra></extra>',
            customdata=grp[['station', 'net_flow']].values,
        ))

    if mode in ('dist', 'cov'):
        df = rd if mode == 'dist' else rc
        sample = df.nlargest(300, 'bikes_moved').dropna(
            subset=['s_lat', 's_lng', 'd_lat', 'd_lng'])
        lats, lons = [], []
        for _, row in sample.iterrows():
            lats += [row['s_lat'], row['d_lat'], None]
            lons += [row['s_lng'], row['d_lng'], None]
        fig.add_trace(go.Scattermapbox(
            lat=lats, lon=lons, mode='lines',
            line=dict(width=1.2, color='#333'),
            opacity=0.5, name='Assignments (top 300)', hoverinfo='skip',
        ))

    fig.update_layout(
        mapbox=dict(style='open-street-map', center=dict(lat=40.73, lon=-73.97), zoom=11),
        margin=dict(l=0, r=0, t=0, b=0),
        legend=dict(bgcolor='rgba(255,255,255,0.85)', x=0.01, y=0.99),
        paper_bgcolor='white',
    )
    return fig


# ── Callback: Bar chart ───────────────────────────────────────────────────────
@app.callback(Output('bar-chart', 'figure'), Input('tabs', 'value'))
def update_bar(_):
    methods = ['Greedy', 'Nearest Neighbour', 'MILP (min dist)', 'MILP (max cov)']
    colours = ['#4472C4', '#2ECC71', '#E67E22', '#E74C3C']

    fig = go.Figure()
    metrics = {
        'Bikes redistributed': [GREEDY_BIKES, NN_BIKES, int(r_dist['bikes']), int(r_cov['bikes'])],
        'Total distance (km)': [GREEDY_DIST,  NN_DIST,  r_dist['distance_km'], r_cov['distance_km']],
        'Coverage (%)':        [GREEDY_COV/TOTAL_DEFICIT*100, NN_COV/TOTAL_DEFICIT*100,
                                r_dist['coverage_pct'], r_cov['coverage_pct']],
    }
    for i, (metric, vals) in enumerate(metrics.items()):
        fig.add_trace(go.Bar(
            name=metric, x=methods, y=vals,
            marker_color=colours,
            text=[f'{v:,.0f}' for v in vals],
            textposition='outside',
            visible=(i == 0),
        ))

    fig.update_layout(
        title='MILP vs Greedy — Key Metrics',
        updatemenus=[dict(
            buttons=[dict(label=m, method='update',
                          args=[{'visible': [j == i for j in range(len(metrics))]},
                                {'title': f'MILP vs Greedy — {m}'}])
                     for i, m in enumerate(metrics)],
            direction='down', x=0.01, y=1.15, showactive=True,
        )],
        paper_bgcolor='white', plot_bgcolor='white',
        yaxis=dict(gridcolor='#EEE'),
        legend_title='Metric',
        height=420,
    )
    return fig


# ── Callback: Distance histogram ──────────────────────────────────────────────
@app.callback(Output('dist-hist', 'figure'), Input('tabs', 'value'))
def update_hist(_):
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=rd['distance_km'], name='Run 1 — Min Distance',
        marker_color='#E67E22', opacity=0.75, nbinsx=30,
    ))
    fig.add_trace(go.Histogram(
        x=rc['distance_km'], name='Run 2 — Max Coverage',
        marker_color='#E74C3C', opacity=0.75, nbinsx=30,
    ))
    fig.update_layout(
        title='Assignment Distance Distribution',
        xaxis_title='Distance (km)', yaxis_title='Number of assignments',
        barmode='overlay', paper_bgcolor='white', plot_bgcolor='white',
        yaxis=dict(gridcolor='#EEE'), height=420,
        legend=dict(x=0.65, y=0.95),
    )
    return fig


if __name__ == '__main__':
    print('Dashboard running at ')
    app.run(debug=False)
http://127.0.0.1:8050