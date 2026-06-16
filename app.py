import dash
from dash import dcc, html, Input, Output, State
import dash_bootstrap_components as dbc
from datetime import datetime

app = dash.Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap",
    ],
    suppress_callback_exceptions=True,
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}],
)
app.title = "FraudGuard - Bank Fraud Detection"
server = app.server

from components.styles import COLORS
from pages import home, analyze, dashboard, surveillance, assistant, login, geomap, historique

SIDEBAR_STYLE = {
    "position": "fixed", "top": 0, "left": 0, "bottom": 0,
    "width": "260px", "backgroundColor": "#0f172a",
    "padding": "0", "overflowY": "auto", "zIndex": 1000,
}
CONTENT_STYLE = {
    "marginLeft": "260px", "padding": "0",
    "minHeight": "100vh", "backgroundColor": "#f8fafc",
    "fontFamily": "'Inter', sans-serif",
}
CONTENT_FULL_STYLE = {
    "marginLeft": "0", "padding": "0",
    "minHeight": "100vh", "backgroundColor": "#0f172a",
    "fontFamily": "'Inter', sans-serif",
}

NAV_ITEMS = [
    ("/",             "home",        "Home"),
    ("/analyze",      "analyze",     "Analyze Transaction"),
    ("/dashboard",    "dashboard",   "Dashboard"),
    ("/geomap",       "geomap",      "Carte Geographique"),
    ("/historique",   "historique",  "Historique des Analyses"),
    ("/surveillance", "surveillance","Surveillance Center"),
    ("/assistant",    "assistant",   "AI Assistant"),
]

ROLE_COLORS = {
    "Analyste":    (COLORS["primary"], "#eff6ff"),
    "Superviseur": (COLORS["success"], "#f0fdf4"),
}

PAGE_MAP = {
    "/":             ("home",        home.layout),
    "/analyze":      ("analyze",     analyze.layout),
    "/dashboard":    ("dashboard",   dashboard.layout),
    "/geomap":       ("geomap",      geomap.layout),
    "/historique":   ("historique",  historique.layout),
    "/surveillance": ("surveillance",surveillance.layout),
    "/assistant":    ("assistant",   assistant.layout),
}


def sidebar(user_data):
    role   = user_data.get("role", "")
    nom    = user_data.get("nom", "")
    access = user_data.get("access", [])
    fg, _  = ROLE_COLORS.get(role, (COLORS["gray"], "#f1f5f9"))

    nav_links = []
    for href, key, label in NAV_ITEMS:
        if key in access:
            nav_links.append(dcc.Link(
                html.Div(label, style={
                    "padding": "10px 12px", "borderRadius": "8px",
                    "color": "#94a3b8", "cursor": "pointer",
                    "marginBottom": "4px", "fontSize": "14px", "fontWeight": "500",
                }),
                href=href, style={"textDecoration": "none"},
            ))

    return html.Div([
        html.Div([
            html.Div("FG", style={
                "width": "36px", "height": "36px", "backgroundColor": "#3b82f6",
                "borderRadius": "8px", "display": "flex", "alignItems": "center",
                "justifyContent": "center", "color": "white",
                "fontSize": "14px", "fontWeight": "800",
            }),
            html.Span("FraudGuard", style={
                "color": "white", "fontWeight": "700",
                "fontSize": "18px", "marginLeft": "10px",
            }),
        ], style={
            "display": "flex", "alignItems": "center",
            "padding": "24px 20px 20px",
            "borderBottom": "1px solid rgba(255,255,255,0.08)",
        }),

        html.Nav(nav_links, style={"padding": "16px 12px"}),

        html.Div([
            html.Div([
                html.Div([
                    html.Div(nom, style={"fontSize": "13px", "fontWeight": "600", "color": "white"}),
                    html.Div(role, style={"fontSize": "11px", "color": fg,
                                          "fontWeight": "700", "marginTop": "2px"}),
                ], style={"flex": "1"}),
                html.Button("Deconnexion", id="btn-logout", style={
                    "backgroundColor": "rgba(239,68,68,0.15)", "color": "#f87171",
                    "border": "1px solid rgba(239,68,68,0.3)", "padding": "6px 10px",
                    "borderRadius": "6px", "cursor": "pointer",
                    "fontSize": "11px", "fontWeight": "600",
                }),
            ], style={"display": "flex", "alignItems": "center", "gap": "10px"}),
        ], style={
            "position": "absolute", "bottom": "0", "left": "0", "right": "0",
            "padding": "16px", "borderTop": "1px solid rgba(255,255,255,0.08)",
            "backgroundColor": "#0f172a",
        }),
    ], style=SIDEBAR_STYLE)


app.layout = html.Div([
    dcc.Location(id="url", refresh=False),
    dcc.Store(id="session-store",    storage_type="session", data={}),
    dcc.Store(id="historique-store", storage_type="session", data=[]),
    html.Div(id="app-container"),
])


@app.callback(
    Output("app-container", "children"),
    Input("url", "pathname"),
    Input("session-store", "data"),
)
def render_app(pathname, session):
    if not session or not session.get("username"):
        return html.Div([
            html.Div(id="login-container", children=login.layout()),
        ], style=CONTENT_FULL_STYLE)

    user_data = session
    access    = user_data.get("access", [])
    key, layout_fn = PAGE_MAP.get(pathname, ("home", home.layout))

    if key not in access:
        content = html.Div([
            html.H2("Acces refuse", style={
                "color": COLORS["danger"], "fontSize": "24px",
                "fontWeight": "700", "marginBottom": "12px",
            }),
            html.P(f"Votre role '{user_data['role']}' n'a pas acces a cette page.",
                   style={"color": COLORS["text_muted"], "marginBottom": "20px"}),
            dcc.Link(html.Button("Retour a l'accueil", style={
                "backgroundColor": COLORS["primary"], "color": "white",
                "border": "none", "padding": "10px 24px",
                "borderRadius": "8px", "cursor": "pointer", "fontWeight": "600",
            }), href="/"),
        ], style={"textAlign": "center", "padding": "80px 40px"})
    else:
        content = layout_fn()

    return html.Div([
        sidebar(user_data),
        html.Div(content, style=CONTENT_STYLE),
    ])


# ── Login ─────────────────────────────────────────────────────────────────────
@app.callback(
    Output("session-store",    "data"),
    Output("login-container",  "children"),
    Input("btn-login",         "n_clicks"),
    State("login-username",    "value"),
    State("login-password",    "value"),
    State("session-store",     "data"),
    prevent_initial_call=True,
)
def handle_login(n_clicks, username, password, session):
    if not n_clicks:
        return session or {}, login.layout()
    username = (username or "").strip()
    password = (password or "").strip()
    result   = login.verify_login(username, password)
    if result:
        return result, login.layout()
    return {}, login.layout(error=True)


# ── Logout ────────────────────────────────────────────────────────────────────
@app.callback(
    Output("session-store", "data",    allow_duplicate=True),
    Output("url",           "pathname"),
    Input("btn-logout",     "n_clicks"),
    prevent_initial_call=True,
)
def handle_logout(n_clicks):
    if n_clicks:
        return {}, "/login"
    return dash.no_update, dash.no_update


# ── Sauvegarder chaque analyse dans l'historique ──────────────────────────────
@app.callback(
    Output("historique-store", "data"),
    Input("analysis-store",    "data"),
    State("historique-store",  "data"),
    prevent_initial_call=True,
)
def save_to_historique(analysis_data, hist):
    if not analysis_data or not analysis_data.get("score"):
        return hist or []

    entry = {
        "tx_data":   analysis_data.get("tx_data", {}),
        "score":     analysis_data.get("score", 0),
        "niveau":    analysis_data.get("niveau", ""),
        "decision":  analysis_data.get("decision", ""),
        "timestamp": datetime.now().strftime("%H:%M"),
    }

    current = list(hist or [])
    current.append(entry)
    return current


# ── Callbacks des pages ───────────────────────────────────────────────────────
from pages.analyze      import register_callbacks as analyze_callbacks
from pages.dashboard    import register_callbacks as dashboard_callbacks
from pages.surveillance import register_callbacks as surveillance_callbacks
from pages.assistant    import register_callbacks as assistant_callbacks
from pages.geomap       import register_callbacks as geomap_callbacks
from pages.historique   import register_callbacks as historique_callbacks

analyze_callbacks(app)
dashboard_callbacks(app)
surveillance_callbacks(app)
assistant_callbacks(app)
geomap_callbacks(app)
historique_callbacks(app)

if __name__ == "__main__":
    app.run(debug=True, port=8050)
