"""Tests for transcriber module."""

from dictation.transcriber import recommended_model, MODEL_SIZES, Transcriber


def test_model_sizes():
    assert "tiny" in MODEL_SIZES
    assert "base" in MODEL_SIZES
    assert "large-v3" in MODEL_SIZES


def test_recommended_model():
    model = recommended_model()
    assert model in MODEL_SIZES


def test_transcriber_init():
    t = Transcriber(model_size="tiny", language="en", custom_vocabulary=["GPT", "Kubernetes"])
    assert t.model_size == "tiny"
    assert t.language == "en"
    assert t.custom_vocabulary == ["GPT", "Kubernetes"]
    assert t._model is None


def test_transcriber_unload():
    t = Transcriber()
    t._model = "fake"
    t.unload()
    assert t._model is None
