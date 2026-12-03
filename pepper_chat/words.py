import re

from . import settings


def words_of(text: str) -> list[str]:
    # "Bye, Pepper!" -> ["bye", "pepper"]  (lowercase, no punctuation)
    return re.findall(r"[a-z']+", text.lower())


def wants_to_quit(text: str) -> bool:
    words = words_of(text)
    said_goodbye = any(word in settings.GOODBYE_WORDS for word in words)
    said_only_stop = len(words) == 1 and words[0] in settings.QUIT_WORDS
    return said_goodbye or said_only_stop


def _find(table: dict, text: str) -> str | None:
    # The gesture for the first phrase from the table found in the text, or None
    lower = text.lower().replace("’", "'")
    found = []
    for phrase, gesture in table.items():
        match = re.search(r"(?<![a-z'])" + re.escape(phrase) + r"(?![a-z])", lower)
        if match:
            found.append((match.start(), gesture))
    return min(found)[1] if found else None


def word_gesture(text: str) -> str | None:
    # What Pepper says: "Oh yes, I love that!" -> "nod"
    return _find(settings.WORD_GESTURES, text)


def asked_for_move(text: str) -> str | None:
    # What you say: "Pepper, can you wave?" -> "wave"
    return _find(settings.MOVE_COMMANDS, text)
