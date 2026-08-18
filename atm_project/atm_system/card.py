"""ATM card — PIN attempt tracking and blocking."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .enums import CardStatus
from .exceptions import CardBlockedError, InvalidPINError

if TYPE_CHECKING:
    from .accounts import Account


class Card:
    MAX_PIN_ATTEMPTS = 3

    def __init__(self, card_number: str, account: "Account", pin: str):
        self._card_number = card_number
        self._account = account
        self.__pin = pin
        self._status = CardStatus.ACTIVE
        self._failed_attempts = 0

    @property
    def card_number(self) -> str:
        return self._card_number

    @property
    def account(self) -> "Account":
        return self._account

    @property
    def status(self) -> CardStatus:
        return self._status

    def is_blocked(self) -> bool:
        return self._status == CardStatus.BLOCKED

    def validate_pin(self, pin: str) -> bool:
        if self.is_blocked():
            raise CardBlockedError("This card is blocked. Please contact your bank.")

        if pin == self.__pin:
            self._failed_attempts = 0
            return True

        self._failed_attempts += 1
        if self._failed_attempts >= self.MAX_PIN_ATTEMPTS:
            self._status = CardStatus.BLOCKED
            self._account.block()
            raise CardBlockedError(
                "3 incorrect PIN attempts. Card is now BLOCKED.")

        remaining = self.MAX_PIN_ATTEMPTS - self._failed_attempts
        raise InvalidPINError(f"Incorrect PIN. {remaining} attempt(s) remaining.")
