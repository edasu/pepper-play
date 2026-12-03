# hello.py — Pepper says hello (text in Choregraphe, Kokoro voice on the Mac).
# Usage:  uv run pepper/hello.py [port]
from pepper_chat.body import Body
from pepper_chat.voice import Voice

TEXT = "Hello, I am Pepper"

body = Body()  # Connects to Pepper (port from the command line, or settings.py)
voice = Voice(warm_up=False)  # Only one sentence, so skip the warm-up

body.show(TEXT)
voice.say(TEXT)
