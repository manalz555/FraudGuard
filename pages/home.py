from dash import html, dcc
from components.styles import *


def layout():
    return html.Div([

        # Hero Banner
        html.Div([
            html.Div([
                html.Span("AI-POWERED", style={
                    "backgroundColor": COLORS["primary"],
                    "color": "white", "padding": "4px 12px",
                    "borderRadius": "20px", "fontSize": "11px",
                    "fontWeight": "700", "marginRight": "8px",
                }),
                html.Span("REAL-TIME", style={
                    "backgroundColor": COLORS["success"],
                    "color": "white", "padding": "4px 12px",
                    "borderRadius": "20px", "fontSize": "11px",
                    "fontWeight": "700",
                }),
            ], style={"marginBottom": "20px"}),

            html.H1([
                "Bank Fraud Detection",
                html.Br(),
                html.Span("by Intelligence Artificielle", style={
                    "color": "#60a5fa", "fontSize": "36px",
                }),
            ], style={
                "color": "white", "fontSize": "42px",
                "fontWeight": "800", "lineHeight": "1.2",
                "margin": "0 0 16px",
            }),

            html.P(
                "Plateforme de detection de fraude bancaire de nouvelle generation. "
                "Analyse comportementale multi-signal, scoring en temps reel et "
                "explainabilite IA via SHAP.",
                style={"color": "#94a3b8", "fontSize": "15px",
                       "maxWidth": "600px", "lineHeight": "1.6"},
            ),

            html.Div([
                dcc.Link(html.Button("Analyser une Transaction", style={
                    "backgroundColor": COLORS["primary"],
                    "color": "white", "border": "none",
                    "padding": "12px 28px", "borderRadius": "8px",
                    "fontWeight": "600", "fontSize": "14px",
                    "cursor": "pointer", "marginRight": "12px",
                }), href="/analyze"),
                dcc.Link(html.Button("Voir le Dashboard", style={
                    "backgroundColor": "rgba(255,255,255,0.1)",
                    "color": "white", "border": "1px solid rgba(255,255,255,0.2)",
                    "padding": "12px 28px", "borderRadius": "8px",
                    "fontWeight": "600", "fontSize": "14px",
                    "cursor": "pointer",
                }), href="/dashboard"),
            ], style={"marginTop": "28px"}),

        ], style={
            "background": "linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%)",
            "borderRadius": "16px",
            "padding": "48px",
            "marginBottom": "32px",
        }),

        # KPI Cards
        html.Div([
            html.Div("PERFORMANCES DU SYSTEME", style=SECTION_TITLE_STYLE),
            html.Div([
                html.Div(kpi_card("89%", "Model Accuracy",  "Global precision",         COLORS["success"]), style={"width": "23%"}),
                html.Div(kpi_card("87%", "Detection Rate",  "Fraud recall",             COLORS["primary"]), style={"width": "23%"}),
                html.Div(kpi_card("16",  "Analyses Total",  "Transactions analyzed",    COLORS["purple"]),  style={"width": "23%"}),
                html.Div(kpi_card("4",   "Critical Alerts", "Require immediate action", COLORS["danger"]),  style={"width": "23%"}),
            ], style={"display": "flex", "gap": "16px", "justifyContent": "space-between"}),
        ]),

        # Comment ca marche + Niveaux de risque
        html.Div([
            html.Div([
                section_title("COMMENT CA FONCTIONNE"),
                html.P([
                    "FraudGuard utilise un ",
                    html.Strong("algorithme de scoring multi-facteurs"),
                    " inspire du machine learning. Chaque transaction est evaluee "
                    "sur 10+ caracteristiques en temps reel.",
                ], style={"color": COLORS["text_muted"], "fontSize": "14px", "lineHeight": "1.7"}),
                html.Div([
                    step(1, "Saisie des parametres de la transaction"),
                    step(2, "Analyse par le moteur de scoring IA"),
                    step(3, "Calcul du score de risque (0-100)"),
                    step(4, "Explication via SHAP (Explainable AI)"),
                    step(5, "Recommandations automatiques"),
                ]),
            ], style={**CARD_STYLE, "width": "46%", "marginBottom": "0"}),

            html.Div([
                section_title("NIVEAUX DE RISQUE"),
                risk_level("TRANSACTION APPROUVEE", "Score 0 - 35",   "#22c55e", "#dcfce7"),
                risk_level("RISQUE MODERE",         "Score 35 - 55",  "#f59e0b", "#fef9c3"),
                risk_level("RISQUE ELEVE",          "Score 55 - 75",  "#f97316", "#ffedd5"),
                risk_level("FRAUDE DETECTEE",       "Score 75 - 100", "#ef4444", "#fee2e2"),
            ], style={**CARD_STYLE, "width": "46%", "marginBottom": "0"}),

        ], style={"display": "flex", "gap": "20px", "marginBottom": "20px", "marginTop": "20px"}),

        # Actions rapides
        html.Div([
            section_title("ACTIONS RAPIDES"),
            html.Div([
                action_card("/analyze",   "Analyser une Transaction", "Evaluez le risque en temps reel"),
                action_card("/dashboard", "Tableau de Bord",          "Statistiques et visualisations"),
                action_card("/assistant", "Assistant IA",             "Posez vos questions d'expert"),
            ], style={"display": "flex", "gap": "16px"}),
        ], style=CARD_STYLE),

        # Features
        html.Div([
            section_title("POURQUOI FRAUDGUARD EST INNOVANT"),
            html.Div([
                feature_card("Explainable AI (SHAP)",
                    "Chaque decision est explicable — les facteurs contribuant au score sont visualises avec leur poids exact."),
                feature_card("Scoring en Temps Reel",
                    "Analyse complete en moins de 100ms. Detection comportementale multi-signal simultanee."),
                feature_card("Detection Comportementale",
                    "VPN, nouvel appareil, frequence anormale, devise etrangere — signaux combines pour une precision maximale."),
                feature_card("Profils Adaptatifs",
                    "Consommateur, e-commerce, international, voyageur. Chaque profil a ses propres seuils de risque."),
                feature_card("Conformite Bancaire",
                    "Recommandations automatiques conformes aux standards PCI-DSS et aux obligations reglementaires."),
                feature_card("Analytics Avances",
                    "Dashboard complet avec heatmap horaire, distribution des montants et importance des variables ML."),
            ], style={
                "display": "grid",
                "gridTemplateColumns": "1fr 1fr 1fr",
                "gap": "16px",
            }),
        ], style=CARD_STYLE),

    ], style=PAGE_STYLE)


def step(n, text):
    return html.Div([
        html.Span(str(n), style={
            "width": "24px", "height": "24px",
            "backgroundColor": COLORS["primary"],
            "color": "white", "borderRadius": "50%",
            "display": "inline-flex", "alignItems": "center",
            "justifyContent": "center", "fontSize": "12px",
            "fontWeight": "700", "flexShrink": "0",
        }),
        html.Span(text, style={
            "marginLeft": "12px", "fontSize": "14px",
            "color": COLORS["text"],
        }),
    ], style={"display": "flex", "alignItems": "center", "marginBottom": "12px"})


def risk_level(label, score_range, color, bg):
    return html.Div([
        html.Div(style={
            "width": "32px", "height": "6px",
            "backgroundColor": color, "borderRadius": "3px",
            "marginRight": "12px", "flexShrink": "0",
        }),
        html.Span(label, style={
            "fontWeight": "700", "fontSize": "12px",
            "color": color, "flex": "1",
        }),
        html.Span(score_range, style={
            "fontSize": "11px", "color": COLORS["text_muted"],
        }),
    ], style={
        "display": "flex", "alignItems": "center",
        "backgroundColor": bg, "padding": "12px 16px",
        "borderRadius": "8px", "marginBottom": "8px",
    })


def action_card(href, title, subtitle):
    return dcc.Link(html.Div([
        html.Div(title,    style={"fontWeight": "600", "fontSize": "15px", "color": COLORS["text"]}),
        html.Div(subtitle, style={"fontSize": "12px", "color": COLORS["text_muted"], "marginTop": "4px"}),
    ], style={
        "flex": "1", "padding": "20px",
        "border": f"1.5px solid {COLORS['primary']}33",
        "borderRadius": "10px", "cursor": "pointer",
        "backgroundColor": "#eff6ff",
    }), href=href, style={"textDecoration": "none", "flex": "1"})


def feature_card(title, text):
    return html.Div([
        html.Div(title, style={
            "fontWeight": "600", "fontSize": "14px",
            "color": COLORS["text"], "marginBottom": "6px",
        }),
        html.Div(text, style={
            "fontSize": "12px", "color": COLORS["text_muted"], "lineHeight": "1.6",
        }),
    ], style={
        "padding": "16px",
        "border": f"1px solid {COLORS['border']}",
        "borderRadius": "10px",
        "backgroundColor": "#f8fafc",
    })
