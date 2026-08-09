import streamlit as st
import json
import os
import plotly.graph_objects as go

from src.pdf_parser import extract_text
from src.skill_extractor import SkillExtractor
from src.semantic_matcher import SemanticMatcher
from src.report_generator import generate_structured_report
from src.report_generator import generate_suggestion_for_skill


st.set_page_config(
    page_title="AI Resume Matcher & Skill Gap Analyzer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(circle at 10% 20%, rgba(74, 108, 247, 0.16), transparent 30%),
        radial-gradient(circle at 90% 10%, rgba(139, 92, 246, 0.14), transparent 30%),
        linear-gradient(135deg, #070b16 0%, #0b1120 50%, #111827 100%);
    color: #f8fafc;
}

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        rgba(10, 15, 30, 0.98),
        rgba(15, 23, 42, 0.98)
    );
    border-right: 1px solid rgba(148, 163, 184, 0.15);
}

[data-testid="stSidebar"] * {
    color: #e2e8f0;
}

.main-title {
    font-size: 3rem;
    font-weight: 800;
    text-align: center;
    margin-top: 10px;
    margin-bottom: 5px;
    background: linear-gradient(
        90deg,
        #60a5fa,
        #8b5cf6,
        #a78bfa
    );
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.subtitle {
    text-align: center;
    color: #94a3b8;
    font-size: 1.05rem;
    margin-bottom: 35px;
}

.section-card {
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 18px;
    padding: 22px;
    box-shadow: 0 10px 35px rgba(0, 0, 0, 0.25);
    backdrop-filter: blur(14px);
}

.metric-card {
    background: linear-gradient(
        145deg,
        rgba(30, 41, 59, 0.86),
        rgba(15, 23, 42, 0.86)
    );
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 18px;
    padding: 22px;
    text-align: center;
    min-height: 145px;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
}

.metric-title {
    font-size: 0.85rem;
    color: #94a3b8;
    font-weight: 600;
    letter-spacing: 0.08em;
}

.metric-value {
    font-size: 2.7rem;
    font-weight: 800;
    margin-top: 8px;
}

.badge-matched {
    color: #10b981;
    font-weight: 800;
}

.badge-partial {
    color: #f59e0b;
    font-weight: 800;
}

.badge-missing {
    color: #f43f5e;
    font-weight: 800;
}

.stButton > button {
    border-radius: 12px;
    border: 1px solid rgba(96, 165, 250, 0.35);
    background: linear-gradient(
        90deg,
        #2563eb,
        #7c3aed
    );
    color: white;
    font-weight: 700;
    padding: 12px 20px;
    box-shadow: 0 8px 25px rgba(37, 99, 235, 0.25);
    transition: all 0.2s ease;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 30px rgba(124, 58, 237, 0.35);
}

div[data-baseweb="input"] > div,
div[data-baseweb="textarea"] > div,
div[data-baseweb="select"] > div {
    background-color: rgba(15, 23, 42, 0.75);
    border: 1px solid rgba(148, 163, 184, 0.2);
    border-radius: 10px;
}

textarea,
input {
    color: #f8fafc !important;
}

.stTextArea textarea {
    background-color: rgba(15, 23, 42, 0.65);
}

.stTextInput input {
    background-color: rgba(15, 23, 42, 0.65);
}

.stRadio label {
    color: #cbd5e1 !important;
}

.stMarkdown {
    color: #e2e8f0;
}

hr {
    border-color: rgba(148, 163, 184, 0.15);
}

[data-testid="stExpander"] {
    background: rgba(15, 23, 42, 0.65);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_matcher():
    extractor = SkillExtractor()
    matcher = SemanticMatcher(extractor)
    return extractor, matcher


extractor, matcher = get_matcher()


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SAMPLE_JDS_PATH = os.path.join(
    BASE_DIR,
    "data",
    "sample_jds",
    "sample_jds.json"
)

sample_jds = {}

if os.path.exists(SAMPLE_JDS_PATH):
    with open(
        SAMPLE_JDS_PATH,
        "r",
        encoding="utf-8"
    ) as f:
        sample_jds = json.load(f)


st.markdown(
    '<div class="main-title">🎯 AI Resume Matcher & Skill Gap Analyzer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Analyze resume-to-job fit, identify skill gaps, '
    'and receive actionable career guidance.'
    '</div>',
    unsafe_allow_html=True
)


with st.sidebar:

    st.image(
        "https://img.icons8.com/isometric-line/100/4a6cf7/brain.png",
        width=70
    )

    st.title("⚙️ Settings & Info")

    st.subheader("💡 Scoring Formula")

    st.latex(
        r"\text{Match Score} = "
        r"\frac{\text{Matched} + 0.5 \times \text{Partial}}"
        r"{\text{Total Required Skills}} \times 100"
    )

    st.divider()

    st.markdown("### 📑 Features")

    st.markdown(
        "- **Semantic Matching** — Handles synonyms and related skills."
    )

    st.markdown(
        "- **Skill Categorization** — Must-have vs Nice-to-have."
    )

    st.markdown(
        "- **Gap Coaching** — Gives actionable advice for missing skills."
    )

    st.markdown(
        "- **Report Generation** — Download the complete analysis."
    )

    st.divider()

    st.caption(
        "Powered by Natural Language Processing & Streamlit"
    )


col_left, col_right = st.columns(
    2,
    gap="large"
)


with col_left:

    st.markdown(
        '<div class="section-card">',
        unsafe_allow_html=True
    )

    st.subheader("📄 1. Candidate Resume Input")

    input_method = st.radio(
        "Resume Format",
        [
            "Upload File (.pdf, .docx, .txt)",
            "Paste Plain Text"
        ],
        horizontal=True
    )

    resume_text = ""

    if input_method == "Upload File (.pdf, .docx, .txt)":

        uploaded_file = st.file_uploader(
            "Upload Resume File",
            type=[
                "pdf",
                "docx",
                "txt"
            ]
        )

        if uploaded_file is not None:

            bytes_data = uploaded_file.read()

            resume_text = extract_text(
                bytes_data,
                uploaded_file.name
            )

            st.success(
                f"Successfully extracted "
                f"{len(resume_text.split())} words "
                f"from '{uploaded_file.name}'."
            )

            with st.expander(
                "Preview Extracted Resume Text"
            ):

                st.text_area(
                    "Resume Content",
                    resume_text,
                    height=180,
                    disabled=True
                )

    else:

        resume_text = st.text_area(
            "Paste Resume Text",
            height=240,
            placeholder=(
                "Paste candidate resume work experience, "
                "education and skills here..."
            )
        )

    st.markdown(
        "</div>",
        unsafe_allow_html=True
    )


with col_right:

    st.markdown(
        '<div class="section-card">',
        unsafe_allow_html=True
    )

    st.subheader("💼 2. Job Description Input")

    custom_role = st.text_input(
        "Enter Any Job Role",
        placeholder=(
            "Example: UI/UX Designer, "
            "Cybersecurity Analyst, "
            "Data Engineer"
        )
    )

    st.caption(
        "You can enter any job role. "
        "The system does not restrict you to predefined roles."
    )

    jd_text = st.text_area(
        "Job Description Text",
        height=240,
        placeholder=(
            "Paste the complete Job Description here..."
        )
    )

    st.markdown(
        "</div>",
        unsafe_allow_html=True
    )


st.write("")


center_col = st.columns(
    [1, 2, 1]
)[1]

with center_col:

    analyze_btn = st.button(
        "🚀 Analyze Skill-Gap & Match Fit",
        use_container_width=True,
        type="primary"
    )


if analyze_btn:

    if not resume_text.strip():

        st.warning(
            "⚠️ Please provide candidate Resume content "
            "before analyzing."
        )

    elif not custom_role.strip():

        st.warning(
            "⚠️ Please enter the Job Role."
        )

    elif not jd_text.strip():

        st.warning(
            "⚠️ Please provide the Job Description."
        )

    else:

        with st.spinner(
            "🔍 Analyzing resume against job requirements..."
        ):

            try:

                results = matcher.compare_resume_to_jd(
                    resume_text,
                    jd_text
                )

                st.session_state["results"] = results

                report_md = generate_structured_report(
                    results
                )

            except Exception as e:

                st.error(
                    f"❌ Analysis failed: {e}"
                )

                st.stop()


        st.markdown(
            "## 📊 Analysis Dashboard"
        )

        st.caption(
            f"Analysis for: **{custom_role}**"
        )


        m_col1, m_col2, m_col3, m_col4 = st.columns(4)


        with m_col1:

            score = results["match_score"]

            color = (
                "#10b981"
                if score >= 75
                else (
                    "#f59e0b"
                    if score >= 50
                    else "#f43f5e"
                )
            )

            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-title">
                        OVERALL MATCH SCORE
                    </div>
                    <div class="metric-value"
                         style="color:{color};">
                        {score}%
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )


        with m_col2:

            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-title">
                        DIRECT MATCHES
                    </div>
                    <div class="metric-value"
                         style="color:#10b981;">
                        {results['matched_count']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )


        with m_col3:

            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-title">
                        PARTIAL MATCHES
                    </div>
                    <div class="metric-value"
                         style="color:#f59e0b;">
                        {results['partial_count']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )


        with m_col4:

            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-title">
                        MISSING SKILLS
                    </div>
                    <div class="metric-value"
                         style="color:#f43f5e;">
                        {results['missing_count']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )


        st.write("")


        chart_col, summary_col = st.columns(
            [1, 1],
            gap="large"
        )


        with chart_col:

            labels = [
                "Direct Matched",
                "Partially Matched",
                "Missing"
            ]

            values = [
                results["matched_count"],
                results["partial_count"],
                results["missing_count"]
            ]

            colors = [
                "#10b981",
                "#f59e0b",
                "#f43f5e"
            ]

            fig = go.Figure(
                data=[
                    go.Pie(
                        labels=labels,
                        values=values,
                        hole=0.6,
                        marker_colors=colors,
                        textinfo="label+percent",
                        insidetextorientation="radial"
                    )
                ]
            )

            fig.update_layout(
                title_text="Skill Alignment Breakdown",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(
                    color="#f8fafc"
                ),
                showlegend=False,
                margin=dict(
                    t=50,
                    b=20,
                    l=20,
                    r=20
                )
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )


        with summary_col:

            st.markdown(
                "### 📝 Fit Assessment Summary"
            )

            summary = generate_structured_report(
                results
            )

            if "## Summary" in summary:

                summary_text = summary.split(
                    "## Summary"
                )[-1].strip()

            else:

                summary_text = summary

            st.info(summary_text)

            st.markdown(
                "**Required Experience Extracted:**"
            )

            st.write(
                f"- **Job Description:** "
                f"`{results['jd_experience']}`"
            )

            st.write(
                f"- **Resume:** "
                f"`{results['resume_experience']}`"
            )


        st.divider()


        tab_matched, tab_partial, tab_missing, tab_full_report = st.tabs(
            [
                f"🟢 Matched ({results['matched_count']})",
                f"🟡 Partially Matched ({results['partial_count']})",
                f"🔴 Missing Skills ({results['missing_count']})",
                "📋 Full Markdown Report"
            ]
        )


        with tab_matched:

            st.markdown(
                "### 🟢 Direct Matched Skills"
            )

            if results["matched_skills"]:

                for item in results["matched_skills"]:

                    st.markdown(
                        f"""
                        ####
                        <span class="badge-matched">
                        MATCHED
                        </span>
                        **{item['skill']}**
                        ({item['requirement_type']})
                        """,
                        unsafe_allow_html=True
                    )

                    st.caption(
                        f"📍 **Found in Resume:** "
                        f"{item['where_found']}"
                    )

                    st.write("---")

            else:

                st.write(
                    "No direct skill matches found."
                )


        with tab_partial:

            st.markdown(
                "### 🟡 Partially Matched Skills"
            )

            if results["partially_matched_skills"]:

                for item in results[
                    "partially_matched_skills"
                ]:

                    st.markdown(
                        f"""
                        ####
                        <span class="badge-partial">
                        PARTIAL
                        </span>
                        **{item['skill']}**
                        ({item['requirement_type']})
                        """,
                        unsafe_allow_html=True
                    )

                    st.write(
                        f"💡 **Related Experience:** "
                        f"{item['related_experience']}"
                    )

                    st.write(
                        f"🔍 **Why Partial:** "
                        f"{item['reason']}"
                    )

                    st.write("---")

            else:

                st.write(
                    "No partially matched skills."
                )


        with tab_missing:

            st.markdown(
                "### 🔴 Missing Skills & "
                "Actionable Gap Coaching"
            )

            if results["missing_skills"]:

                for item in results["missing_skills"]:

                    suggestion = (
                        generate_suggestion_for_skill(
                            item["skill"],
                            item.get(
                                "category",
                                ""
                            )
                        )
                    )

                    st.markdown(
                        f"""
                        ####
                        <span class="badge-missing">
                        MISSING
                        </span>
                        **{item['skill']}**
                        ({item['requirement_type']})
                        """,
                        unsafe_allow_html=True
                    )

                    st.markdown(
                        f"💡 **Actionable Career Advice:** "
                        f"{suggestion}"
                    )

                    st.write("---")

            else:

                st.success(
                    "🎉 Great job! No required skills "
                    "are missing from the resume."
                )


        with tab_full_report:

            st.markdown(
                "### 📋 Generated Skill-Gap Report"
            )

            st.code(
                report_md,
                language="markdown"
            )

            st.download_button(
                label="📥 Download Skill-Gap Report (.md)",
                data=report_md,
                file_name="resume_skill_gap_report.md",
                mime="text/markdown"
            )