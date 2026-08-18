"""Customer — owns accounts and cards."""

from __future__ import annotations

from typing import TYPE_CHECKING, Dict, List

from .exceptions import InvalidAccountError

if TYPE_CHECKING:
    from .accounts import Account
    from .card import Card


class Customer:
    def __init__(self, customer_id: str, name: str, contact: str):
        self._customer_id = customer_id
        self._name = name
        self._contact = contact
        self._accounts: Dict[str, "Account"] = {}
        self._cards: Dict[str, "Card"] = {}

    @property
    def customer_id(self) -> str:
        return self._customer_id

    @property
    def name(self) -> str:
        return self._name

    def add_account(self, account: "Account") -> None:
        self._accounts[account.account_number] = account

    def add_card(self, card: "Card") -> None:
        self._cards[card.card_number] = card

    def get_account(self, account_number: str) -> "Account":
        if account_number not in self._accounts:
            raise InvalidAccountError("Account does not belong to this customer.")
        return self._accounts[account_number]

    @property
    def accounts(self) -> List["Account"]:
        return list(self._accounts.values())

    @property
    def cards(self) -> List["Card"]:
        return list(self._cards.values())
