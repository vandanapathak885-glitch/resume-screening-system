from io import BytesIO

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import RGBColor
from fpdf import FPDF

ORDER = ["Summary", "Skills", "Experience", "Projects", "Education"]
FRESHER = ["Summary", "Education", "Skills", "Projects", "Experience"]

TEMPLATES = {
    "Classic": {"layout": "classic", "font": "Times", "docx_font": "Times New Roman",
                "color": (0, 0, 0), "order": ORDER},
    "Banner": {"layout": "banner", "font": "Helvetica", "docx_font": "Calibri",
               "color": (20, 70, 140), "order": ORDER},
    "Stripe": {"layout": "stripe", "font": "Helvetica", "docx_font": "Arial",
               "color": (0, 120, 95), "order": FRESHER},
    "Boxed": {"layout": "boxed", "font": "Helvetica", "docx_font": "Verdana",
              "color": (125, 40, 80), "order": ORDER},
    "Side Headings": {"layout": "side", "font": "Times", "docx_font": "Georgia",
                      "color": (170, 85, 0), "order": FRESHER},
}


def clean(text):  # built-in PDF fonts support Latin-1 only
    for old, new in [("₹", "Rs "), ("•", "-"), ("’", "'"), ("–", "-")]:
        text = text.replace(old, new)
    return text.encode("latin-1", "replace").decode("latin-1")


def make_pdf(name, contact, sections, style):
    layout, color, font = style["layout"], style["color"], style["font"]
    pdf = FPDF()
    pdf.set_margins(18, 15, 18)
    pdf.add_page()

    def write(text, size, bold="", align="L", ink=(30, 30, 30), height=6, x=None):
        pdf.set_font(font, bold, size)
        pdf.set_text_color(*ink)
        pdf.set_x(x or pdf.l_margin)
        pdf.multi_cell(0, height, clean(text), align=align,
                       new_x="LMARGIN", new_y="NEXT")

    def rule(width=0.3):
        pdf.set_draw_color(*color)
        pdf.set_line_width(width)
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
        pdf.ln(2)

    if layout == "banner":
        pdf.set_fill_color(*color)
        pdf.rect(0, 0, pdf.w, 40, "F")
        pdf.set_y(11)
        write(name, 24, "B", ink=(255, 255, 255), height=11)
        write(contact, 10, ink=(255, 255, 255))
        pdf.set_y(44)
    elif layout == "classic":
        write(name.upper(), 22, "B", "C", height=11)
        write(contact, 10, align="C")
        pdf.ln(2)
        rule(0.8)
    else:
        if layout == "stripe":
            pdf.set_fill_color(*color)
            pdf.rect(0, 0, 9, pdf.h, "F")
        write(name, 24, "B", ink=color, height=11)
        write(contact, 10)
        if layout == "side":
            pdf.ln(2)
            rule(1.2)

    for title, body in sections:
        pdf.ln(4)
        x = None
        if layout == "side":  # heading on the left, text on the right
            if pdf.get_y() > 260:  # keep heading and text on one page
                pdf.add_page()
            y = pdf.get_y()
            pdf.set_font(font, "B", 11)
            pdf.set_text_color(*color)
            pdf.cell(38, 6, title.upper())
            pdf.set_y(y)
            x = pdf.l_margin + 42
        elif layout == "boxed":
            pdf.set_fill_color(*color)
            pdf.set_text_color(255, 255, 255)
            pdf.set_font(font, "B", 11)
            pdf.cell(0, 8, "  " + title.upper(), fill=True,
                     new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)
        else:
            write(title.upper(), 12, "B", ink=color, height=7)
            if layout == "classic":
                rule()
        for line in body.splitlines():
            if line.strip():
                write(line.strip(), 11, x=x)

    return bytes(pdf.output())


def make_docx(name, contact, sections, style):
    doc = Document()
    doc.styles["Normal"].font.name = style["docx_font"]

    def heading(text, level):
        p = doc.add_heading(text, level)
        for run in p.runs:
            run.font.name = style["docx_font"]
            run.font.color.rgb = RGBColor(*style["color"])
        return p

    top = [heading(name, 0), doc.add_paragraph(contact)]
    if style["layout"] == "classic":
        for p in top:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    for title, body in sections:
        heading(title, 1)
        for line in body.splitlines():
            if line.strip():
                doc.add_paragraph(line.strip())

    buffer = BytesIO()
    doc.save(buffer)
    return buffer.getvalue()