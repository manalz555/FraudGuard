from dash import html, dcc
import plotly.graph_objects as go
from components.styles import *

TRANSACTIONS = [
    {"id": 1,  "amount": 2850,  "type": "En ligne",    "horaire": "Nuit",        "loc": "Pays inconnu",   "score": 88.4, "niveau": "FRAUDE", "status": "En attente"},
    {"id": 2,  "amount": 145.5, "type": "Magasin",     "horaire": "Matin",       "loc": "Pays habituel",  "score": 12.3, "niveau": "FAIBLE", "status": "Verifiee"},
    {"id": 3,  "amount": 1200,  "type": "En ligne",    "horaire": "Soiree",      "loc": "Etranger connu", "score": 62.1, "niveau": "ELEVE",  "status": "En attente"},
    {"id": 4,  "amount": 320,   "type": "Distributeur","horaire": "Apres-midi",  "loc": "Pays habituel",  "score": 18.7, "niveau": "FAIBLE", "status": "Verifiee"},
    {"id": 5,  "amount": 4750,  "type": "Virement",    "horaire": "Petit matin", "loc": "Pays inconnu",   "score": 91.2, "niveau": "FRAUDE", "status": "Bloquee"},
    {"id": 6,  "amount": 89.99, "type": "Magasin",     "horaire": "Matin",       "loc": "Pays habituel",  "score": 8.5,  "niveau": "FAIBLE", "status": "Verifiee"},
    {"id": 7,  "amount": 560,   "type": "En ligne",    "horaire": "Nuit",        "loc": "Etranger connu", "score": 48.3, "niveau": "MODERE", "status": "En attente"},
    {"id": 8,  "amount": 3200,  "type": "En ligne",    "horaire": "Nuit",        "loc": "Pays inconnu",   "score": 85.7, "niveau": "FRAUDE", "status": "Bloquee"},
    {"id": 9,  "amount": 75,    "type": "Magasin",     "horaire": "Apres-midi",  "loc": "Pays habituel",  "score": 9.1,  "niveau": "FAIBLE", "status": "Verifiee"},
    {"id": 10, "amount": 890,   "type": "En ligne",    "horaire": "Soiree",      "loc": "Etranger connu", "score": 38.4, "niveau": "MODERE", "status": "En attente"},
    {"id": 11, "amount": 2100,  "type": "Virement",    "horaire": "Petit matin", "loc": "Pays inconnu",   "score": 79.6, "niveau": "FRAUDE", "status": "En attente"},
    {"id": 12, "amount": 210,   "type": "Distributeur","horaire": "Matin",       "loc": "Pays habituel",  "score": 14.2, "niveau": "FAIBLE", "status": "Verifiee"},
    {"id": 13, "amount": 640,   "type": "En ligne",    "horaire": "Soiree",      "loc": "Etranger connu", "score": 52.8, "niveau": "ELEVE",  "status": "En attente"},
    {"id": 14, "amount": 1580,  "type": "En ligne",    "horaire": "Nuit",        "loc": "Pays inconnu",   "score": 71.3, "niveau": "ELEVE",  "status": "En attente"},
    {"id": 15, "amount": 45,    "type": "Magasin",     "horaire": "Apres-midi",  "loc": "Pays habituel",  "score": 7.2,  "niveau": "FAIBLE", "status": "Verifiee"},
    {"id": 16, "amount": 150,   "type": "Magasin",     "horaire": "Matin",       "loc": "Pays habituel",  "score": 8.7,  "niveau": "FAIBLE", "status": "En attente"},
    {"id": 17, "amount": 150,   "type": "Magasin",     "horaire": "Matin",       "loc": "Pays habituel",  "score": 12.0, "niveau": "FAIBLE", "status": "En attente"},
]

FEATURES = [
    ("Horaire a risque (nuit/tot le matin)", 28),
    ("Montant eleve vs profil",              22),
    ("Localisation inconnue",                18),
    ("Nouveau marchand",                     12),
    ("Frequence tx/heure elevee",            10),
    ("VPN/Proxy detecte",                     5),
    ("Transactions rapides multiples",         3),
    ("Devise differente",                      2),
]


def layout():
    total      = len(TRANSACTIONS)
    fraudes    = sum(1 for t in TRANSACTIONS if t["niveau"] == "FRAUDE")
    taux       = round(fraudes / total * 100, 1)
    en_attente = sum(1 for t in TRANSACTIONS if t["status"] == "En attente")
    bloquees   = sum(1 for t in TRANSACTIONS if t["status"] == "Bloquee")
    score_moyen = round(sum(t["score"] for t in TRANSACTIONS) / total, 1)

    return html.Div([
        page_header("Analytics Dashboard",
                    "Vue d'ensemble des performances de detection de fraude"),

        html.Div([
            html.Div(kpi_card(total,         "Analyses Totales",  "", COLORS["primary"]), style={"flex": "1"}),
            html.Div(kpi_card(fraudes,       "Fraudes Detectees", "", COLORS["danger"]),  style={"flex": "1"}),
            html.Div(kpi_card(f"{taux}%",   "Taux de Fraude",    "", COLORS["warning"]), style={"flex": "1"}),
            html.Div(kpi_card(en_attente,   "En Attente",         "", COLORS["purple"]),  style={"flex": "1"}),
            html.Div(kpi_card(bloquees,     "Bloquees Auj.",      "", COLORS["danger"]),  style={"flex": "1"}),
            html.Div(kpi_card(score_moyen,  "Score Moyen",        "", COLORS["success"]), style={"flex": "1"}),
        ], style={"display": "flex", "gap": "12px", "marginBottom": "20px"}),

        html.Div([
            html.Div([
                html.P("FRAUDES VS TRANSACTIONS NORMALES", style=SECTION_TITLE_STYLE),
                dcc.Graph(figure=donut_chart(), config={"displayModeBar": False}, style={"height": "280px"}),
            ], style={**CARD_STYLE, "flex": "1", "marginBottom": "0"}),

            html.Div([
                html.P("RISQUE MOYEN PAR HEURE (HEATMAP)", style=SECTION_TITLE_STYLE),
                dcc.Graph(figure=heatmap_chart(), config={"displayModeBar": False}, style={"height": "280px"}),
            ], style={**CARD_STYLE, "flex": "1.5", "marginBottom": "0"}),
        ], style={"display": "flex", "gap": "16px", "marginBottom": "20px"}),

        html.Div([
            html.Div([
                html.P("DISTRIBUTION DES MONTANTS", style=SECTION_TITLE_STYLE),
                dcc.Graph(figure=distribution_chart(), config={"displayModeBar": False}, style={"height": "260px"}),
            ], style={**CARD_STYLE, "flex": "1", "marginBottom": "0"}),

            html.Div([
                html.P("IMPORTANCE DES VARIABLES (FEATURE IMPORTANCE)", style=SECTION_TITLE_STYLE),
                feature_importance_ui(),
            ], style={**CARD_STYLE, "flex": "1", "marginBottom": "0"}),
        ], style={"display": "flex", "gap": "16px"}),

    ], style=PAGE_STYLE)


def donut_chart():
    legit  = sum(1 for t in TRANSACTIONS if t["niveau"] == "FAIBLE")
    risque = len(TRANSACTIONS) - legit
    fig = go.Figure(go.Pie(
        labels=["Legitimes", "Fraudes/Risque"],
        values=[legit, risque],
        hole=0.55,
        marker_colors=[COLORS["success"], COLORS["danger"]],
        textinfo="label+percent",
        hovertemplate="<b>%{label}</b><br>Transactions: %{value}<extra></extra>",
    ))
    fig.update_layout(
        margin={"t": 10, "b": 30, "l": 20, "r": 20},
        paper_bgcolor="white", font={"family": "Inter", "size": 12},
        legend={"orientation": "h", "y": -0.1},
        annotations=[{"text": "Precision<br><b>89%</b>", "x": 0.5, "y": 0.5,
                       "showarrow": False, "font": {"size": 13}}],
    )
    return fig


def heatmap_chart():
    hours  = list(range(1, 24, 2))
    values = [45, 65, 80, 30, 50, 55, 85, 90, 20, 60, 75, 50]
    bar_colors = [COLORS["success"] if v < 40 else COLORS["warning"] if v < 70 else COLORS["danger"] for v in values]
    fig = go.Figure(go.Bar(
        x=[f"{h}h" for h in hours],
        y=values,
        marker_color=bar_colors,
        hovertemplate="<b>%{x}</b><br>Risque moyen: %{y}<extra></extra>",
    ))
    fig.update_layout(
        margin={"t": 10, "b": 30, "l": 30, "r": 10},
        paper_bgcolor="white", plot_bgcolor="white",
        xaxis={"showgrid": False},
        yaxis={"gridcolor": "#f1f5f9", "range": [0, 100]},
        font={"family": "Inter", "size": 11},
    )
    return fig


def distribution_chart():
    labels   = ["0-100", "100-500", "500-1K", "1K-2K", "2K-5K", "5K+"]
    total_v  = [5, 3, 2, 2, 2, 44]
    fraude_v = [0, 1, 1, 1, 2, 1]
    fig = go.Figure([
        go.Bar(name="Total",   x=labels, y=total_v,  marker_color=COLORS["primary"], opacity=0.8),
        go.Bar(name="Fraudes", x=labels, y=fraude_v, marker_color=COLORS["danger"],  opacity=0.9),
    ])
    fig.update_layout(
        barmode="group",
        margin={"t": 10, "b": 30, "l": 30, "r": 10},
        paper_bgcolor="white", plot_bgcolor="white",
        xaxis={"showgrid": False},
        yaxis={"gridcolor": "#f1f5f9"},
        legend={"orientation": "h", "y": -0.2},
        font={"family": "Inter", "size": 11},
    )
    return fig


def feature_importance_ui():
    return html.Div([
        html.Div([
            html.Div([
                html.Span(name, style={"fontSize": "13px", "color": COLORS["text"], "flex": "1"}),
                html.Span(f"{pct}%", style={
                    "fontSize": "13px", "fontWeight": "700",
                    "color": COLORS["text"], "minWidth": "36px", "textAlign": "right",
                }),
            ], style={"display": "flex", "marginBottom": "4px"}),
            html.Div(style={
                "height": "6px", "borderRadius": "3px",
                "backgroundColor": COLORS["danger"],
                "width": f"{pct / 28 * 100}%",
                "marginBottom": "12px",
            }),
        ]) for name, pct in FEATURES
    ])


def register_callbacks(app):
    pass
