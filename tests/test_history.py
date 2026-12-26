"""Тесты хранилища истории диалогов."""

import asyncio
from pathlib import Path

from tg_agent.services.history import HistoryRepository


def test_repository_returns_chat_messages_in_order(tmp_path: Path) -> None:
    # Подготовка
    repository = HistoryRepository(database_path=tmp_path / "history.db")
    asyncio.run(repository.init())
    asyncio.run(repository.add_message(chat_id=1, role="user", content="Привет"))
    asyncio.run(
        repository.add_message(chat_id=1, role="assistant", content="Привет! 👋"),
    )
    asyncio.run(repository.add_message(chat_id=1, role="user", content="И ещё"))

    # Действие
    messages = asyncio.run(repository.get_recent_messages(chat_id=1, limit=10))

    # Проверка
    assert [(message.role, message.content) for message in messages] == [
        ("user", "Привет"),
        ("assistant", "Привет! 👋"),
        ("user", "И ещё"),
    ]


def test_repository_limits_history_per_chat(tmp_path: Path) -> None:
    # Подготовка
    repository = HistoryRepository(database_path=tmp_path / "history.db")
    asyncio.run(repository.init())
    asyncio.run(repository.add_message(chat_id=1, role="user", content="1"))
    asyncio.run(repository.add_message(chat_id=1, role="assistant", content="2"))
    asyncio.run(repository.add_message(chat_id=1, role="user", content="3"))

    # Действие
    messages = asyncio.run(repository.get_recent_messages(chat_id=1, limit=2))

    # Проверка
    assert [message.content for message in messages] == ["2", "3"]


def test_repository_separates_chats(tmp_path: Path) -> None:
    # Подготовка
    repository = HistoryRepository(database_path=tmp_path / "history.db")
    asyncio.run(repository.init())
    asyncio.run(repository.add_message(chat_id=1, role="user", content="chat one"))
    asyncio.run(repository.add_message(chat_id=2, role="user", content="chat two"))

    # Действие
    first = asyncio.run(repository.get_recent_messages(chat_id=1, limit=10))
    second = asyncio.run(repository.get_recent_messages(chat_id=2, limit=10))

    # Проверка
    assert [message.content for message in first] == ["chat one"]
    assert [message.content for message in second] == ["chat two"]
