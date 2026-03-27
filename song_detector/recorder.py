import sounddevice as sd
import soundfile as sf
import numpy as np
import tempfile
import os
from pathlib import Path


SAMPLE_RATE = 44100
CHANNELS = 1


def record_audio(duration: int = 15, output_path: str | None = None) -> str:
    """Record audio from the microphone for `duration` seconds.
    Returns the path to the saved WAV file."""
    if output_path is None:
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        output_path = tmp.name
        tmp.close()

    audio = sd.rec(
        int(duration * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="float32",
    )
    sd.wait()  # block until recording is done

    sf.write(output_path, audio, SAMPLE_RATE)
    return output_path


def get_audio_duration(path: str) -> float:
    with sf.SoundFile(path) as f:
        return len(f) / f.samplerate
