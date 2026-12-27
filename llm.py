import ollama

MODEL = "gemma3:4b"
MAX_HISTORY = 10  # limits the context size

def stream_reply(system, history, temperature, stats):
    messages = [{"role": "system", "content": system}] + history[-MAX_HISTORY:]
    for chunk in ollama.chat(model=MODEL, messages=messages, stream=True,
                             options={"temperature": temperature}):
        yield chunk.message.content
        if chunk.done and chunk.eval_duration:
            stats["tokens"] = chunk.eval_count
            stats["tokens_per_s"] = round(chunk.eval_count / chunk.eval_duration * 1e9, 1)
            stats["total_s"] = round(chunk.total_duration / 1e9, 1)