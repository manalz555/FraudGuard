from dash import html, dcc, Input, Output, State
import plotly.graph_objects as go
from datetime import datetime
from components.styles import *


def layout():
    return html.Div([
        page_header("Historique des Analyses",
                    "Suivi de toutes les transactions analysees dans la session courante"),

        # KPIs dynamiques
        html.Div(id="hist-kpis", style={"marginBottom": "20px"}),

        # Filtres + recherche
        html.Div([
            section_title("RECHERCHE ET FILTRES"),
            html.Div([
                # Recherche texte
                html.Div([
                    html.Label("RECHERCHE", style={
                        "fontSize": "11px", "fontWeight": "700",
                        "color": COLORS["text_muted"], "letterSpacing": "1px",
                        "display": "block", "marginBottom": "8px",
                    }),
                    dcc.Input(
                        id="hist-search",
                        type="text",
                        placeholder="Montant, type, localisation...",
                        style={
                            "width": "100%", "padding": "10px 14px",
                            "border": f"1px solid {COLORS['border']}",
                            "borderRadius": "8px", "fontSize": "14px",
                            "outline": "none", "boxSizing": "border-box",
                        },
                        debounce=True,
                    ),
                ], style={"flex": "2"}),

                # Filtre niveau
                html.Div([
                    html.Label("NIVEAU DE RISQUE", style={
                        "fontSize": "11px", "fontWeight": "700",
                        "color": COLORS["text_muted"], "letterSpacing": "1px",
                        "display": "block", "marginBottom": "8px",
                    }),
                    dcc.Dropdown(
                        id="hist-filter-niveau",
                        options=[
                            {"label": "Tous",   "value": "Tous"},
                            {"label": "FAIBLE", "value": "FAIBLE"},
                            {"label": "MODERE", "value": "MODERE"},
                            {"label": "ELEVE",  "value": "ELEVE"},
                            {"label": "FRAUDE", "value": "FRAUDE"},
                        ],
                        value="Tous", clearable=False,
                    ),
                ], style={"flex": "1"}),

                # Filtre tri
                html.Div([
                    html.Label("TRIER PAR", style={
                        "fontSize": "11px", "fontWeight": "700",
                        "color": COLORS["text_muted"], "letterSpacing": "1px",
                        "display": "block", "marginBottom": "8px",
                    }),
                    dcc.Dropdown(
                        id="hist-sort",
                        options=[
                            {"label": "Plus recent",       "value": "recent"},
                            {"label": "Score croissant",   "value": "score_asc"},
                            {"label": "Score decroissant", "value": "score_desc"},
                            {"label": "Montant croissant", "value": "amount_asc"},
                            {"label": "Montant decroissant","value": "amount_desc"},
                        ],
                        value="recent", clearable=False,
                    ),
                ], style={"flex": "1"}),

                html.Div([
                    html.Button("Vider l'historique", id="btn-clear-hist", style={
                        "backgroundColor": "#fef2f2",
                        "color": COLORS["danger"],
                        "border": f"1px solid {COLORS['danger']}33",
                        "padding": "10px 16px", "borderRadius": "8px",
                        "cursor": "pointer", "fontSize": "12px",
                        "fontWeight": "700", "marginTop": "24px",
                        "whiteSpace": "nowrap",
                    }),
                ]),
            ], style={"display": "flex", "gap": "16px", "alignItems": "flex-start"}),
        ], style=CARD_STYLE),

        # Graphique evolution + comparaison
        html.Div([
            html.Div([
                html.P("EVOLUTION DU SCORE DANS LA SESSION", style=SECTION_TITLE_STYLE),
                dcc.Graph(id="hist-evolution-chart",
                          config={"displayModeBar": False},
                          style={"height": "220px"}),
            ], style={**CARD_STYLE, "flex": "1.6", "marginBottom": "0"}),

            html.Div([
                html.P("REPARTITION PAR NIVEAU", style=SECTION_TITLE_STYLE),
                dcc.Graph(id="hist-donut-chart",
                          config={"displayModeBar": False},
                          style={"height": "220px"}),
            ], style={**CARD_STYLE, "flex": "1", "marginBottom": "0"}),
        ], style={"display": "flex", "gap": "16px", "marginBottom": "20px"}),

        # Compteur résultats
        html.Div(id="hist-count", style={
            "fontSize": "13px", "color": COLORS["text_muted"],
            "marginBottom": "8px",
        }),

        # Liste des analyses
        html.Div(id="hist-list"),

    ], style=PAGE_STYLE)


def build_kpis(analyses):
    if not analyses:
        return html.Div([
            html.Div(kpi_card(0, "Analyses",       "Cette session",    COLORS["primary"]), style={"flex": "1"}),
            html.Div(kpi_card(0, "Fraudes",         "Detectees",       COLORS["danger"]),  style={"flex": "1"}),
            html.Div(kpi_card("--", "Score Moyen", "Session",          COLORS["purple"]),  style={"flex": "1"}),
            html.Div(kpi_card(0, "Alertes",         "Score > 75",      COLORS["warning"]), style={"flex": "1"}),
        ], style={"display": "flex", "gap": "16px"})

    total   = len(analyses)
    fraudes = sum(1 for a in analyses if a["niveau"] == "FRAUDE")
    alertes = sum(1 for a in analyses if a["score"] > 55)
    score_m = round(sum(a["score"] for a in analyses) / total, 1)

    return html.Div([
        html.Div(kpi_card(total,         "Analyses",     "Cette session",  COLORS["primary"]), style={"flex": "1"}),
        html.Div(kpi_card(fraudes,       "Fraudes",      "Detectees",      COLORS["danger"]),  style={"flex": "1"}),
        html.Div(kpi_card(score_m,       "Score Moyen",  "Session",        COLORS["purple"]),  style={"flex": "1"}),
        html.Div(kpi_card(alertes,       "A Surveiller", "Score > 55",     COLORS["warning"]), style={"flex": "1"}),
    ], style={"display": "flex", "gap": "16px"})


def build_evolution_chart(analyses):
    if not analyses:
        fig = go.Figure()
        fig.update_layout(
            height=220, paper_bgcolor="white", plot_bgcolor="white",
            annotations=[{"text": "Aucune analyse dans la session",
                          "x": 0.5, "y": 0.5, "showarrow": False,
                          "font": {"color": COLORS["text_muted"], "size": 14}}],
            xaxis={"visible": False}, yaxis={"visible": False},
        )
        return fig

    x      = [f"#{i+1}" for i in range(len(analyses))]
    scores = [a["score"] for a in analyses]
    colors_line = [
        COLORS["success"] if s <= 35 else
        COLORS["warning"] if s <= 55 else
        "#ea580c"         if s <= 75 else
        COLORS["danger"]
        for s in scores
    ]

    fig = go.Figure()

    # Zone de fond
    fig.add_hrect(y0=0,  y1=35,  fillcolor="#dcfce7", opacity=0.3, line_width=0)
    fig.add_hrect(y0=35, y1=55,  fillcolor="#fef9c3", opacity=0.3, line_width=0)
    fig.add_hrect(y0=55, y1=75,  fillcolor="#ffedd5", opacity=0.3, line_width=0)
    fig.add_hrect(y0=75, y1=100, fillcolor="#fee2e2", opacity=0.3, line_width=0)

    # Ligne
    fig.add_trace(go.Scatter(
        x=x, y=scores,
        mode="lines+markers",
        line=dict(color=COLORS["primary"], width=2),
        marker=dict(size=8, color=colors_line, line=dict(width=2, color="white")),
        hovertemplate="Analyse %{x}<br>Score: <b>%{y}</b><extra></extra>",
        name="Score",
    ))

    # Ligne moyenne
    avg = sum(scores) / len(scores)
    fig.add_hline(y=avg, line_dash="dot", line_color=COLORS["gray"],
                  annotation_text=f"Moy: {avg:.1f}",
                  annotation_position="right")

    fig.update_layout(
        height=220,
        margin={"t": 20, "b": 30, "l": 40, "r": 60},
        paper_bgcolor="white", plot_bgcolor="white",
        xaxis={"showgrid": False, "title": "Analyses"},
        yaxis={"gridcolor": "#f1f5f9", "range": [0, 105], "title": "Score"},
        font={"family": "Inter", "size": 11},
        showlegend=False,
    )
    return fig


def build_donut_chart(analyses):
    if not analyses:
        fig = go.Figure()
        fig.update_layout(height=220, paper_bgcolor="white")
        return fig

    counts = {"FAIBLE": 0, "MODERE": 0, "ELEVE": 0, "FRAUDE": 0}
    for a in analyses:
        counts[a["niveau"]] = counts.get(a["niveau"], 0) + 1

    labels = [k for k, v in counts.items() if v > 0]
    values = [v for v in counts.values() if v > 0]
    clrs   = []
    for l in labels:
        clrs.append({
            "FAIBLE": COLORS["success"],
            "MODERE": "#f59e0b",
            "ELEVE":  COLORS["warning"],
            "FRAUDE": COLORS["danger"],
        }[l])

    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.55,
        marker_colors=clrs,
        textinfo="label+value",
        hovertemplate="<b>%{label}</b><br>%{value} analyse(s)<extra></extra>",
    ))
    fig.update_layout(
        height=220,
        margin={"t": 10, "b": 10, "l": 10, "r": 10},
        paper_bgcolor="white",
        font={"family": "Inter", "size": 11},
        legend={"orientation": "h", "y": -0.1},
    )
    return fig


def build_hist_list(analyses):
    if not analyses:
        return html.Div([
            html.Div([
                html.P("Aucune analyse dans la session.", style={
                    "color": COLORS["text_muted"], "textAlign": "center",
                    "fontSize": "14px", "padding": "40px",
                }),
                html.P(
                    "Rendez-vous sur la page 'Analyze Transaction' pour analyser votre premiere transaction.",
                    style={"color": COLORS["text_muted"], "textAlign": "center",
                           "fontSize": "12px"},
                ),
                html.Div(
                    dcc.Link(html.Button("Analyser une Transaction", style={
                        "backgroundColor": COLORS["primary"], "color": "white",
                        "border": "none", "padding": "10px 24px",
                        "borderRadius": "8px", "cursor": "pointer",
                        "fontWeight": "600", "fontSize": "14px",
                    }), href="/analyze"),
                    style={"textAlign": "center", "marginTop": "16px"},
                ),
            ], style={**CARD_STYLE, "textAlign": "center"}),
        ])

    rows = []
    for i, a in enumerate(analyses):
        tx   = a.get("tx_data", {})
        cfg  = {
            "FAIBLE": (COLORS["success"], "#f0fdf4"),
            "MODERE": ("#ca8a04",         "#fef9c3"),
            "ELEVE":  ("#ea580c",         "#ffedd5"),
            "FRAUDE": (COLORS["danger"],  "#fee2e2"),
        }.get(a["niveau"], (COLORS["gray"], "#f8fafc"))
        fg, bg = cfg

        score_color = (
            COLORS["success"] if a["score"] <= 35 else
            COLORS["warning"] if a["score"] <= 55 else
            COLORS["danger"]
        )

        rows.append(html.Div([
            # Numero
            html.Div(f"#{i+1}", style={
                "fontSize": "13px", "fontWeight": "700",
                "color": COLORS["text_muted"], "minWidth": "32px",
            }),

            # Infos transaction
            html.Div([
                html.Div([
                    html.Span(f"{tx.get('amount', 0):.2f} EUR", style={
                        "fontWeight": "700", "fontSize": "15px",
                        "color": COLORS["text"],
                    }),
                    html.Span(f"  —  {tx.get('type', '-')}", style={
                        "fontSize": "13px", "color": COLORS["text_muted"],
                    }),
                ]),
                html.Div([
                    html.Span(tx.get("horaire", "-"), style={
                        "fontSize": "12px", "color": COLORS["text_muted"],
                        "marginRight": "12px",
                    }),
                    html.Span(tx.get("localisation", "-"), style={
                        "fontSize": "12px", "color": COLORS["text_muted"],
                        "marginRight": "12px",
                    }),
                    html.Span(tx.get("marchand", "-"), style={
                        "fontSize": "12px", "color": COLORS["text_muted"],
                    }),
                ], style={"marginTop": "4px"}),
            ], style={"flex": "1"}),

            # Score
            html.Div([
                html.Div(str(a["score"]), style={
                    "fontSize": "24px", "fontWeight": "800",
                    "color": score_color, "textAlign": "right",
                }),
                html.Div("/100", style={
                    "fontSize": "10px", "color": COLORS["text_muted"],
                    "textAlign": "right",
                }),
            ], style={"minWidth": "60px"}),

            # Badge niveau
            html.Div(a["niveau"], style={
                "backgroundColor": bg, "color": fg,
                "padding": "4px 12px", "borderRadius": "20px",
                "fontSize": "11px", "fontWeight": "700",
                "minWidth": "70px", "textAlign": "center",
            }),

            # Horodatage
            html.Div(a.get("timestamp", "--"), style={
                "fontSize": "11px", "color": COLORS["text_muted"],
                "minWidth": "70px", "textAlign": "right",
            }),

        ], style={
            "display": "flex", "alignItems": "center", "gap": "16px",
            "padding": "14px 20px",
            "borderBottom": f"1px solid {COLORS['border']}",
            "backgroundColor": "white",
        }))

    # Header
    header = html.Div([
        html.Span("#",           style={"minWidth": "32px", "fontSize": "11px", "fontWeight": "700", "color": COLORS["text_muted"]}),
        html.Span("TRANSACTION", style={"flex": "1",        "fontSize": "11px", "fontWeight": "700", "color": COLORS["text_muted"]}),
        html.Span("SCORE",       style={"minWidth": "60px", "fontSize": "11px", "fontWeight": "700", "color": COLORS["text_muted"], "textAlign": "right"}),
        html.Span("NIVEAU",      style={"minWidth": "70px", "fontSize": "11px", "fontWeight": "700", "color": COLORS["text_muted"], "textAlign": "center"}),
        html.Span("HEURE",       style={"minWidth": "70px", "fontSize": "11px", "fontWeight": "700", "color": COLORS["text_muted"], "textAlign": "right"}),
    ], style={
        "display": "flex", "alignItems": "center", "gap": "16px",
        "padding": "10px 20px",
        "backgroundColor": COLORS["light_gray"],
        "borderRadius": "8px 8px 0 0",
    })

    return html.Div([
        html.Div([
            section_title("LISTE DES ANALYSES"),
            header,
            html.Div(rows),
        ], style={**CARD_STYLE, "padding": "20px 0", "overflow": "hidden"}),
    ])


def filter_and_sort(analyses, search, niveau, sort_by):
    result = list(analyses)

    # Filtre niveau
    if niveau and niveau != "Tous":
        result = [a for a in result if a.get("niveau") == niveau]

    # Recherche texte
    if search and search.strip():
        q = search.strip().lower()
        result = [
            a for a in result
            if q in str(a.get("tx_data", {}).get("amount", "")).lower()
            or q in a.get("tx_data", {}).get("type", "").lower()
            or q in a.get("tx_data", {}).get("localisation", "").lower()
            or q in a.get("tx_data", {}).get("marchand", "").lower()
            or q in a.get("tx_data", {}).get("horaire", "").lower()
            or q in a.get("niveau", "").lower()
        ]

    # Tri
    if sort_by == "score_asc":
        result.sort(key=lambda x: x.get("score", 0))
    elif sort_by == "score_desc":
        result.sort(key=lambda x: x.get("score", 0), reverse=True)
    elif sort_by == "amount_asc":
        result.sort(key=lambda x: x.get("tx_data", {}).get("amount", 0))
    elif sort_by == "amount_desc":
        result.sort(key=lambda x: x.get("tx_data", {}).get("amount", 0), reverse=True)
    else:  # recent
        result = list(reversed(result))

    return result


def register_callbacks(app):

    @app.callback(
        Output("hist-kpis",             "children"),
        Output("hist-evolution-chart",  "figure"),
        Output("hist-donut-chart",      "figure"),
        Output("hist-list",             "children"),
        Output("hist-count",            "children"),
        Input("hist-search",            "value"),
        Input("hist-filter-niveau",     "value"),
        Input("hist-sort",              "value"),
        Input("btn-clear-hist",         "n_clicks"),
        Input("historique-store",       "data"),
    )
    def update_historique(search, niveau, sort_by, clear_clicks, analyses):
        from dash import callback_context
        ctx = callback_context
        triggered = ctx.triggered[0]["prop_id"] if ctx.triggered else ""

        if "btn-clear-hist" in triggered:
            return (
                build_kpis([]),
                build_evolution_chart([]),
                build_donut_chart([]),
                build_hist_list([]),
                "0 analyse(s) affichee(s)",
            )

        all_analyses = analyses or []
        filtered     = filter_and_sort(all_analyses, search, niveau, sort_by)

        count_text = f"{len(filtered)} analyse(s) affichee(s) sur {len(all_analyses)} au total"

        return (
            build_kpis(all_analyses),
            build_evolution_chart(all_analyses),
            build_donut_chart(all_analyses),
            build_hist_list(filtered),
            count_text,
        )
