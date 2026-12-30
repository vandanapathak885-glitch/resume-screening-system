import os

import streamlit as st

from core.scoring import ats_check
from core.templates import TEMPLATES, make_docx, make_pdf


def resume_builder():
    st.title("Create an ATS-friendly resume")
    if "user" not in st.session_state:
        st.warning("Please log in first.")
        return

    st.subheader("Our templates")
    columns = st.columns(len(TEMPLATES))
    for column, template in zip(columns, TEMPLATES):
        picture = f"previews/{template}.png"
        if os.path.exists(picture):
            column.image(picture, caption=template)
        else:
            column.warning(f"{template}.png is missing")

    choice = st.radio("Choose a template", list(TEMPLATES), horizontal=True)
    style = TEMPLATES[choice]
    name = st.text_input("Full name")
    email = st.text_input("Email")
    phone = st.text_input("Phone")
    city = st.text_input("City")
    values = {t: st.text_area(t) for t in style["order"]}
    sections = [(t, values[t]) for t in style["order"] if values[t].strip()]

    if not name or not email or not sections:
        st.info("Enter your name, email and at least one section.")
        return

    contact = " | ".join(x for x in [email, phone, city] if x)
    text = "\n".join([name, contact] + [f"{t}\n{b}" for t, b in sections])
    score, checks = ats_check(text)
    st.metric("ATS score", f"{score}/100", border=True)
    for label, passed in checks:
        if not passed:
            st.write("To improve:", label)

    st.download_button("Download PDF", make_pdf(name, contact, sections, style),
                       f"resume_{choice}.pdf", "application/pdf", on_click="ignore")
    st.download_button(
        "Download DOCX", make_docx(name, contact, sections, style),
        f"resume_{choice}.docx",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        on_click="ignore")