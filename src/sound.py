"""Short original cues generated in memory without external audio files."""
from array import array
from functools import lru_cache
from io import BytesIO
from math import pi, sin
from threading import Thread
import wave

try:
    import winsound
except ImportError:
    winsound = None


NOTES = {
    "deal": (392, 494, 587),
    "draw": (440, 330),
    "play": (659,),
    "special": (587, 880),
    "win": (523, 659, 784, 1047),
}


@lru_cache(maxsize=len(NOTES))
def make_wave(cue):
    rate = 22050
    length = int(rate * (0.12 if cue == "win" else 0.065))
    samples = array("h")
    for hz in NOTES[cue]:
        for i in range(length):
            phase = 2 * pi * hz * i / rate
            envelope = min(1, i / 90) * (1 - i / length) ** 2
            samples.append(round(7200 * envelope * (sin(phase) + 0.2 * sin(2 * phase))))
    data = BytesIO()
    with wave.open(data, "wb") as stream:
        stream.setparams((1, 2, rate, 0, "NONE", "uncompressed"))
        stream.writeframes(samples.tobytes())
    return data.getvalue()


def _play(cue):
    try:
        winsound.PlaySound(make_wave(cue), winsound.SND_MEMORY | winsound.SND_NODEFAULT)
    except RuntimeError:
        pass  # A missing audio device should never interrupt a turn.


def play_sound(root, cue):
    if winsound is None:
        root.bell()
    else:
        # Windows cannot combine SND_MEMORY with SND_ASYNC.
        Thread(target=_play, args=(cue,), daemon=True).start()
