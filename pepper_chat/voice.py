# voice.py — Pepper's voice: Kokoro is loaded once, then every sentence is fast.

import hashlib
import logging

import numpy as np
import sounddevice as sd
from kokoro_onnx import Kokoro  # Offline text-to-speech

from . import settings

logging.getLogger("phonemizer").setLevel(logging.ERROR)  # Hide a harmless warning

# Kokoro is slow the first times it meets new sentence lengths, then fast.
# Making one long sentence at startup, silently, makes every real reply fast.
WARM_UP_SENTENCE = ("Hi! I'm Pepper, a friendly robot, and I really love chatting with people about their day, "
                    "their hobbies, their pets, and all the fun things they are curious about.")


class Voice:
    def __init__(self, warm_up: bool = True):
        print("Loading Pepper's voice...")
        self.kokoro = Kokoro(str(settings.KOKORO_MODEL), str(settings.KOKORO_VOICES))  # Load once
        self.play_rate = int(24000 * settings.PITCH)  # Kokoro makes 24 kHz audio; playing faster raises the pitch
        self.lang = "en-gb" if settings.VOICE.startswith("b") else "en-us"
        if warm_up:
            self.prepare(WARM_UP_SENTENCE)

    def prepare(self, text: str, cache: bool = False) -> np.ndarray:
        # Turns text into audio, without playing it.
        # Pitch trick: make speech at SPEED / PITCH, then play it PITCH times faster.
        # cache=True saves the audio in .voice_cache, so fixed phrases are instant next time.
        key = f"{settings.VOICE}|{settings.PITCH}|{settings.SPEED}|{text}"
        cache_file = settings.VOICE_CACHE / (hashlib.md5(key.encode()).hexdigest() + ".npy")
        if cache and cache_file.exists():
            return np.load(cache_file)
        samples, _ = self.kokoro.create(text, voice=settings.VOICE, speed=settings.SPEED / settings.PITCH, lang=self.lang)
        if cache:
            settings.VOICE_CACHE.mkdir(exist_ok=True)
            np.save(cache_file, samples)
        return samples

    def play(self, audio: np.ndarray) -> None:
        # Waits for the previous sentence to end, then starts this one WITHOUT waiting,
        # so the next sentence can be prepared while Pepper talks
        self.wait()
        sd.play(audio, self.play_rate)

    def wait(self) -> None:
        sd.wait()  # Waits until Pepper has finished talking

    def say(self, text: str) -> None:
        # Prepare, play and wait: the simple way to say a fixed phrase
        print(f"Pepper: {text}")
        self.play(self.prepare(text, cache=True))
        self.wait()
