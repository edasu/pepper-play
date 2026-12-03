# body.py — Pepper's body: connects to the robot with qi and plays gestures in the background.

import re
import subprocess
import sys
import threading

import qi

from . import settings

# Right arm joints, angles in radians (0.5 rad is about 30 degrees)
ARM = ["RShoulderPitch", "RShoulderRoll", "RElbowYaw", "RElbowRoll", "RWristYaw", "RHand"]
ARM_UP = [-0.6, -0.5, 1.6, 1.3, -0.5, 1.0]  # Raised to the side, elbow bent, hand open
HEAD = ["HeadYaw", "HeadPitch"]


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
        self.motion.wakeUp()  # Motors on (needed on a real robot)
        self.rest_arm = self.motion.getAngles(ARM, True)  # Starting pose, to go back to
        self.rest_head = self.motion.getAngles(HEAD, True)
        self._thread: threading.Thread | None = None

    def show(self, text: str) -> None:
        # Shows the words in Choregraphe's Robot view, without waiting
        if settings.SHOW_TEXT_ON_ROBOT:
            self.tts.say(text, _async=True)

    def gesture(self, name: str) -> None:
        # Starts a gesture in the background, so Pepper can talk at the same time.
        # Skipped if another gesture is still running.
        if self._thread and self._thread.is_alive():
            return
        moves = {"wave": self._wave, "nod": self._nod, "shake": self._shake}
        self._thread = threading.Thread(target=moves[name], daemon=True)
        self._thread.start()

    def wait(self) -> None:
        # Waits until the current gesture has finished
        if self._thread:
            self._thread.join()

    def close(self) -> None:
        # Finishes the gesture, then goes back to the starting pose
        self.wait()
        self.motion.angleInterpolationWithSpeed(ARM + HEAD, self.rest_arm + self.rest_head, 0.3)

    # ---------- Gestures (speeds are a fraction of the motors' top speed) ----------

    def _wave(self) -> None:
        move = self.motion.angleInterpolationWithSpeed
        move(ARM, ARM_UP, 0.3)  # Raise the arm
        for _ in range(3):
            move("RElbowRoll", 0.5, 0.4)  # Forearm out
            move("RElbowRoll", 1.3, 0.4)  # Forearm back
        move(ARM, self.rest_arm, 0.3)  # Lower the arm

    def _nod(self) -> None:
        pitch = self.rest_head[1]
        down = min(pitch + 0.45, 0.6)  # About 25 degrees down (the head can't go past 0.63)
        up = max(pitch - 0.15, -0.7)  # A little up (the head can't go past -0.7)
        for _ in range(3):
            self.motion.angleInterpolationWithSpeed("HeadPitch", down, 0.5)  # Down
            self.motion.angleInterpolationWithSpeed("HeadPitch", up, 0.5)  # Up
        self.motion.angleInterpolationWithSpeed("HeadPitch", pitch, 0.3)

    def _shake(self) -> None:
        yaw = self.rest_head[0]
        for _ in range(2):
            self.motion.angleInterpolationWithSpeed("HeadYaw", yaw + 0.3, 0.3)  # Left
            self.motion.angleInterpolationWithSpeed("HeadYaw", yaw - 0.3, 0.3)  # Right
        self.motion.angleInterpolationWithSpeed("HeadYaw", yaw, 0.3)
