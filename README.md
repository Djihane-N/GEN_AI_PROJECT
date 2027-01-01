# English Buddy

A local LLM-based English learning assistant for Algerian middle-school learners (B1–B2).
It runs **gemma3:4b** on your own computer through **Ollama**, with a **Streamlit** interface.

## Features

| Area | What it does |
|---|---|
| Conversation | Short exchanges with gentle corrections |
| Text correction | Corrected text with explanations |
| Vocabulary | Meaning, part of speech, examples, synonyms |
| Exercises | Practice on a chosen topic |
| Grammar Coach | Rule, examples, mini-practice |
| Writing Assistant | Plan, Write, Review |
| Reading | Short text with comprehension questions |
| Quiz | Five AI-generated questions on any topic |
| My Progress | Scores, charts, topics to revise, mistake notebook |

## Requirements

- Python 3
- [Ollama](https://ollama.com), installed and running
- The `gemma3:4b` model

## Installation

```bash
git clone https://github.com/Djihane-N/GEN_AI_PROJECT.git
cd GEN_AI_PROJECT
ollama pull gemma3:4b
pip install streamlit ollama pandas
```

## Run

From the project folder:

```bash
python -m streamlit run app.py
```

Then open <http://localhost:8501>.

## How the quiz works

1. The learner types a topic.
2. Gemma generates the questions and the answer key.
3. Python checks their structure and calculates the score.
4. SQLite saves the attempt in `progress.db`. Retries are not saved.

## Project structure

```text
├── app.py              # Navigation and chat
├── llm.py              # Ollama calls and streaming
├── prompts.py          # Tutor instructions
├── quiz.py             # Quiz generation and scoring
├── database.py         # SQLite storage
├── progress.py         # Progress dashboard
├── ui.py               # Styling
├── test_all.py         # Smoke tests
├── benchmark.py        # Performance measurements
└── .streamlit/
    └── config.toml     # Theme
```

## Tests

With Ollama running:

```bash
python test_all.py
```

Results are written to `test_report.txt`. A `PASS` means no runtime error; it does not check that the English is correct.

## Performance

With Ollama running:

```bash
python benchmark.py              # gemma3:4b
python benchmark.py phi4-mini    # comparison (ollama pull phi4-mini first)
```

Measured on an Intel i7-1185G7 with 32 GB RAM, CPU only: gemma3:4b generates about 10.6 tokens/s and uses 2.89 GB when loaded. Details are in [the report](English_Buddy_Report.pdf).

## Limitations

- The model can give wrong explanations or quiz answers. Check important content with a teacher.
- Quiz generation can take several minutes, and may fail for some topics.
- Chat history is not kept after the session ends.
- There are no user accounts.

## Authors

Tasnim BAGHA and Djihane NACERALLAH
Module: Generative AI. Instructor: Brahimi Said. University of 8 May 1945, Guelma, 2026–2027.