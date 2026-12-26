"""Тесты клиента Crypto Pay."""

from decimal import Decimal

import pytest

from tg_agent.services.crypto_pay import (
    CryptoPayClient,
    CryptoPayError,
    DonationInvoice,
    PaymentInvoice,
    _format_amount,
)


def test_parse_invoice_success() -> None:
    # Подготовка
    data = {
        "ok": True,
        "result": {"invoice_id": 7, "amount": "10", "bot_invoice_url": "pay"},
    }

    # Действие
    invoice = CryptoPayClient._parse_invoice(data)

    # Проверка
    assert isinstance(invoice, DonationInvoice)
    assert invoice.invoice_id == 7
    assert invoice.amount == "10"
    assert invoice.payment_url == "pay"


def test_parse_invoice_rejects_unsuccessful() -> None:
    # Действие / Проверка
    with pytest.raises(CryptoPayError):
        CryptoPayClient._parse_invoice({"ok": False})


def test_parse_payment_invoice_success() -> None:
    # Подготовка
    data = {
        "ok": True,
        "result": {
            "invoice_id": 8,
            "amount": "15",
            "fiat": "USD",
            "bot_invoice_url": "pay",
        },
    }

    # Действие
    invoice = CryptoPayClient._parse_payment_invoice(data, ("USDT",))

    # Проверка
    assert isinstance(invoice, PaymentInvoice)
    assert invoice.invoice_id == 8
    assert invoice.amount == "15"
    assert invoice.fiat == "USD"
    assert invoice.accepted_assets == ("USDT",)


def test_format_amount_normalizes_decimal() -> None:
    # Действие
    result = _format_amount(Decimal("15.50"))

    # Проверка
    assert result == "15.5"
