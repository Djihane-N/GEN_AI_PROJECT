import streamlit as st
from llm import stream_reply
from prompts import MODES, system_prompt

st.title("English learning assistant")
mode = st.sidebar.radio("Activity", list(MODES))
temperature = st.sidebar.slider("Temperature", 0.0, 1.0, 0.4)

# one history per activity
history = st.session_state.setdefault(mode, [])
if st.sidebar.button("Clear chat"):
    history.clear()

for m in history:
    st.chat_message(m["role"]).write(m["content"])

text = st.chat_input("Write in English...")
if text and text.strip():
    history.append({"role": "user", "content": text})
    st.chat_message("user").write(text)
    stats = {}
    try:
        with st.chat_message("assistant"):
            answer = st.write_stream(stream_reply(system_prompt(mode), history, temperature, stats))
        history.append({"role": "assistant", "content": answer})
        if stats:
            st.caption(f"{stats['tokens']} tokens, {stats['tokens_per_s']} tokens/s, {stats['total_s']} s")
    except Exception as e:
        history.pop()
        st.error(f"Model unavailable. Check that Ollama is running and gemma3:4b is installed. ({e})")