# say_hi.py — Pepper waves its right arm while saying hi.
# Usage:  uv run pepper/say_hi.py [port]
from pepper_chat.body import Body
from pepper_chat.voice import Voice

TEXT = "Hi! I am Pepper. Nice to meet you!"

body = Body()
voice = Voice(warm_up=False) # Don't warm up the voice, because we want to start talking right away.

audio = voice.prepare(TEXT, cache=True)  # Make the audio first, so voice and wave start together
body.gesture("wave")  # Waves in the background...
body.show(TEXT)
voice.play(audio)  # ...while talking
voice.wait()
body.close()  # Waits for the wave to finish, then back to the start pose
