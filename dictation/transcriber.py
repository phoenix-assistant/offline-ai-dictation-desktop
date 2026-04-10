"""Whisper transcription engine using faster-whisper."""

import platform
import logging
from typing import Optional, List

logger = logging.getLogger(__name__)

# Model sizes ordered by quality/speed tradeoff
MODEL_SIZES = ["tiny", "base", "small", "medium", "large-v3"]


def recommended_model() -> str:
    """Auto-select model based on hardware."""
    system = platform.system()
    try:
        import os
        cpu_count = os.cpu_count() or 4
        if system == "Darwin":
            # Apple Silicon generally handles small well
            return "small" if cpu_count >= 8 else "base"
        return "base" if cpu_count >= 4 else "tiny"
    except Exception:
        return "base"


class Transcriber:
    def __init__(self, model_size: str = "base", language: str = "en",
                 custom_vocabulary: Optional[List[str]] = None):
        self.model_size = model_size
        self.language = language
        self.custom_vocabulary = custom_vocabulary or []
        self._model = None

    def _ensure_model(self):
        if self._model is None:
            from faster_whisper import WhisperModel
            device = "auto"
            compute_type = "int8"
            try:
                import platform as _p
                if _p.system() == "Darwin" and _p.machine() == "arm64":
                    compute_type = "float32"
            except Exception:
                pass
            logger.info(f"Loading Whisper model: {self.model_size} (device={device}, compute={compute_type})")
            self._model = WhisperModel(self.model_size, device=device, compute_type=compute_type)

    def transcribe(self, audio_path: str) -> tuple:
        """Transcribe audio file. Returns (text, info_dict)."""
        self._ensure_model()

        initial_prompt = None
        if self.custom_vocabulary:
            initial_prompt = ", ".join(self.custom_vocabulary)

        segments, info = self._model.transcribe(
            audio_path,
            language=self.language,
            initial_prompt=initial_prompt,
            beam_size=5,
            vad_filter=True,
        )

        text_parts = []
        for segment in segments:
            text_parts.append(segment.text.strip())

        full_text = " ".join(text_parts).strip()
        return full_text, {
            "language": info.language,
            "language_probability": info.language_probability,
            "duration": info.duration,
        }

    def unload(self):
        self._model = None
