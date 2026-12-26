"""Тесты клиента Google Calendar."""

import asyncio
from datetime import datetime

import pytest

from tg_agent.services.calendar import GoogleCalendarClient, GoogleCalendarError


def make_client(calendar_id: str) -> GoogleCalendarClient:
    """Создать клиент с тестовыми учётными данными."""
    return GoogleCalendarClient(
        service_account_info={
            "type": "service_account",
            "client_email": "test@example.com",
            "private_key": "key",
            "token_uri": "https://oauth2.googleapis.com/token",
        },
        calendar_id=calendar_id,
        time_zone="Europe/Moscow",
    )


def test_create_event_rejects_primary_calendar_id() -> None:
    # Подготовка
    client = make_client("primary")

    # Действие / Проверка
    with pytest.raises(GoogleCalendarError):
        asyncio.run(
            client.create_event(
                summary="Встреча",
                start_at=datetime(2026, 5, 14, 15, 0),
                end_at=datetime(2026, 5, 14, 16, 0),
            ),
        )


def test_parse_event_builds_event() -> None:
    # Подготовка
    client = make_client("abc@calendar")
    data = {
        "id": "evt1",
        "summary": "Встреча",
        "htmlLink": "https://example.com/evt1",
    }
    start = datetime(2026, 5, 14, 15, 0)
    end = datetime(2026, 5, 14, 16, 0)

    # Действие
    event = client._parse_event(data, start, end)

    # Проверка
    assert event.event_id == "evt1"
    assert event.summary == "Встреча"
    assert event.html_link == "https://example.com/evt1"
    assert event.start_at == start
    assert event.end_at == end
    assert event.time_zone == "Europe/Moscow"


def test_parse_event_rejects_missing_html_link() -> None:
    # Подготовка
    client = make_client("abc@calendar")
    data = {"id": "evt1", "summary": "Встреча"}
    start = datetime(2026, 5, 14, 15, 0)
    end = datetime(2026, 5, 14, 16, 0)

    # Действие / Проверка
    with pytest.raises(GoogleCalendarError):
        client._parse_event(data, start, end)
