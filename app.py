import html
import time
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from ai_helpers import make_questions, score_interview
from avatar import create_interviewer, get_conversation_text, get_minutes_left
from auth_pages import render_auth_page
from landing_page import render_landing_page
from utils import clean_one_line, read_resume


# Configure the page once for the whole app.
st.set_page_config(page_title="AI Interviewer", layout="centered")

RAM_AVATAR = str(Path(__file__).parent / "assets" / "ram-avatar.svg")
USER_AVATAR = str(Path(__file__).parent / "assets" / "user-avatar.svg")


# Clear all session values and return to the welcome screen.
def reset_session():
    is_authenticated = st.session_state.get("is_authenticated", False)
    user_email = st.session_state.get("user_email")
    demo_mode = st.session_state.get("demo_mode", False)
    st.session_state.clear()
    st.session_state["step"] = "name"
    st.session_state["chat"] = []
    st.session_state["app_page"] = "interview"
    if is_authenticated:
        st.session_state["is_authenticated"] = True
        st.session_state["user_email"] = user_email
    if demo_mode:
        st.session_state["demo_mode"] = True
    st.rerun()


# Initialise session memory and the first usage check exactly once.
def initialise_session():
    if "step" not in st.session_state:
        st.session_state["step"] = "name"
        st.session_state["chat"] = []
    if "chat" not in st.session_state:
        st.session_state["chat"] = []
    if st.session_state["step"] == "name" and not st.session_state["chat"]:
        st.session_state["chat"].append({"who": "assistant", "text": "Hi! What's your name?"})
    if "displayed_chat_count" not in st.session_state:
        st.session_state["displayed_chat_count"] = 0
    if "minutes_left" not in st.session_state:
        st.session_state["minutes_left"] = None
        try:
            with st.spinner("Checking free avatar minutes..."):
                st.session_state["minutes_left"] = get_minutes_left()
        except Exception:
            st.session_state["minutes_left"] = None


# Show the title and free-minutes line shared by the welcome flow.
def show_header():
    st.title("AI Interviewer")
    st.caption("Practise a real interview with an AI video interviewer. It takes about 5 minutes.")
    minutes = st.session_state.get("minutes_left")
    if isinstance(minutes, int):
        st.caption(f"Free avatar minutes left this month: {minutes}")
        if minutes < 2:
            st.warning("The free avatar minutes for this month are used up. You can still practise in Text mode.")
    else:
        st.caption("Free avatar minutes left this month: unknown")


# Show Ram's typing indicator briefly before displaying a new chat response.
def show_typing_indicator():
    placeholder = st.empty()
    with placeholder.container():
        with st.chat_message("Ram", avatar=RAM_AVATAR):
            st.markdown(
                '<span class="ram-typing">Ram is typing'
                '<span class="ram-typing-dots"><i></i><i></i><i></i></span></span>',
                unsafe_allow_html=True,
            )
    time.sleep(1.25)
    placeholder.empty()


# Render saved conversation bubbles and animate only messages not yet shown.
def show_chat():
    messages = st.session_state.get("chat", [])
    displayed = min(st.session_state.get("displayed_chat_count", 0), len(messages))
    for index in range(displayed, len(messages)):
        message = messages[index]
        if message["who"] == "assistant":
            show_typing_indicator()
            with st.chat_message("Ram", avatar=RAM_AVATAR):
                st.write(message["text"])
        else:
            with st.chat_message("You", avatar=USER_AVATAR):
                st.write(message["text"])
        st.session_state["displayed_chat_count"] = index + 1


# Show account controls in a polished top bar instead of a sidebar.
def show_dashboard_topbar():
    css_path = Path(__file__).parent / "assets" / "css" / "dashboard.css"
    css = css_path.read_text(encoding="utf-8")
    st.markdown(
        f"<style>{css}</style><div class='dashboard-scope-marker' aria-hidden='true'></div>",
        unsafe_allow_html=True,
    )
    brand, account, home, restart, signout = st.columns([1.7, 1.35, 0.9, 0.85, 0.8])
    with brand:
        st.markdown(
            '<div class="dashboard-brand"><span class="dashboard-logo">'
            '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" '
            'stroke="white" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3h11A2.5 2.5 0 0 1 20 5.5v8a2.5 2.5 0 0 1-2.5 2.5H10l-5 4v-4.2A2.5 2.5 0 0 1 4 13.5z"/>'
            '<path d="M9 9v2M12 7v6M15 9v2"/></svg></span>AI Interviewer</div>',
            unsafe_allow_html=True,
        )
    with account:
        label = "Demo session" if st.session_state.get("demo_mode") else st.session_state.get("user_email", "Account")
        st.markdown(
            f'<div class="dashboard-account">{html.escape(str(label))}</div>',
            unsafe_allow_html=True,
        )
    with home:
        if st.button("Home", key="dashboard_home", use_container_width=True):
            st.session_state["app_page"] = "landing"
            st.session_state["demo_mode"] = False
            st.rerun()
    with restart:
        if st.button("Start over", key="dashboard_reset", use_container_width=True):
            reset_session()
    with signout:
        if st.session_state.get("is_authenticated"):
            if st.button("Sign out", key="dashboard_signout", use_container_width=True):
                st.session_state.clear()
                st.session_state["app_page"] = "landing"
                st.rerun()


# Display the welcome and collect the user's name.
def show_name_screen():
    show_header()
    show_chat()
    submitted_name = st.chat_input("Type your name and press Enter")
    if submitted_name is not None:
        if not submitted_name.strip():
            st.error("Please type your name so I know what to call you.")
            return
        st.session_state["name"] = clean_one_line(submitted_name, 40)
        st.session_state["chat"].append({"who": "user", "text": st.session_state["name"]})
        st.session_state["chat"].append({
            "who": "assistant",
            "text": f"Nice to meet you, {st.session_state['name']}! Which role are you applying for?",
        })
        st.session_state["step"] = "role"
        st.rerun()


# Display the role prompt and collect the target role.
def show_role_screen():
    show_header()
    show_chat()
    st.caption("For example: AI Engineer, Software Developer")
    submitted_role = st.chat_input("Type the role, for example AI Engineer")
    if submitted_role is not None:
        if not submitted_role.strip():
            st.error("Please type the role you are applying for.")
            return
        st.session_state["role"] = clean_one_line(submitted_role, 60)
        st.session_state["chat"].append({"who": "user", "text": st.session_state["role"]})
        st.session_state["chat"].append({"who": "assistant", "text": "Great. Please upload your resume as a PDF."})
        st.session_state["step"] = "resume"
        st.rerun()


# Render the resume uploader and turn PDF text into three questions.
def show_resume_screen():
    show_header()
    show_chat()
    uploaded = st.file_uploader(
        "Upload your resume (PDF only, up to 5 MB)",
        type=["pdf"],
    )
    continue_button = st.button("Continue", disabled=uploaded is None, use_container_width=True)
    st.caption("Your resume text is sent to an AI service to write your questions. This app does not store it anywhere.")

    if continue_button:
        try:
            with st.spinner("Reading your resume..."):
                resume_text = read_resume(uploaded)
            st.session_state["resume_text"] = resume_text
        except Exception as error:
            st.error(str(error))
            return

        try:
            with st.spinner("Writing your interview questions..."):
                questions = make_questions(
                    st.session_state["role"],
                    st.session_state["resume_text"],
                )
            st.session_state["questions"] = questions
            st.session_state["chat"].append({
                "who": "assistant",
                "text": f"Your 3 questions are ready, {st.session_state['name']}.",
            })
            st.session_state["chat"].append({
                "who": "assistant",
                "text": "How would you like to take the interview?",
            })
            st.session_state["step"] = "choose"
            st.rerun()
        except Exception as error:
            st.error(str(error))
            if st.button("Try again"):
                try:
                    with st.spinner("Writing your interview questions..."):
                        questions = make_questions(
                            st.session_state["role"],
                            st.session_state["resume_text"],
                        )
                    st.session_state["questions"] = questions
                    st.session_state["chat"].append({
                        "who": "assistant",
                        "text": f"Your 3 questions are ready, {st.session_state['name']}.",
                    })
                    st.session_state["chat"].append({
                        "who": "assistant",
                        "text": "How would you like to take the interview?",
                    })
                    st.session_state["step"] = "choose"
                    st.rerun()
                except Exception as retry_error:
                    st.error(str(retry_error))


# Offer video and text modes and create the avatar when requested.
def show_choose_screen():
    show_header()
    show_chat()
    video_column, text_column = st.columns(2)
    minutes = st.session_state.get("minutes_left")
    low_minutes = isinstance(minutes, int) and minutes < 2

    with video_column:
        video_disabled = low_minutes
        if st.button(
            "Start video interview",
            disabled=video_disabled,
            use_container_width=True,
            type="primary",
        ):
            try:
                with st.spinner("Getting your video interviewer ready..."):
                    agent_id = create_interviewer(
                        st.session_state["name"],
                        st.session_state["role"],
                        st.session_state["questions"],
                    )
                st.session_state["agent_id"] = agent_id
                st.session_state["mode"] = "video"
                st.session_state["step"] = "video"
                st.rerun()
            except Exception as error:
                st.error(str(error))
        st.caption("Uses up to 2 free avatar minutes. Allow your microphone when the browser asks.")
        if low_minutes:
            st.warning("The free avatar minutes for this month are used up. You can still practise in Text mode.")

    with text_column:
        if st.button("Use text mode", use_container_width=True):
            st.session_state["mode"] = "text"
            st.session_state["step"] = "text"
            st.rerun()
        st.caption("Same 3 questions, but you type your answers.")


# Embed the Beyond Presence interviewer in the app.
def show_video_screen():
    st.title(f"Your interview, {st.session_state.get('name', '')}")
    st.write(
        "Allow your microphone when your browser asks. The interviewer will greet you and ask 3 short "
        "questions, one at a time. Speak your answer, then wait for the next question. The interview "
        "lasts about 90 seconds and ends by itself after at most 2 minutes."
    )
    agent_id = st.session_state["agent_id"]
    frame = (
        f'<iframe src="https://bey.chat/{agent_id}" '
        'allow="camera; microphone; fullscreen" allowfullscreen '
        'style="width:100%; height:600px; border:none; border-radius:12px;"></iframe>'
    )
    components.html(frame, height=620)
    st.link_button(
        "Video not showing? Open it in a new tab",
        f"https://bey.chat/{agent_id}",
        use_container_width=True,
    )
    if st.button("I finished the interview", use_container_width=True, type="primary"):
        st.session_state["step"] = "scoring"
        st.rerun()


# Collect three typed answers and move to scoring.
def show_text_screen():
    st.title(f"Text interview for {st.session_state['role']}")
    st.write("Answer each question in a few sentences.")
    answers = []
    for index, question in enumerate(st.session_state["questions"], start=1):
        st.markdown(f"**Question {index} of 3: {question}**")
        answer = st.text_area(
            "Type your answer here",
            key=f"text_answer_{index}",
            height=150,
            label_visibility="collapsed",
        )
        answers.append(answer)

    if st.button("Submit my answers", use_container_width=True, type="primary"):
        if not any(answer.strip() for answer in answers):
            st.error("Please answer at least one question before submitting.")
            return
        st.session_state["answers"] = [answer.strip() for answer in answers]
        st.session_state["step"] = "scoring"
        st.rerun()


# Format text answers into the same conversation shape used for scoring.
def format_text_answers():
    lines = []
    for index, (question, answer) in enumerate(
        zip(st.session_state["questions"], st.session_state["answers"]),
        start=1,
    ):
        lines.append(f"Question {index}: {question}")
        lines.append(f"Answer {index}: {answer}")
    return "\n".join(lines)


# Collect a video transcript or score typed answers.
def show_scoring_screen():
    conversation = ""
    if st.session_state.get("mode") == "video":
        try:
            with st.spinner("Collecting what was said in your interview..."):
                conversation = get_conversation_text(st.session_state["agent_id"])
        except Exception as error:
            message = str(error)
            st.error(message)
            try_again, text_mode = st.columns(2)
            with try_again:
                if "I didn't hear any answers" in message:
                    if st.button("Try the video interview again", use_container_width=True):
                        st.session_state["step"] = "choose"
                        st.rerun()
                elif st.button("Try again", use_container_width=True):
                    st.rerun()
            with text_mode:
                if st.button("Use text mode", use_container_width=True):
                    st.session_state["mode"] = "text"
                    st.session_state["step"] = "text"
                    st.rerun()
            return
    else:
        conversation = format_text_answers()

    try:
        with st.spinner("Scoring your answers..."):
            result = score_interview(
                st.session_state["role"],
                st.session_state["resume_text"],
                st.session_state["questions"],
                conversation,
            )
        st.session_state["result"] = result
        st.session_state["conversation_text"] = conversation
        st.session_state["step"] = "scorecard"
        st.rerun()
    except Exception as error:
        st.error(str(error))
        if st.button("Try again", use_container_width=True):
            st.rerun()


# Show the final scorecard and permit a complete restart.
def show_scorecard_screen():
    st.title("Your interview scorecard")
    st.caption(f"{st.session_state['name']} · {st.session_state['role']}")

    result = st.session_state["result"]
    left, right = st.columns(2)
    with left:
        st.metric("Interview score", f"{result['interview_score']} / 100")
    with right:
        st.metric("Resume fit for this role", f"{result['resume_fit_percent']}%")

    st.subheader("How you did, question by question")
    for index, answer in enumerate(result["answers"], start=1):
        title = f"Q{index}: {answer['question']}  ·  {answer['score']}/10"
        with st.expander(title):
            st.markdown("**What you said:**")
            st.write(answer["summary"])
            st.markdown("**What was missing:**")
            if answer["missing"]:
                for point in answer["missing"]:
                    st.write(f"- {point}")
            else:
                st.write("Nothing important was missing.")

    st.subheader("Skills missing from your resume")
    for skill in result["missing_skills"]:
        st.write(f"- {skill}")

    st.subheader("One project to add to your resume")
    st.markdown(
        f'<div style="background-color:#EFF6FF;border:1px solid #DBEAFE;'
        f'border-radius:12px;padding:16px;color:#0F172A;">'
        f'{html.escape(str(result["project_idea"]))}</div>',
        unsafe_allow_html=True,
    )
    if st.button("Start a new interview", use_container_width=True, type="primary"):
        reset_session()


# Initialise state, render the top bar, and route to the active screen.
def main():
    page = st.session_state.get("app_page", "landing")
    is_authenticated = st.session_state.get("is_authenticated", False)
    demo_mode = st.session_state.get("demo_mode", False)
    if page == "landing":
        render_landing_page()
        return
    if page == "auth":
        if not is_authenticated and not demo_mode:
            render_auth_page()
            return
        page = "interview"
        st.session_state["app_page"] = "interview"
    if page != "interview":
        st.session_state["app_page"] = "landing"
        render_landing_page()
        return
    if not is_authenticated and not demo_mode:
        st.session_state["app_page"] = "auth"
        st.session_state["auth_view"] = "login"
        render_auth_page()
        return
    initialise_session()
    show_dashboard_topbar()
    step = st.session_state["step"]
    if step == "name":
        show_name_screen()
    elif step == "role":
        show_role_screen()
    elif step == "resume":
        show_resume_screen()
    elif step == "choose":
        show_choose_screen()
    elif step == "video":
        show_video_screen()
    elif step == "text":
        show_text_screen()
    elif step == "scoring":
        show_scoring_screen()
    elif step == "scorecard":
        show_scorecard_screen()
    else:
        st.session_state["step"] = "name"
        st.rerun()


main()
