from dash import html, dcc
from components.styles import *


USERS = {
    "analyste": {
        "password": "analyste123",
        "role": "Analyste",
        "nom": "Sara Bennani",
        "access": ["home", "analyze", "dashboard", "geomap", "historique", "assistant"],
    },
    "superviseur": {
        "password": "super456",
        "role": "Superviseur",
        "nom": "Karim Idrissi",
        "access": ["home", "analyze", "dashboard", "geomap", "historique", "surveillance", "assistant"],
    },
}


def verify_login(username, password):
    user = USERS.get(username)
    if user and user["password"] == password:
        return {
            "username": username,
            "role": user["role"],
            "nom": user["nom"],
            "access": user["access"],
        }
    return None


def layout(error=False):
    return html.Div([

        # Fond
        html.Div(style={
            "position": "fixed", "top": 0, "left": 0,
            "width": "100%", "height": "100%",
            "background": "linear-gradient(135deg, #0f172a 0%, #1e3a5f 50%, #0f172a 100%)",
            "zIndex": -1,
        }),

        # Carte login centrée
        html.Div([

            # Logo et titre
            html.Div([
                html.Div("FG", style={
                    "width": "56px", "height": "56px",
                    "backgroundColor": COLORS["primary"],
                    "borderRadius": "14px",
                    "display": "flex", "alignItems": "center",
                    "justifyContent": "center",
                    "color": "white", "fontSize": "22px",
                    "fontWeight": "800", "margin": "0 auto 16px",
                }),
                html.H1("FraudGuard", style={
                    "color": "white", "fontSize": "28px",
                    "fontWeight": "800", "margin": "0 0 6px",
                    "textAlign": "center",
                }),
                html.P("Plateforme de detection de fraude bancaire", style={
                    "color": "#94a3b8", "fontSize": "13px",
                    "textAlign": "center", "margin": "0 0 32px",
                }),
            ]),

            # Formulaire
            html.Div([

                html.Div([
                    html.Label("IDENTIFIANT", style={
                        "fontSize": "11px", "fontWeight": "700",
                        "color": "#94a3b8", "letterSpacing": "1px",
                        "display": "block", "marginBottom": "8px",
                    }),
                    dcc.Input(
                        id="login-username",
                        type="text",
                        placeholder="Entrez votre identifiant",
                        style={
                            "width": "100%", "padding": "12px 16px",
                            "backgroundColor": "rgba(255,255,255,0.08)",
                            "border": "1px solid rgba(255,255,255,0.15)",
                            "borderRadius": "8px", "fontSize": "14px",
                            "color": "white", "outline": "none",
                            "boxSizing": "border-box",
                        },
                        debounce=False,
                    ),
                ], style={"marginBottom": "20px"}),

                html.Div([
                    html.Label("MOT DE PASSE", style={
                        "fontSize": "11px", "fontWeight": "700",
                        "color": "#94a3b8", "letterSpacing": "1px",
                        "display": "block", "marginBottom": "8px",
                    }),
                    dcc.Input(
                        id="login-password",
                        type="password",
                        placeholder="Entrez votre mot de passe",
                        style={
                            "width": "100%", "padding": "12px 16px",
                            "backgroundColor": "rgba(255,255,255,0.08)",
                            "border": "1px solid rgba(255,255,255,0.15)",
                            "borderRadius": "8px", "fontSize": "14px",
                            "color": "white", "outline": "none",
                            "boxSizing": "border-box",
                        },
                        debounce=False,
                    ),
                ], style={"marginBottom": "12px"}),

                # Message erreur
                html.Div(
                    "Identifiant ou mot de passe incorrect." if error else "",
                    id="login-error",
                    style={
                        "color": COLORS["danger"],
                        "fontSize": "13px",
                        "marginBottom": "16px",
                        "minHeight": "20px",
                    },
                ),

                html.Button("Se connecter", id="btn-login", style={
                    "width": "100%", "padding": "13px",
                    "backgroundColor": COLORS["primary"],
                    "color": "white", "border": "none",
                    "borderRadius": "8px", "fontSize": "15px",
                    "fontWeight": "700", "cursor": "pointer",
                }),

            ], style={
                "backgroundColor": "rgba(255,255,255,0.05)",
                "border": "1px solid rgba(255,255,255,0.1)",
                "borderRadius": "12px", "padding": "32px",
            }),

            # Comptes de demo
            html.Div([
                html.P("Comptes de demonstration", style={
                    "color": "#64748b", "fontSize": "11px",
                    "fontWeight": "700", "letterSpacing": "1px",
                    "textAlign": "center", "margin": "24px 0 12px",
                }),
                html.Div([
                    demo_account("Analyste", "analyste", "analyste123",
                                 "Home, Analyze, Dashboard, Assistant"),
                    demo_account("Superviseur", "superviseur", "super456",
                                 "Acces complet + Surveillance"),
                ], style={"display": "flex", "gap": "12px"}),
            ]),

        ], style={
            "width": "420px",
            "margin": "0 auto",
            "paddingTop": "80px",
            "fontFamily": "Inter, sans-serif",
        }),

    ], style={
        "minHeight": "100vh",
        "backgroundColor": "#0f172a",
        "fontFamily": "Inter, sans-serif",
    })


def demo_account(role, username, password, access):
    return html.Div([
        html.Div(role, style={
            "fontSize": "12px", "fontWeight": "700",
            "color": COLORS["primary"], "marginBottom": "4px",
        }),
        html.Div(f"ID: {username}", style={"fontSize": "11px", "color": "#94a3b8"}),
        html.Div(f"MDP: {password}", style={"fontSize": "11px", "color": "#94a3b8"}),
        html.Div(access, style={
            "fontSize": "10px", "color": "#475569",
            "marginTop": "4px", "lineHeight": "1.4",
        }),
    ], style={
        "flex": "1", "padding": "12px",
        "backgroundColor": "rgba(59,130,246,0.08)",
        "border": "1px solid rgba(59,130,246,0.2)",
        "borderRadius": "8px",
    })
