import pandas as pd
import streamlit as st

from database import get_attempts, get_mistakes
from ui import hero

LOW_SCORE = 60  # below this, an attempt counts as weak


def summarize(attempts):
    """Compute the dashboard numbers from saved attempts (no LLM)."""
    df = pd.DataFrame(attempts)
    df["topic"] = df["topic"].str.strip().str.capitalize()  # "past simple" == "Past simple"
    topics = df.groupby("topic").agg(
        attempts=("score_percentage", "size"),
        average=("score_percentage", "mean"),
        latest=("score_percentage", "last"),
        weak=("score_percentage", lambda s: int((s < LOW_SCORE).sum())),
    )
    topics["average"] = topics["average"].round().astype(int)
    # revise: weak at least twice AND the latest result is still below 80
    revise = topics[(topics["weak"] >= 2) & (topics["latest"] < 80)].index.tolist()
    return df, topics.drop(columns="weak"), revise


def suggestion(df, revise):
    if revise:
        return f"Review '{revise[0]}' with Grammar Coach, then take a new quiz."
    last = df.iloc[-1]
    if last["score_percentage"] < 80:
        return f"Take another quiz on '{last['topic']}'."
    return "Good work. Try a new topic."


def practise(topic):
    st.session_state.page = "Quiz"
    st.session_state.quiz_topic = topic
    st.session_state.pop("quiz", None)


def progress_page():
    hero("My Progress", "Your real quiz results, saved on this computer.")
    attempts = get_attempts()
    if not attempts:
        st.info("No results yet. Open Quiz and finish one to see your progress.")
        return

    df, topics, revise = summarize(attempts)
    scores = df["score_percentage"]
    cols = st.columns(4)
    for col, (label, value) in zip(cols, [("Quizzes", len(df)), ("Average", f"{scores.mean():.0f}%"),
                                          ("Latest", f"{scores.iloc[-1]}%"), ("Best", f"{scores.max()}%")]):
        col.metric(label, value)

    st.info("Next: " + suggestion(df, revise), icon=":material/lightbulb:")
    st.subheader("Score over attempts")
    chart = df[["score_percentage"]].set_axis(range(1, len(df) + 1))
    st.line_chart(chart, x_label="Attempt", y_label="Score (%)", color="#835D6A")

    st.subheader("Topics")
    if len(topics) > 1 and topics["average"].nunique() > 1:
        left, right = st.columns(2)
        left.metric("Strongest topic", topics["average"].idxmax())
        right.metric("Weakest topic", topics["average"].idxmin())
    for name, row in topics.sort_values("average").iterrows():
        avg = int(row["average"])
        level = "Strength" if avg >= 80 else "Getting there" if avg >= LOW_SCORE else "Needs practice"
        left, right = st.columns([4, 1], vertical_alignment="bottom")
        left.progress(avg / 100, text=f"**{name}**: {avg}%, {level.lower()} ({int(row['attempts'])} quizzes)")
        right.button("Practise", key=f"practise_{name}", on_click=practise, args=(name,), width="stretch")
    if revise:
        st.warning("To revise: " + ", ".join(revise))

    mistakes = get_mistakes()
    if mistakes:
        st.subheader("Mistake notebook")
        for question, given, correct in mistakes:
            with st.expander(question):
                st.markdown(f"You wrote ~~{given}~~. Correct: **{correct}**")
