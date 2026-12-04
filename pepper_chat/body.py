# body.py — Pepper's body: connects to the robot with qi and plays gestures in the background.

import math
import random
import re
import subprocess
import sys
import threading
import time

import qi

from . import settings

# Arm joints, angles in radians (0.5 rad is about 30 degrees). Poses are for the right arm;
# mirror() turns a right-arm pose into the same pose for the left arm.
ARM = ["RShoulderPitch", "RShoulderRoll", "RElbowYaw", "RElbowRoll", "RWristYaw", "RHand"]
LEFT_ARM = ["L" + joint[1:] for joint in ARM]
ARMS = ARM + LEFT_ARM
HEAD = ["HeadYaw", "HeadPitch"]  # Pepper's head turns and nods, but can't tilt to the side
HEAD_DOWN, HEAD_UP = 0.44, -0.7  # How far HeadPitch can go

ARM_UP = [-0.6, -0.5, 1.6, 1.3, -0.5, 1.0]  # Wave: raised to the side, elbow bent, hand open
CHIN = [0.2, -0.2, 0.6, 1.55, 0.5, 0.3]  # Think: hand in front of the chin
EXPLAIN = [0.9, -0.25, 1.2, 1.0, 1.4, 0.8]  # Talk: forearm forward, palm up
SHRUG = [1.0, -0.6, 1.6, 0.9, 1.6, 1.0]  # Shrug: arms out to the side, palms up
CHEER = [-0.6, -0.35, 1.5, 0.5, 0.0, 1.0]  # Happy: arms up
CHEST = [0.9, -0.01, 1.0, 1.5, 0.0, 0.8]  # "Me": hand in front of the chest
THANKS = [0.79, -0.15, 1.6, 0.2, 1.4, 1.0]  # "Thank you": arm raised 45 degrees, nearly straight, open palm up
SAD = [1.65, -0.02, 1.4, 0.3, 0.0, 0.1]  # Sad: arms hanging close to the body, a little forward, hands closed


def mirror(pose: list[float]) -> list[float]:
    # Right-arm pose -> left-arm pose (the roll and yaw joints turn the other way)
    pitch, roll, elbow_yaw, elbow_roll, wrist, hand = pose
    return [pitch, -roll, -elbow_yaw, -elbow_roll, -wrist, hand]


def gray(level: float) -> int:
    # 0.0-1.0 -> a white light that bright, as 0xRRGGBB
    value = int(255 * level)
    return value << 16 | value << 8 | value


def find_virtual_robot_port() -> int | None:
    # Choregraphe gives its virtual robot a random port each start, so look it up:
    # the port the virtual robot's program (naoqi-bin) is listening on
    try:
        out = subprocess.run(["lsof", "-nP", "-a", "-c", "naoqi-bin", "-iTCP", "-sTCP:LISTEN"],
                             capture_output=True, text=True).stdout
    except FileNotFoundError:
        return None
    ports = re.findall(r":(\d+) \(LISTEN\)", out)
    return int(ports[0]) if ports else None


def port_from_args() -> int:
    # No number: PORT from settings.py, or (if that is None) the virtual robot's port, found automatically
    if len(sys.argv) > 1:
        return int(sys.argv[1])
    if settings.PORT:
        return settings.PORT
    port = find_virtual_robot_port() if settings.HOST == "127.0.0.1" else None
    if not port:
        raise SystemExit("Can't find the virtual robot. Open Choregraphe and connect to the virtual robot first.")
    print(f"Found the virtual robot on port {port}")
    return port


class Body:
    def __init__(self, port: int | None = None):
        port = port or port_from_args()
        self.session = qi.Session()
        try:
            self.session.connect(f"tcp://{settings.HOST}:{port}")
        except RuntimeError:
            raise SystemExit(
                f"Can't reach Pepper at {settings.HOST}:{port}.\n"
                "Is Choregraphe open and connected to the virtual robot? Check the port in\n"
                f"Choregraphe > Edit > Preferences > Virtual robot, then run again with it: "
                f"uv run {sys.argv[0]} <port>"
            )
        self.motion = self.session.service("ALMotion")
        self.tts = self.session.service("ALTextToSpeech")
        self.leds = self.session.service("ALLeds") if settings.EYE_LIGHTS else None
        self.motion.wakeUp()  # Motors on (needed on a real robot)
        self.rest_arms = self.motion.getAngles(ARMS, True)  # Starting pose, to go back to
        self.rest_arm = self.rest_arms[:6]  # Right arm only
        self.rest_head = self.motion.getAngles(HEAD, True)
        self.rest_hip = self.motion.getAngles("HipPitch", True)[0]

        # One movement at a time runs in the background, so Pepper can talk or listen meanwhile.
        # A "mood" (listening, thinking) lasts until something else starts; a gesture plays once.
        self._thread: threading.Thread | None = None
        self._stop = threading.Event()  # Set = the running mood should end
        self._mood: str | None = None
        self.hearing_you = False  # True while you're talking (Pepper nods along)
        self._eyes = "normal"
        self._flicker: threading.Thread | None = None

    def show(self, text: str) -> None:
        # Shows the words in Choregraphe's Robot view, without waiting
        if settings.SHOW_TEXT_ON_ROBOT:
            self.tts.say(text, _async=True)

    # ---------- What to do now (each returns right away; the movement runs in the background) ----------

    def gesture(self, name: str) -> None:
        # Plays a gesture once: "wave", "nod", "shake", "explain", "right_hand", "left_hand",
        # "shrug", "happy", "me", "thanks", "spin", "sad". Ends a mood first. Skipped if another gesture is still running.
        if self._busy() and not self._mood:
            return
        self._run(getattr(self, "_" + name))

    def listen(self) -> None:
        # Looks up at you with blue eyes. When heard_you() is called, nods along while you talk.
        self.hearing_you = False
        self.eyes("listen")
        if self._mood != "listen" or not self._busy():
            self._run(self._listening, mood="listen")

    def heard_you(self) -> None:
        # You started talking
        self.hearing_you = True

    def think(self) -> None:
        # Hand to chin, looks up and away, purple eyes: while the AI writes the reply
        self.eyes("think")
        self._run(self._thinking, mood="think")

    def talking(self) -> None:
        # Eyes flicker like they go with the voice
        self.eyes("talk")

    def relax(self) -> None:
        # Ends listening or thinking, and goes back to the starting pose
        if self._mood:
            self._run(None, mood="relax")

    def wait(self) -> None:
        # Waits until the current gesture has finished
        if self._thread:
            self._thread.join()

    def close(self) -> None:
        # Finishes the gesture, then goes back to the starting pose
        self._stop.set()
        self.wait()
        self.eyes("normal")
        self.motion.angleInterpolationWithSpeed(ARMS + HEAD + ["HipPitch"],
                                                self.rest_arms + self.rest_head + [self.rest_hip], 0.3)

    # ---------- Eyes (on a real Pepper; Choregraphe may not show them) ----------

    def eyes(self, mode: str) -> None:
        # "normal", "listen", "think" = a color from settings.EYE_COLORS; "talk" = flickering white
        if not self.leds:
            return
        self._eyes = mode
        if mode == "talk":
            if not (self._flicker and self._flicker.is_alive()):
                self._flicker = threading.Thread(target=self._flickering, daemon=True)
                self._flicker.start()
        else:
            self.leds.fadeRGB("FaceLeds", settings.EYE_COLORS[mode], 0.3, _async=True)

    def _flickering(self) -> None:
        while self._eyes == "talk":
            self.leds.fadeRGB("FaceLeds", gray(random.uniform(0.3, 1.0)), 0.08)
            time.sleep(0.04)
        self.leds.fadeRGB("FaceLeds", settings.EYE_COLORS[self._eyes], 0.3)  # The color of what comes next

    # ---------- Running movements in the background ----------

    def _busy(self) -> bool:
        return bool(self._thread and self._thread.is_alive())

    def _run(self, move, mood: str | None = None) -> None:
        # Ends the running mood, then starts `move` once the previous movement has finished
        self._stop.set()
        stop = self._stop = threading.Event()
        previous = self._thread

        def run():
            if previous:
                previous.join()
            if move and not stop.is_set():  # Not replaced while waiting
                move(stop) if mood else move()

        self._mood = mood
        self._thread = threading.Thread(target=run, daemon=True)
        self._thread.start()

    def _move(self, joints, angles, speed: float = 0.3) -> None:
        # Speeds are a fraction of the motors' top speed
        self.motion.angleInterpolationWithSpeed(joints, angles, speed)

    def _arms_back(self, speed: float = 0.3) -> None:
        self._move(ARMS, self.rest_arms, speed)

    # ---------- Moods: they last until stop is set ----------

    def _listening(self, stop: threading.Event) -> None:
        yaw, pitch = self.rest_head
        look = max(pitch - 0.15, HEAD_UP)  # A little up, at your face
        self._move("HeadPitch", look, 0.2)
        side = 1
        while not stop.wait(1.0):
            if self.hearing_you:  # Small "mm-hm" nod (about 15 degrees), turning a little to one side then the other
                self._move(HEAD, [yaw + 0.08 * side, min(look + 0.27, HEAD_DOWN)], 0.4)
                self._move("HeadPitch", look, 0.4)
                side = -side
        self._move(HEAD, self.rest_head, 0.3)

    def _thinking(self, stop: threading.Event) -> None:
        yaw, pitch = self.rest_head
        self._move(ARM + HEAD, CHIN + [yaw + 0.3, max(pitch - 0.25, HEAD_UP)], 0.25)
        stop.wait()
        self._move(ARM + HEAD, self.rest_arm + self.rest_head, 0.3)

    # ---------- Gestures: they play once ----------

    def _wave(self) -> None:
        self._move(ARM, ARM_UP)  # Raise the arm
        for _ in range(3):
            self._move("RElbowRoll", 0.5, 0.4)  # Forearm out
            self._move("RElbowRoll", 1.3, 0.4)  # Forearm back
        self._move(ARM, self.rest_arm)  # Lower the arm

    def _nod(self) -> None:
        pitch = self.rest_head[1]
        down = min(pitch + 0.45, HEAD_DOWN)  # About 25 degrees down
        up = max(pitch - 0.15, HEAD_UP)  # A little up
        for _ in range(3):
            self._move("HeadPitch", down, 0.5)
            self._move("HeadPitch", up, 0.5)
        self._move("HeadPitch", pitch)

    def _shake(self) -> None:
        yaw = self.rest_head[0]
        for _ in range(2):
            self._move("HeadYaw", yaw + 0.3)  # Left
            self._move("HeadYaw", yaw - 0.3)  # Right
        self._move("HeadYaw", yaw)

    def _explain(self) -> None:
        # Both hands forward, palms up, with two small beats
        self._move(ARMS, EXPLAIN + mirror(EXPLAIN), 0.25)
        for _ in range(2):
            self._move(["RElbowRoll", "LElbowRoll"], [0.7, -0.7], 0.25)
            self._move(["RElbowRoll", "LElbowRoll"], [1.0, -1.0], 0.25)
        self._arms_back(0.25)

    def _right_hand(self) -> None:
        # One hand forward while talking
        self._move(ARM, EXPLAIN, 0.25)
        self._move("RElbowRoll", 0.7, 0.2)
        self._move("RElbowRoll", 1.0, 0.2)
        self._move(ARM, self.rest_arm, 0.25)

    def _left_hand(self) -> None:
        self._move(LEFT_ARM, mirror(EXPLAIN), 0.25)
        self._move("LElbowRoll", -0.7, 0.2)
        self._move("LElbowRoll", -1.0, 0.2)
        self._move(LEFT_ARM, self.rest_arms[6:], 0.25)

    def _shrug(self) -> None:
        # Arms out, palms up, head down a little: "I don't know"
        pitch = self.rest_head[1]
        self._move(ARMS + ["HeadPitch"], SHRUG + mirror(SHRUG) + [min(pitch + 0.2, HEAD_DOWN)], 0.4)
        time.sleep(0.6)
        self._move(ARMS + ["HeadPitch"], self.rest_arms + [pitch])

    def _happy(self) -> None:
        # Both arms up, with a little shake: "Yay!"
        self._move(ARMS + ["HeadPitch"], CHEER + mirror(CHEER) + [max(self.rest_head[1] - 0.2, HEAD_UP)], 0.4)
        for _ in range(2):
            self._move(["RElbowRoll", "LElbowRoll"], [0.9, -0.9], 0.5)
            self._move(["RElbowRoll", "LElbowRoll"], [0.5, -0.5], 0.5)
        self._move(ARMS + ["HeadPitch"], self.rest_arms + [self.rest_head[1]])

    def _me(self) -> None:
        # Hand to the chest: "I'm Pepper"
        self._move(ARM, CHEST)
        time.sleep(0.8)
        self._move(ARM, self.rest_arm)

    def _sad(self) -> None:
        # Head down, arms hanging, hands closed, a slight lean forward, dim blue eyes; everything slow
        pitch = self.rest_head[1]
        self.eyes("sad")
        self._move(ARMS + ["HeadPitch", "HipPitch"], SAD + mirror(SAD) + [HEAD_DOWN, self.rest_hip - 0.15], 0.1)
        time.sleep(1.5)
        self._move(ARMS + ["HeadPitch", "HipPitch"], self.rest_arms + [pitch, self.rest_hip], 0.15)
        if self._eyes == "sad":  # Nothing else changed the eyes meanwhile
            self.eyes("normal")

    def _spin(self) -> None:
        # Turns a full circle on the wheels, in two halves, and ends up facing you again
        for _ in range(2):
            self.motion.moveTo(0.0, 0.0, math.pi)

    def _thanks(self) -> None:
        # One hand raised 45 degrees, palm up: "Thank you"
        self._move(ARM, THANKS)
        time.sleep(0.8)
        self._move(ARM, self.rest_arm)
