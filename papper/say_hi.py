# -*- coding: utf-8 -*-
# say_hi.py — Pepper waves its right arm while saying hello (Kokoro voice on the Mac).
# Usage:  python papper/say_hi.py 50711
import os
import subprocess
import sys
from naoqi import ALProxy

TEXT = "Hi! I am Pepper. Nice to meet you!"
HOST = "127.0.0.1"
PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Right arm joints, angles in radians (0.5 rad is about 30 degrees)
ARM = ["RShoulderPitch", "RShoulderRoll", "RElbowYaw", "RElbowRoll", "RWristYaw", "RHand"]
ARM_UP = [-0.6, -0.5, 1.6, 1.3, -0.5, 1.0]  # Arm raised to the side, elbow bent, hand open
MIN_WAVES = 3


def start_voice(text):
    # Starts Kokoro (Python 3, see voice/speak.py) without waiting for it to finish
    voice = os.path.join(PROJECT, "voice")
    env = dict(os.environ)
    for name in ("PYTHONPATH", "DYLD_LIBRARY_PATH", "VIRTUAL_ENV"):
        env.pop(name, None)  # Keep the Python 2.7 / NAOqi settings out of Python 3
    return subprocess.Popen(["uv", "run", "--project", voice, os.path.join(voice, "speak.py"), text], env=env)


port = int(sys.argv[1])
motion = ALProxy("ALMotion", HOST, port)
tts = ALProxy("ALTextToSpeech", HOST, port)

motion.wakeUp()  # Turns the motors on (needed on a real robot)
start = motion.getAngles(ARM, True)  # Remember the arm pose, to go back to it after

voice = start_voice(TEXT)
tts.post.say(TEXT)  # Shows the text in Choregraphe without waiting

motion.angleInterpolationWithSpeed(ARM, ARM_UP, 0.3)  # Raise the arm (0.3 = 30% of max speed)

# Wave: swing the forearm out and back, at least MIN_WAVES times and until the voice has finished
waves = 0
while waves < MIN_WAVES or voice.poll() is None:
    motion.angleInterpolationWithSpeed("RElbowRoll", 0.5, 0.4)  # Forearm out
    motion.angleInterpolationWithSpeed("RElbowRoll", 1.3, 0.4)  # Forearm back
    waves += 1

voice.wait()
motion.angleInterpolationWithSpeed(ARM, start, 0.3)  # Lower the arm back to where it was
