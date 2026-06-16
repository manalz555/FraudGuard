from dash import html, dcc, Input, Output
import plotly.graph_objects as go
import plotly.express as px
from components.styles import *

# ── Données transactions avec coordonnées géographiques ──────────────────────

GEO_TRANSACTIONS = [
    # France (pays habituel)
    {"id": 2,  "pays": "France",        "lat": 46.2276,  "lon": 2.2137,   "amount": 145.5,  "score": 12.3, "niveau": "FAIBLE",  "type": "Magasin",     "ville": "Paris"},
    {"id": 4,  "pays": "France",        "lat": 43.2965,  "lon": 5.3698,   "amount": 320.0,  "score": 18.7, "niveau": "FAIBLE",  "type": "Distributeur","ville": "Marseille"},
    {"id": 6,  "pays": "France",        "lat": 45.7640,  "lon": 4.8357,   "amount": 89.99,  "score": 8.5,  "niveau": "FAIBLE",  "type": "Magasin",     "ville": "Lyon"},
    {"id": 9,  "pays": "France",        "lat": 43.6047,  "lon": 1.4442,   "amount": 75.0,   "score": 9.1,  "niveau": "FAIBLE",  "type": "Magasin",     "ville": "Toulouse"},
    {"id": 12, "pays": "France",        "lat": 47.2184,  "lon": -1.5536,  "amount": 210.0,  "score": 14.2, "niveau": "FAIBLE",  "type": "Distributeur","ville": "Nantes"},
    {"id": 15, "pays": "France",        "lat": 48.5734,  "lon": 7.7521,   "amount": 45.0,   "score": 7.2,  "niveau": "FAIBLE",  "type": "Magasin",     "ville": "Strasbourg"},
    {"id": 16, "pays": "France",        "lat": 50.6292,  "lon": 3.0573,   "amount": 150.0,  "score": 8.7,  "niveau": "FAIBLE",  "type": "Magasin",     "ville": "Lille"},
    {"id": 17, "pays": "France",        "lat": 44.8378,  "lon": -0.5792,  "amount": 150.0,  "score": 12.0, "niveau": "FAIBLE",  "type": "Magasin",     "ville": "Bordeaux"},

    # Etranger connu (risque modere/eleve)
    {"id": 3,  "pays": "Espagne",       "lat": 40.4168,  "lon": -3.7038,  "amount": 1200.0, "score": 62.1, "niveau": "ELEVE",   "type": "En ligne",    "ville": "Madrid"},
    {"id": 7,  "pays": "Italie",        "lat": 41.9028,  "lon": 12.4964,  "amount": 560.0,  "score": 48.3, "niveau": "MODERE",  "type": "En ligne",    "ville": "Rome"},
    {"id": 10, "pays": "Allemagne",     "lat": 52.5200,  "lon": 13.4050,  "amount": 890.0,  "score": 38.4, "niveau": "MODERE",  "type": "En ligne",    "ville": "Berlin"},
    {"id": 13, "pays": "Belgique",      "lat": 50.8503,  "lon": 4.3517,   "amount": 640.0,  "score": 52.8, "niveau": "ELEVE",   "type": "En ligne",    "ville": "Bruxelles"},

    # Pays inconnu (fraude)
    {"id": 1,  "pays": "Nigeria",       "lat": 9.0820,   "lon": 8.6753,   "amount": 2850.0, "score": 88.4, "niveau": "FRAUDE",  "type": "En ligne",    "ville": "Lagos"},
    {"id": 5,  "pays": "Russie",        "lat": 55.7558,  "lon": 37.6173,  "amount": 4750.0, "score": 91.2, "niveau": "FRAUDE",  "type": "Virement",    "ville": "Moscou"},
    {"id": 8,  "pays": "Chine",         "lat": 39.9042,  "lon": 116.4074, "amount": 3200.0, "score": 85.7, "niveau": "FRAUDE",  "type": "En ligne",    "ville": "Pekin"},
    {"id": 11, "pays": "Coree du Nord", "lat": 39.0392,  "lon": 125.7625, "amount": 2100.0, "score": 79.6, "niveau": "FRAUDE",  "type": "Virement",    "ville": "Pyongyang"},
    {"id": 14, "pays": "Venezuela",     "lat": 6.4238,   "lon": -66.5897, "amount": 1580.0, "score": 71.3, "niveau": "ELEVE",   "type": "En ligne",    "ville": "Caracas"},
]

NIVEAU_CONFIG = {
    "FAIBLE":  {"color": "#22c55e", "size": 10, "symbol": "circle"},
    "MODERE":  {"color": "#f59e0b", "size": 14, "symbol": "circle"},
    "ELEVE":   {"color": "#f97316", "size": 18, "symbol": "circle"},
    "FRAUDE":  {"color": "#ef4444", "size": 22, "symbol": "circle"},
}


def build_map(filter_niveau="Tous"):
    filtered = GEO_TRANSACTIONS if filter_niveau == "Tous" else [
        t for t in GEO_TRANSACTIONS if t["niveau"] == filter_niveau
    ]

    fig = go.Figure()

    for niveau, cfg in NIVEAU_CONFIG.items():
        points = [t for t in filtered if t["niveau"] == niveau]
        if not points:
            continue

        fig.add_trace(go.Scattergeo(
            lat=[t["lat"] for t in points],
            lon=[t["lon"] for t in points],
            mode="markers",
            name=niveau,
            marker=dict(
                size=cfg["size"],
                color=cfg["color"],
                symbol=cfg["symbol"],
                line=dict(width=1.5, color="white"),
                opacity=0.9,
            ),
            text=[
                f"<b>Transaction #{t['id']}</b><br>"
                f"Ville: {t['ville']}, {t['pays']}<br>"
                f"Montant: {t['amount']:.2f} EUR<br>"
                f"Score: {t['score']}<br>"
                f"Type: {t['type']}<br>"
                f"Risque: <b>{t['niveau']}</b>"
                for t in points
            ],
            hovertemplate="%{text}<extra></extra>",
        ))

    fig.update_layout(
        geo=dict(
            showframe=False,
            showcoastlines=True,
            coastlinecolor="#cbd5e1",
            showland=True,
            landcolor="#f1f5f9",
            showocean=True,
            oceancolor="#e0f2fe",
            showlakes=True,
            lakecolor="#e0f2fe",
            showcountries=True,
            countrycolor="#e2e8f0",
            projection_type="natural earth",
            bgcolor="white",
        ),
        paper_bgcolor="white",
        margin={"t": 10, "b": 10, "l": 0, "r": 0},
        height=480,
        legend=dict(
            orientation="h",
            yanchor="bottom", y=1.02,
            xanchor="left", x=0,
            font=dict(size=12),
            bgcolor="rgba(255,255,255,0.8)",
            bordercolor="#e2e8f0",
            borderwidth=1,
        ),
        font=dict(family="Inter"),
    )

    return fig


def build_country_chart(filter_niveau="Tous"):
    filtered = GEO_TRANSACTIONS if filter_niveau == "Tous" else [
        t for t in GEO_TRANSACTIONS if t["niveau"] == filter_niveau
    ]

    country_stats = {}
    for t in filtered:
        p = t["pays"]
        if p not in country_stats:
            country_stats[p] = {"count": 0, "total": 0, "fraudes": 0, "score_sum": 0}
        country_stats[p]["count"]     += 1
        country_stats[p]["total"]     += t["amount"]
        country_stats[p]["score_sum"] += t["score"]
        if t["niveau"] == "FRAUDE":
            country_stats[p]["fraudes"] += 1

    sorted_countries = sorted(country_stats.items(), key=lambda x: x[1]["score_sum"] / x[1]["count"], reverse=True)

    pays   = [c[0] for c in sorted_countries]
    scores = [round(c[1]["score_sum"] / c[1]["count"], 1) for c in sorted_countries]
    colors = [
        COLORS["danger"]  if s >= 75 else
        COLORS["warning"] if s >= 55 else
        "#f59e0b"         if s >= 35 else
        COLORS["success"]
        for s in scores
    ]

    fig = go.Figure(go.Bar(
        x=scores, y=pays,
        orientation="h",
        marker_color=colors,
        text=[f"{s}" for s in scores],
        textposition="outside",
        hovertemplate="<b>%{y}</b><br>Score moyen: %{x}<extra></extra>",
    ))
    fig.update_layout(
        height=320,
        margin={"t": 10, "b": 10, "l": 10, "r": 40},
        paper_bgcolor="white", plot_bgcolor="white",
        xaxis={"range": [0, 105], "showgrid": True, "gridcolor": "#f1f5f9", "title": "Score moyen"},
        yaxis={"showgrid": False},
        font=dict(family="Inter", size=11),
    )
    return fig


def layout():
    total   = len(GEO_TRANSACTIONS)
    fraudes = sum(1 for t in GEO_TRANSACTIONS if t["niveau"] == "FRAUDE")
    pays_a_risque = len(set(t["pays"] for t in GEO_TRANSACTIONS if t["niveau"] in ["FRAUDE", "ELEVE"]))
    montant_fraude = sum(t["amount"] for t in GEO_TRANSACTIONS if t["niveau"] == "FRAUDE")

    return html.Div([
        page_header("Carte Geographique des Transactions",
                    "Visualisation mondiale des transactions et zones a risque"),

        # KPIs
        html.Div([
            html.Div(kpi_card(total,               "Transactions",         "Mappees sur la carte",  COLORS["primary"]), style={"flex": "1"}),
            html.Div(kpi_card(fraudes,             "Fraudes Detectees",    "Transactions critiques", COLORS["danger"]),  style={"flex": "1"}),
            html.Div(kpi_card(pays_a_risque,       "Pays a Risque",        "Eleve ou Fraude",        COLORS["warning"]), style={"flex": "1"}),
            html.Div(kpi_card(f"{montant_fraude:,.0f} EUR", "Montant Fraudes", "Total expose",      COLORS["danger"]),  style={"flex": "1"}),
        ], style={"display": "flex", "gap": "16px", "marginBottom": "20px"}),

        # Filtre
        html.Div([
            html.Div([
                html.P("FILTRER PAR NIVEAU DE RISQUE", style={**SECTION_TITLE_STYLE, "marginBottom": "10px"}),
                html.Div([
                    filter_btn("Tous",   "Tous",   "filter-tous"),
                    filter_btn("FAIBLE", "Faible", "filter-faible"),
                    filter_btn("MODERE", "Modere", "filter-modere"),
                    filter_btn("ELEVE",  "Eleve",  "filter-eleve"),
                    filter_btn("FRAUDE", "Fraude", "filter-fraude"),
                ], style={"display": "flex", "gap": "8px"}),
            ]),
            html.Div(id="geo-transaction-count", style={
                "fontSize": "13px", "color": COLORS["text_muted"],
                "alignSelf": "flex-end",
            }),
        ], style={
            **CARD_STYLE,
            "display": "flex", "justifyContent": "space-between",
            "alignItems": "flex-end",
        }),

        dcc.Store(id="geo-filter-store", data="Tous"),

        # Carte principale
        html.Div([
            html.P("CARTE MONDIALE DES TRANSACTIONS", style=SECTION_TITLE_STYLE),

            # Legende
            html.Div([
                legende_item("#22c55e", "Faible (0-35)"),
                legende_item("#f59e0b", "Modere (35-55)"),
                legende_item("#f97316", "Eleve (55-75)"),
                legende_item("#ef4444", "Fraude (75-100)"),
            ], style={"display": "flex", "gap": "20px", "marginBottom": "16px"}),

            dcc.Graph(id="geo-map", config={"displayModeBar": True,
                      "modeBarButtonsToRemove": ["select2d", "lasso2d"]},
                      style={"borderRadius": "8px", "overflow": "hidden"}),
        ], style=CARD_STYLE),

        # Score par pays + Liste transactions
        html.Div([
            # Score moyen par pays
            html.Div([
                html.P("SCORE MOYEN PAR PAYS", style=SECTION_TITLE_STYLE),
                dcc.Graph(id="geo-country-chart", config={"displayModeBar": False}),
            ], style={**CARD_STYLE, "flex": "1", "marginBottom": "0"}),

            # Top transactions risquees
            html.Div([
                html.P("TRANSACTIONS LES PLUS RISQUEES", style=SECTION_TITLE_STYLE),
                html.Div(id="geo-top-transactions"),
            ], style={**CARD_STYLE, "flex": "1", "marginBottom": "0"}),

        ], style={"display": "flex", "gap": "16px"}),

    ], style=PAGE_STYLE)


def filter_btn(value, label, btn_id):
    color_map = {
        "Tous":   (COLORS["primary"], "#eff6ff"),
        "FAIBLE": (COLORS["success"], "#f0fdf4"),
        "MODERE": ("#ca8a04",         "#fef9c3"),
        "ELEVE":  ("#ea580c",         "#ffedd5"),
        "FRAUDE": (COLORS["danger"],  "#fef2f2"),
    }
    fg, bg = color_map.get(value, (COLORS["gray"], "#f1f5f9"))
    return html.Button(label, id=btn_id, n_clicks=0, style={
        "backgroundColor": bg, "color": fg,
        "border": f"1px solid {fg}44",
        "padding": "6px 16px", "borderRadius": "20px",
        "cursor": "pointer", "fontSize": "12px", "fontWeight": "700",
    })


def legende_item(color, label):
    return html.Div([
        html.Div(style={
            "width": "12px", "height": "12px",
            "backgroundColor": color, "borderRadius": "50%",
            "marginRight": "6px", "flexShrink": "0",
        }),
        html.Span(label, style={"fontSize": "12px", "color": COLORS["text_muted"]}),
    ], style={"display": "flex", "alignItems": "center"})


def build_top_transactions(filter_niveau="Tous"):
    filtered = GEO_TRANSACTIONS if filter_niveau == "Tous" else [
        t for t in GEO_TRANSACTIONS if t["niveau"] == filter_niveau
    ]
    top = sorted(filtered, key=lambda x: x["score"], reverse=True)[:8]

    rows = []
    for t in top:
        cfg = NIVEAU_CONFIG[t["niveau"]]
        rows.append(html.Div([
            html.Div([
                html.Div(f"#{t['id']}", style={
                    "fontSize": "11px", "color": COLORS["text_muted"],
                    "marginBottom": "2px",
                }),
                html.Div(f"{t['ville']}, {t['pays']}", style={
                    "fontSize": "13px", "fontWeight": "600", "color": COLORS["text"],
                }),
                html.Div(f"{t['type']} — {t['amount']:.2f} EUR", style={
                    "fontSize": "11px", "color": COLORS["text_muted"],
                }),
            ], style={"flex": "1"}),
            html.Div([
                html.Div(str(t["score"]), style={
                    "fontSize": "18px", "fontWeight": "800",
                    "color": cfg["color"], "textAlign": "right",
                }),
                html.Div(t["niveau"], style={
                    "fontSize": "10px", "fontWeight": "700",
                    "color": cfg["color"], "textAlign": "right",
                }),
            ]),
        ], style={
            "display": "flex", "alignItems": "center",
            "padding": "10px 0",
            "borderBottom": f"1px solid {COLORS['border']}",
        }))

    return html.Div(rows) if rows else html.P(
        "Aucune transaction pour ce filtre.",
        style={"color": COLORS["text_muted"], "fontSize": "13px"},
    )


def register_callbacks(app):

    @app.callback(
        Output("geo-filter-store", "data"),
        Input("filter-tous",   "n_clicks"),
        Input("filter-faible", "n_clicks"),
        Input("filter-modere", "n_clicks"),
        Input("filter-eleve",  "n_clicks"),
        Input("filter-fraude", "n_clicks"),
        prevent_initial_call=False,
    )
    def update_filter(n_tous, n_faible, n_modere, n_eleve, n_fraude):
        from dash import callback_context
        ctx = callback_context
        if not ctx.triggered or not ctx.triggered[0]["value"]:
            return "Tous"
        btn_id = ctx.triggered[0]["prop_id"].split(".")[0]
        mapping = {
            "filter-tous":   "Tous",
            "filter-faible": "FAIBLE",
            "filter-modere": "MODERE",
            "filter-eleve":  "ELEVE",
            "filter-fraude": "FRAUDE",
        }
        return mapping.get(btn_id, "Tous")

    @app.callback(
        Output("geo-map",               "figure"),
        Output("geo-country-chart",     "figure"),
        Output("geo-top-transactions",  "children"),
        Output("geo-transaction-count", "children"),
        Input("geo-filter-store", "data"),
    )
    def update_map(filter_niveau):
        filtered = GEO_TRANSACTIONS if filter_niveau == "Tous" else [
            t for t in GEO_TRANSACTIONS if t["niveau"] == filter_niveau
        ]
        count = f"{len(filtered)} transaction(s) affichee(s)"
        return (
            build_map(filter_niveau),
            build_country_chart(filter_niveau),
            build_top_transactions(filter_niveau),
            count,
        )
