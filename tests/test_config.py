"""Config defaults and OpenAI key check."""

import pytest

from langrover.config import Config


def test_config_fields():
    config = Config()
    assert config.LLM_PROVIDER in ("ollama", "openai", "hailo")
    assert isinstance(config.OLLAMA_MODEL, str) and config.OLLAMA_MODEL
    assert 0 < config.DEFAULT_MOTOR_SPEED <= 100
    assert config.MIN_SAFE_DISTANCE_CM > config.CRITICAL_DISTANCE_CM > 0
    assert config.SIMULATION_STEPS > 0


def test_openai_requires_a_key():
    config = Config()
    config.LLM_PROVIDER = "openai"
    config.OPENAI_API_KEY = ""
    with pytest.raises(ValueError):
        config.validate()
