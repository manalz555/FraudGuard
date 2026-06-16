from dash import html, dcc, Input, Output
from components.styles import *
from pages.dashboard import TRANSACTIONS

PRIORITY_MAP = {
    "FRAUDE": ("Critical", COLORS["danger"]),
    "ELEVE":  ("High",     COLORS["warning"]),
    "MODERE": ("Medium",   "#f59e0b"),
    "FAIBLE": ("Low",      COLORS["gray"]),
}


def layout():
    critiques  = sum(1 for t in TRANSACTIONS if t["niveau"] == "FRAUDE")
    en_attente = sum(1 for t in TRANSACTIONS if t["status"] == "En attente")
    bloquees   = sum(1 for t in TRANSACTIONS if t["status"] == "Bloquee")

    return html.Div([
        html.Div([
            html.Div([
                html.H1("Centre de Surveillance Anti-Fraude", style={
                    "fontSize": "26px", "fontWeight": "700",
                    "color": COLORS["text"], "margin": "0 0 4px",
                }),
                html.P("Supervision et gestion des transactions suspectes en temps reel",
                       style={"color": COLORS["text_muted"], "margin": "0", "fontSize": "14px"}),
            ]),
            html.Button("Rafraichir", id="btn-refresh", style={
                "border": f"1px solid {COLORS['border']}",
                "backgroundColor": "white", "padding": "8px 16px",
                "borderRadius": "8px", "cursor": "pointer", "fontSize": "13px",
            }),
        ], style={"display": "flex", "justifyContent": "space-between",
                  "alignItems": "center", "marginBottom": "20px"}),

        html.Div([
            html.Strong(f"{critiques} transaction(s) critique(s) necessitent une action immediate"),
            f" — {en_attente} en attente de verification",
        ], style={
            "backgroundColor": "#fef2f2", "border": f"1px solid {COLORS['danger']}33",
            "color": COLORS["danger"], "padding": "12px 16px",
            "borderRadius": "8px", "fontSize": "14px", "marginBottom": "20px",
        }) if critiques > 0 else html.Div(),

        html.Div([
            counter_card(str(len(TRANSACTIONS)), "Total",      COLORS["text"]),
            counter_card(str(critiques),          "Critiques",  COLORS["danger"]),
            counter_card(str(en_attente),          "En attente", COLORS["warning"]),
            counter_card(str(bloquees),            "Bloquees",   COLORS["danger"]),
        ], style={"display": "flex", "gap": "16px", "marginBottom": "20px"}),

        html.Div([
            html.P("FILTRES", style={**SECTION_TITLE_STYLE, "marginBottom": "12px"}),
            html.Div([
                html.Div([
                    html.Label("NIVEAU DE RISQUE", style={
                        "fontSize": "11px", "fontWeight": "700",
                        "color": COLORS["text_muted"], "letterSpacing": "1px",
                        "display": "block", "marginBottom": "6px",
                    }),
                    dcc.Dropdown(
                        id="filter-niveau",
                        options=[
                            {"label": "Tous",   "value": "Tous"},
                            {"label": "FAIBLE", "value": "FAIBLE"},
                            {"label": "MODERE", "value": "MODERE"},
                            {"label": "ELEVE",  "value": "ELEVE"},
                            {"label": "FRAUDE", "value": "FRAUDE"},
                        ],
                        value="Tous", clearable=False, style={"width": "200px"},
                    ),
                ]),
                html.Div([
                    html.Label("STATUT", style={
                        "fontSize": "11px", "fontWeight": "700",
                        "color": COLORS["text_muted"], "letterSpacing": "1px",
                        "display": "block", "marginBottom": "6px",
                    }),
                    dcc.Dropdown(
                        id="filter-statut",
                        options=[
                            {"label": "Tous",       "value": "Tous"},
                            {"label": "En attente", "value": "En attente"},
                            {"label": "Verifiee",   "value": "Verifiee"},
                            {"label": "Bloquee",    "value": "Bloquee"},
                        ],
                        value="Tous", clearable=False, style={"width": "200px"},
                    ),
                ]),
                html.Div(id="filter-count", style={
                    "fontSize": "13px", "color": COLORS["text_muted"],
                    "alignSelf": "flex-end", "paddingBottom": "6px",
                }),
            ], style={"display": "flex", "gap": "20px", "alignItems": "flex-end"}),
        ], style=CARD_STYLE),

        html.Div(id="surveillance-table"),

    ], style=PAGE_STYLE)


def counter_card(value, label, color):
    return html.Div([
        html.Div(value, style={
            "fontSize": "32px", "fontWeight": "700",
            "color": color, "lineHeight": "1",
        }),
        html.Div(label, style={"fontSize": "13px", "color": COLORS["text_muted"], "marginTop": "4px"}),
    ], style={**CARD_STYLE, "flex": "1", "marginBottom": "0"})


def build_table(transactions):
    header = html.Tr([
        html.Th(col, style={
            "fontSize": "11px", "fontWeight": "700",
            "color": COLORS["text_muted"], "letterSpacing": "1px",
            "padding": "10px 14px", "textAlign": "left",
        }) for col in ["#", "MONTANT", "TYPE", "HORAIRE", "LOCALISATION", "SCORE", "RISQUE", "PRIORITE", "STATUT"]
    ])

    rows = []
    for t in transactions:
        prio_label, prio_color = PRIORITY_MAP.get(t["niveau"], ("Low", COLORS["gray"]))
        score_color = (COLORS["success"] if t["score"] < 35 else
                       COLORS["warning"] if t["score"] < 55 else COLORS["danger"])
        td = {"padding": "12px 14px", "fontSize": "13px", "color": COLORS["text"]}
        rows.append(html.Tr([
            html.Td(f"#{t['id']}",           style={**td, "color": COLORS["text_muted"]}),
            html.Td(f"{t['amount']:.2f} EUR", style={**td, "fontWeight": "600"}),
            html.Td(t["type"],               style=td),
            html.Td(t["horaire"],            style=td),
            html.Td(t["loc"],               style=td),
            html.Td(f"{t['score']}",         style={**td, "fontWeight": "700", "color": score_color}),
            html.Td(risk_badge(t["niveau"]), style=td),
            html.Td(html.Span([
                html.Span("— ", style={"color": prio_color}),
                prio_label,
            ], style={"fontSize": "12px"}), style=td),
            html.Td(status_badge(t["status"]), style=td),
        ], style={"borderBottom": f"1px solid {COLORS['border']}"}))

    return html.Table(
        [html.Thead(header, style={"backgroundColor": COLORS["light_gray"]}), html.Tbody(rows)],
        style={"width": "100%", "borderCollapse": "collapse"},
    )


def register_callbacks(app):

    @app.callback(
        Output("surveillance-table", "children"),
        Output("filter-count", "children"),
        Input("filter-niveau", "value"),
        Input("filter-statut", "value"),
        Input("btn-refresh", "n_clicks"),
    )
    def filter_table(niveau, statut, _):
        filtered = TRANSACTIONS
        if niveau != "Tous":
            filtered = [t for t in filtered if t["niveau"] == niveau]
        if statut != "Tous":
            filtered = [t for t in filtered if t["status"] == statut]

        table = html.Div([
            html.P("TRANSACTIONS SURVEILLEES", style={**SECTION_TITLE_STYLE, "marginBottom": "16px"}),
            build_table(filtered) if filtered else html.P(
                "Aucune transaction correspondante.",
                style={"color": COLORS["text_muted"], "textAlign": "center", "padding": "20px"},
            ),
        ], style=CARD_STYLE)

        return table, f"{len(filtered)} transaction(s) affichee(s)"
