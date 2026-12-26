"""Тесты загрузки настроек приложения."""

from pathlib import Path

import pytest

from tg_agent.config import load_settings


def test_load_settings_reads_required_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Подготовка
    monkeypatch.setenv("BOT_TOKEN", "123456:token")
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test")

    # Действие
    settings = load_settings()

    # Проверка
    assert settings.bot_token == "123456:token"
    assert settings.openrouter_api_key == "sk-or-test"


def test_load_settings_applies_default_model_and_database(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Подготовка
    monkeypatch.setenv("BOT_TOKEN", "123456:token")
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test")

    # Действие
    settings = load_settings()

    # Проверка
    assert settings.openrouter_model == "openrouter/free"
    assert settings.database_path == Path("data/bot.sqlite3")


def test_load_settings_requires_bot_token(monkeypatch: pytest.MonkeyPatch) -> None:
    # Подготовка
    monkeypatch.delenv("BOT_TOKEN", raising=False)
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-test")

    # Действие / Проверка
    with pytest.raises(RuntimeError):
        load_settings()


def test_load_settings_requires_openrouter_api_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Подготовка
    monkeypatch.setenv("BOT_TOKEN", "123456:token")
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)

    # Действие / Проверка
    with pytest.raises(RuntimeError):
        load_settings()
