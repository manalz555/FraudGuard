from dash import html, dcc, Input, Output, State
import plotly.graph_objects as go
from components.styles import *
from components.pdf_report import generate_pdf


def calculate_fraud_score(amount, horaire, localisation, tx_type, marchand, profil, freq):
    score = 0
    shap  = {}

    freq_score = min((freq - 1) / 49 * 60, 60)
    shap["Frequence tx/heure"] = freq_score
    score += freq_score

    thresholds   = {"Consommateur": 500, "E-commerce": 2000, "International": 5000, "Voyageur": 3000}
    threshold    = thresholds.get(profil, 500)
    amount_score = min(amount / threshold * 25, 35) if amount > threshold else amount / threshold * 5
    shap["Montant transaction"] = amount_score
    score += amount_score

    horaire_scores = {
        "Matin (8h-12h)": 2, "Apres-midi (12h-18h)": 5,
        "Soiree (18h-22h)": 15, "Nuit (22h-6h)": 25, "Petit matin (6h-8h)": 20,
    }
    h_score = horaire_scores.get(horaire, 10)
    shap["Horaire a risque"] = h_score
    score += h_score

    loc_scores = {"Pays habituel": 0, "Etranger connu": 15, "Pays inconnu": 30}
    l_score    = loc_scores.get(localisation, 0)
    shap["Localisation"] = l_score
    score += l_score

    type_scores = {
        "Achat en magasin": 0, "Achat en ligne": 10,
        "Virement bancaire": 15, "Retrait distributeur": 5,
    }
    t_score = type_scores.get(tx_type, 5)
    shap["Type de transaction"] = t_score
    score += t_score

    m_scores = {"Marchand connu": 0, "Nouveau marchand": 15, "Marchand suspect": 30}
    m_score  = m_scores.get(marchand, 0)
    shap["Nouveau marchand"] = m_score
    score += m_score

    score = min(max(score, 0), 100)

    if score <= 35:
        niveau, decision, dec_color = "FAIBLE", "TRANSACTION APPROUVEE", COLORS["success"]
    elif score <= 55:
        niveau, decision, dec_color = "MODERE", "RISQUE MODERE", COLORS["warning"]
    elif score <= 75:
        niveau, decision, dec_color = "ELEVE", "RISQUE ELEVE", "#ea580c"
    else:
        niveau, decision, dec_color = "FRAUDE", "FRAUDE DETECTEE", COLORS["danger"]

    return round(score, 1), niveau, decision, dec_color, shap


def get_signals(amount, horaire, localisation, tx_type, marchand, profil, freq):
    alerts, reassuring = [], []
    if freq > 10:
        alerts.append(f"Frequence elevee: {freq} tx/heure (suspect)")
    if localisation == "Pays inconnu":
        alerts.append("Transaction depuis un pays inconnu")
    if localisation == "Etranger connu":
        alerts.append("Transaction depuis l'etranger")
    if horaire in ["Nuit (22h-6h)", "Petit matin (6h-8h)"]:
        alerts.append(f"Horaire risque: {horaire}")
    if marchand == "Nouveau marchand":
        alerts.append("Marchand jamais frequente")
    if marchand == "Marchand suspect":
        alerts.append("Marchand signale comme suspect")
    if tx_type == "Virement bancaire" and amount > 1000:
        alerts.append(f"Virement important: {amount:.2f} EUR")
    threshold = {"Consommateur": 500, "E-commerce": 2000,
                 "International": 5000, "Voyageur": 3000}.get(profil, 500)
    if amount > threshold:
        alerts.append(f"Montant eleve pour profil {profil}")
    if amount <= 500:
        reassuring.append(f"Montant raisonnable: {amount:.2f} EUR")
    if horaire in ["Matin (8h-12h)", "Apres-midi (12h-18h)"]:
        reassuring.append(f"Horaire normal: {horaire}")
    if localisation == "Pays habituel":
        reassuring.append("Transaction depuis le pays habituel")
    if marchand == "Marchand connu":
        reassuring.append("Marchand deja frequente")
    if freq <= 5:
        reassuring.append(f"{freq} tx/h — frequence normale")
    reassuring.append("Pas de VPN/Proxy detecte")
    reassuring.append("Appareil reconnu")
    return alerts, reassuring


def get_recommendations(niveau):
    recs = {
        "FAIBLE": ["Transaction validee automatiquement", "Mise a jour du profil utilisateur",
                   "Aucune action requise", "Surveillance standard maintenue", "Appliquer le scoring habituel"],
        "MODERE": ["Demander une authentification 2FA", "Notifier le client par SMS",
                   "Surveiller les prochaines transactions", "Journaliser pour analyse ML", "Revoir le profil de risque"],
        "ELEVE":  ["Bloquer temporairement la transaction", "Contacter le client immediatement",
                   "Declencher une verification manuelle", "Alerter l'equipe fraude", "Geler le compte si non confirme"],
        "FRAUDE": ["BLOQUER la transaction immediatement", "Alerter le responsable fraude",
                   "Notifier la banque centrale", "Geler le compte preventivementt", "Ouvrir un dossier d'investigation"],
    }
    return recs.get(niveau, recs["FAIBLE"])


def label_style():
    return {"fontSize": "11px", "fontWeight": "700", "color": COLORS["text_muted"],
            "letterSpacing": "1px", "display": "block", "marginBottom": "8px"}

def input_style():
    return {"width": "100%", "padding": "10px 14px", "border": f"1px solid {COLORS['border']}",
            "borderRadius": "8px", "fontSize": "14px", "outline": "none", "boxSizing": "border-box"}


def whatif_section():
    """Section simulation What If independante."""
    return html.Div([
        html.Div([
            html.Div([
                html.P("SIMULATION WHAT IF — IMPACT EN TEMPS REEL", style={
                    **SECTION_TITLE_STYLE, "marginBottom": "4px",
                }),
                html.P(
                    "Modifiez les parametres ci-dessous pour voir instantanement "
                    "comment chaque variable influence le score de risque.",
                    style={"fontSize": "12px", "color": COLORS["text_muted"], "margin": "0 0 20px"},
                ),
            ]),

            html.Div([
                # Colonne gauche — sliders
                html.Div([

                    # Montant
                    html.Div([
                        html.Div([
                            html.Label("Montant (EUR)", style={
                                "fontSize": "12px", "fontWeight": "600",
                                "color": COLORS["text"],
                            }),
                            html.Span(id="wi-amount-val", style={
                                "fontSize": "13px", "fontWeight": "700",
                                "color": COLORS["primary"],
                            }),
                        ], style={"display": "flex", "justifyContent": "space-between",
                                  "marginBottom": "6px"}),
                        dcc.Slider(id="wi-amount", min=0, max=10000, step=50, value=150,
                                   marks={0: "0", 2500: "2500", 5000: "5000", 10000: "10K"},
                                   tooltip={"placement": "bottom", "always_visible": False}),
                    ], style={"marginBottom": "20px"}),

                    # Frequence
                    html.Div([
                        html.Div([
                            html.Label("Frequence tx/heure", style={
                                "fontSize": "12px", "fontWeight": "600",
                                "color": COLORS["text"],
                            }),
                            html.Span(id="wi-freq-val", style={
                                "fontSize": "13px", "fontWeight": "700",
                                "color": COLORS["primary"],
                            }),
                        ], style={"display": "flex", "justifyContent": "space-between",
                                  "marginBottom": "6px"}),
                        dcc.Slider(id="wi-freq", min=1, max=50, step=1, value=2,
                                   marks={1: "1", 10: "10", 25: "25", 50: "50"},
                                   tooltip={"placement": "bottom", "always_visible": False}),
                    ], style={"marginBottom": "20px"}),

                    # Horaire
                    html.Div([
                        html.Label("Horaire", style={
                            "fontSize": "12px", "fontWeight": "600",
                            "color": COLORS["text"], "display": "block",
                            "marginBottom": "8px",
                        }),
                        dcc.Dropdown(id="wi-horaire", options=[
                            {"label": "Matin (8h-12h)",       "value": "Matin (8h-12h)"},
                            {"label": "Apres-midi (12h-18h)", "value": "Apres-midi (12h-18h)"},
                            {"label": "Soiree (18h-22h)",     "value": "Soiree (18h-22h)"},
                            {"label": "Nuit (22h-6h)",        "value": "Nuit (22h-6h)"},
                            {"label": "Petit matin (6h-8h)",  "value": "Petit matin (6h-8h)"},
                        ], value="Matin (8h-12h)", clearable=False),
                    ], style={"marginBottom": "20px"}),

                    # Localisation
                    html.Div([
                        html.Label("Localisation", style={
                            "fontSize": "12px", "fontWeight": "600",
                            "color": COLORS["text"], "display": "block",
                            "marginBottom": "8px",
                        }),
                        dcc.Dropdown(id="wi-localisation", options=[
                            {"label": "Pays habituel",  "value": "Pays habituel"},
                            {"label": "Etranger connu", "value": "Etranger connu"},
                            {"label": "Pays inconnu",   "value": "Pays inconnu"},
                        ], value="Pays habituel", clearable=False),
                    ], style={"marginBottom": "20px"}),

                    # Marchand
                    html.Div([
                        html.Label("Marchand", style={
                            "fontSize": "12px", "fontWeight": "600",
                            "color": COLORS["text"], "display": "block",
                            "marginBottom": "8px",
                        }),
                        dcc.Dropdown(id="wi-marchand", options=[
                            {"label": "Marchand connu",   "value": "Marchand connu"},
                            {"label": "Nouveau marchand", "value": "Nouveau marchand"},
                            {"label": "Marchand suspect", "value": "Marchand suspect"},
                        ], value="Marchand connu", clearable=False),
                    ]),

                ], style={"flex": "1", "paddingRight": "24px"}),

                # Colonne droite — résultat temps reel
                html.Div([

                    # Score en temps reel
                    html.Div([
                        html.P("SCORE EN TEMPS REEL", style={
                            "fontSize": "11px", "fontWeight": "700",
                            "color": COLORS["primary"], "letterSpacing": "1px",
                            "margin": "0 0 12px",
                        }),
                        html.Div(id="wi-score-display"),
                    ], style={**CARD_STYLE, "marginBottom": "16px",
                               "backgroundColor": "#f8fafc"}),

                    # Graphique contribution
                    html.Div([
                        html.P("CONTRIBUTION PAR FACTEUR", style={
                            "fontSize": "11px", "fontWeight": "700",
                            "color": COLORS["primary"], "letterSpacing": "1px",
                            "margin": "0 0 8px",
                        }),
                        dcc.Graph(id="wi-shap-chart",
                                  config={"displayModeBar": False},
                                  style={"height": "200px"}),
                    ], style={**CARD_STYLE, "marginBottom": "0",
                               "backgroundColor": "#f8fafc"}),

                ], style={"flex": "1"}),

            ], style={"display": "flex", "gap": "0"}),
        ]),
    ], style={**CARD_STYLE, "border": f"2px solid {COLORS['primary']}33",
               "backgroundColor": "#fafbff"})


def layout():
    return html.Div([
        page_header("Analyse de Transaction",
                    "Evaluez le risque de fraude avec notre moteur IA de pointe"),

        # Formulaire principal
        html.Div([
            section_title("INFORMATIONS DE LA TRANSACTION"),

            html.Div([
                html.Div([
                    html.Label("MONTANT (EUR)", style=label_style()),
                    dcc.Input(id="inp-amount", type="number", value=150,
                              min=0, max=100000, step=0.01, style=input_style()),
                ], style={"flex": "1"}),
                html.Div([
                    html.Label("HORAIRE", style=label_style()),
                    dcc.Dropdown(id="inp-horaire", options=[
                        {"label": "Matin (8h-12h)",       "value": "Matin (8h-12h)"},
                        {"label": "Apres-midi (12h-18h)", "value": "Apres-midi (12h-18h)"},
                        {"label": "Soiree (18h-22h)",     "value": "Soiree (18h-22h)"},
                        {"label": "Nuit (22h-6h)",        "value": "Nuit (22h-6h)"},
                        {"label": "Petit matin (6h-8h)",  "value": "Petit matin (6h-8h)"},
                    ], value="Matin (8h-12h)", clearable=False),
                ], style={"flex": "1"}),
                html.Div([
                    html.Label("LOCALISATION", style=label_style()),
                    dcc.Dropdown(id="inp-localisation", options=[
                        {"label": "Pays habituel",  "value": "Pays habituel"},
                        {"label": "Etranger connu", "value": "Etranger connu"},
                        {"label": "Pays inconnu",   "value": "Pays inconnu"},
                    ], value="Pays habituel", clearable=False),
                ], style={"flex": "1"}),
            ], style={"display": "flex", "gap": "16px", "marginBottom": "20px"}),

            html.Div([
                html.Div([
                    html.Label("TYPE DE TRANSACTION", style=label_style()),
                    dcc.Dropdown(id="inp-type", options=[
                        {"label": "Achat en magasin",    "value": "Achat en magasin"},
                        {"label": "Achat en ligne",      "value": "Achat en ligne"},
                        {"label": "Virement bancaire",   "value": "Virement bancaire"},
                        {"label": "Retrait distributeur","value": "Retrait distributeur"},
                    ], value="Achat en magasin", clearable=False),
                ], style={"flex": "1"}),
                html.Div([
                    html.Label("MARCHAND", style=label_style()),
                    dcc.Dropdown(id="inp-marchand", options=[
                        {"label": "Marchand connu",   "value": "Marchand connu"},
                        {"label": "Nouveau marchand", "value": "Nouveau marchand"},
                        {"label": "Marchand suspect", "value": "Marchand suspect"},
                    ], value="Marchand connu", clearable=False),
                ], style={"flex": "1"}),
                html.Div([
                    html.Label("PROFIL DE RISQUE", style=label_style()),
                    dcc.Dropdown(id="inp-profil", options=[
                        {"label": "Consommateur",  "value": "Consommateur"},
                        {"label": "E-commerce",    "value": "E-commerce"},
                        {"label": "International", "value": "International"},
                        {"label": "Voyageur",      "value": "Voyageur"},
                    ], value="Consommateur", clearable=False),
                ], style={"flex": "1"}),
            ], style={"display": "flex", "gap": "16px", "marginBottom": "24px"}),

            html.Div([
                html.Div([
                    html.Label("TRANSACTIONS PAR HEURE", style=label_style()),
                    html.Span(id="freq-display", children="2", style={
                        "backgroundColor": COLORS["primary"], "color": "white",
                        "padding": "2px 10px", "borderRadius": "6px",
                        "fontSize": "13px", "fontWeight": "700",
                    }),
                ], style={"display": "flex", "justifyContent": "space-between", "marginBottom": "10px"}),
                dcc.Slider(id="inp-freq", min=1, max=50, step=1, value=2,
                           marks={1: "1 (normal)", 25: "25", 50: "50 (suspect)"}),
            ], style={"marginBottom": "28px"}),

            html.Div(
                html.Button("Analyser la Transaction", id="btn-analyze", style={
                    "backgroundColor": COLORS["primary"], "color": "white",
                    "border": "none", "padding": "14px 48px", "borderRadius": "10px",
                    "fontWeight": "700", "fontSize": "15px", "cursor": "pointer",
                }),
                style={"textAlign": "center"},
            ),
        ], style=CARD_STYLE),

        # Section What If
        whatif_section(),

        dcc.Store(id="analysis-store", data={}),
        html.Div(id="analyze-results"),

    ], style=PAGE_STYLE)


def register_callbacks(app):

    @app.callback(
        Output("freq-display", "children"),
        Input("inp-freq", "value"),
    )
    def update_freq_display(freq):
        return str(freq)

    # ── Callback What If (temps reel) ─────────────────────────────────────────
    @app.callback(
        Output("wi-score-display", "children"),
        Output("wi-shap-chart",    "figure"),
        Output("wi-amount-val",    "children"),
        Output("wi-freq-val",      "children"),
        Input("wi-amount",      "value"),
        Input("wi-freq",        "value"),
        Input("wi-horaire",     "value"),
        Input("wi-localisation","value"),
        Input("wi-marchand",    "value"),
        State("inp-profil",     "value"),
    )
    def update_whatif(amount, freq, horaire, localisation, marchand, profil):
        amount  = amount  or 0
        freq    = freq    or 1
        profil  = profil  or "Consommateur"

        score, niveau, decision, dec_color, shap = calculate_fraud_score(
            amount, horaire, localisation, "Achat en magasin", marchand, profil, freq
        )

        # Couleur de fond selon niveau
        bg_map = {
            "FAIBLE": "#f0fdf4", "MODERE": "#fefce8",
            "ELEVE":  "#fff7ed", "FRAUDE": "#fef2f2",
        }
        bg = bg_map.get(niveau, "#f8fafc")

        score_display = html.Div([
            html.Div([
                html.Span(str(score), style={
                    "fontSize": "52px", "fontWeight": "800",
                    "color": dec_color, "lineHeight": "1",
                }),
                html.Span("/100", style={
                    "fontSize": "16px", "color": COLORS["text_muted"],
                    "marginLeft": "4px", "alignSelf": "flex-end",
                    "marginBottom": "8px",
                }),
            ], style={"display": "flex", "alignItems": "baseline",
                      "justifyContent": "center", "marginBottom": "8px"}),

            html.Div(decision, style={
                "backgroundColor": dec_color, "color": "white",
                "textAlign": "center", "padding": "8px 16px",
                "borderRadius": "8px", "fontWeight": "800",
                "fontSize": "13px", "letterSpacing": "1px",
            }),

            # Barre de progression
            html.Div([
                html.Div(style={
                    "height": "8px", "borderRadius": "4px",
                    "backgroundColor": dec_color,
                    "width": f"{score}%",
                    "transition": "width 0.4s ease",
                }),
            ], style={
                "backgroundColor": "#e2e8f0", "borderRadius": "4px",
                "marginTop": "12px", "overflow": "hidden",
            }),
            html.Div(f"Score: {score} / 100", style={
                "textAlign": "center", "fontSize": "11px",
                "color": COLORS["text_muted"], "marginTop": "4px",
            }),
        ], style={
            "backgroundColor": bg, "padding": "16px",
            "borderRadius": "8px", "textAlign": "center",
        })

        # Graphique SHAP What If
        shap_filtered = {k: v for k, v in shap.items() if v > 0}
        shap_sorted   = dict(sorted(shap_filtered.items(), key=lambda x: x[1]))
        bar_colors    = [
            COLORS["danger"] if v > 15 else
            COLORS["warning"] if v > 8 else
            COLORS["success"]
            for v in shap_sorted.values()
        ]
        fig = go.Figure(go.Bar(
            x=list(shap_sorted.values()),
            y=list(shap_sorted.keys()),
            orientation="h",
            marker_color=bar_colors,
            text=[f"{v:.1f}" for v in shap_sorted.values()],
            textposition="outside",
        ))
        fig.update_layout(
            height=200, margin={"t": 10, "b": 10, "l": 10, "r": 40},
            paper_bgcolor="transparent", plot_bgcolor="transparent",
            xaxis={"range": [0, 65], "showgrid": True,
                   "gridcolor": "#f1f5f9", "showticklabels": False},
            yaxis={"showgrid": False},
            font={"family": "Inter", "size": 11},
        )

        return score_display, fig, f"{amount:.0f} EUR", f"{freq} tx/h"

    # ── Callback analyse principale ───────────────────────────────────────────
    @app.callback(
        Output("analyze-results", "children"),
        Output("analysis-store",  "data"),
        Input("btn-analyze", "n_clicks"),
        State("inp-amount",      "value"),
        State("inp-horaire",     "value"),
        State("inp-localisation","value"),
        State("inp-type",        "value"),
        State("inp-marchand",    "value"),
        State("inp-profil",      "value"),
        State("inp-freq",        "value"),
        State("session-store",   "data"),
        prevent_initial_call=True,
    )
    def run_analysis(n_clicks, amount, horaire, localisation,
                     tx_type, marchand, profil, freq, session):
        if not n_clicks:
            return [], {}

        amount = amount or 0
        freq   = freq   or 1

        score, niveau, decision, dec_color, shap = calculate_fraud_score(
            amount, horaire, localisation, tx_type, marchand, profil, freq
        )
        alerts, reassuring = get_signals(
            amount, horaire, localisation, tx_type, marchand, profil, freq
        )
        recs = get_recommendations(niveau)

        tx_data = {
            "amount": amount, "horaire": horaire, "localisation": localisation,
            "type": tx_type, "marchand": marchand, "profil": profil, "freq": freq,
        }
        store_data = {
            "tx_data": tx_data, "score": score, "niveau": niveau,
            "decision": decision, "shap": shap,
            "alerts": alerts, "reassuring": reassuring, "recs": recs,
            "user": session if session else {},
        }

        gauge = go.Figure(go.Indicator(
            mode="gauge+number", value=score,
            title={"text": "SCORE DE RISQUE", "font": {"size": 12, "color": "#64748b"}},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": dec_color, "thickness": 0.3},
                "bgcolor": "white",
                "steps": [
                    {"range": [0, 35],   "color": "#dcfce7"},
                    {"range": [35, 55],  "color": "#fef9c3"},
                    {"range": [55, 75],  "color": "#ffedd5"},
                    {"range": [75, 100], "color": "#fee2e2"},
                ],
            },
            number={"font": {"size": 42, "color": dec_color}},
        ))
        gauge.update_layout(
            height=220, margin={"t": 40, "b": 0, "l": 20, "r": 20},
            paper_bgcolor="white", font={"family": "Inter"},
        )

        shap_filtered = {k: v for k, v in shap.items() if v > 0}
        shap_sorted   = dict(sorted(shap_filtered.items(), key=lambda x: x[1]))
        shap_fig = go.Figure(go.Bar(
            x=list(shap_sorted.values()), y=list(shap_sorted.keys()),
            orientation="h",
            marker_color=[COLORS["danger"] if v > 10 else "#fca5a5"
                          for v in shap_sorted.values()],
        ))
        shap_fig.update_layout(
            height=220, margin={"t": 20, "b": 20, "l": 20, "r": 20},
            paper_bgcolor="white", plot_bgcolor="white",
            xaxis={"title": "Contribution au score", "range": [0, 65]},
            font={"family": "Inter", "size": 12},
        )

        results = html.Div([
            html.Div([
                html.H2("Resultat de l'Analyse", style={
                    "fontSize": "22px", "fontWeight": "700",
                    "color": COLORS["text"], "margin": "0",
                }),
                html.Div([
                    dcc.Link(html.Button("Nouvelle Analyse", style={
                        "border": f"1px solid {COLORS['border']}",
                        "backgroundColor": "white", "padding": "8px 16px",
                        "borderRadius": "8px", "cursor": "pointer",
                        "fontSize": "13px", "marginRight": "8px",
                    }), href="/analyze"),
                    html.Button("Telecharger le Rapport PDF", id="btn-pdf", style={
                        "backgroundColor": COLORS["danger"], "color": "white",
                        "border": "none", "padding": "8px 18px",
                        "borderRadius": "8px", "cursor": "pointer",
                        "fontSize": "13px", "fontWeight": "700", "marginRight": "8px",
                    }),
                    dcc.Link(html.Button("Voir Surveillance", style={
                        "backgroundColor": COLORS["primary"], "color": "white",
                        "border": "none", "padding": "8px 16px",
                        "borderRadius": "8px", "cursor": "pointer", "fontSize": "13px",
                    }), href="/surveillance"),
                ]),
            ], style={"display": "flex", "justifyContent": "space-between",
                      "alignItems": "center", "marginBottom": "20px"}),

            dcc.Download(id="pdf-download"),

            html.Div([
                html.Div([
                    html.P("SCORE DE RISQUE", style={
                        "fontSize": "11px", "fontWeight": "700",
                        "color": COLORS["primary"], "letterSpacing": "1px", "margin": "0 0 8px",
                    }),
                    dcc.Graph(figure=gauge, config={"displayModeBar": False}),
                    html.Div(decision, style={
                        "backgroundColor": dec_color, "color": "white",
                        "textAlign": "center", "padding": "10px", "borderRadius": "8px",
                        "fontWeight": "800", "fontSize": "13px",
                        "letterSpacing": "1px", "margin": "8px 0",
                    }),
                    html.P(f"Certitude: {100 - int(score)}%", style={
                        "textAlign": "center", "fontSize": "13px",
                        "color": COLORS["text_muted"], "margin": "0",
                    }),
                ], style={**CARD_STYLE, "flex": "1", "marginBottom": "0"}),

                html.Div([
                    html.P("SIGNAUX D'ALERTE", style={
                        "fontSize": "11px", "fontWeight": "700",
                        "color": COLORS["danger"], "letterSpacing": "1px", "margin": "0 0 10px",
                    }),
                    html.Div(
                        [html.Div(a, style={"fontSize": "13px", "marginBottom": "6px",
                                            "color": COLORS["danger"]}) for a in alerts]
                        if alerts else
                        [html.Div("Aucun signal d'alerte detecte",
                                  style={"color": COLORS["success"], "fontSize": "13px"})],
                        style={"marginBottom": "16px"},
                    ),
                    html.P("FACTEURS RASSURANTS", style={
                        "fontSize": "11px", "fontWeight": "700",
                        "color": COLORS["success"], "letterSpacing": "1px", "margin": "0 0 10px",
                    }),
                    html.Div([
                        html.Div(r, style={
                            "backgroundColor": "#f0fdf4",
                            "border": f"1px solid {COLORS['success']}33",
                            "padding": "8px 12px", "borderRadius": "6px",
                            "fontSize": "12px", "marginBottom": "6px", "color": "#166534",
                        }) for r in reassuring
                    ]),
                ], style={**CARD_STYLE, "flex": "1.2", "marginBottom": "0"}),

                html.Div([
                    html.P("RECOMMANDATIONS", style={
                        "fontSize": "11px", "fontWeight": "700",
                        "color": COLORS["primary"], "letterSpacing": "1px", "margin": "0 0 12px",
                    }),
                    html.Div([
                        html.Div([
                            html.Span(str(i + 1), style={
                                "width": "24px", "height": "24px",
                                "backgroundColor": COLORS["success"], "color": "white",
                                "borderRadius": "50%", "display": "inline-flex",
                                "alignItems": "center", "justifyContent": "center",
                                "fontSize": "11px", "fontWeight": "700", "flexShrink": "0",
                            }),
                            html.Span(rec, style={"marginLeft": "10px", "fontSize": "13px",
                                                  "color": COLORS["text"]}),
                        ], style={
                            "display": "flex", "alignItems": "center",
                            "backgroundColor": "#f0fdf4", "padding": "10px 12px",
                            "borderRadius": "6px", "marginBottom": "8px",
                        }) for i, rec in enumerate(recs)
                    ]),
                ], style={**CARD_STYLE, "flex": "1", "marginBottom": "0"}),
            ], style={"display": "flex", "gap": "16px", "marginBottom": "20px"}),

            html.Div([
                html.P("EXPLAINABLE AI - CONTRIBUTION DES FACTEURS (SHAP)", style={
                    "fontSize": "11px", "fontWeight": "700",
                    "color": COLORS["primary"], "letterSpacing": "1px", "margin": "0 0 4px",
                }),
                html.P("Chaque barre montre la contribution de chaque caracteristique au score final.",
                       style={"fontSize": "12px", "color": COLORS["text_muted"], "margin": "0 0 12px"}),
                dcc.Graph(figure=shap_fig, config={"displayModeBar": False}),
            ], style=CARD_STYLE),
        ])

        return results, store_data

    @app.callback(
        Output("pdf-download", "data"),
        Input("btn-pdf", "n_clicks"),
        State("analysis-store", "data"),
        State("session-store",  "data"),
        prevent_initial_call=True,
    )
    def download_pdf(n_clicks, store_data, session):
        if not n_clicks or not store_data:
            return None
        user_info = None
        if session and session.get("nom"):
            user_info = {"nom": session["nom"], "role": session["role"]}
        pdf_b64  = generate_pdf(
            transaction_data = store_data.get("tx_data", {}),
            score            = store_data.get("score", 0),
            niveau           = store_data.get("niveau", "FAIBLE"),
            decision         = store_data.get("decision", ""),
            shap_values      = store_data.get("shap", {}),
            alerts           = store_data.get("alerts", []),
            reassuring       = store_data.get("reassuring", []),
            recommendations  = store_data.get("recs", []),
            user_info        = user_info,
        )
        from datetime import datetime
        filename = f"FraudGuard_Rapport_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        return {"content": pdf_b64, "filename": filename,
                "type": "application/pdf", "base64": True}
