from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(slots=True)
class EmailMessage:
    to: str
    subject: str
    body: str


class EmailSenderMock:
    """
    Мок отправки email
    Пишет в консоль
    Можно интегрировать реальный SMTP
    """

    @staticmethod
    def send(message: EmailMessage) -> None:
        print(
            "\n=== MOCK EMAIL SENT ===\n"
            f"To: {message.to}\n"
            f"Subject: {message.subject}\n"
            f"Body:\n{message.body}\n"
            "=======================\n"
        )

    @staticmethod
    def send_bulk(messages: Iterable[EmailMessage]) -> None:
        for m in messages:
            EmailSenderMock.send(m)
