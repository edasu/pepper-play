# speak.py — Says text out loud with Kokoro (Python 3; hello.py calls it).
# Usage:  uv run --project voice voice/speak.py "Hello, I am Pepper"

import logging
import sys
from pathlib import Path

import sounddevice as sd  # Plays audio
from kokoro_onnx import Kokoro  # Offline text-to-speech

# ---------- Settings ----------
VOICE = "af_sky"  # af_ = American, bf_ = British (e.g. "af_sky", "bf_lily")
PITCH = 1.0  # 1.0 = normal; higher = higher voice, lower = deeper
SPEED = 1.0  # Lower = slower

MODELS = Path(__file__).parent / "models"  # Kokoro files (linked from the Reachy project) to save space in the repo

logging.getLogger("phonemizer").setLevel(logging.ERROR)  # Hide a harmless warning


def main() -> None:
    text = " ".join(sys.argv[1:]) or "Hello, I am Pepper"  # Text from the command line
    kokoro = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))  # Load voice (slow part)
    lang = "en-gb" if VOICE.startswith("b") else "en-us"  # British or American pronunciation
    # Pitch trick: make speech at SPEED / PITCH, then play PITCH times faster
    samples, rate = kokoro.create(text, voice=VOICE, speed=SPEED / PITCH, lang=lang)
    sd.play(samples, int(rate * PITCH))  # Play
    sd.wait()  # Wait until finished


if __name__ == "__main__":
    main()
