"""
Phishing Awareness Trainer
CS + Psychology/Education interdisciplinary project

A simple, free-to-run Streamlit app that shows users simulated emails,
asks them to classify each as phishing or legitimate, and tracks their
accuracy and which "red flag" categories they tend to miss.

Run locally with:
    streamlit run app.py
"""

import json
import random
import uuid
from collections import Counter

import streamlit as st
import pandas as pd

import db

# ---------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------

st.set_page_config(page_title="Phishing Awareness Trainer", page_icon="🎣", layout="centered")

db.init_db()

with open("data/emails.json", "r", encoding="utf-8") as f:
    ALL_EMAILS = json.load(f)

FLAG_LABELS = {
    "urgency": "Urgency / time pressure",
    "mismatched_domain": "Sender domain doesn't match",
    "generic_greeting": "Generic greeting (not your name)",
    "suspicious_link": "Suspicious / unfamiliar link",
    "threat_intimidation": "Threat or intimidation",
    "too_good_to_be_true": "Too good to be true",
    "credential_request": "Asks for password / bank details",
    "spelling_grammar": "Spelling or grammar mistakes",
}

# ---------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------

if "page" not in st.session_state:
    st.session_state.page = "start"
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())[:8]
if "round_index" not in st.session_state:
    st.session_state.round_index = 0
if "email_order" not in st.session_state:
    st.session_state.email_order = []
if "score" not in st.session_state:
    st.session_state.score = 0
if "answered_this_round" not in st.session_state:
    st.session_state.answered_this_round = False
if "last_result" not in st.session_state:
    st.session_state.last_result = None
if "username" not in st.session_state:
    st.session_state.username = ""

TOTAL_ROUNDS = 10  # keep a session short - 10 emails per playthrough


def start_session(username, num_rounds=TOTAL_ROUNDS):
    st.session_state.username = username
    st.session_state.session_id = str(uuid.uuid4())[:8]
    order = list(range(len(ALL_EMAILS)))
    random.shuffle(order)
    st.session_state.email_order = order[:num_rounds]
    st.session_state.round_index = 0
    st.session_state.score = 0
    st.session_state.answered_this_round = False
    st.session_state.last_result = None
    st.session_state.page = "play"


def submit_answer(user_label, selected_flags):
    idx = st.session_state.email_order[st.session_state.round_index]
    email = ALL_EMAILS[idx]
    actual_label = "phishing" if email["is_phishing"] else "legit"
    correct = user_label == actual_label

    db.log_attempt(
        username=st.session_state.username,
        session_id=st.session_state.session_id,
        round_number=st.session_state.round_index + 1,
        email_id=email["id"],
        actual_label=actual_label,
        user_label=user_label,
        correct=correct,
        selected_flags=selected_flags,
        actual_flags=email["red_flags"],
    )

    if correct:
        st.session_state.score += 1

    st.session_state.answered_this_round = True
    st.session_state.last_result = {
        "correct": correct,
        "actual_label": actual_label,
        "explanation": email["explanation"],
        "actual_flags": email["red_flags"],
        "selected_flags": selected_flags,
    }


def next_round():
    st.session_state.round_index += 1
    st.session_state.answered_this_round = False
    st.session_state.last_result = None
    if st.session_state.round_index >= len(st.session_state.email_order):
        st.session_state.page = "results"


# ---------------------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------------------

st.sidebar.title("🎣 Phishing Trainer")
nav = st.sidebar.radio("Go to", ["Play", "Dashboard", "About"], index=0)

if nav == "Dashboard":
    st.session_state.page = "dashboard"
elif nav == "About":
    st.session_state.page = "about"
elif nav == "Play" and st.session_state.page in ("dashboard", "about"):
    st.session_state.page = "start" if not st.session_state.username else "play"

# ---------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------

def render_start():
    st.title("🎣 Phishing Awareness Trainer")
    st.write(
        "You'll see 10 simulated emails, one at a time. For each one, decide "
        "whether it's **phishing** or **legitimate**. If you think it's phishing, "
        "flag the clues you noticed. You'll get instant feedback and a summary "
        "at the end."
    )
    username = st.text_input("Enter your name to begin", value=st.session_state.username)
    if st.button("Start", type="primary", disabled=not username.strip()):
        start_session(username.strip())
        st.rerun()


def render_email_card(email):
    st.markdown(
        f"""
<div style="border:1px solid #ddd; border-radius:8px; padding:16px; background-color:#fafafa;">
<b>From:</b> {email['sender_name']} &lt;{email['sender_email']}&gt;<br>
<b>Subject:</b> {email['subject']}<br>
<hr style="margin:8px 0;">
<div style="white-space:pre-wrap; font-family: Georgia, serif;">{email['body']}</div>
</div>
""",
        unsafe_allow_html=True,
    )


def render_play():
    total = len(st.session_state.email_order)
    round_num = st.session_state.round_index

    if round_num >= total:
        st.session_state.page = "results"
        st.rerun()
        return

    idx = st.session_state.email_order[round_num]
    email = ALL_EMAILS[idx]

    st.progress(round_num / total, text=f"Email {round_num + 1} of {total}")
    st.subheader(f"Round {round_num + 1}")
    render_email_card(email)

    if not st.session_state.answered_this_round:
        st.write("")
        col1, col2 = st.columns(2)
        choice = st.radio("Is this email phishing or legitimate?", ["phishing", "legit"], horizontal=True, index=None, format_func=lambda x: "🚩 Phishing" if x == "phishing" else "✅ Legitimate")

        selected_flags = []
        if choice == "phishing":
            selected_flags = st.multiselect(
                "Which red flags do you notice? (select all that apply)",
                options=list(FLAG_LABELS.keys()),
                format_func=lambda k: FLAG_LABELS[k],
            )

        if st.button("Submit answer", type="primary", disabled=choice is None):
            submit_answer(choice, selected_flags)
            st.rerun()

    else:
        result = st.session_state.last_result
        if result["correct"]:
            st.success("Correct!")
        else:
            st.error(f"Not quite - this email was actually **{result['actual_label']}**.")

        st.write(result["explanation"])

        if result["actual_flags"]:
            st.write("**Actual red flags in this email:**")
            for flag in result["actual_flags"]:
                hit = flag in result["selected_flags"]
                marker = "✅" if hit else "➕"
                st.write(f"{marker} {FLAG_LABELS.get(flag, flag)}")

        st.write("")
        st.metric("Current score", f"{st.session_state.score} / {round_num + 1}")

        label = "See results" if round_num + 1 >= total else "Next email"
        if st.button(label, type="primary"):
            next_round()
            st.rerun()


def render_results():
    total = len(st.session_state.email_order)
    st.title("Session complete!")
    st.metric("Final score", f"{st.session_state.score} / {total}")

    accuracy = st.session_state.score / total if total else 0
    if accuracy >= 0.8:
        st.success("Great job - you're spotting phishing attempts reliably.")
    elif accuracy >= 0.5:
        st.warning("Decent start - a few red flags are still slipping past you.")
    else:
        st.error("This is exactly why security awareness training matters - keep practicing.")

    history = db.get_session_summary(st.session_state.session_id)
    if history:
        df = pd.DataFrame(history)
        st.write("### Accuracy over this session")
        df["round_number"] = df["round_number"].astype(int)
        st.line_chart(df.set_index("round_number")["correct"])

        st.write("### Red flags you missed most")
        missed = Counter()
        for row in history:
            if row["correct"] == 0 and row["actual_label"] == "phishing":
                actual = set(f for f in row["actual_flags"].split(",") if f)
                selected = set(f for f in row["selected_flags"].split(",") if f)
                for f in actual - selected:
                    missed[FLAG_LABELS.get(f, f)] += 1
        if missed:
            missed_df = pd.DataFrame(sorted(missed.items(), key=lambda x: -x[1]), columns=["Red flag", "Times missed"])
            st.bar_chart(missed_df.set_index("Red flag"))
        else:
            st.write("No missed red flags recorded - nice work.")

    if st.button("Play again"):
        st.session_state.page = "start"
        st.rerun()


def render_dashboard():
    st.title("📊 Dashboard - All sessions")
    st.write("Aggregate stats across everyone who has used this trainer.")

    data = db.get_all_attempts()
    if not data:
        st.info("No attempts recorded yet. Play a round first.")
        return

    df = pd.DataFrame(data)
    total_attempts = len(df)
    accuracy = df["correct"].mean() * 100

    col1, col2, col3 = st.columns(3)
    col1.metric("Total answers logged", total_attempts)
    col2.metric("Overall accuracy", f"{accuracy:.1f}%")
    col3.metric("Unique users", df["username"].nunique())

    st.write("### Accuracy by user")
    by_user = df.groupby("username")["correct"].mean().sort_values(ascending=False) * 100
    st.bar_chart(by_user)

    st.write("### Most commonly missed red flags (all users)")
    missed = Counter()
    for _, row in df.iterrows():
        if row["correct"] == 0 and row["actual_label"] == "phishing":
            actual = set(f for f in str(row["actual_flags"]).split(",") if f)
            selected = set(f for f in str(row["selected_flags"]).split(",") if f)
            for f in actual - selected:
                missed[FLAG_LABELS.get(f, f)] += 1
    if missed:
        missed_df = pd.DataFrame(sorted(missed.items(), key=lambda x: -x[1]), columns=["Red flag", "Times missed"])
        st.bar_chart(missed_df.set_index("Red flag"))
    else:
        st.write("No missed red flags recorded yet.")

    with st.expander("Raw data"):
        st.dataframe(df)


def render_about():
    st.title("About this project")
    st.write(
        """
**Phishing Awareness Trainer** is an interdisciplinary project combining
**Computer Science** (the web app, database, and data visualization) with
**Psychology / Security Education** (why phishing emails work, and how
targeted practice improves detection).

Every email in this trainer is a hand-written simulation - no real phishing
content, no external API calls, no data leaves your machine. All data is
stored locally in a SQLite file (`trainer.db`).

See the project's technical documentation for the full write-up of the
psychology behind each red flag category, system architecture, and testing
approach.
"""
    )


if st.session_state.page == "start":
    render_start()
elif st.session_state.page == "play":
    render_play()
elif st.session_state.page == "results":
    render_results()
elif st.session_state.page == "dashboard":
    render_dashboard()
elif st.session_state.page == "about":
    render_about()
