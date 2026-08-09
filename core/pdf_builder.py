import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from .schema import DocumentRequest

BRAND_COLOR = colors.HexColor("#1B4F72")
LIGHT_GREY = colors.HexColor("#F2F3F4")

def build_pdf(req: DocumentRequest, totals: dict, cover_paragraph: str, output_path: str) -> str:
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    doc = SimpleDocTemplate(output_path, pagesize=letter, topMargin=0.6*inch, bottomMargin=0.6*inch,
                             leftMargin=0.6*inch, rightMargin=0.6*inch)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="BrandTitle", fontSize=22, textColor=BRAND_COLOR, fontName="Helvetica-Bold"))
    styles.add(ParagraphStyle(name="DocLabel", fontSize=13, textColor=colors.grey, alignment=2))
    styles.add(ParagraphStyle(name="SectionHead", fontSize=11, textColor=BRAND_COLOR, fontName="Helvetica-Bold", spaceBefore=14, spaceAfter=6))
    styles.add(ParagraphStyle(name="Body", fontSize=10, leading=14, spaceAfter=6))
    styles.add(ParagraphStyle(name="Small", fontSize=8.5, textColor=colors.grey))

    story = [
        Table([[Paragraph(req.our_company, styles["BrandTitle"]),
                Paragraph(f"{req.doc_type.upper()}<br/>#{req.doc_id}", styles["DocLabel"])]], colWidths=[3.8*inch, 3.0*inch]),
        HRFlowable(width="100%", thickness=1.2, color=BRAND_COLOR, spaceBefore=6, spaceAfter=10),
        Table([[Paragraph(f"<b>Bill To:</b><br/>{req.client_name}", styles["Body"]),
                Paragraph(f"<b>Date:</b> {req.date}", styles["Body"])]], colWidths=[3.8*inch, 3.0*inch]),
        Paragraph("Summary", styles["SectionHead"]),
        Paragraph(cover_paragraph, styles["Body"]),
        Paragraph("Details", styles["SectionHead"]),
    ]
    table_data = [["Service / Item", "Qty", "Rate", "Amount"]]
    for item in totals["line_items"]:
        table_data.append([item["name"], f'{item["quantity"]:g}', f'{req.currency}{item["rate"]:,.2f}', f'{req.currency}{item["line_total"]:,.2f}'])
    items_table = Table(table_data, colWidths=[3.3*inch, 0.8*inch, 1.2*inch, 1.4*inch])
    items_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), BRAND_COLOR), ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, LIGHT_GREY]),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#D5D8DC")),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 10))
    totals_rows = [["Subtotal", f'{req.currency}{totals["subtotal"]:,.2f}'], ["TOTAL", f'{req.currency}{totals["grand_total"]:,.2f}']]
    story.append(Table(totals_rows, colWidths=[5.7*inch, 1.0*inch]))
    if req.notes:
        story.append(Paragraph("Notes & Terms", styles["SectionHead"]))
        story.append(Paragraph(req.notes, styles["Body"]))
    doc.build(story)
    return output_path
