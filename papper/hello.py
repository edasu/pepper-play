# -*- coding: utf-8 -*-
import subprocess
import sys
from naoqi import ALProxy

TEXT = "Hello, I am Pepper"
HOST = "127.0.0.1"

port = int(sys.argv[1])
tts = ALProxy("ALTextToSpeech", HOST, port)
tts.say(TEXT)

# The virtual robot in Choregraphe only shows the text and makes no sound,
# so on the local simulator also speak it with the Mac's own voice.
if HOST == "127.0.0.1" and sys.platform == "darwin":
    subprocess.call(["say", TEXT])
