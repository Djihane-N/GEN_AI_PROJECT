
import sys
from pathlib import Path

import ollama

from llm import MAX_HISTORY, MODEL
from prompts import system_prompt

model = sys.argv[1] if len(sys.argv) > 1 else MODEL
out = Path(f"bench_{model.replace(':', '_')}.txt")
lines = []


def log(line=""):
    print(line, flush=True)
    lines.append(line)
    out.write_text("\n".join(lines), encoding="utf-8")


def ask(mode, text, temperature=0.4, history=()):
    messages = [{"role": "system", "content": system_prompt(mode)}, *history,
                {"role": "user", "content": text}]
    r = ollama.chat(model=model, messages=messages, options={"temperature": temperature})
    return {"time": r.total_duration / 1e9,
            "tokens": r.eval_count,
            "speed": r.eval_count / r.eval_duration * 1e9,
            "text": r.message.content}


def mean(results, key):
    return sum(r[key] for r in results) / len(results)


log(f"# Benchmark: {model}")
ask("Conversation", "Hello")  # loads the model, not counted

log("\n## 1. Response time (5 runs each)")
log("| Activity | Mean time (s) | Min | Max | Mean tokens | Tokens/s |")
log("|---|---|---|---|---|---|")
for mode, text in [("Conversation", "What did you do at school today?"),
                   ("Text correction", "Yesterday I go to school and I eated a apple."),
                   ("Vocabulary", "library")]:
    rs = [ask(mode, text) for _ in range(5)]
    times = [r["time"] for r in rs]
    log(f"| {mode} | {mean(rs, 'time'):.1f} | {min(times):.1f} | {max(times):.1f} "
        f"| {mean(rs, 'tokens'):.0f} | {mean(rs, 'speed'):.1f} |")

log("\n## 2. Memory used by the loaded model (ollama ps)")
for m in ollama.ps().models:
    total, gpu = m.size / 1e9, (m.size_vram or 0) / 1e9
    log(f"{m.model}: total {total:.2f} GB, GPU {gpu:.2f} GB, RAM {total - gpu:.2f} GB")

log("\n## 3. Temperature (3 runs each)")
samples = []
log("| Temperature | Different answers | Mean tokens | Mean time (s) |")
log("|---|---|---|---|")
for t in (0.0, 0.4, 1.0):
    rs = [ask("Vocabulary", "library", temperature=t) for _ in range(3)]
    log(f"| {t} | {len({r['text'] for r in rs})}/3 | {mean(rs, 'tokens'):.0f} | {mean(rs, 'time'):.1f} |")
    samples += [f"\n--- temperature {t} ---\n{r['text']}" for r in rs]

log("\n## 4. History length")
log("| Previous messages | Time (s) | Tokens | Tokens/s |")
log("|---|---|---|---|")
pair = [{"role": "user", "content": "Tell me about your favourite school subject."},
        {"role": "assistant", "content": "I like English because we can read stories and talk "
                                         "with friends. Which subject do you like?"}]
for n in (0, 4, MAX_HISTORY):
    r = ask("Conversation", "I like science.", history=pair * (n // 2))
    log(f"| {n} | {r['time']:.1f} | {r['tokens']} | {r['speed']:.1f} |")

log("\n## Answers to check by hand")
log("".join(samples))