# chat.py — Talk with Pepper.
# You talk (or type), Ollama (local AI) writes the replies, Kokoro speaks them, and Pepper moves along.
# Talk or type: INPUT_MODE in pepper_chat/settings.py.
# Everything is loaded once at the start, so each reply is fast.
# Usage:  uv run pepper/chat.py [port]        (needs Ollama running: `ollama serve`)

import random
import time
import urllib.error

from pepper_chat import brain, settings
from pepper_chat.body import Body
from pepper_chat.ears import Ears
from pepper_chat.voice import Voice
from pepper_chat.words import asked_for_move, wants_to_quit, word_gesture

body = Body()  # First, so a wrong port is reported before the slow loading
voice = Voice()
ears = Ears() if settings.INPUT_MODE == "voice" else None  # No ears needed when typing
brain.warm_up()

messages = [{"role": "system", "content": settings.SYSTEM_PROMPT}]  # Conversation history


def talk_gesture(text: str) -> str | None:
    # "Yes!" -> nod. No word fits: often a hand gesture, so Pepper doesn't talk standing still
    if word_gesture(text):
        return word_gesture(text)
    if random.random() < settings.TALK_GESTURE_CHANCE:
        return random.choice(settings.TALK_GESTURES)
    return None


def speak(text: str) -> None:
    # One sentence: make the audio, start playing it (without waiting), show it, and gesture
    audio = voice.prepare(text)
    print(f"Pepper: {text}")
    voice.play(audio)  # Waits for the previous sentence, then starts this one
    body.show(text)
    body.talking()
    gesture = talk_gesture(text)
    if gesture:
        body.gesture(gesture)
    else:
        body.relax()  # Stop thinking: hand down from the chin


def listen() -> tuple[str, float]:
    # Returns what you said (or typed), and when you stopped. Pepper looks at you meanwhile.
    body.listen()
    if not ears:
        return input("You: ").strip(), time.perf_counter()
    print("(listening... talk now)")
    audio = ears.record(on_start=body.heard_you)  # Pepper nods along once you start talking
    stopped_at = time.perf_counter()
    text = ears.transcribe(audio)
    if text:
        print(f"You: {text}")
    return text, stopped_at


try:
    if ears:
        ears.measure_noise()
    body.gesture("wave")
    body.show(settings.GREETING)
    body.talking()
    voice.say(settings.GREETING)
    messages.append({"role": "assistant", "content": settings.GREETING})
    print("(Say or type bye whenever you want to stop.)")

    while True:
        user_text, stopped_at = listen()
        if not user_text:
            continue
        if wants_to_quit(user_text):  # "Bye!": a fixed goodbye, no AI, so Pepper doesn't ask you to stay
            body.gesture("wave")
            body.show(settings.GOODBYE)
            body.talking()
            voice.say(settings.GOODBYE)
            break
        messages.append({"role": "user", "content": user_text})
        if asked_for_move(user_text):  # "Can you wave?": start moving right away, while the AI writes its reply
            body.gesture(asked_for_move(user_text))
        else:
            body.think()  # Hand to chin while the AI writes

        reply, first_sound_at = [], 0.0
        try:
            for i, sentence in enumerate(brain.reply_sentences(messages)):
                if i >= settings.MAX_REPLY_SENTENCES:  # Long enough: stop here
                    break
                reply.append(sentence)
                speak(sentence)
                first_sound_at = first_sound_at or time.perf_counter()
        except urllib.error.HTTPError as error:  # Ollama answered with an error (e.g. model missing)
            print(f"Ollama error: {error.read().decode()}\nTip: download the model with `ollama pull {settings.MODEL}`")
            voice.say("Hmm, my brain gave me an error. Check the terminal.")
            break
        except urllib.error.URLError:  # Couldn't connect at all
            voice.say("Hmm, I can't reach my brain. Is Ollama running?")
            break

        voice.wait()  # Let Pepper finish the last sentence
        messages.append({"role": "assistant", "content": " ".join(reply)})
        if first_sound_at:
            print(f"   [timing] Pepper started talking {first_sound_at - stopped_at:.2f}s after you stopped")
except KeyboardInterrupt:  # Ctrl+C
    print()
finally:
    voice.wait()
    body.close()  # Back to the start pose
