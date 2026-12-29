import os

import joblib
import plotly.express as px
import streamlit as st

from core import auth
from core.builder import resume_builder
from core.reader import read_file
from core.scoring import ats_check, rank

TYPES = ["pdf", "docx", "txt"]


def register():
    st.title("Register")
    with st.form("register"):
        name = st.text_input("Full name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        role = st.selectbox("Account type", ["Job seeker", "HR"])
        if st.form_submit_button("Create account"):
            ok, message = auth.register(name, email, password, role)
            (st.success if ok else st.error)(message)


def login():
    st.title("Log in")
    user = st.session_state.get("user")
    if user:
        st.success(f"Logged in as {user['name']} ({user['role']})")
        if st.button("Log out"):
            del st.session_state["user"]
            st.rerun()
        return
    with st.form("login"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Log in"):
            user = auth.login(email, password)
            if user:
                st.session_state["user"] = user
                st.rerun()
            st.error("Wrong email or password.")


def hr_screening():
    st.title("HR resume screening")
    if "user" not in st.session_state:
        st.warning("Please log in first.")
        return

    jd = st.text_area("Paste the job description", height=180)
    jd_file = st.file_uploader("Or upload the job description", type=TYPES)
    files = st.file_uploader("Resumes", type=TYPES, accept_multiple_files=True)
    if not st.button("Score resumes"):
        return

    if jd_file:
        jd += " " + read_file(jd_file)
    resumes = [(f.name, read_file(f)) for f in files]
    resumes = [(name, text) for name, text in resumes if text.strip()]
    if not jd.strip() or not resumes:
        st.error("Add a job description and at least one readable resume.")
        return

    df = rank(jd, resumes)

    best = df.iloc[0]
    col1, col2, col3 = st.columns(3)
    col1.metric("Resumes checked", len(df), border=True)
    col2.metric("Top score", f"{best['Score']}%", border=True)
    col3.metric("Average score", f"{df['Score'].mean():.1f}%", border=True)
    st.success(f"Best match: {best['Resume']}", icon="🏆")

    st.dataframe(df, hide_index=True)
    st.plotly_chart(px.bar(df, x="Resume", y="Score"))
    st.plotly_chart(px.scatter_3d(df, x="Similarity", y="Keyword match",
                                  z="Words", color="Score", hover_name="Resume"))
    st.download_button("Download results", df.to_csv(index=False),
                       "results.csv", on_click="ignore")

def ats():
    st.title("Check your resume for ATS")
    if "user" not in st.session_state:
        st.warning("Please log in first.")
        return
    f = st.file_uploader("Upload your resume", type=TYPES)
    if f and st.button("Check resume"):
        text = read_file(f)
        score, checks = ats_check(text)
        verdict = ("ATS friendly" if score >= 75
                   else "Needs improvement" if score >= 50
                   else "Not ATS friendly")
        st.metric("ATS score", f"{score}/100", verdict,
                  delta_color="off", border=True)
        st.progress(score / 100)
        for label, passed in checks:
            st.write("✅" if passed else "❌", label)
        if text.strip() and os.path.exists("ml/model.joblib"):
            model = joblib.load("ml/model.joblib")
            st.write("Predicted job category:", model.predict([text])[0])

st.set_page_config(page_title="Resume screening and managing system",
                   page_icon="📄", layout="wide")
st.title("📄 Resume screening and managing system")
st.caption("Screen, check and create resumes in one place")
st.divider()

st.navigation(
    [
        st.Page(register, title="Register", icon=":material/person_add:"),
        st.Page(login, title="Log in", icon=":material/login:"),
        st.Page(hr_screening, title="HR Screening", icon=":material/group:"),
        st.Page(ats, title="ATS Check", icon=":material/fact_check:"),
        st.Page(resume_builder, title="Create Resume", icon=":material/edit_document:"),
    ],
    position="top",
).run()