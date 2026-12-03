# settings.py — Everything you might want to change, in one place.

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # The pepper-play folder


# ---------------------- Robot (Pepper) ----------------------

HOST = "127.0.0.1"  # Virtual robot on this Mac; a real Pepper's IP address otherwise
PORT = None  # None = find the virtual robot's port by itself (it changes each start).
SHOW_TEXT_ON_ROBOT = True  # Shows Pepper's words in Choregraphe. Set False on a real Pepper, or it speaks twice


# ---------------------- Voice (Kokoro) ----------------------

# Female English voices (am_ / bm_ = male voices):
#   American: af_alloy, af_aoede, af_bella, af_heart, af_jessica, af_kore, af_nicole, af_nova, af_river, af_sarah, af_sky
#   British:  bf_alice, bf_emma, bf_isabella, bf_lily
VOICE = "bf_emma"
PITCH = 1.0  # 1.0 = normal; higher = higher voice, lower = deeper
SPEED = 1.0  # Lower = slower

KOKORO_MODEL = ROOT / "models/kokoro-v1.0.onnx"  # Linked from the Reachy project, to save space
KOKORO_VOICES = ROOT / "models/voices-v1.0.bin"
VOICE_CACHE = ROOT / ".voice_cache"  # Saved audio for fixed phrases, so they play instantly


# ---------------------- Brain (Ollama) ----------------------

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"  # Any model downloaded with `ollama pull <name>`
MAX_REPLY_SENTENCES = 3  # Pepper stops after this many sentences

SYSTEM_PROMPT = """You are Pepper, a friendly humanoid robot about 1.2 meters tall,
with a head, two arms with hands, a tablet on your chest, and wheels instead of legs.
You are warm, curious and kind. You are having a casual spoken conversation, so:
- Reply in 1 to 3 short sentences, like a real person chatting, and often end with a short question.
- Never use emojis, markdown, lists, or asterisks, because your words are read aloud.
- Never describe your actions (no "*waves*", no "(nods)"). Only write the words you say out loud.
- You cannot see anything right now. If asked what you see, say your cameras are not switched on yet.
- Your body waves, nods and shakes its head by itself when it fits, so never say you can't."""


# ---------------------- Ears (Whisper + the Mac's microphone) ----------------------

INPUT_MODE = "voice"  # "voice" = talk into the Mac's microphone, "text" = type
WHISPER_MODEL = "base.en"  # "tiny.en" = faster, "small.en" = more accurate (downloaded on first run)
MIC_RATE = 16000  # Whisper expects 16 kHz audio
SILENCE_SECONDS = 0.8  # How long you must be quiet before Pepper answers
MAX_RECORD_SECONDS = 15


# ---------------------- Words ----------------------

GREETING = "Hi! I'm Pepper. It's so nice to meet you. How are you today?"
GOODBYE = "Bye bye! It was lovely talking with you. See you soon!"  # Said when you say bye, then the chat ends

# When Pepper SAYS one of these, it does the gesture ("Hello!" -> wave)
WORD_GESTURES = {"hello": "wave", "hi": "wave", "hey": "wave", "bye": "wave", "goodbye": "wave",
                 "yes": "nod", "yeah": "nod", "of course": "nod", "sure": "nod", "exactly": "nod",
                 "no,": "shake", "no.": "shake", "nope": "shake", "not really": "shake"}

# When YOU say one of these, Pepper does the gesture right away
MOVE_COMMANDS = {"wave": "wave", "say hi": "wave", "say hello": "wave", "nod": "nod", "shake your head": "shake"}

GOODBYE_WORDS = ("bye", "goodbye")  # End the chat anywhere in a sentence ("Okay, bye Pepper!")
QUIT_WORDS = ("quit", "exit", "stop")  # End the chat only when said alone ("Stop.")
