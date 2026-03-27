import whisper
import os

_model = None


def _get_model(model_size: str = "base") -> whisper.Whisper:
    global _model
    if _model is None:
        _model = whisper.load_model(model_size)
    return _model


def transcribe(audio_path: str, model_size: str = "base") -> dict:
    """Transcribe audio using Whisper.
    Returns dict with 'text' (full transcript) and 'language'."""
    model = _get_model(model_size)
    result = model.transcribe(audio_path, task="transcribe", fp16=False)
    return {
        "text": result.get("text", "").strip(),
        "language": result.get("language", "unknown"),
        "segments": result.get("segments", []),
    }
