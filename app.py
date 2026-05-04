import streamlit as st
import pdfplumber
from groq import Groq
import json
import re

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

* { font-family: 'Inter', sans-serif; }

.header-title {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 42px;
    font-weight: 700;
    text-align: center;
    margin-bottom: 0.25rem;
}

.header-subtitle {
    text-align: center;
    color: #64748b;
    font-size: 16px;
    margin-bottom: 2rem;
}

.section-card {
    background: #f8fafc;
    border-radius: 12px;
    padding: 1.5rem;
    margin: 1rem 0;
    border-left: 4px solid #667eea;
}

.section-title {
    font-size: 18px;
    font-weight: 600;
    color: #1e293b;
    margin-bottom: 1rem;
}

.skill-tag-matched {
    display: inline-block;
    background: #d1fae5;
    color: #065f46;
    border: 1px solid #6ee7b7;
    border-radius: 20px;
    padding: 4px 14px;
    margin: 4px;
    font-size: 13px;
    font-weight: 500;
}

.skill-tag-missing {
    display: inline-block;
    background: #fee2e2;
    color: #991b1b;
    border: 1px solid #fca5a5;
    border-radius: 20px;
    padding: 4px 14px;
    margin: 4px;
    font-size: 13px;
    font-weight: 500;
}

.improvement-card {
    background: white;
    border-radius: 10px;
    padding: 1rem;
    margin: 0.5rem 0;
    border: 1px solid #e2e8f0;
    box-shadow: 0 2px 4px rgba(0,0,0,0.04);
}

.improvement-area {
    font-size: 14px;
    font-weight: 600;
    color: #667eea;
    margin-bottom: 0.3rem;
}

.improvement-text {
    font-size: 14px;
    color: #475569;
    line-height: 1.6;
}

.bullet-card {
    background: white;
    border-radius: 10px;
    padding: 1rem 1rem 1rem 1.25rem;
    margin: 0.5rem 0;
    border: 1px solid #e2e8f0;
    border-left: 4px solid #10b981;
    font-size: 14px;
    color: #1e293b;
    line-height: 1.6;
}

.strength-item {
    background: #f0fdf4;
    border-radius: 8px;
    padding: 0.75rem 1rem;
    margin: 0.4rem 0;
    border-left: 3px solid #22c55e;
    font-size: 14px;
    color: #166534;
    line-height: 1.6;
}

.tip-item {
    background: #fffbeb;
    border-radius: 8px;
    padding: 0.75rem 1rem;
    margin: 0.4rem 0;
    border-left: 3px solid #f59e0b;
    font-size: 14px;
    color: #78350f;
    line-height: 1.6;
}

div[data-testid="stProgress"] > div > div > div {
    background: linear-gradient(90deg, #667eea, #764ba2);
    border-radius: 10px;
}

.stButton > button {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.75rem 2rem !important;
    font-size: 16px !important;
    font-weight: 600 !important;
    transition: all 0.3s ease !important;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(102,126,234,0.4) !important;
}
</style>
""", unsafe_allow_html=True)


# ── Helpers ────────────────────────────────────────────────────────────────────

def extract_text_from_pdf(pdf_file) -> str | None:
    """Extract all text from an uploaded PDF using pdfplumber."""
    text = ""
    try:
        with pdfplumber.open(pdf_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        st.error(f"Error reading PDF: {e}")
        return None
    return text.strip() or None


def analyze_resume(resume_text: str, job_description: str, api_key: str) -> str:
    """Send resume + JD to Groq and return raw JSON string."""
    client = Groq(api_key=api_key)

    system_prompt = """You are an expert ATS (Applicant Tracking System) analyst and career coach
with 15+ years of experience in talent acquisition and resume optimization.

Analyze the provided resume against the job description and return a comprehensive,
actionable report as a single valid JSON object with EXACTLY this structure:

{
  "score": <integer 0-100>,
  "score_rationale": "<2-3 sentence explanation of the score>",
  "matched_skills": ["<skill>", ...],
  "missing_skills": ["<skill>", ...],
  "strengths": ["<strength>", "<strength>", "<strength>", "<strength>", "<strength>"],
  "improvements": [
    {"area": "<area name>", "suggestion": "<specific actionable suggestion>"},
    {"area": "<area name>", "suggestion": "<specific actionable suggestion>"},
    {"area": "<area name>", "suggestion": "<specific actionable suggestion>"},
    {"area": "<area name>", "suggestion": "<specific actionable suggestion>"},
    {"area": "<area name>", "suggestion": "<specific actionable suggestion>"}
  ],
  "suggested_bullets": [
    "<metrics-driven STAR bullet 1>",
    "<metrics-driven STAR bullet 2>",
    "<metrics-driven STAR bullet 3>",
    "<metrics-driven STAR bullet 4>",
    "<metrics-driven STAR bullet 5>"
  ],
  "ats_tips": [
    "<ATS tip 1>",
    "<ATS tip 2>",
    "<ATS tip 3>",
    "<ATS tip 4>",
    "<ATS tip 5>"
  ]
}

Rules:
- Score must reflect real ATS keyword density, formatting, and experience alignment.
- Bullet points must use STAR format with quantifiable metrics (%, $, hours saved, etc.).
- Improvements must be specific to this resume, not generic advice.
- Return ONLY the JSON object — no markdown fences, no extra text."""

    user_prompt = (
        f"=== RESUME ===\n{resume_text[:4000]}\n\n"
        f"=== JOB DESCRIPTION ===\n{job_description[:2000]}\n\n"
        "Analyze and return the JSON report."
    )

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3,
        max_tokens=2000,
        response_format={"type": "json_object"},
    )
    return response.choices[0].message.content


def parse_analysis(raw: str) -> dict:
    """Parse and validate the JSON response from OpenAI."""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if not match:
            raise ValueError("No JSON object found in AI response.")
        data = json.loads(match.group())

    required = [
        "score", "score_rationale", "matched_skills", "missing_skills",
        "strengths", "improvements", "suggested_bullets", "ats_tips",
    ]
    missing = [k for k in required if k not in data]
    if missing:
        raise ValueError(f"AI response is missing fields: {missing}")
    return data


def score_meta(score: int) -> tuple[str, str]:
    if score >= 80:
        return "#10b981", "Excellent Match"
    if score >= 60:
        return "#3b82f6", "Good Match"
    if score >= 40:
        return "#f59e0b", "Fair Match"
    return "#ef4444", "Needs Work"


# ── Render helpers ──────────────────────────────────────────────────────────────

def render_score(score: int, rationale: str):
    color, label = score_meta(score)
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, {color}cc, {color});
                border-radius: 20px; padding: 2.5rem; text-align: center;
                color: white; margin: 1rem 0; box-shadow: 0 10px 30px {color}55;">
        <div style="font-size:76px; font-weight:700; line-height:1;">{score}%</div>
        <div style="font-size:20px; font-weight:600; margin-top:0.5rem;">{label}</div>
        <div style="font-size:14px; opacity:0.92; margin-top:1rem; line-height:1.7;
                    max-width:600px; margin-left:auto; margin-right:auto;">{rationale}</div>
    </div>
    """, unsafe_allow_html=True)
    st.progress(score / 100)


def render_skills(matched: list, missing: list):
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.markdown('<div class="section-card"><div class="section-title">✅ Matched Skills</div>', unsafe_allow_html=True)
        html = "".join(f'<span class="skill-tag-matched">✓ {s}</span>' for s in matched)
        st.markdown(html or "<p style='color:#64748b;font-size:14px;'>No matched skills detected.</p>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="section-card" style="border-left-color:#ef4444"><div class="section-title">❌ Missing Skills</div>', unsafe_allow_html=True)
        html = "".join(f'<span class="skill-tag-missing">✗ {s}</span>' for s in missing)
        st.markdown(html or "<p style='color:#64748b;font-size:14px;'>Great — no obvious skill gaps found!</p>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)


def render_strengths(strengths: list):
    st.markdown('<div class="section-card" style="border-left-color:#22c55e"><div class="section-title">💪 Resume Strengths</div>', unsafe_allow_html=True)
    for s in strengths:
        st.markdown(f'<div class="strength-item">✦ {s}</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


def render_improvements(improvements: list):
    st.markdown('<div class="section-card" style="border-left-color:#f97316"><div class="section-title">🎯 Actionable Improvements</div>', unsafe_allow_html=True)
    for item in improvements:
        area = item.get("area", "General")
        suggestion = item.get("suggestion", "")
        st.markdown(f"""
        <div class="improvement-card">
            <div class="improvement-area">▸ {area}</div>
            <div class="improvement-text">{suggestion}</div>
        </div>""", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


def render_bullets(bullets: list):
    st.markdown('<div class="section-card" style="border-left-color:#10b981"><div class="section-title">✨ AI-Generated Resume Bullets</div>', unsafe_allow_html=True)
    st.markdown('<p style="color:#64748b;font-size:13px;margin-bottom:0.5rem;">Copy these metrics-driven bullet points to strengthen your resume:</p>', unsafe_allow_html=True)
    for b in bullets:
        st.markdown(f'<div class="bullet-card">{b}</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


def render_ats_tips(tips: list):
    st.markdown('<div class="section-card" style="border-left-color:#f59e0b"><div class="section-title">⚡ ATS Optimization Tips</div>', unsafe_allow_html=True)
    for i, tip in enumerate(tips, 1):
        st.markdown(f'<div class="tip-item"><strong>Tip {i}:</strong> {tip}</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔑 API Configuration")
    api_key = st.text_input(
        "Groq API Key",
        type="password",
        placeholder="gsk_...",
        help="Used only for this session — never stored or logged.",
    )
    if api_key:
        st.success("✓ API key loaded")
    else:
        st.info("Enter your Groq API key to get started.")

    st.markdown("---")
    st.markdown("## 📖 How to Use")
    st.markdown("""
1. **Enter** your OpenAI API key above
2. **Upload** your resume (PDF)
3. **Paste** the target job description
4. **Click** Analyze Resume
5. **Review** your personalized AI report
""")

    st.markdown("---")
    st.markdown("## ℹ️ About")
    st.markdown("""
Powered by **Llama 3.3 70B via Groq**, this tool gives you:
- ATS compatibility score (0–100%)
- Matched vs. missing skills
- Actionable improvement tips
- Rewritten bullet points with metrics
- ATS keyword optimization guide
""")

    st.markdown("---")
    st.markdown(
        '<p style="font-size:12px;color:#94a3b8;text-align:center;">🔒 Your data is never stored</p>',
        unsafe_allow_html=True,
    )


# ── Main ───────────────────────────────────────────────────────────────────────
st.markdown('<h1 class="header-title">📄 AI Resume Analyzer</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="header-subtitle">Get an instant ATS score, skill gap analysis, '
    'and AI-powered suggestions — in seconds.</p>',
    unsafe_allow_html=True,
)
st.markdown("---")

col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown("### 📤 Upload Your Resume")
    uploaded_file = st.file_uploader(
        "Drag and drop your PDF resume",
        type=["pdf"],
        help="Only PDF files are supported. Scanned image PDFs won't work.",
    )
    if uploaded_file:
        st.success(f"✓ Uploaded: **{uploaded_file.name}**")

with col2:
    st.markdown("### 📋 Job Description")
    job_description = st.text_area(
        "Paste the full job description here",
        height=215,
        placeholder=(
            "Paste the job posting you're applying for...\n\n"
            "Include requirements, responsibilities, and qualifications for best results."
        ),
    )

st.markdown("---")

if st.button("🚀  Analyze Resume", use_container_width=True):
    if not api_key:
        st.error("⚠️  Please enter your OpenAI API key in the sidebar.")
    elif not uploaded_file:
        st.error("⚠️  Please upload a PDF resume.")
    elif not job_description.strip():
        st.error("⚠️  Please paste a job description.")
    else:
        with st.spinner("🔍  Extracting resume text..."):
            resume_text = extract_text_from_pdf(uploaded_file)

        if not resume_text:
            st.error(
                "❌  Could not extract text from this PDF. "
                "Make sure it's not a scanned image — use a text-based PDF."
            )
        else:
            with st.spinner("🤖  Analyzing with AI… this takes 10–20 seconds…"):
                try:
                    raw_result = analyze_resume(resume_text, job_description, api_key)
                    analysis = parse_analysis(raw_result)

                    st.markdown("---")
                    st.markdown("## 📊 Your Resume Analysis Report")

                    render_score(analysis["score"], analysis["score_rationale"])
                    st.markdown("---")
                    render_skills(analysis["matched_skills"], analysis["missing_skills"])
                    render_strengths(analysis["strengths"])
                    render_improvements(analysis["improvements"])
                    render_bullets(analysis["suggested_bullets"])
                    render_ats_tips(analysis["ats_tips"])

                    st.balloons()
                    st.success("✅  Analysis complete! Scroll up to review your full report.")

                except ValueError as exc:
                    st.error(f"❌  Could not parse AI response: {exc}. Please try again.")
                except Exception as exc:
                    msg = str(exc).lower()
                    if "authentication" in msg or "invalid api key" in msg or "401" in msg:
                        st.error("❌  Invalid API key. Double-check your Groq key and try again.")
                    elif "rate limit" in msg or "429" in msg:
                        st.error("❌  Rate limit hit. Wait a moment and retry.")
                    elif "connection" in msg or "network" in msg:
                        st.error("❌  Network error. Check your internet connection.")
                    else:
                        st.error(f"❌  Unexpected error: {exc}")
