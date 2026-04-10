"""Audio recorder using system microphone."""

import wave
import tempfile
import threading
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# Sample rate for Whisper
SAMPLE_RATE = 16000
CHANNELS = 1
SAMPLE_WIDTH = 2  # 16-bit


class Recorder:
    def __init__(self):
        self._recording = False
        self._frames = []
        self._thread: threading.Thread | None = None
        self._stream = None
        self._audio = None

    @property
    def is_recording(self) -> bool:
        return self._recording

    def start(self):
        if self._recording:
            return
        self._frames = []
        self._recording = True
        self._thread = threading.Thread(target=self._record_loop, daemon=True)
        self._thread.start()
        logger.info("Recording started")

    def stop(self) -> str:
        """Stop recording and return path to WAV file."""
        if not self._recording:
            return ""
        self._recording = False
        if self._thread:
            self._thread.join(timeout=3)

        if not self._frames:
            logger.warning("No audio frames captured")
            return ""

        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        with wave.open(tmp.name, "wb") as wf:
            wf.setnchannels(CHANNELS)
            wf.setsampwidth(SAMPLE_WIDTH)
            wf.setframerate(SAMPLE_RATE)
            wf.writeframes(b"".join(self._frames))

        logger.info(f"Recording saved: {tmp.name} ({len(self._frames)} frames)")
        return tmp.name

    def _record_loop(self):
        try:
            import pyaudio
            self._audio = pyaudio.PyAudio()
            self._stream = self._audio.open(
                format=pyaudio.paInt16,
                channels=CHANNELS,
                rate=SAMPLE_RATE,
                input=True,
                frames_per_buffer=1024,
            )
            while self._recording:
                data = self._stream.read(1024, exception_on_overflow=False)
                self._frames.append(data)
        except ImportError:
            logger.warning("pyaudio not available, trying sounddevice")
            self._record_sounddevice()
        except Exception as e:
            logger.error(f"Recording error: {e}")
        finally:
            self._cleanup_stream()

    def _record_sounddevice(self):
        try:
            import sounddevice as sd
            import numpy as np

            def callback(indata, frames, time_info, status):
                if self._recording:
                    self._frames.append(indata.copy().tobytes())

            with sd.InputStream(samplerate=SAMPLE_RATE, channels=CHANNELS,
                                dtype="int16", callback=callback):
                while self._recording:
                    import time
                    time.sleep(0.05)
        except Exception as e:
            logger.error(f"sounddevice error: {e}")

    def _cleanup_stream(self):
        if self._stream:
            try:
                self._stream.stop_stream()
                self._stream.close()
            except Exception:
                pass
        if self._audio:
            try:
                self._audio.terminate()
            except Exception:
                pass
