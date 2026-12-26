"""Тесты конвертации аудио."""

import pytest

from tg_agent.services.audio import AudioConversionError, convert_ogg_opus_to_wav


def test_convert_rejects_non_audio_bytes() -> None:
    # Действие / Проверка
    with pytest.raises(AudioConversionError):
        convert_ogg_opus_to_wav(b"this is not audio data")
