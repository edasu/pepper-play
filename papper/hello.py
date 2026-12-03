# -*- coding: utf-8 -*-
import os
import subprocess
import sys
from naoqi import ALProxy

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TEXT = "Hello, I am Pepper"
HOST = "127.0.0.1"

port = int(sys.argv[1])
tts = ALProxy("ALTextToSpeech", HOST, port)
tts.say(TEXT)

# The virtual robot in Choregraphe only shows the text and makes no sound,
# so on the local simulator also speak it on the Mac with Kokoro (Python 3,
# run by uv in voice/). If that fails, fall back to the Mac's built-in voice.
if HOST == "127.0.0.1" and sys.platform == "darwin":
    voice = os.path.join(PROJECT, "voice")
    env = dict(os.environ)
    for name in ("PYTHONPATH", "DYLD_LIBRARY_PATH", "VIRTUAL_ENV"):
        env.pop(name, None)  # Keep the Python 2.7 / NAOqi settings out of Python 3
    code = subprocess.call(["uv", "run", "--project", voice, os.path.join(voice, "speak.py"), TEXT], env=env)
    if code != 0:
        subprocess.call(["say", TEXT])
