from dash import html, dcc, Input, Output, State
import requests
import json
from components.styles import *

# ── Configuration Groq ────────────────────────────────────────────────────────
GROQ_API_KEY = "YOUR_GROQ_API_KEY_HERE"   # <-- Remplace par ta cle sur console.groq.com
GROQ_MODEL   = "llama-3.3-70b-versatile"  # Modeles dispo: llama-3.3-70b-versatile, mixtral-8x7b-32768, gemma2-9b-it

SYSTEM_PROMPT = """Tu es l'assistant expert FraudGuard, specialise en detection de fraude bancaire et machine learning.
Tu reponds en francais, de facon claire et precise.
Tu peux expliquer:
- Comment fonctionne la detection de fraude par IA
- Les scores de risque et leur interpretation
- La methode SHAP pour l'explainabilite IA
- Les metriques du modele (precision, rappel, F1)
- Comment utiliser FraudGuard efficacement
- Les patterns de fraude bancaire courants
Reste factuel, professionnel et pedagogique."""

SUGGESTIONS = [
    "Comment fonctionne la detection de fraude ?",
    "Expliquer le score de risque",
    "Que signifie SHAP ?",
    "Quelles sont les metriques du modele ?",
    "Comment utiliser FraudGuard ?",
]


def call_groq(question, history):
    """
    Appel a l'API Groq (compatible OpenAI).
    Doc: https://console.groq.com/docs/openai
    """
    try:
        messages = (
            [{"role": "system", "content": SYSTEM_PROMPT}]
            + (history or [])
            + [{"role": "user", "content": question}]
        )
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {GROQ_API_KEY}",
            },
            json={
                "model": GROQ_MODEL,
                "max_tokens": 1024,
                "temperature": 0.7,
                "messages": messages,
            },
            timeout=30,
        )
        data = response.json()

        if response.status_code != 200:
            error_msg = data.get("error", {}).get("message", "Erreur inconnue")
            return f"Erreur API Groq ({response.status_code}): {error_msg}"

        return data["choices"][0]["message"]["content"]

    except requests.exceptions.Timeout:
        return "Erreur: La requete a depasse le delai d'attente (30s). Reessayez."
    except requests.exceptions.ConnectionError:
        return "Erreur: Impossible de se connecter a l'API Groq. Verifiez votre connexion internet."
    except Exception as e:
        return f"Erreur inattendue: {str(e)}"


def bot_bubble(text):
    return html.Div([
        html.Div("IA", style={
            "width": "36px", "height": "36px",
            "backgroundColor": COLORS["primary"],
            "borderRadius": "50%",
            "display": "flex", "alignItems": "center", "justifyContent": "center",
            "color": "white", "fontSize": "11px", "fontWeight": "700",
            "flexShrink": "0",
        }),
        html.Div(text, style={
            "backgroundColor": "#f1f5f9",
            "padding": "12px 16px", "borderRadius": "12px",
            "fontSize": "14px", "lineHeight": "1.7",
            "color": COLORS["text"], "maxWidth": "80%",
            "whiteSpace": "pre-wrap",
        }),
    ], style={"display": "flex", "gap": "12px", "marginBottom": "16px", "alignItems": "flex-start"})


def user_bubble(text):
    return html.Div([
        html.Div(text, style={
            "backgroundColor": COLORS["primary"],
            "color": "white",
            "padding": "12px 16px", "borderRadius": "12px",
            "fontSize": "14px", "lineHeight": "1.7",
            "maxWidth": "80%",
        }),
    ], style={"display": "flex", "justifyContent": "flex-end", "marginBottom": "16px"})


def layout():
    return html.Div([
        html.Div([
            html.Div([
                html.H1("Assistant IA", style={
                    "fontSize": "26px", "fontWeight": "700",
                    "color": COLORS["text"], "margin": "0 0 4px",
                }),
                html.P("Expert en detection de fraude bancaire et machine learning",
                       style={"color": COLORS["text_muted"], "margin": "0", "fontSize": "14px"}),
            ]),
            html.Button("Nouvelle conversation", id="btn-new-conv", style={
                "border": f"1px solid {COLORS['border']}",
                "backgroundColor": "white", "padding": "8px 16px",
                "borderRadius": "8px", "cursor": "pointer", "fontSize": "13px",
            }),
        ], style={"display": "flex", "justifyContent": "space-between",
                  "alignItems": "center", "marginBottom": "20px"}),

        html.Div([
            html.P("CONVERSATION", style={**SECTION_TITLE_STYLE, "marginBottom": "16px"}),

            html.Div(id="chat-messages", children=[
                bot_bubble(
                    "Bonjour ! Je suis l'assistant expert FraudGuard, specialise en "
                    "detection de fraude bancaire et machine learning. "
                    "Comment puis-je vous aider ?"
                ),
            ], style={
                "minHeight": "320px", "maxHeight": "420px",
                "overflowY": "auto", "marginBottom": "20px",
            }),

            html.Div([
                html.P("SUGGESTIONS", style={
                    "fontSize": "11px", "fontWeight": "700",
                    "color": COLORS["text_muted"], "letterSpacing": "1px", "marginBottom": "10px",
                }),
                html.Div([
                    html.Button(s,
                        id={"type": "suggestion", "index": i},
                        style={
                            "border": f"1px solid {COLORS['primary']}44",
                            "backgroundColor": "#eff6ff",
                            "color": COLORS["primary"],
                            "padding": "6px 14px", "borderRadius": "20px",
                            "cursor": "pointer", "fontSize": "12px",
                            "fontWeight": "500", "margin": "4px 4px 4px 0",
                        }
                    ) for i, s in enumerate(SUGGESTIONS)
                ]),
            ], style={"marginBottom": "16px"}),

            html.Div([
                dcc.Textarea(
                    id="chat-input",
                    placeholder="Posez votre question sur la detection de fraude, les metriques ML...",
                    style={
                        "flex": "1",
                        "border": f"1px solid {COLORS['border']}",
                        "borderRadius": "10px", "padding": "12px 16px",
                        "fontSize": "14px", "resize": "none",
                        "outline": "none", "height": "80px",
                        "fontFamily": "Inter, sans-serif",
                    },
                ),
                html.Button("Envoyer", id="btn-send", style={
                    "backgroundColor": COLORS["primary"], "color": "white",
                    "border": "none", "padding": "12px 20px",
                    "borderRadius": "10px", "cursor": "pointer",
                    "fontSize": "13px", "fontWeight": "700",
                    "alignSelf": "flex-end", "marginLeft": "12px",
                }),
            ], style={"display": "flex", "alignItems": "flex-start"}),

            html.P("Appuyez sur Envoyer pour envoyer votre message",
                   style={"fontSize": "11px", "color": COLORS["text_muted"], "marginTop": "8px"}),

        ], style=CARD_STYLE),

        dcc.Store(id="chat-history", data=[]),

    ], style=PAGE_STYLE)


def register_callbacks(app):

    @app.callback(
        Output("chat-messages", "children"),
        Output("chat-history",  "data"),
        Output("chat-input",    "value"),
        Input("btn-send",    "n_clicks"),
        Input("btn-new-conv","n_clicks"),
        *[Input({"type": "suggestion", "index": i}, "n_clicks") for i in range(len(SUGGESTIONS))],
        State("chat-input",   "value"),
        State("chat-history", "data"),
        State("chat-messages","children"),
        prevent_initial_call=True,
    )
    def handle_chat(send_clicks, new_conv_clicks, *args):
        from dash import callback_context
        ctx = callback_context
        if not ctx.triggered:
            return [], [], ""

        triggered_id = ctx.triggered[0]["prop_id"]
        user_text, history, current_messages = args[len(SUGGESTIONS):]

        # Nouvelle conversation
        if "btn-new-conv" in triggered_id:
            return [bot_bubble("Bonjour ! Je suis l'assistant expert FraudGuard. Comment puis-je vous aider ?")], [], ""

        # Suggestion cliquee
        if "suggestion" in triggered_id:
            idx       = json.loads(triggered_id.split(".")[0])["index"]
            user_text = SUGGESTIONS[idx]

        if not user_text or not user_text.strip():
            return current_messages or [], history or [], ""

        question = user_text.strip()
        answer   = call_groq(question, history or [])

        new_history = (history or []) + [
            {"role": "user",      "content": question},
            {"role": "assistant", "content": answer},
        ]
        new_messages = (current_messages or []) + [
            user_bubble(question),
            bot_bubble(answer),
        ]

        return new_messages, new_history, ""
