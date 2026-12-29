from io import BytesIO

import streamlit as st
from docx import Document
from fpdf import FPDF

from core.scoring import ats_check


def make_docx(name, contact, sections):
    doc = Document()
    doc.add_heading(name, 0)
    doc.add_paragraph(contact)
    for title, body in sections:
        doc.add_heading(title, 1)
        for line in body.splitlines():
            if line.strip():
                doc.add_paragraph(line.strip())
    buffer = BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


def make_pdf(name, contact, sections):
    def clean(text):
        text = text.replace("₹", "Rs ").replace("•", "-").replace("’", "'")
        return text.encode("latin-1", "replace").decode("latin-1")

    pdf = FPDF()
    pdf.add_page()

    def write(text, size, style="", height=6):
        pdf.set_font("Helvetica", style, size)
        pdf.multi_cell(0, height, clean(text), new_x="LMARGIN", new_y="NEXT")

    write(name, 18, "B", 10)
    write(contact, 10)
    for title, body in sections:
        pdf.ln(3)
        write(title.upper(), 12, "B", 8)
        for line in body.splitlines():
            if line.strip():
                write(line.strip(), 11)
    return bytes(pdf.output())


def resume_builder():
    st.title("Create an ATS-friendly resume")
    if "user" not in st.session_state:
        st.warning("Please log in first.")
        return

    name = st.text_input("Full name")
    email = st.text_input("Email")
    phone = st.text_input("Phone")
    city = st.text_input("City")
    titles = ["Summary", "Skills", "Experience", "Projects", "Education"]
    sections = [(t, st.text_area(t)) for t in titles]
    sections = [(t, body) for t, body in sections if body.strip()]

    if not name or not email or not sections:
        st.info("Enter your name, email and at least one section.")
        return

    contact = " | ".join(x for x in [email, phone, city] if x)
    text = "\n".join([name, contact] + [f"{t}\n{b}" for t, b in sections])
    score, checks = ats_check(text)
    st.subheader(f"ATS score: {score}/100")
    for label, passed in checks:
        if not passed:
            st.write("To improve:", label)

    st.download_button("Download PDF", make_pdf(name, contact, sections),
                       "resume.pdf", "application/pdf", on_click="ignore")
    st.download_button(
        "Download DOCX", make_docx(name, contact, sections), "resume.docx",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        on_click="ignore")