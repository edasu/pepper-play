# settings.py — Everything you might want to change, in one place.

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # The pepper-play folder


# ---------------------- Robot (Pepper) ----------------------

HOST = "127.0.0.1"  # Virtual robot on this Mac; a real Pepper's IP address otherwise
PORT = None  # None = find the virtual robot's port by itself (it changes each start).
SHOW_TEXT_ON_ROBOT = True  # Shows Pepper's words in Choregraphe. Set False on a real Pepper, or it speaks twice

# Eye lights (Pepper's mouth can't move, so the eyes show what Pepper is doing). Colors are 0xRRGGBB.
EYE_LIGHTS = True
EYE_COLORS = {"normal": 0xFFFFFF, "listen": 0x0080FF, "think": 0xA040FF, "sad": 0x102850}  # White, blue, purple, dim blue; talking = flickering

# Hand gestures while talking: the chance (0 to 1) that a sentence gets one, when no word gesture fits
TALK_GESTURE_CHANCE = 0.6
TALK_GESTURES = ("explain", "right_hand", "left_hand")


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
- Your body moves by itself when it fits (you wave, nod, shake your head, shrug, cheer, look sad, turn around and talk
  with your hands), so never say you can't."""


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
                 "no,": "shake", "no.": "shake", "nope": "shake", "not really": "shake",
                 "i don't know": "shrug", "not sure": "shrug", "maybe": "shrug", "who knows": "shrug",
                 "great": "happy", "awesome": "happy", "amazing": "happy", "wonderful": "happy", "yay": "happy",
                 "thank you": "thanks", "thanks": "thanks",
                 "i'm pepper": "me", "i am pepper": "me", "my name": "me", "i'm a robot": "me", "me too": "me",
                 "oh no": "sad", "that's sad": "sad", "so sad": "sad", "aww": "sad", "i'm sorry to hear": "sad"}

# When YOU say one of these, Pepper does the gesture right away
MOVE_COMMANDS = {"wave": "wave", "say hi": "wave", "say hello": "wave", "nod": "nod", "shake your head": "shake",
                 "shrug": "shrug", "turn around": "spin", "spin": "spin", "cheer": "happy", "dance": "happy",
                 "sad": "sad", "cry": "sad"}

GOODBYE_WORDS = ("bye", "goodbye")  # End the chat anywhere in a sentence ("Okay, bye Pepper!")
QUIT_WORDS = ("quit", "exit", "stop")  # End the chat only when said alone ("Stop.")
