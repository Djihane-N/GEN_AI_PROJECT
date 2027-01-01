"""Run from the project folder:  python test_all.py   (Ollama must be running)."""
import tempfile
import time
import traceback
from pathlib import Path

from streamlit.testing.v1 import AppTest

import database
from prompts import MODES

database.DB_PATH = Path(tempfile.mkdtemp()) / "test.db"  # your progress.db is not touched
INPUTS = {
    "Conversation": "Hello, how are you?",
    "Text correction": "Yesterday I go to school and I eated a apple.",
    "Vocabulary": "library",
    "Exercises": "past simple",
    "Grammar Coach": "Explain the Present Perfect",
    "Writing Assistant": "Help me write an email to my teacher",
    "Reading": "school trip",
}
report = []


def log(line):
    print(line, flush=True)
    report.append(line)
    Path("test_report.txt").write_text("\n".join(report), encoding="utf-8")


def button(at, label):
    return next(b for b in at.button if b.key == f"nav_{label}" or b.label == label)


def check(name, test):
    start = time.time()
    try:
        at = AppTest.from_file("app.py", default_timeout=900).run()
        detail = test(at) or ""
        assert not at.exception, at.exception[0].message
        log(f"PASS  {name} ({time.time() - start:.0f}s)\n{detail}")
    except Exception:
        log(f"FAIL  {name}\n{traceback.format_exc(limit=3)}")


def chat(mode):
    def test(at):
        button(at, mode).click().run()
        at.chat_input[0].set_value(INPUTS.get(mode, "Hello")).run()
        assert not at.error, at.error[0].value
        history = at.session_state[mode]
        assert len(history) == 2 and history[1]["content"].strip(), "no reply"
        return history[1]["content"] + "\n"
    return test


def quiz(topic):
    def test(at):
        button(at, "Quiz").click().run()
        at.text_input[0].set_value(topic).run()
        button(at, "Generate quiz").click().run()
        assert not at.error, at.error[0].value
        questions = at.session_state["quiz"]["questions"]
        for i, q in enumerate(questions):
            at.radio[0].set_value(q["answer"]).run()
            button(at, "Submit answers" if i == len(questions) - 1 else "Next question").click().run()
        assert at.metric[0].value.startswith("5/5"), at.metric[0].value
        return "".join(f"  {q['question']} {q['options']} -> {q['answer']}\n" for q in questions)
    return test


def progress(at):
    button(at, "My Progress").click().run()
    assert at.metric, "no statistics (all quizzes failed?)"
    return f"  Quizzes saved: {at.metric[0].value}\n"


for mode in MODES:
    check(f"Chat: {mode}", chat(mode))
for topic in ("Past simple", "Comparatives", "Present perfect", "School subjects"):
    check(f"Quiz: {topic}", quiz(topic))
check("My Progress", progress)
log("Done. Send me test_report.txt")
