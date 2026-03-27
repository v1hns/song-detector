import librosa
import numpy as np


NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def hz_to_note(freq: float) -> str:
    if freq <= 0:
        return "unknown"
    midi = 12 * np.log2(freq / 440.0) + 69
    note_idx = int(round(midi)) % 12
    octave = int(round(midi)) // 12 - 1
    return f"{NOTE_NAMES[note_idx]}{octave}"


def analyze_tone(audio_path: str) -> dict:
    """Analyze pitch and tone from a WAV file.
    Returns dominant key, tempo estimate, and avg pitch."""
    y, sr = librosa.load(audio_path, sr=None, mono=True)

    # Tempo
    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
    tempo_val = float(tempo[0]) if hasattr(tempo, "__len__") else float(tempo)

    # Fundamental frequency via pyin
    f0, voiced_flag, _ = librosa.pyin(
        y,
        fmin=librosa.note_to_hz("C2"),
        fmax=librosa.note_to_hz("C7"),
        sr=sr,
    )

    voiced_f0 = f0[voiced_flag] if voiced_flag is not None else np.array([])
    avg_pitch_hz = float(np.median(voiced_f0)) if len(voiced_f0) > 0 else 0.0
    dominant_note = hz_to_note(avg_pitch_hz)

    # Chroma — estimate musical key
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr)
    chroma_mean = chroma.mean(axis=1)
    key_idx = int(np.argmax(chroma_mean))
    estimated_key = NOTE_NAMES[key_idx]

    return {
        "tempo_bpm": round(tempo_val, 1),
        "avg_pitch_hz": round(avg_pitch_hz, 2),
        "dominant_note": dominant_note,
        "estimated_key": estimated_key,
    }
