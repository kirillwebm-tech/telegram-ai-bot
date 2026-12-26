"""Тесты клиента поиска Tavily."""

import pytest

from tg_agent.services.search import (
    SearchError,
    SearchResponse,
    TavilySearchClient,
)


def test_parse_response_returns_search_response() -> None:
    # Подготовка
    data = {"results": [{"url": "https://example.com"}]}

    # Действие
    response = TavilySearchClient._parse_response(data)

    # Проверка
    assert isinstance(response, SearchResponse)
    assert response.raw_data == data


def test_parse_response_rejects_missing_results() -> None:
    # Действие / Проверка
    with pytest.raises(SearchError):
        TavilySearchClient._parse_response({"query": "test"})


def test_parse_response_rejects_empty_results() -> None:
    # Действие / Проверка
    with pytest.raises(SearchError):
        TavilySearchClient._parse_response({"results": []})
