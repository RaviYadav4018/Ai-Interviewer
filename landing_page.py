from datetime import date
from pathlib import Path

import streamlit as st


# Return a small original outline icon used across the landing page.
def svg_icon(name, size=20):
    shapes = {
        "arrow": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
        "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M8 13h8M8 17h6"/>',
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        "video": '<rect x="3" y="6" width="13" height="12" rx="2"/><path d="m16 10 5-3v10l-5-3z"/>',
        "chart": '<path d="M3 3v18h18"/><path d="m7 14 4-4 4 3 6-7"/>',
        "upload": '<path d="M12 16V4"/><path d="m7 9 5-5 5 5"/><path d="M4 20h16"/>',
        "brain": '<path d="M12 18V5"/><path d="M8 5a3 3 0 0 0-5 2 3 3 0 0 0 1 5 3 3 0 0 0 2 5 3 3 0 0 0 5 1"/><path d="M16 5a3 3 0 0 1 5 2 3 3 0 0 1-1 5 3 3 0 0 1-2 5 3 3 0 0 1-5 1"/>',
        "briefcase": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 12h18M10 12v2h4v-2"/>',
        "message": '<path d="M21 11.5a8.4 8.4 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8A8.5 8.5 0 0 1 8.7 4a8.4 8.4 0 0 1 3.8-.9h.5a8.5 8.5 0 0 1 8 8z"/>',
        "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
        "check": '<path d="m5 12 4 4L19 6"/>',
        "code": '<path d="m8 17-5-5 5-5M16 7l5 5-5 5M14 4l-4 16"/>',
        "mic": '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10v2a7 7 0 0 0 14 0v-2M12 19v3M8 22h8"/>',
        "clipboard": '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4.5h6a1 1 0 0 0-1-2h-4a1 1 0 0 0-1 2ZM8 12l2 2 5-5"/>',
        "search": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5M8 10h5M10.5 7.5v5"/>',
    }
    return (
        f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" '
        f'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
        f'stroke-linejoin="round">{shapes[name]}</svg>'
    )


# Add a trusted Streamlit button that opens the existing interview flow.
def open_dashboard():
    if st.session_state.get("is_authenticated") or st.session_state.get("demo_mode"):
        st.session_state["app_page"] = "interview"
    else:
        st.session_state["app_page"] = "auth"
        st.session_state["auth_view"] = "login"
    st.rerun()


# Open the existing interview flow without creating or signing into an account.
def start_demo():
    is_authenticated = st.session_state.get("is_authenticated", False)
    user_email = st.session_state.get("user_email")
    st.session_state.clear()
    if is_authenticated:
        st.session_state["is_authenticated"] = True
        st.session_state["user_email"] = user_email
    st.session_state["demo_mode"] = True
    st.session_state["app_page"] = "interview"
    st.session_state["step"] = "name"
    st.session_state["chat"] = []


# Draw a landing-page call to action with real Streamlit navigation.
def dashboard_button(label, key, full_width=True):
    if st.button(label, key=key, use_container_width=full_width, type="primary"):
        open_dashboard()


# Render a controlled HTML fragment for one landing-page section.
def render_html(content):
    st.markdown(content, unsafe_allow_html=True)


# Show the brand, anchor navigation, and dashboard action.
def render_header():
    brand, links, demo, action = st.columns([1.1, 2.25, 0.9, 1.4])
    with brand:
        render_html(
            '<a class="lp-brand" href="#home" aria-label="AI Interviewer home">'
            '<span class="lp-logo"><svg aria-hidden="true" width="23" height="23" viewBox="0 0 24 24" '
            'fill="none" stroke="white" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3h11A2.5 2.5 0 0 1 20 5.5v8a2.5 2.5 0 0 1-2.5 2.5H10l-5 4v-4.2A2.5 2.5 0 0 1 4 13.5z"/>'
            '<path d="M9 9v2M12 7v6M15 9v2"/></svg></span>AI Interviewer</a>'
        )
    with links:
        render_html(
            '<nav class="lp-nav" aria-label="Main navigation">'
            '<a href="#home">Home</a><a href="#how">How It Works</a>'
            '<a href="#features">Features</a><a href="#modes">Interview Modes</a>'
            '<a href="#faq">FAQ</a></nav>'
        )
    with demo:
        st.button(
            "Try Demo",
            key="landing_try_demo",
            use_container_width=True,
            on_click=start_demo,
        )
    with action:
        dashboard_button("Go to dashboard →", "landing_header_dashboard")
    render_html('<div class="lp-header-rule"></div>')


# Display the main promise and an illustrative interview interface.
def render_hero():
    left, right = st.columns([1.05, 0.95], gap="large")
    with left:
        render_html(
            '<section id="home" class="lp-section lp-hero-copy">'
            '<p class="lp-eyebrow">AI-powered mock interviews</p>'
            '<h1>Practice today.<br>Interview <span class="lp-blue">with confidence.</span></h1>'
            '<p class="lp-lede">Upload your resume, choose your target role, and take a personalized '
            '5-minute AI interview. Get detailed feedback, discover missing skills, and know exactly '
            'what to improve before your next interview.</p>'
            '<div class="lp-hero-points">'
            f'<span class="lp-hero-point">{svg_icon("clock", 16)} 5-minute sessions</span>'
            f'<span class="lp-hero-point">{svg_icon("file", 16)} Resume-based questions</span>'
            f'<span class="lp-hero-point">{svg_icon("check", 16)} Instant feedback</span>'
            '</div></section>'
        )
        start, how = st.columns([1.1, 1])
        with start:
            dashboard_button("Start Mock Interview →", "landing_hero_start")
        with how:
            render_html('<a class="lp-secondary-link" href="#how">↓&nbsp; See How It Works</a>')
    with right:
        render_html(
            '<div class="lp-section lp-preview" aria-label="Illustrative interview preview">'
            '<div class="lp-preview-top"><div class="lp-preview-title">'
            '<span class="lp-mini-logo">AI</span>Mock Interview</div>'
            '<span class="lp-status">In progress&nbsp; · &nbsp;03:42</span></div>'
            '<div class="lp-preview-body"><div class="lp-interviewer">'
            '<div class="lp-avatar"><svg aria-hidden="true" width="68" height="68" viewBox="0 0 68 68">'
            '<circle cx="34" cy="24" r="12" fill="#9bbcf2"/><path d="M12 62c2-15 10-23 22-23s20 8 22 23" fill="#7fa7e8"/>'
            '<path d="M20 22c1-10 7-16 15-16 8 0 14 6 14 15-4-3-8-5-13-5-5 0-10 2-16 6" fill="#315a9d"/>'
            '</svg></div><strong>AI Interviewer</strong><small>Technical Interview</small>'
            '<div class="lp-wave" aria-hidden="true"><i style="--h:6px"></i><i style="--h:12px"></i>'
            '<i style="--h:8px"></i><i style="--h:17px"></i><i style="--h:10px"></i>'
            '<i style="--h:14px"></i><i style="--h:7px"></i><i style="--h:11px"></i></div></div>'
            '<p class="lp-question">Can you explain one technical challenge you faced in your recent project and how you solved it?</p>'
            '<div class="lp-preview-bottom"><span>◉ &nbsp;Microphone&nbsp;&nbsp;&nbsp; ◉ &nbsp;Camera</span>'
            '<span>Question 2 of 3</span><span class="lp-end">End interview</span></div></div>'
            '<div class="lp-demo-feedback"><strong>Answer feedback</strong>'
            'Good explanation. Include a measurable result to make your answer stronger.</div>'
            '<p class="lp-mock-caption">Illustrative product preview · Controls are not active</p></div>'
        )


# Present four brief product capabilities beneath the hero.
def render_product_highlights():
    render_html(
        '<section class="lp-section lp-band"><div class="lp-highlights">'
        f'<div class="lp-highlight"><span class="lp-icon">{svg_icon("search")}</span><div><strong>Resume Analysis</strong><span>Questions tailored to your experience</span></div></div>'
        f'<div class="lp-highlight"><span class="lp-icon">{svg_icon("clock")}</span><div><strong>5-Minute Interview</strong><span>Focused practice for busy schedules</span></div></div>'
        f'<div class="lp-highlight"><span class="lp-icon">{svg_icon("video")}</span><div><strong>Two Interview Modes</strong><span>Choose video or text</span></div></div>'
        f'<div class="lp-highlight"><span class="lp-icon">{svg_icon("chart")}</span><div><strong>Detailed Scorecard</strong><span>Understand what to improve</span></div></div>'
        '</div></section>'
    )


# Explain the interview preparation journey in four steps.
def render_how_it_works():
    render_html(
        '<section id="how" class="lp-section lp-content-section">'
        '<div class="lp-section-heading"><p class="lp-eyebrow">How it works</p>'
        '<h2>From resume to feedback in four steps.</h2>'
        '<p>Prepare for your next opportunity with a personalized interview experience built around your skills and career goals.</p></div>'
        '<div class="lp-steps">'
        f'<article class="lp-step"><span class="lp-step-number">01</span><span class="lp-icon">{svg_icon("upload")}</span><h3>Upload your resume</h3><p>Enter your name, select your target job role, and upload your resume in PDF format.</p></article>'
        f'<article class="lp-step"><span class="lp-step-number">02</span><span class="lp-icon">{svg_icon("search")}</span><h3>Get personalized questions</h3><p>AI analyzes your resume, projects, and skills to prepare relevant interview questions.</p></article>'
        f'<article class="lp-step"><span class="lp-step-number">03</span><span class="lp-icon">{svg_icon("mic")}</span><h3>Take your interview</h3><p>Choose video or text and practice answering questions in a focused session.</p></article>'
        f'<article class="lp-step"><span class="lp-step-number">04</span><span class="lp-icon">{svg_icon("clipboard")}</span><h3>Review your performance</h3><p>Receive a detailed scorecard, answer-level feedback, missing skills, and a project recommendation.</p></article>'
        '</div></section>'
    )


# Compare the existing video and text interview options.
def render_interview_modes():
    render_html(
        '<section id="modes" class="lp-section lp-content-section lp-soft-section">'
        '<div class="lp-section-heading"><p class="lp-eyebrow">Interview modes</p>'
        '<h2>Practice the way you prefer.</h2>'
        '<p>Choose the interview format that fits your preparation style.</p></div>'
        '<div class="lp-mode-grid">'
        f'<article class="lp-mode"><span class="lp-icon">{svg_icon("video")}</span><h3>Video Interview</h3>'
        '<p>Practice speaking with an AI interviewer in a realistic, face-to-face interview environment.</p>'
        '<ul class="lp-mode-list"><li>Practice verbal communication.</li><li>Experience an interactive AI avatar.</li><li>Build confidence answering questions aloud.</li></ul>'
        '<div class="lp-mode-visual"><div class="lp-video-mock"><div class="lp-video-person"><span></span></div>'
        '<div class="lp-video-side"><b>AI Interviewer</b><small>Technical Interview</small><div class="lp-wave"><i style="--h:5px"></i><i style="--h:13px"></i><i style="--h:8px"></i><i style="--h:16px"></i><i style="--h:7px"></i></div>'
        '<small>◉ Microphone&nbsp; · &nbsp;◉ Camera&nbsp; · &nbsp;04:12</small></div></div></div></article>'
        f'<article class="lp-mode"><span class="lp-icon">{svg_icon("message")}</span><h3>Text Interview</h3>'
        '<p>Focus on the quality and structure of your answers through a conversational text-based interview.</p>'
        '<ul class="lp-mode-list"><li>Practice structured responses.</li><li>Improve technical explanations.</li><li>Prepare without using a camera.</li></ul>'
        '<div class="lp-mode-visual"><div class="lp-chat-card"><div class="lp-chat-bubble"><b>AI Interviewer</b><br>Tell me about a project where you used machine learning.</div>'
        '<div class="lp-chat-bubble lp-candidate"><b>Candidate</b><br>I developed a customer churn prediction model using Python and compared classification algorithms.</div>'
        '<div class="lp-chat-bubble"><b>AI Interviewer</b><br>How did you handle class imbalance in your dataset?</div>'
        '<div class="lp-chat-input">Type your answer here…</div></div></div></article>'
        '</div></section>'
    )
    video, text = st.columns(2)
    with video:
        dashboard_button("Explore Video Interview →", "landing_video_mode")
    with text:
        dashboard_button("Explore Text Interview →", "landing_text_mode")
    render_html('<p class="lp-mode-note">Both options continue through the existing resume and interview setup.</p>')


# List the six core features provided by the interview app.
def render_features():
    feature_rows = [
        ("search", "Intelligent Resume Analysis", "AI reviews your resume to understand your technical skills, projects, education, and experience."),
        ("briefcase", "Role-Specific Questions", "Practice questions relevant to the position you are applying for."),
        ("message", "Conversational AI", "Experience a natural interview conversation that helps you practice explaining your ideas."),
        ("clipboard", "Answer-Level Feedback", "Understand what worked in each answer and how you could respond more effectively."),
        ("target", "Skill Gap Analysis", "Discover relevant skills missing from your resume and identify areas worth learning."),
        ("code", "Project Recommendations", "Receive a personalized project idea that can strengthen your technical profile."),
    ]
    cards = "".join(
        f'<article class="lp-feature"><span class="lp-icon">{svg_icon(icon)}</span>'
        f'<h3>{title}</h3><p>{description}</p></article>'
        for icon, title, description in feature_rows
    )
    render_html(
        '<section id="features" class="lp-section lp-content-section">'
        '<div class="lp-section-heading"><p class="lp-eyebrow">Features</p>'
        '<h2>Everything you need to prepare better.</h2>'
        '<p>Go beyond generic interview questions with practice that adapts to your resume and target role.</p></div>'
        f'<div class="lp-feature-grid">{cards}</div></section>'
    )


# Show a clearly marked example of the scorecard format.
def render_scorecard_preview():
    copy, preview = st.columns([0.85, 1.15], gap="large")
    with copy:
        render_html(
            '<section class="lp-section lp-copy"><p class="lp-eyebrow">Detailed feedback</p>'
            '<h2>Don’t just practice.<br>Know where to improve.</h2>'
            '<p>After every interview, receive a clear breakdown of your performance with actionable feedback on your answers, missing skills, and next steps.</p>'
            '<ul class="lp-check-list"><li>Understand your overall performance.</li>'
            '<li>Review feedback for individual answers.</li><li>Identify missing technical skills.</li>'
            '<li>Receive a personalized improvement project.</li></ul></section>'
        )
        dashboard_button("Get My Scorecard →", "landing_scorecard_cta")
    with preview:
        render_html(
            '<section class="lp-section lp-scorecard" aria-label="Illustrative sample scorecard">'
            '<div class="lp-score-head"><div><strong>Sample Scorecard</strong>'
            '<small>Ravi Yadav · Backend Developer</small>'
            '<span class="lp-score-meta">Video interview · 5 minutes</span></div>'
            '<span class="lp-sample-label">Illustrative sample data</span></div>'
            '<div class="lp-score-main"><div><div class="lp-score-number">82<small> / 100</small></div>'
            '<span class="lp-score-meta">Interview score</span></div>'
            '<div class="lp-score-track" style="flex:1"><span style="width:82%"></span></div></div>'
            '<div class="lp-score-fit"><span>Resume fit for this role</span><b>72%</b>'
            '<div class="lp-score-track"><span style="width:72%"></span></div></div>'
            '<div class="lp-answer-box"><strong>Q1 · SQL and NoSQL databases · 8/10</strong>'
            'Your explanation covered the basic differences. Strengthen it by discussing scalability, consistency, and practical use cases.</div>'
            '<div class="lp-score-bottom"><div><span class="lp-mini-heading">Areas to improve</span>'
            '<ul class="lp-skill-list"><li>Explain technical trade-offs.</li><li>Include practical examples.</li><li>Structure answers clearly.</li></ul></div>'
            '<div><span class="lp-mini-heading">Skills missing from resume</span>'
            '<div class="lp-skill-tags"><span>Docker</span><span>Redis</span><span>System Design</span></div></div></div>'
            '</section>'
        )


# Present a sample project recommendation and explain its purpose.
def render_project_recommendation():
    visual, copy = st.columns([0.95, 1.05], gap="large")
    with visual:
        render_html(
            '<section class="lp-section lp-project-card"><span class="lp-sample-label">Example recommendation</span>'
            '<div class="lp-project-title">Scalable URL Shortener</div>'
            '<p>Build a URL shortening service with custom aliases, analytics, caching, and API rate limiting.</p>'
            '<div class="lp-tech-tags"><span>Python</span><span>FastAPI</span><span>PostgreSQL</span><span>Redis</span><span>Docker</span></div>'
            '<div class="lp-project-skills"><b>Skills to develop</b><br>REST API design · Database management · Caching · Backend architecture · Deployment</div>'
            '<div class="lp-project-flow"><span>Client</span><i></i><span>API</span><i></i><span>Database</span></div>'
            '</section>'
        )
    with copy:
        render_html(
            '<section class="lp-section lp-copy"><p class="lp-eyebrow">Personalized guidance</p>'
            '<h2>Turn feedback into your next project.</h2>'
            '<p>Discover what your resume may be missing and get a practical project recommendation designed to help you strengthen relevant skills.</p>'
            '<ul class="lp-check-list"><li>Identify relevant missing skills.</li><li>Build practical experience.</li>'
            '<li>Strengthen your resume for future opportunities.</li></ul></section>'
        )
        dashboard_button("Start Improving →", "landing_improve_cta")


# Add an accessible native accordion with verified product information.
def render_faq():
    faq_entries = [
        ("What is AI Interviewer?", "AI Interviewer is a mock interview platform that uses artificial intelligence to generate personalized interview questions based on your resume and target job role."),
        ("How long does an interview take?", "Each interview is designed to last approximately five minutes, making it easy to include interview practice in your daily schedule."),
        ("What resume format is supported?", "You can upload your resume in PDF format. The application analyzes the information in your resume to prepare relevant interview questions."),
        ("Can I choose between video and text interviews?", "Yes. You can choose a video interview with an AI avatar or a text-based conversational interview."),
        ("How is my interview evaluated?", "The AI evaluates your interview responses and generates a scorecard with feedback and suggested areas for improvement."),
        ("What feedback will I receive?", "You will receive an overall interview score, feedback on individual answers, relevant missing skills, and a personalized project recommendation."),
        ("Who can use AI Interviewer?", "The platform is designed for students, fresh graduates, internship applicants, and job seekers preparing for interviews."),
        ("Can I practice for different job roles?", "You can enter your target job role so the AI can tailor the interview questions to your preparation goals."),
    ]
    rows = "".join(
        f'<details class="lp-faq"><summary>{question}</summary><p>{answer}</p></details>'
        for question, answer in faq_entries
    )
    render_html(
        '<section id="faq" class="lp-section lp-content-section"><div class="lp-faq-wrap">'
        '<div class="lp-section-heading"><p class="lp-eyebrow">FAQ</p>'
        '<h2>Frequently asked questions.</h2></div>'
        f'{rows}</div></section>'
    )


# Close the page with one clear invitation to practice.
def render_final_cta():
    render_html(
        '<section class="lp-section lp-final"><h2>Your next interview starts here.</h2>'
        '<p>Take five minutes to practice, understand your strengths, and discover what to improve.</p>'
        '<p class="lp-support">Personalized questions. Actionable feedback. Better preparation.</p></section>'
    )
    dashboard_button("Start Your Mock Interview →", "landing_final_cta")


# Render the footer and working links to landing sections.
def render_footer():
    year = date.today().year
    render_html(
        '<footer class="lp-section lp-footer"><div class="lp-footer-grid">'
        '<div class="lp-footer-about"><a class="lp-brand" href="#home"><span class="lp-logo">'
        '<svg aria-hidden="true" width="23" height="23" viewBox="0 0 24 24" fill="none" stroke="white" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3h11A2.5 2.5 0 0 1 20 5.5v8a2.5 2.5 0 0 1-2.5 2.5H10l-5 4v-4.2A2.5 2.5 0 0 1 4 13.5z"/><path d="M9 9v2M12 7v6M15 9v2"/></svg>'
        '</span>AI Interviewer</a><p>Personalized AI-powered interview practice for students and job seekers.</p></div>'
        '<div><h3>Product</h3><div class="lp-footer-links"><a href="#how">How It Works</a>'
        '<a href="#modes">Interview Modes</a><a href="#features">Features</a><a href="#faq">FAQ</a></div></div>'
        '<div><h3>Quick access</h3><div class="lp-footer-links"><a href="#home">Back to top ↑</a>'
        '</div></div>'
        f'</div><div class="lp-footer-bottom">© {year} AI Interviewer. All rights reserved.'
        '<span class="lp-credit">Designed and developed by Ravi Yadav</span></div></footer>'
    )
    access = st.columns([1, 1, 2])
    with access[0]:
        dashboard_button("Go to dashboard →", "landing_footer_dashboard")
    with access[1]:
        dashboard_button("Start Mock Interview →", "landing_footer_start")


# Load landing-only styles and render all sections in the requested order.
def render_landing_page():
    css_path = Path(__file__).parent / "assets" / "css" / "landing.css"
    css = css_path.read_text(encoding="utf-8")
    render_html(f"<style>{css}</style><div class='lp-scope-marker' aria-hidden='true'></div>")
    render_header()
    render_hero()
    render_product_highlights()
    render_how_it_works()
    render_interview_modes()
    render_features()
    render_scorecard_preview()
    render_project_recommendation()
    render_faq()
    render_final_cta()
    render_footer()
