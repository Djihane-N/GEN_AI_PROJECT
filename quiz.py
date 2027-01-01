import json
import re
import uuid

import ollama
import streamlit as st

from database import save_attempt
from llm import MODEL
from ui import hero


N_QUESTIONS = 5


# Topic-specific instructions sent to Gemma.
# Gemma generates the questions for ALL topics.
TOPIC_RULES = {
    "Past simple": (
        "Test only the Past Simple tense. "
        "Put the base verb in brackets after the blank. "
        "Every sentence must include a clear finished-past time expression "
        "such as yesterday, last week, or two days ago. "
        "The three options must be forms of the same verb. "
        "Example: She ___ (go) home yesterday."
    ),

    "Comparatives": (
        "Test only comparative adjectives. "
        "Put the base adjective in brackets after the blank. "
        "Every sentence must contain the word 'than'. "
        "The three options must be complete forms of the same adjective. "
        "Only one option must be grammatically correct. "
        "Do not use 'more', 'less' or 'fewer' alone as an option. "
        "Do not confuse comparative forms with superlative forms. "
        "Example: Ali is ___ (tall) than Sami."
    ),

    "Present perfect": (
        "Test only the Present Perfect tense. "
        "Put the base verb in brackets after the blank. "
        "Test the structure have/has + past participle. "
        "Use clear contexts such as already, just, yet, ever, never, "
        "since, for, or a present result. "
        "Do not use finished past-time expressions such as yesterday "
        "or last year. "
        "The three options must be complete verb forms, with only one "
        "grammatically correct answer. "
        "Example: She ___ (finish) her homework already."
    ),
}


# JSON structure required from Gemma.
SCHEMA = {
    "type": "object",
    "properties": {
        "questions": {
            "type": "array",
            "minItems": N_QUESTIONS,
            "maxItems": N_QUESTIONS,
            "items": {
                "type": "object",
                "properties": {
                    "question": {"type": "string"},
                    "options": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 3,
                        "maxItems": 3,
                    },
                    "answer": {"type": "string"},
                    "explanation": {"type": "string"},
                },
                "required": [
                    "question",
                    "options",
                    "answer",
                    "explanation",
                ],
            },
        }
    },
    "required": ["questions"],
}


# Tips displayed by Python after the quiz.
TOPIC_TIPS = {
    "Past simple": (
        "A finished past action takes the past form: "
        "go → went, play → played."
    ),

    "Comparatives": (
        "Short adjectives usually take -er (tall → taller). "
        "Long adjectives usually use 'more' (more difficult)."
    ),

    "Present perfect": (
        "Use have/has + past participle. "
        "He, she and it take 'has'."
    ),
}


GENERIC_RULE = (
    "If the topic is a grammar rule, test only that grammar rule. "
    "If the topic is a vocabulary theme, test vocabulary related to it. "
    "Keep all questions relevant to the requested topic. "
    "The two wrong options must be clearly incorrect."
)


def normalize_topic(text):
    """
    Normalize spaces and match known topics without changing
    the capitalization of custom topics.
    """
    cleaned = " ".join(text.split())

    known_topics = {
        topic.casefold(): topic
        for topic in TOPIC_RULES
    }

    return known_topics.get(cleaned.casefold(), cleaned)


def is_valid(q, topic):
    """
    Check the structure of a question.

    Important:
    This checks the question format, not its grammatical correctness.
    """
    if not isinstance(q, dict):
        return False

    text = q.get("question")
    options = q.get("options")
    answer = q.get("answer")
    explanation = q.get("explanation")

    if not isinstance(text, str) or not text.strip():
        return False

    if not isinstance(options, list) or len(options) != 3:
        return False

    if not all(isinstance(option, str) and option.strip()
               for option in options):
        return False

    if not isinstance(answer, str) or not answer.strip():
        return False

    if not isinstance(explanation, str) or not explanation.strip():
        return False

    # All three options must be different.
    normalized_options = [option.strip().casefold() for option in options]

    if len(set(normalized_options)) != 3:
        return False

    # The correct answer must be one of the options.
    if answer.strip() not in [option.strip() for option in options]:
        return False

    # Exactly one blank is required.
    if len(re.findall(r"_+", text)) != 1:
        return False

    if "Options:" in text:
        return False

    # Tested grammar topics require the base word in brackets.
    if topic in TOPIC_RULES:
        if not re.search(r"\([A-Za-z][A-Za-z -]*\)", text):
            return False

    # Comparative questions must use "than".
    if topic == "Comparatives":
        if not re.search(r"\bthan\b", text, re.IGNORECASE):
            return False

        invalid_options = {"more", "less", "fewer"}

        if any(option.strip().casefold() in invalid_options
               for option in options):
            return False

    return True


def generate_quiz(topic, tries=3):
    """
    Generate all quiz questions using Gemma through Ollama.

    Python only validates the structure and collects unique questions.
    It does not generate the questions or their answer keys.
    """

    topic_instruction = TOPIC_RULES.get(topic, GENERIC_RULE)

    system_prompt = (
        
        "You are a careful English teacher and quiz writer. "
        "You create accurate English questions for B1–B2 students. "
        "Use clear, natural English and school-related contexts. "
        "Every question must have exactly one correct answer. "
        "Never invent incorrect grammar explanations. "
        "Return only JSON matching the required schema."
    )

    user_prompt = f"""
Create exactly {N_QUESTIONS} multiple-choice English questions.

TOPIC: {topic}

TOPIC-SPECIFIC INSTRUCTIONS:
{topic_instruction}

GENERAL REQUIREMENTS:
1. Every question must test the requested topic.
2. Every question must contain exactly one blank: ___
3. Every question must have exactly 3 different options.
4. Only ONE option must be grammatically correct.
5. The "answer" must be an exact copy of the correct option.
6. Every question must have a short and accurate explanation.
7. Do not repeat questions or use nearly identical sentences.
8. Use simple, natural English suitable for B1–B2 students.
9. Use school-related or everyday-life examples.
10. Do not include answers outside the JSON.
11. Do not include Markdown or text before or after the JSON.

Generate the questions now.
"""

    good = {}

    for _ in range(tries):

        response = ollama.chat(
            model=MODEL,
            format=SCHEMA,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            options={"temperature": 0.3},
        )

        try:
            data = json.loads(response.message.content)
            questions = data.get("questions", [])

            if not isinstance(questions, list):
                continue

            for q in questions:

                if not is_valid(q, topic):
                    continue
                q["answer"] = q["answer"].strip()
                q["options"] = [o.strip() for o in q["options"]]

                # Avoid duplicate questions across attempts.
                signature = re.sub(
                    r"\s+",
                    " ",
                    q["question"].strip().casefold(),
                )

                if signature not in good:
                    good[signature] = q

            if len(good) >= N_QUESTIONS:
                return list(good.values())[:N_QUESTIONS]

        except (
            json.JSONDecodeError,
            KeyError,
            TypeError,
            AttributeError,
        ):
            continue

    raise ValueError(
        "Gemma could not produce five valid questions. Try again."
    )


def score_quiz(questions, answers):
    """Calculate the score using Python, without the LLM."""

    correct = sum(
        answer == question["answer"]
        for question, answer in zip(questions, answers)
    )

    total = len(questions)

    return correct, total, round(100 * correct / total)


def new_quiz(topic, questions, practice=False):
    st.session_state.quiz = {
        "id": uuid.uuid4().hex,
        "topic": topic,
        "questions": questions,
        "answers": [None] * len(questions),
        "current": 0,
        "submitted": False,
        "practice": practice,
    }


def show_results(quiz):

    questions = quiz["questions"]
    answers = quiz["answers"]

    correct, total, percent = score_quiz(questions, answers)

    st.metric("Your score", f"{correct}/{total} ({percent}%)")
    st.progress(percent / 100)

    if percent >= 80:
        st.success(
            "Great work. You are ready for a new topic.",
            icon=":material/trophy:",
        )

    elif percent >= 60:
        st.info(
            "Good effort. Review your mistakes, then retry.",
            icon=":material/thumb_up:",
        )

    else:
        st.warning(
            "Read the rule below, then try again.",
            icon=":material/menu_book:",
        )

    if quiz["practice"]:
        st.caption("Practice retry: not saved in My Progress.")

    if correct < total and quiz["topic"] in TOPIC_TIPS:
        st.markdown(
            f"**Rule to remember:** {TOPIC_TIPS[quiz['topic']]}"
        )

    only_wrong = st.toggle(
        "Show only my mistakes",
        key=f"wrong_{quiz['id']}",
    )

    for i, (q, answer) in enumerate(zip(questions, answers)):

        right_answer = answer == q["answer"]

        if right_answer and only_wrong:
            continue

        lines = [f"**{i + 1}. {q['question']}**"]

        for option in q["options"]:

            if option == q["answer"]:
                label = (
                    " (your answer)"
                    if option == answer
                    else " (correct answer)"
                )

                lines.append(f"✓ **{option}**{label}")

            elif option == answer:
                lines.append(f"✗ ~~{option}~~ (your answer)")

            else:
                lines.append(option)

        if not right_answer:
            lines.append(f"Why: {q['explanation']}")

        (st.success if right_answer else st.error)(
            "  \n".join(lines)
        )

    left, right = st.columns(2)

    left.button(
        "Retry this quiz",
        on_click=new_quiz,
        args=(quiz["topic"], questions, True),
        width="stretch",
    )

    right.button(
        "Take another quiz",
        type="primary",
        width="stretch",
        on_click=lambda: st.session_state.pop("quiz"),
    )


def quiz_page():

    hero(
        "Quiz",
        "Five questions, one at a time. You see the answers after you submit.",
    )

    quiz = st.session_state.get("quiz")

    if not quiz:

        topic = st.text_input(
            "Topic",
            key="quiz_topic",
            max_chars=60,
            placeholder="Past simple, articles, food, school...",
        )

        if st.button("Generate quiz", type="primary"):

            topic = normalize_topic(topic)

            if not topic:
                st.warning("Write a topic first.")
                return

            try:
                with st.spinner("Gemma is writing your questions..."):
                    questions = generate_quiz(topic)

                new_quiz(topic, questions)
                st.rerun()

            except Exception as e:
                st.error(f"Could not create the quiz. ({e})")

        return

    if quiz["submitted"]:
        show_results(quiz)
        return

    i = quiz["current"]
    total = len(quiz["questions"])

    q = quiz["questions"][i]
    answers = quiz["answers"]

    st.progress(
        (i + 1) / total,
        text=f"{quiz['topic']}: question {i + 1} of {total}",
    )

    with st.container(key="card"):

        saved = (
            q["options"].index(answers[i])
            if answers[i]
            else None
        )

        answers[i] = st.radio(
            q["question"],
            q["options"],
            index=saved,
            key=f"{quiz['id']}_{i}",
        )

    back, forward = st.columns(2)

    if back.button(
        "Back",
        disabled=i == 0,
        width="stretch",
    ):
        quiz["current"] -= 1
        st.rerun()

    last = i == total - 1

    if forward.button(
        "Submit answers" if last else "Next question",
        type="primary",
        disabled=answers[i] is None,
        width="stretch",
    ):

        if last:

            if not quiz["practice"]:
                save_attempt(
                    quiz["topic"],
                    quiz["questions"],
                    answers,
                )

            quiz["submitted"] = True

        else:
            quiz["current"] += 1

        st.rerun()