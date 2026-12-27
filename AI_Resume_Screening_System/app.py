import streamlit as st
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re
import pandas as pd
import sqlite3
from datetime import datetime
def display_chart(matching, missing):

    st.subheader("📊 Skills Analysis Chart")

    chart_data = pd.DataFrame({
        "Skill Status": ["Matching", "Missing"],
        "Count": [len(matching), len(missing)]
    })

    st.bar_chart(
        chart_data,
        x="Skill Status",
        y="Count"
    )
def display_skill_suggestions(missing_skills):
    st.subheader("💡 Skill Suggestions")

    if missing_skills:
        st.write("Learn these skills to improve your resume:")

        for skill in missing_skills:
            st.write(f"📌 Learn {skill}")

    else:
        st.success("All required skills are present!")
def display_improvement_tips(score, missing_skills):

    st.subheader("💡 Resume Improvement Tips")

    if score >= 80:
        st.success("Your resume is a strong match!")
    elif score >= 50:
        st.info("Your resume needs some improvements.")
    else:
        st.warning("Your resume needs significant improvements.")

    if missing_skills:
        st.write("### Skills to Improve")
        for skill in missing_skills:
            st.write("• Learn or improve " + skill)

    st.write("### General Suggestions")
    st.write("• Add relevant projects.")
    st.write("• Include certifications.")
    st.write("• Highlight your technical skills.")
    st.write("• Use relevant job description keywords.")
def display_dashboard(score, matching_skills, missing_skills):

    st.markdown("## 📊 Resume Analysis Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric("Matching Score", f"{score:.2f}%")

    col2.metric("Matching Skills", len(matching_skills))

    col3.metric("Missing Skills", len(missing_skills))

    st.markdown("### Resume Matching Progress")

    st.progress(min(max(score / 100, 0.0), 1.0))

    st.markdown("---")

    if score >= 80:
        st.success("Excellent Match!")
    elif score >= 60:
        st.info("Good Match!")
    else:
        st.warning("Needs Improvement")

    st.markdown("### 🟢 Matching Skills")

    for skill in matching_skills:
        st.success(skill)

    st.markdown("### 🔴 Missing Skills")

    for skill in missing_skills:
        st.error(skill)

st.set_page_config(
    page_title="AI Resume Screening System",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.sidebar.title("🤖 AI Resume Screener")

st.sidebar.markdown("---")

st.sidebar.subheader("📌 Project Information")

st.sidebar.info(
    "AI-powered resume screening using NLP "
    "and machine learning techniques."
)

st.sidebar.markdown("---")

st.sidebar.write("### 🛠️ Technology Stack")

st.sidebar.write("""
- Python
- Streamlit
- NLP
- Scikit-learn
- SQLite
""")

st.sidebar.markdown("---")

st.sidebar.success("Project Status: Active")

# Database connection
conn = sqlite3.connect("resume_history.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT,
    match_score REAL,
    similarity REAL,
    matching_skills TEXT,
    missing_skills TEXT,
    analysis_date TEXT
)
""")

conn.commit()

skills_list = [
    "Python", "Java", "SQL", "HTML",
    "CSS", "JavaScript", "C++", "C",
    "React", "MongoDB", "Django",
    "Flask", "Machine Learning"
]

def extract_skills(text):
    detected = []

    for skill in skills_list:
        pattern = r"(?<![\w+])" + re.escape(skill) + r"(?![\w+])"

        if re.search(pattern, text, re.IGNORECASE):
            detected.append(skill)

    return detected


def calculate_similarity(resume_text, job_description):
    try:
        vectorizer = TfidfVectorizer()

        vectors = vectorizer.fit_transform(
            [resume_text, job_description]
        )

        return float(cosine_similarity(
            vectors[0:1], vectors[1:2]
        )[0][0]) * 100

    except ValueError:
        return 0.0


st.title("📄 AI Resume Screening System")
st.markdown("### Smart Resume Analysis & Job Matching")
st.divider()

tab1, tab2, tab3 = st.tabs([
    "🔍 Resume Analysis",
    "📚 Analysis History",
    "🏆 Resume Ranking"
])

with tab1:

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📤 Upload Resume")
        resume = st.file_uploader(
            "Choose a PDF resume",
            type=["pdf"]
        )

    with col2:
        st.subheader("💼 Job Description")
        job_description = st.text_area(
            "Enter job requirements",
            height=200
        )

    if st.button("Analyze Resume", type="primary"):

        if resume is None or not job_description.strip():
            st.warning("Upload resume and enter job description.")

        else:
            try:
                reader = PdfReader(resume)
                resume_text = ""

                for page in reader.pages:
                    resume_text += (page.extract_text() or "") + "\n"

                if not resume_text.strip():
                    st.warning("No readable text found.")
                    st.stop()

            except Exception:
                st.error("Unable to read this PDF.")
                st.stop()

            resume_skills = extract_skills(resume_text)
            required_skills = extract_skills(job_description)

            matching = [
                s for s in required_skills
                if s in resume_skills
            ]

            missing = [
                s for s in required_skills
                if s not in resume_skills
            ]

            if not required_skills:
                st.warning("No supported skills found.")
                st.stop()

            score = len(matching) / len(required_skills) * 100

            similarity = calculate_similarity(
                resume_text, job_description
            )

            display_dashboard(score, matching, missing)
            display_skill_suggestions(missing)
            display_improvement_tips(score, missing)
            display_chart(matching, missing)

            st.metric("Text Similarity", f"{similarity:.1f}%")

            st.subheader("Improvement Suggestions")

            for skill in missing:
                st.write("Consider learning:", skill)

            # Save analysis in database
            cursor.execute("""
                INSERT INTO history (
                    filename, match_score, similarity,
                    matching_skills, missing_skills,
                    analysis_date
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                resume.name,
                score,
                similarity,
                ", ".join(matching),
                ", ".join(missing),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

            conn.commit()

            st.success("Analysis saved successfully!")


with tab2:

    st.subheader("📚 Previous Analysis History")

    cursor.execute("""
        SELECT filename, match_score, similarity,
               matching_skills, missing_skills, analysis_date
        FROM history
        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    if records:

        for record in records:

            with st.expander(record[0]):

                st.write("Match Score:", round(record[1], 2), "%")
                st.write("Text Similarity:", round(record[2], 2), "%")
                st.write("Matching Skills:", record[3])
                st.write("Missing Skills:", record[4])
                st.write("Date:", record[5])

    else:
        st.info("No previous analysis available.")
with tab3:
    st.subheader("🏆 Multiple Resume Ranking")

    resumes = st.file_uploader(
        "Upload Multiple Resumes",
        type=["pdf"],
        accept_multiple_files=True,
        key="ranking_upload"
    )

    ranking_jd = st.text_area(
        "Enter Job Description",
        key="ranking_jd"
    )

    if st.button("Rank Resumes"):
        if not resumes or not ranking_jd.strip():
            st.warning("Upload resumes and enter job description.")

        else:
            ranking_results = []

            for resume in resumes:
                try:
                    reader = PdfReader(resume)
                    resume_text = ""

                    for page in reader.pages:
                        resume_text += (page.extract_text() or "") + "\n"

                    if not resume_text.strip():
                        st.warning(f"Cannot read {resume.name}")
                        continue

                    score = calculate_similarity(
                        resume_text, ranking_jd
                    )

                    ranking_results.append({
                        "Resume Name": resume.name,
                        "Match Score": round(score, 2)
                    })

                except Exception:
                    st.warning(f"Error reading {resume.name}")

            if ranking_results:
                ranking_results.sort(
                    key=lambda x: x["Match Score"],
                    reverse=True
                )

                for i, result in enumerate(ranking_results):
                    result["Rank"] = i + 1

                best = ranking_results[0]

                st.success("Resume Ranking Completed!")

                st.subheader("🏆 Top Matching Resume")

                col1, col2 = st.columns(2)

                col1.metric("Best Resume", best["Resume Name"])
                col2.metric("Match Score", f'{best["Match Score"]}%')

                st.subheader("📊 Ranking Results")

                df = pd.DataFrame(ranking_results)
                df = df[["Rank", "Resume Name", "Match Score"]]

                st.table(df)

                st.bar_chart(df.set_index("Resume Name")["Match Score"])

                csv = df.to_csv(index=False).encode("utf-8")

                st.download_button(
                    "📥 Download Ranking Report",
                    data=csv,
                    file_name="resume_ranking_report.csv",
                    mime="text/csv"
                )

conn.close()