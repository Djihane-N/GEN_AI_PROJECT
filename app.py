import streamlit as st

from llm import stream_reply
from progress import progress_page
from prompts import MODES, system_prompt
from quiz import quiz_page
from ui import apply_style, hero

# icon, introduction, starter message
ACTIVITIES = {
    "Conversation": ("forum", "Practise everyday English. I correct you gently.", "Let's talk about my school day."),
    "Text correction": ("spellcheck", "Paste your text and learn from each mistake.", "Yesterday I go to school and I eated a apple."),
    "Vocabulary": ("dictionary", "Type a word to get its meaning and examples.", "library"),
    "Exercises": ("edit_note", "Name a topic, answer, then get corrections.", "past simple"),
    "Grammar Coach": ("school", "Ask about a rule, then practise it.", "Explain the Present Perfect"),
    "Writing Assistant": ("stylus_note", "Plan and write a text one step at a time.", "Help me write an email to my teacher"),
        "Reading": ("menu_book", "Read a short text, then answer questions.", "Give me a text about a school trip."),
}

st.set_page_config(page_title="English Buddy", page_icon=":material/school:", layout="centered")
apply_style()
state = st.session_state
state.setdefault("page", "Chat")
state.setdefault("mode", next(iter(MODES)))


MORE = {
    "Conversation": ["What do you do after school?", "Ask me about my family."],
    "Text correction": ["She don't likes math.", "I am going to school yesterday."],
    "Vocabulary": ["homework", "look after"],
    "Exercises": ["comparatives", "much and many"],
    "Grammar Coach": ["When do we use much and many?", "Explain comparative adjectives."],
}

# Writing Assistant stages: tip, instruction for the model, suggestions
STAGES = {
    "Plan": ("Choose a topic, then collect ideas and make an outline.",
             "The student is PLANNING. Give ideas and a short outline only. Do not write the text.",
             ["Give me ideas about my school.", "Outline an email to my teacher."]),
    "Write": ("Write one or two sentences at a time, using your outline.",
              "The student is WRITING. Help with one sentence or paragraph at a time.",
              ["Help me write my first sentence.", "Give me linking words."]),
    "Review": ("Paste your draft. Check the ideas, then grammar and punctuation.",
               "The student wants a REVIEW. Name one strength, then the main mistakes and why.",
               ["Review this: My school is big and I likes it."]),
}


def go(key, value):
    state[key] = value
    state.page = value if key == "page" else "Chat"


def nav(label, icon, key, active):
    st.button(label, icon=f":material/{icon}:", key=f"nav_{label}", width="stretch",
              type="primary" if active else "secondary", on_click=go, args=(key, label))


with st.sidebar:
    st.markdown('<div class="brand">English Buddy</div>', unsafe_allow_html=True)
    for label, icon in (("Chat", "chat"), ("Quiz", "quiz"), ("My Progress", "monitoring")):
        nav(label, icon, "page", state.page == label)
    if state.page == "Chat":
        st.caption("Activities")
        for mode in MODES:
            nav(mode, ACTIVITIES.get(mode, ("chat",))[0], "mode", state.mode == mode)
        with st.expander("Settings"):
            state.temperature = st.slider("Temperature", 0.0, 1.0, state.get("temperature", 0.4))

if state.page == "Quiz":
    quiz_page()
    st.stop()
if state.page == "My Progress":
    progress_page()
    st.stop()

mode = state.mode
_, intro, starter = ACTIVITIES.get(mode, ("chat", "Your English tutor.", "Hello!"))
history = state.setdefault(mode, [])  # one history per activity
hero(mode, intro)


def show(role, content, i):
    with st.container(key=f"msg_{role}_{i}"):
        st.chat_message(role).write(content)


extra = ""
if mode == "Writing Assistant":
    stage = st.radio("Writing step", list(STAGES), horizontal=True, key="stage")
    tip, extra, suggestions = STAGES[stage]
    st.caption(tip)
else:
    suggestions = [starter] + MORE.get(mode, [])

for i, m in enumerate(history):
    show(m["role"], m["content"], i)

clicked = None
welcome = st.empty()
if history:
    st.button("Clear chat", icon=":material/delete:", on_click=history.clear)
else:
    with welcome.container():
        st.markdown("**Hello! What shall we practise?** Pick a question or write your own.")
        for suggestion in suggestions:
            if st.button(suggestion, icon=":material/chat_bubble:", width="stretch"):
                clicked = suggestion

text = st.chat_input("Write in English...") or clicked
if text and text.strip():
    welcome.empty()
    history.append({"role": "user", "content": text})
    show("user", text, len(history) - 1)
    stats = {}
    try:
        with st.container(key=f"msg_assistant_{len(history)}"), st.chat_message("assistant"):
            system = f"{system_prompt(mode)}\n{extra}"
            chunks = stream_reply(system, history, state.get("temperature", 0.4), stats)
            box, answer = st.empty(), ""
            with st.spinner("Your tutor is thinking..."):
                answer = next(chunks, "")
            for chunk in chunks:
                box.markdown(answer + " ▌")
                answer += chunk
            box.markdown(answer)
        history.append({"role": "assistant", "content": answer})
        state.last_stats = stats
        st.rerun()
    except Exception as e:
        history.pop()
        st.error(f"Model unavailable. Check that Ollama is running and gemma3:4b is installed. ({e})")

if history and state.get("last_stats"):
    s = state.last_stats
    st.caption(f"Last reply: {s['tokens']} tokens, {s['tokens_per_s']} tokens/s, {s['total_s']} s")
