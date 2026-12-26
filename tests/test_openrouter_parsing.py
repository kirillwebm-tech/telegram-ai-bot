"""Tests for OpenRouter response parsing helpers."""

import base64
from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest

from tg_agent.services.openrouter import (
    OpenRouterClient,
    OpenRouterError,
    _extract_json_object,
)


def test_extract_content_returns_first_choice_content() -> None:
    # Подготовка
    data = {"choices": [{"message": {"content": "  Привет  "}}]}

    # Действие
    content = OpenRouterClient._extract_content(data)

    # Проверка
    assert content == "Привет"


def test_extract_content_rejects_missing_choices() -> None:
    # Действие / Проверка
    with pytest.raises(OpenRouterError):
        OpenRouterClient._extract_content({})


def test_extract_content_rejects_non_string_content() -> None:
    # Действие / Проверка
    with pytest.raises(OpenRouterError):
        OpenRouterClient._extract_content(
            {"choices": [{"message": {"content": 5}}]},
        )


def test_extract_image_url_returns_data_url() -> None:
    # Подготовка
    data_url = "data:image/png;base64,AAAA"
    image = {"image_url": {"url": data_url}}
    message = {"message": {"images": [image]}}
    data = {"choices": [message]}

    # Действие
    result = OpenRouterClient._extract_image_url(data)

    # Проверка
    assert result == data_url


def test_extract_image_url_rejects_url_without_data_scheme() -> None:
    # Подготовка
    data_url = "https://example.com/x.png"
    image = {"image_url": {"url": data_url}}
    message = {"message": {"images": [image]}}
    data = {"choices": [message]}

    # Действие / Проверка
    with pytest.raises(OpenRouterError):
        OpenRouterClient._extract_image_url(data)


def test_decode_data_url_decodes_image_bytes() -> None:
    # Подготовка
    payload = base64.b64encode(b"fake-image").decode("utf-8")
    data_url = f"data:image/png;base64,{payload}"

    # Действие
    image = OpenRouterClient._decode_data_url(data_url)

    # Проверка
    assert image.content == b"fake-image"
    assert image.extension == "png"


def test_decode_data_url_rejects_missing_separator() -> None:
    # Действие / Проверка
    with pytest.raises(OpenRouterError):
        OpenRouterClient._decode_data_url("data:image/png;base64")


def test_decode_data_url_rejects_invalid_base64() -> None:
    # Действие / Проверка
    with pytest.raises(OpenRouterError):
        OpenRouterClient._decode_data_url("data:image/png;base64,!!!")


def test_parse_invoice_intent_returns_none_when_not_requested() -> None:
    # Действие
    intent = OpenRouterClient._parse_invoice_intent('{"create_invoice": false}')

    # Проверка
    assert intent is None


def test_parse_invoice_intent_parses_full_intent() -> None:
    # Подготовка
    content = (
        '{"create_invoice": true, "amount_usd": "15", '
        '"assets": ["USDT", "TON", "BTC"], "description": "Счёт на 15"}'
    )

    # Действие
    intent = OpenRouterClient._parse_invoice_intent(content)

    # Проверка
    assert intent is not None
    assert intent.amount_usd == Decimal("15")
    assert intent.accepted_assets == ("USDT", "TON", "BTC")
    assert intent.description == "Счёт на 15"


def test_parse_invoice_intent_defaults_assets_and_description() -> None:
    # Подготовка
    content = '{"create_invoice": true, "amount_usd": 20}'

    # Действие
    intent = OpenRouterClient._parse_invoice_intent(content)

    # Проверка
    assert intent is not None
    assert intent.accepted_assets == ("USDT", "TON", "BTC")
    assert intent.description == "Счет на $20"


def test_parse_invoice_intent_rejects_invalid_amount() -> None:
    # Действие / Проверка
    with pytest.raises(OpenRouterError):
        OpenRouterClient._parse_invoice_intent(
            '{"create_invoice": true, "amount_usd": "abc"}',
        )


def test_parse_invoice_intent_rejects_zero_amount() -> None:
    # Действие
    intent = OpenRouterClient._parse_invoice_intent(
        '{"create_invoice": true, "amount_usd": "0"}',
    )

    # Проверка
    assert intent is None


def test_parse_calendar_event_intent_returns_none_when_not_requested() -> None:
    # Действие
    intent = OpenRouterClient._parse_calendar_event_intent(
        '{"create_event": false}',
        "Europe/Moscow",
    )

    # Проверка
    assert intent is None


def test_parse_calendar_event_intent_parses_event_with_times() -> None:
    # Подготовка
    content = (
        '{"create_event": true, "summary": "Встреча", '
        '"start_local": "2026-05-14T15:00:00", '
        '"end_local": "2026-05-14T16:00:00"}'
    )
    start = datetime(2026, 5, 14, 15, 0)
    end = datetime(2026, 5, 14, 16, 0)

    # Действие
    intent = OpenRouterClient._parse_calendar_event_intent(content, "Europe/Moscow")

    # Проверка
    assert intent is not None
    assert intent.summary == "Встреча"
    assert intent.start_at.replace(tzinfo=None) == start
    assert intent.end_at.replace(tzinfo=None) == end
    assert intent.end_at > intent.start_at


def test_parse_calendar_event_intent_defaults_end_to_one_hour() -> None:
    # Подготовка
    content = (
        '{"create_event": true, "summary": "Встреча", '
        '"start_local": "2026-05-14T15:00:00"}'
    )

    # Действие
    intent = OpenRouterClient._parse_calendar_event_intent(content, "Europe/Moscow")

    # Проверка
    assert intent is not None
    assert intent.end_at.replace(tzinfo=None) == datetime(2026, 5, 14, 16, 0)


def test_parse_calendar_event_intent_rejects_missing_summary() -> None:
    # Подготовка
    content = '{"create_event": true, "start_local": "2026-05-14T15:00:00"}'

    # Действие
    intent = OpenRouterClient._parse_calendar_event_intent(content, "Europe/Moscow")

    # Проверка
    assert intent is None


def test_parse_calendar_event_intent_rejects_invalid_datetime() -> None:
    # Подготовка
    content = '{"create_event": true, "summary": "Встреча", "start_local": "нет даты"}'

    # Действие / Проверка
    with pytest.raises(OpenRouterError):
        OpenRouterClient._parse_calendar_event_intent(content, "Europe/Moscow")


def test_parse_calendar_event_intent_rejects_end_before_start() -> None:
    # Подготовка
    content = (
        '{"create_event": true, "summary": "Встреча", '
        '"start_local": "2026-05-14T15:00:00", '
        '"end_local": "2026-05-14T14:00:00"}'
    )

    # Действие
    intent = OpenRouterClient._parse_calendar_event_intent(content, "Europe/Moscow")

    # Проверка
    assert intent is None


def test_parse_naive_datetime_strips_z_suffix() -> None:
    # Подготовка
    zone = ZoneInfo("UTC")

    # Действие
    parsed = OpenRouterClient._parse_naive_datetime("2026-05-14T15:00:00Z", zone)

    # Проверка
    assert parsed.replace(tzinfo=None) == datetime(2026, 5, 14, 15, 0)
    assert parsed.tzinfo is zone


def test_parse_naive_datetime_strips_offset() -> None:
    # Подготовка
    zone = ZoneInfo("UTC")

    # Действие
    parsed = OpenRouterClient._parse_naive_datetime(
        "2026-05-14T15:00:00+02:00",
        zone,
    )

    # Проверка
    assert parsed.replace(tzinfo=None) == datetime(2026, 5, 14, 15, 0)


def test_extract_json_object_extracts_json_block() -> None:
    # Действие
    data = _extract_json_object(
        'Появился {"create_invoice": false} в конце',
        "invoice intent",
    )

    # Проверка
    assert data == {"create_invoice": False}


def test_extract_json_object_rejects_text_without_json() -> None:
    # Действие / Проверка
    with pytest.raises(OpenRouterError):
        _extract_json_object("нет JSON", "invoice intent")
