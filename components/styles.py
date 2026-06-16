from dash import html

COLORS = {
    "primary":    "#3b82f6",
    "success":    "#22c55e",
    "warning":    "#f97316",
    "danger":     "#ef4444",
    "purple":     "#a855f7",
    "dark":       "#0f172a",
    "gray":       "#64748b",
    "light_gray": "#f1f5f9",
    "border":     "#e2e8f0",
    "text":       "#1e293b",
    "text_muted": "#64748b",
}

RISK_COLORS = {
    "FAIBLE": ("#dcfce7", "#16a34a"),
    "MODERE": ("#fef9c3", "#ca8a04"),
    "ELEVE":  ("#ffedd5", "#ea580c"),
    "FRAUDE": ("#fee2e2", "#dc2626"),
}

STATUS_COLORS = {
    "En attente": ("#fff7ed", "#ea580c"),
    "Verifiee":   ("#dcfce7", "#16a34a"),
    "Bloquee":    ("#fee2e2", "#dc2626"),
}

PAGE_STYLE = {
    "padding": "32px 40px",
    "minHeight": "100vh",
    "backgroundColor": "#f8fafc",
}

CARD_STYLE = {
    "backgroundColor": "white",
    "borderRadius": "12px",
    "padding": "24px",
    "border": "1px solid #e2e8f0",
    "boxShadow": "0 1px 3px rgba(0,0,0,0.06)",
    "marginBottom": "20px",
}

KPI_CARD_STYLE = {
    "backgroundColor": "white",
    "borderRadius": "12px",
    "padding": "20px",
    "border": "1px solid #e2e8f0",
    "boxShadow": "0 1px 3px rgba(0,0,0,0.06)",
}

SECTION_TITLE_STYLE = {
    "fontSize": "11px",
    "fontWeight": "700",
    "letterSpacing": "1.5px",
    "color": COLORS["primary"],
    "marginBottom": "16px",
    "textTransform": "uppercase",
}


def page_header(title, subtitle):
    return html.Div([
        html.H1(title, style={
            "fontSize": "28px", "fontWeight": "700",
            "color": COLORS["text"], "margin": "0 0 6px",
        }),
        html.P(subtitle, style={
            "color": COLORS["text_muted"], "margin": "0", "fontSize": "14px",
        }),
    ], style={"marginBottom": "28px"})


def kpi_card(value, label, sublabel, color):
    bg_map = {
        COLORS["success"]: "#f0fdf4",
        COLORS["primary"]: "#eff6ff",
        COLORS["purple"]:  "#faf5ff",
        COLORS["danger"]:  "#fef2f2",
        COLORS["warning"]: "#fff7ed",
    }
    bg = bg_map.get(color, "#f8fafc")
    return html.Div([
        html.Div(str(value), style={
            "fontSize": "36px", "fontWeight": "700",
            "color": color, "lineHeight": "1.1",
        }),
        html.Div(label, style={
            "fontSize": "13px", "fontWeight": "600",
            "color": COLORS["text"], "marginTop": "4px",
        }),
        html.Div(sublabel, style={
            "fontSize": "11px", "color": COLORS["text_muted"],
        }),
    ], style={**KPI_CARD_STYLE, "backgroundColor": bg, "border": f"1px solid {color}22"})


def risk_badge(level):
    bg, fg = RISK_COLORS.get(level, ("#f1f5f9", "#475569"))
    return html.Span(level, style={
        "backgroundColor": bg,
        "color": fg,
        "padding": "3px 10px",
        "borderRadius": "20px",
        "fontSize": "11px",
        "fontWeight": "700",
        "letterSpacing": "0.5px",
    })


def status_badge(status):
    bg, fg = STATUS_COLORS.get(status, ("#f1f5f9", "#475569"))
    return html.Span(status, style={
        "backgroundColor": bg,
        "color": fg,
        "padding": "4px 12px",
        "borderRadius": "20px",
        "fontSize": "11px",
        "fontWeight": "700",
    })


def section_title(text):
    return html.Div(text, style=SECTION_TITLE_STYLE)
