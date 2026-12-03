# brain.py — Pepper's brain: Ollama (a local AI) writes the replies, one sentence at a time.

import json
import re
import urllib.error
import urllib.request

from . import settings


def _request(body: dict) -> urllib.request.Request:
    return urllib.request.Request(settings.OLLAMA_URL, data=json.dumps(body).encode(),
                                  headers={"Content-Type": "application/json"})


def warm_up() -> None:
    # Loads the model now and keeps it in memory for 30 min, so the first reply isn't slow
    try:
        urllib.request.urlopen(_request({"model": settings.MODEL, "messages": [], "keep_alive": "30m"}), timeout=120).read()
    except urllib.error.URLError:
        pass  # chat.py explains the problem if Ollama is really missing


def clean_for_speech(text: str) -> str:
    # Removes things that shouldn't be read aloud: *actions*, (actions), [tags], stray * and extra spaces
    text = re.sub(r"\*[^*]*\*|\([^)]*\)|\[[^\]]*\]|\*", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def reply_sentences(messages: list[dict]):
    # Streams the reply from Ollama and yields it one sentence at a time, as soon as each one is complete,
    # so Pepper can start talking before the whole reply is written
    body = {"model": settings.MODEL, "messages": messages, "stream": True, "keep_alive": "30m"}
    buffer = ""
    with urllib.request.urlopen(_request(body), timeout=120) as response:
        for line in response:
            buffer += json.loads(line).get("message", {}).get("content", "")
            # Split after . ! or ? but not after "..." ("Hmm... let me see" is one sentence)
            *sentences, buffer = re.split(r"(?<!\.\.)(?<=[.!?])\s+", buffer)
            for sentence in sentences:
                if clean_for_speech(sentence):
                    yield clean_for_speech(sentence)
    if clean_for_speech(buffer):
        yield clean_for_speech(buffer)
