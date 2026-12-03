# -*- coding: utf-8 -*-
import sys
from naoqi import ALProxy

port = int(sys.argv[1])
tts = ALProxy("ALTextToSpeech", "127.0.0.1", port)
tts.say("Hello, I am Pepper")
