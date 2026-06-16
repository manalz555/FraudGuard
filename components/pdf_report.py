import io
import base64
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

# ── Palette de couleurs ────────────────────────────────────────────────────────
C_PRIMARY  = colors.HexColor("#3b82f6")
C_SUCCESS  = colors.HexColor("#22c55e")
C_WARNING  = colors.HexColor("#f97316")
C_DANGER   = colors.HexColor("#ef4444")
C_DARK     = colors.HexColor("#0f172a")
C_GRAY     = colors.HexColor("#64748b")
C_LIGHT    = colors.HexColor("#f8fafc")
C_BORDER   = colors.HexColor("#e2e8f0")
C_TEXT     = colors.HexColor("#1e293b")

NIVEAU_COLORS = {
    "FAIBLE":  (colors.HexColor("#dcfce7"), C_SUCCESS),
    "MODERE":  (colors.HexColor("#fef9c3"), colors.HexColor("#ca8a04")),
    "ELEVE":   (colors.HexColor("#ffedd5"), C_WARNING),
    "FRAUDE":  (colors.HexColor("#fee2e2"), C_DANGER),
}


def get_styles():
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        "FGTitle",
        fontName="Helvetica-Bold",
        fontSize=22,
        textColor=C_DARK,
        spaceAfter=4,
        alignment=TA_LEFT,
    ))
    styles.add(ParagraphStyle(
        "FGSubtitle",
        fontName="Helvetica",
        fontSize=11,
        textColor=C_GRAY,
        spaceAfter=0,
        alignment=TA_LEFT,
    ))
    styles.add(ParagraphStyle(
        "FGSectionTitle",
        fontName="Helvetica-Bold",
        fontSize=9,
        textColor=C_PRIMARY,
        spaceBefore=16,
        spaceAfter=8,
        letterSpacing=1.5,
    ))
    styles.add(ParagraphStyle(
        "FGBody",
        fontName="Helvetica",
        fontSize=10,
        textColor=C_TEXT,
        leading=15,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        "FGSmall",
        fontName="Helvetica",
        fontSize=8,
        textColor=C_GRAY,
        spaceAfter=2,
    ))
    styles.add(ParagraphStyle(
        "FGCenter",
        fontName="Helvetica",
        fontSize=10,
        textColor=C_TEXT,
        alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        "FGRight",
        fontName="Helvetica",
        fontSize=9,
        textColor=C_GRAY,
        alignment=TA_RIGHT,
    ))
    return styles


def generate_pdf(
    transaction_data,
    score,
    niveau,
    decision,
    shap_values,
    alerts,
    reassuring,
    recommendations,
    user_info=None,
):
    """
    Genere un rapport PDF complet et retourne le base64.

    transaction_data : dict avec les parametres de la transaction
    score            : float score de risque
    niveau           : str FAIBLE/MODERE/ELEVE/FRAUDE
    decision         : str label de la decision
    shap_values      : dict {facteur: valeur}
    alerts           : list de str signaux d'alerte
    reassuring       : list de str facteurs rassurants
    recommendations  : list de str recommandations
    user_info        : dict optionnel {nom, role}
    """
    buffer  = io.BytesIO()
    styles  = get_styles()
    bg_col, fg_col = NIVEAU_COLORS.get(niveau, (C_LIGHT, C_GRAY))
    now     = datetime.now()
    ref_id  = f"FG-{now.strftime('%Y%m%d%H%M%S')}"

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2*cm,  bottomMargin=2*cm,
    )

    story = []

    # ── EN-TETE ───────────────────────────────────────────────────────────────
    header_data = [[
        Paragraph("<b>FraudGuard</b>", ParagraphStyle(
            "Logo", fontName="Helvetica-Bold", fontSize=18,
            textColor=C_PRIMARY,
        )),
        Paragraph(
            f"Rapport d'Analyse de Transaction<br/>"
            f"<font size=9 color='#64748b'>Reference: {ref_id}</font>",
            ParagraphStyle("HeaderRight", fontName="Helvetica-Bold",
                           fontSize=12, textColor=C_DARK, alignment=TA_RIGHT),
        ),
    ]]
    header_table = Table(header_data, colWidths=[8*cm, 9*cm])
    header_table.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("BOTTOMPADDING", (0,0), (-1,-1), 12),
    ]))
    story.append(header_table)
    story.append(HRFlowable(width="100%", thickness=2, color=C_PRIMARY, spaceAfter=8))

    # Infos doc
    info_left  = f"Date: {now.strftime('%d/%m/%Y a %H:%M:%S')}"
    info_right = f"Analyste: {user_info['nom']} ({user_info['role']})" if user_info else "Analyste: Systeme automatique"
    story.append(Table(
        [[Paragraph(info_left, styles["FGSmall"]),
          Paragraph(info_right, styles["FGRight"])]],
        colWidths=[9*cm, 8*cm],
    ))
    story.append(Spacer(1, 16))

    # ── SCORE PRINCIPAL ───────────────────────────────────────────────────────
    story.append(Paragraph("RESULTAT DE L'ANALYSE", styles["FGSectionTitle"]))

    score_data = [[
        # Score
        Table([[
            Paragraph(f"<b>{score}</b>", ParagraphStyle(
                "Score", fontName="Helvetica-Bold", fontSize=42,
                textColor=fg_col, alignment=TA_CENTER,
            )),
            Paragraph("/100", ParagraphStyle(
                "ScoreSub", fontName="Helvetica", fontSize=14,
                textColor=C_GRAY, alignment=TA_CENTER,
            )),
            Paragraph("SCORE DE RISQUE", ParagraphStyle(
                "ScoreLabel", fontName="Helvetica-Bold", fontSize=8,
                textColor=C_GRAY, alignment=TA_CENTER, letterSpacing=1,
            )),
        ]], colWidths=[5*cm]),

        # Decision
        Table([[
            Paragraph(f"<b>{decision}</b>", ParagraphStyle(
                "Decision", fontName="Helvetica-Bold", fontSize=16,
                textColor=fg_col, alignment=TA_CENTER,
            )),
            Paragraph(f"Niveau de risque: <b>{niveau}</b>", ParagraphStyle(
                "NiveauLabel", fontName="Helvetica", fontSize=11,
                textColor=C_TEXT, alignment=TA_CENTER,
            )),
            Paragraph(f"Certitude: {100 - int(score)}%", ParagraphStyle(
                "Certitude", fontName="Helvetica", fontSize=10,
                textColor=C_GRAY, alignment=TA_CENTER,
            )),
        ]], colWidths=[10*cm]),
    ]]

    score_table = Table(score_data, colWidths=[5.5*cm, 11*cm])
    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (0,0), bg_col),
        ("BACKGROUND", (1,0), (1,0), bg_col),
        ("ROUNDEDCORNERS", [8]),
        ("BOX", (0,0), (-1,-1), 1, fg_col),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING", (0,0), (-1,-1), 14),
        ("BOTTOMPADDING", (0,0), (-1,-1), 14),
        ("LEFTPADDING", (0,0), (-1,-1), 12),
        ("RIGHTPADDING", (0,0), (-1,-1), 12),
    ]))
    story.append(score_table)
    story.append(Spacer(1, 16))

    # ── PARAMETRES DE LA TRANSACTION ─────────────────────────────────────────
    story.append(Paragraph("PARAMETRES DE LA TRANSACTION", styles["FGSectionTitle"]))

    tx = transaction_data
    params = [
        ["Montant",            f"{tx.get('amount', 0):.2f} EUR",
         "Horaire",            tx.get('horaire', '-')],
        ["Localisation",       tx.get('localisation', '-'),
         "Type",               tx.get('type', '-')],
        ["Marchand",           tx.get('marchand', '-'),
         "Profil de risque",   tx.get('profil', '-')],
        ["Freq. transactions", f"{tx.get('freq', 1)} tx/heure",
         "Reference",         ref_id],
    ]

    param_table_data = []
    for row in params:
        param_table_data.append([
            Paragraph(f"<b>{row[0]}</b>", styles["FGSmall"]),
            Paragraph(row[1], styles["FGBody"]),
            Paragraph(f"<b>{row[2]}</b>", styles["FGSmall"]),
            Paragraph(row[3], styles["FGBody"]),
        ])

    param_table = Table(param_table_data, colWidths=[4*cm, 5.5*cm, 4*cm, 4*cm])
    param_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), C_LIGHT),
        ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#f1f5f9")),
        ("BACKGROUND", (2,0), (2,-1), colors.HexColor("#f1f5f9")),
        ("BOX", (0,0), (-1,-1), 0.5, C_BORDER),
        ("INNERGRID", (0,0), (-1,-1), 0.5, C_BORDER),
        ("TOPPADDING", (0,0), (-1,-1), 8),
        ("BOTTOMPADDING", (0,0), (-1,-1), 8),
        ("LEFTPADDING", (0,0), (-1,-1), 10),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(param_table)
    story.append(Spacer(1, 16))

    # ── SIGNAUX D'ALERTE ET FACTEURS RASSURANTS ───────────────────────────────
    story.append(Paragraph("ANALYSE DES SIGNAUX", styles["FGSectionTitle"]))

    signals_data = [[
        # Alertes
        [Paragraph("<b>SIGNAUX D'ALERTE</b>", ParagraphStyle(
            "AlertTitle", fontName="Helvetica-Bold", fontSize=9,
            textColor=C_DANGER, letterSpacing=1,
        ))] + ([
            Paragraph(f"• {a}", ParagraphStyle(
                "Alert", fontName="Helvetica", fontSize=9,
                textColor=C_DANGER, leftIndent=4, spaceAfter=3,
            )) for a in alerts
        ] if alerts else [
            Paragraph("Aucun signal d'alerte detecte.", ParagraphStyle(
                "NoAlert", fontName="Helvetica", fontSize=9, textColor=C_SUCCESS,
            ))
        ]),

        # Rassurants
        [Paragraph("<b>FACTEURS RASSURANTS</b>", ParagraphStyle(
            "ReassTitle", fontName="Helvetica-Bold", fontSize=9,
            textColor=C_SUCCESS, letterSpacing=1,
        ))] + [
            Paragraph(f"• {r}", ParagraphStyle(
                "Reass", fontName="Helvetica", fontSize=9,
                textColor=colors.HexColor("#166534"), leftIndent=4, spaceAfter=3,
            )) for r in reassuring[:6]
        ],
    ]]

    sig_left  = [[item] for item in signals_data[0][0]]
    sig_right = [[item] for item in signals_data[0][1]]

    sig_left_table  = Table(sig_left,  colWidths=[8*cm])
    sig_right_table = Table(sig_right, colWidths=[8*cm])

    sig_left_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#fef2f2")),
        ("BOX", (0,0), (-1,-1), 0.5, C_DANGER),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
        ("LEFTPADDING", (0,0), (-1,-1), 10),
    ]))
    sig_right_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#f0fdf4")),
        ("BOX", (0,0), (-1,-1), 0.5, C_SUCCESS),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
        ("LEFTPADDING", (0,0), (-1,-1), 10),
    ]))

    combined = Table([[sig_left_table, sig_right_table]], colWidths=[8.5*cm, 8.5*cm])
    combined.setStyle(TableStyle([("VALIGN", (0,0), (-1,-1), "TOP")]))
    story.append(combined)
    story.append(Spacer(1, 16))

    # ── ANALYSE SHAP ─────────────────────────────────────────────────────────
    story.append(Paragraph("EXPLAINABLE AI — CONTRIBUTION DES FACTEURS (SHAP)", styles["FGSectionTitle"]))
    story.append(Paragraph(
        "Chaque facteur ci-dessous indique sa contribution au score de risque final. "
        "Plus la valeur est elevee, plus ce facteur a influence la decision.",
        styles["FGSmall"],
    ))
    story.append(Spacer(1, 8))

    shap_sorted = sorted(shap_values.items(), key=lambda x: x[1], reverse=True)
    shap_data   = [[
        Paragraph("<b>Facteur</b>", styles["FGSmall"]),
        Paragraph("<b>Contribution</b>", styles["FGSmall"]),
        Paragraph("<b>Visualisation</b>", styles["FGSmall"]),
    ]]
    max_val = max(shap_values.values()) if shap_values else 1

    for facteur, valeur in shap_sorted:
        if valeur <= 0:
            continue
        pct    = valeur / max_val
        bar_w  = max(0.3, pct * 6)
        bar_color = C_DANGER if valeur > 15 else colors.HexColor("#fca5a5")

        bar_table = Table(
            [[""]], colWidths=[bar_w * cm],
        )
        bar_table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,-1), bar_color),
            ("TOPPADDING", (0,0), (-1,-1), 4),
            ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ]))

        shap_data.append([
            Paragraph(facteur, styles["FGBody"]),
            Paragraph(f"{valeur:.1f} pts", styles["FGBody"]),
            bar_table,
        ])

    shap_table = Table(shap_data, colWidths=[6*cm, 3*cm, 8*cm])
    shap_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#f1f5f9")),
        ("BOX", (0,0), (-1,-1), 0.5, C_BORDER),
        ("INNERGRID", (0,0), (-1,-1), 0.5, C_BORDER),
        ("TOPPADDING", (0,0), (-1,-1), 7),
        ("BOTTOMPADDING", (0,0), (-1,-1), 7),
        ("LEFTPADDING", (0,0), (-1,-1), 10),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, C_LIGHT]),
    ]))
    story.append(shap_table)
    story.append(Spacer(1, 16))

    # ── RECOMMANDATIONS ───────────────────────────────────────────────────────
    story.append(Paragraph("RECOMMANDATIONS", styles["FGSectionTitle"]))

    rec_data = []
    for i, rec in enumerate(recommendations, 1):
        rec_data.append([
            Paragraph(f"<b>{i}</b>", ParagraphStyle(
                "RecNum", fontName="Helvetica-Bold", fontSize=11,
                textColor=C_SUCCESS, alignment=TA_CENTER,
            )),
            Paragraph(rec, styles["FGBody"]),
        ])

    rec_table = Table(rec_data, colWidths=[1.2*cm, 15.8*cm])
    rec_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#f0fdf4")),
        ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#dcfce7")),
        ("BOX", (0,0), (-1,-1), 0.5, C_SUCCESS),
        ("INNERGRID", (0,0), (-1,-1), 0.5, colors.HexColor("#bbf7d0")),
        ("TOPPADDING", (0,0), (-1,-1), 8),
        ("BOTTOMPADDING", (0,0), (-1,-1), 8),
        ("LEFTPADDING", (0,0), (-1,-1), 10),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(rec_table)
    story.append(Spacer(1, 20))

    # ── PIED DE PAGE ─────────────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=1, color=C_BORDER, spaceAfter=8))
    footer_data = [[
        Paragraph(
            "FraudGuard — Plateforme de detection de fraude bancaire par IA<br/>"
            "<font size=7>Ce rapport est genere automatiquement. "
            "Les decisions finales restent sous la responsabilite de l'analyste humain.</font>",
            ParagraphStyle("Footer", fontName="Helvetica", fontSize=8, textColor=C_GRAY),
        ),
        Paragraph(
            f"Confidentiel — Usage interne<br/>"
            f"<font size=7>Ref: {ref_id} | {now.strftime('%d/%m/%Y')}</font>",
            ParagraphStyle("FooterRight", fontName="Helvetica", fontSize=8,
                           textColor=C_GRAY, alignment=TA_RIGHT),
        ),
    ]]
    story.append(Table(footer_data, colWidths=[10*cm, 7*cm]))

    # ── GENERATION ───────────────────────────────────────────────────────────
    doc.build(story)
    buffer.seek(0)
    pdf_bytes  = buffer.read()
    pdf_base64 = base64.b64encode(pdf_bytes).decode("utf-8")
    return pdf_base64
