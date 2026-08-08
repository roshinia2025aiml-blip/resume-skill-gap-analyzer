import streamlit as st
import json
import os
import plotly.graph_objects as go
import plotly.express as px

from src.pdf_parser import extract_text
from src.skill_extractor import SkillExtractor
from src.semantic_matcher import SemanticMatcher
from src.report_generator import generate_structured_report

# Page configuration
st.set_page_config(
    page_title="AI Resume Matcher & Skill Gap Analyzer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Modern Dark Glassmorphism CSS Styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
        color: #f8fafc;
    }
    
    /* Header Card */
    .header-card {
        background: rgba(30, 41, 59, 0.7);
        backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 20px;
        padding: 2.5rem;
        margin-bottom: 2rem;
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
        text-align: center;
    }
    
    .header-title {
        font-size: 2.8rem;
        font-weight: 700;
        background: linear-gradient(135deg, #6366f1 0%, #a855f7 50%, #ec4899 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    
    .header-subtitle {
        font-size: 1.1rem;
        color: #94a3b8;
        max-width: 700px;
        margin: 0 auto;
    }
    
    /* Metric Glass Card */
    .metric-card {
        background: rgba(30, 41, 59, 0.6);
        backdrop-filter: blur(12px);
        border-radius: 16px;
        padding: 1.5rem;
        border: 1px solid rgba(255, 255, 255, 0.08);
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3);
        text-align: center;
    }
    
    /* Status Badges */
    .badge-matched {
        background-color: rgba(16, 185, 129, 0.2);
        color: #10b981;
        border: 1px solid #10b981;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        display: inline-block;
    }
    
    .badge-partial {
        background-color: rgba(245, 158, 11, 0.2);
        color: #f59e0b;
        border: 1px solid #f59e0b;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        display: inline-block;
    }
    
    .badge-missing {
        background-color: rgba(244, 63, 94, 0.2);
        color: #f43f5e;
        border: 1px solid #f43f5e;
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        display: inline-block;
    }
    
    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background: rgba(30, 41, 59, 0.5);
        border-radius: 10px;
        color: #94a3b8;
        padding: 10px 20px;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #6366f1, #a855f7) !important;
        color: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Matcher
@st.cache_resource
def get_matcher():
    extractor = SkillExtractor()
    matcher = SemanticMatcher(extractor)
    return extractor, matcher

extractor, matcher = get_matcher()

# Load sample JDs
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAMPLE_JDS_PATH = os.path.join(BASE_DIR, "data", "sample_jds", "sample_jds.json")
sample_jds = {}
if os.path.exists(SAMPLE_JDS_PATH):
    with open(SAMPLE_JDS_PATH, "r", encoding="utf-8") as f:
        sample_jds = json.load(f)

# Main Header UI
st.markdown("""
<div class="header-card">
    <div class="header-title">🎯 AI Resume Matcher & Skill-Gap Analyzer</div>
    <div class="header-subtitle">
        Upload your resume and pair it against any Job Description to generate a semantic skill-gap analysis, percentage match score, and actionable career coaching recommendations.
    </div>
</div>
""", unsafe_allow_html=True)

# Sidebar Configuration
with st.sidebar:
    st.image("https://img.icons8.com/isometric-line/100/4a6cf7/brain.png", width=70)
    st.title("⚙️ Settings & Info")
    
    st.subheader("💡 Scoring Formula")
    st.latex(r"\text{Match Score} = \frac{\text{Matched} + 0.5 \times \text{Partial}}{\text{Total Required Skills}} \times 100")
    
    st.divider()
    st.markdown("### 📑 Features")
    st.markdown("- **Semantic Matching**: Handles synonyms (e.g. *ML ↔ Machine Learning*).")
    st.markdown("- **Categorization**: Must-have vs Nice-to-have.")
    st.markdown("- **Actionable Coaching**: Tailored advice for skill gaps.")
    st.markdown("- **Exportable Reports**: One-click Markdown report generator.")
    st.divider()
    st.caption("Powered by Natural Language Processing & Streamlit")

# Inputs Column Setup
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("📄 1. Candidate Resume Input")
    input_method = st.radio("Resume Format", ["Upload File (.pdf, .docx, .txt)", "Paste Plain Text"], horizontal=True)
    
    resume_text = ""
    if input_method == "Upload File (.pdf, .docx, .txt)":
        uploaded_file = st.file_uploader("Upload Resume File", type=["pdf", "docx", "txt"])
        if uploaded_file is not None:
            bytes_data = uploaded_file.read()
            resume_text = extract_text(bytes_data, uploaded_file.name)
            st.success(f"Successfully extracted {len(resume_text.split())} words from '{uploaded_file.name}'.")
            with st.expander("Preview Extracted Resume Text"):
                st.text_area("Resume Content", resume_text, height=180, disabled=True)
    else:
        resume_text = st.text_area("Paste Resume Text", height=240, placeholder="Paste candidate resume work experience and skills here...")

with col_right:
    st.subheader("💼 2. Job Description Input")
    
    selected_sample = st.selectbox("Load Sample Role (Optional)", ["-- Custom Job Description --"] + list(sample_jds.keys()))
    
    default_jd_text = ""
    if selected_sample != "-- Custom Job Description --":
        default_jd_text = sample_jds[selected_sample]
        
    jd_text = st.text_area("Job Description Text", value=default_jd_text, height=240, placeholder="Paste full Job Description text here...")

st.divider()

# Analyze Button
center_col = st.columns([1, 2, 1])[1]
with center_col:
    analyze_btn = st.button("🚀 Analyze Skill-Gap & Match Fit", use_container_width=True, type="primary")

if analyze_btn or (resume_text and jd_text and "results" in st.session_state):
    if not resume_text.strip():
        st.warning("⚠️ Please provide candidate Resume content before analyzing.")
    elif not jd_text.strip():
        st.warning("⚠️ Please provide Job Description text before analyzing.")
    else:
        # Execute Matching
        results = matcher.compare_resume_to_jd(resume_text, jd_text)
        st.session_state["results"] = results
        report_md = generate_structured_report(results)
        
        st.markdown("## 📊 Analysis Dashboard")
        
        # Top Metrics Cards
        m_col1, m_col2, m_col3, m_col4 = st.columns(4)
        
        with m_col1:
            score = results["match_score"]
            color = "#10b981" if score >= 75 else ("#f59e0b" if score >= 50 else "#f43f5e")
            st.markdown(f"""
            <div class="metric-card">
                <div style="font-size: 0.9rem; color: #94a3b8;">OVERALL MATCH SCORE</div>
                <div style="font-size: 2.8rem; font-weight: 700; color: {color};">{score}%</div>
            </div>
            """, unsafe_allow_html=True)
            
        with m_col2:
            st.markdown(f"""
            <div class="metric-card">
                <div style="font-size: 0.9rem; color: #94a3b8;">DIRECT MATCHES</div>
                <div style="font-size: 2.8rem; font-weight: 700; color: #10b981;">{results['matched_count']}</div>
            </div>
            """, unsafe_allow_html=True)
            
        with m_col3:
            st.markdown(f"""
            <div class="metric-card">
                <div style="font-size: 0.9rem; color: #94a3b8;">PARTIAL MATCHES</div>
                <div style="font-size: 2.8rem; font-weight: 700; color: #f59e0b;">{results['partial_count']}</div>
            </div>
            """, unsafe_allow_html=True)
            
        with m_col4:
            st.markdown(f"""
            <div class="metric-card">
                <div style="font-size: 0.9rem; color: #94a3b8;">MISSING SKILLS</div>
                <div style="font-size: 2.8rem; font-weight: 700; color: #f43f5e;">{results['missing_count']}</div>
            </div>
            """, unsafe_allow_html=True)
            
        st.write("")
        
        # Donut Chart & Breakdown
        chart_col, summary_col = st.columns([1, 1])
        
        with chart_col:
            labels = ['Direct Matched', 'Partially Matched', 'Missing']
            values = [results['matched_count'], results['partial_count'], results['missing_count']]
            colors = ['#10b981', '#f59e0b', '#f43f5e']
            
            fig = go.Figure(data=[go.Pie(
                labels=labels, 
                values=values, 
                hole=.6, 
                marker_colors=colors,
                textinfo='label+percent',
                insidetextorientation='radial'
            )])
            fig.update_layout(
                title_text="Skill Alignment Breakdown",
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#f8fafc', family='Outfit'),
                showlegend=False,
                margin=dict(t=40, b=20, l=20, r=20)
            )
            st.plotly_chart(fig, use_container_width=True)
            
        with summary_col:
            st.markdown("### 📝 Fit Assessment Summary")
            st.info(generate_structured_report(results).split("## Summary")[-1].strip())
            
            st.markdown("**Required Experience Extracted:**")
            st.write(f"- **Job Description Expectation:** `{results['jd_experience']}`")
            st.write(f"- **Resume Stated Experience:** `{results['resume_experience']}`")

        st.divider()

        # Tabs for Skills Categorization
        tab_matched, tab_partial, tab_missing, tab_full_report = st.tabs([
            f"🟢 Matched ({results['matched_count']})", 
            f"🟡 Partially Matched ({results['partial_count']})", 
            f"🔴 Missing Skills ({results['missing_count']})",
            "📋 Full Markdown Report"
        ])

        with tab_matched:
            st.markdown("### Direct Matched Skills")
            if results["matched_skills"]:
                for item in results["matched_skills"]:
                    st.markdown(f"#### <span class='badge-matched'>MATCHED</span> **{item['skill']}** ({item['requirement_type']})", unsafe_allow_html=True)
                    st.caption(f"📍 **Found in Resume:** {item['where_found']}")
                    st.write("---")
            else:
                st.write("No direct skill matches found.")

        with tab_partial:
            st.markdown("### Partially Matched Skills (Transferable Experience)")
            if results["partially_matched_skills"]:
                for item in results["partially_matched_skills"]:
                    st.markdown(f"#### <span class='badge-partial'>PARTIAL</span> **{item['skill']}** ({item['requirement_type']})", unsafe_allow_html=True)
                    st.write(f"💡 **Related Experience:** {item['related_experience']}")
                    st.write(f"🔍 **Why Partial:** {item['reason']}")
                    st.write("---")
            else:
                st.write("No partially matched skills.")

        with tab_missing:
            st.markdown("### Missing Skills & Actionable Gap Coaching")
            if results["missing_skills"]:
                for item in results["missing_skills"]:
                    from src.report_generator import generate_suggestion_for_skill
                    suggestion = generate_suggestion_for_skill(item['skill'], item.get('category', ''))
                    st.markdown(f"#### <span class='badge-missing'>MISSING</span> **{item['skill']}** ({item['requirement_type']})", unsafe_allow_html=True)
                    st.markdown(f"💡 **Actionable Career Advice:** {suggestion}")
                    st.write("---")
            else:
                st.success("Great job! No required skills are missing from the resume.")

        with tab_full_report:
            st.markdown("### Generated Skill-Gap Report (Markdown Output)")
            st.code(report_md, language="markdown")
            st.download_button(
                label="📥 Download Skill-Gap Report (.md)",
                data=report_md,
                file_name="resume_skill_gap_report.md",
                mime="text/markdown"
            )
