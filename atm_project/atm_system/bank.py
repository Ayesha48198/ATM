"""Bank — registers customers, opens accounts, issues cards."""

from __future__ import annotations

import itertools
from typing import Dict

from .accounts import Account, CurrentAccount, SavingsAccount
from .card import Card
from .customer import Customer
from .exceptions import InvalidAccountError


class Bank:
    def __init__(self, name: str):
        self.name = name
        self._customers: Dict[str, Customer] = {}
        self._accounts: Dict[str, Account] = {}
        self._account_seq = itertools.count(10000001)
        self._card_seq = itertools.count(4000000000000001)

    def register_customer(self, name: str, contact: str) -> Customer:
        customer_id = f"CUST-{len(self._customers) + 1:04d}"
        customer = Customer(customer_id, name, contact)
        self._customers[customer_id] = customer
        return customer

    def open_account(self, customer: Customer, kind: str, pin: str,
                      initial_balance: float = 0.0) -> Account:
        account_number = str(next(self._account_seq))
        if kind.lower() == "savings":
            account = SavingsAccount(account_number, customer, pin, initial_balance)
        elif kind.lower() == "current":
            account = CurrentAccount(account_number, customer, pin, initial_balance)
        else:
            raise InvalidAccountError(f"Unknown account type: {kind}")

        self._accounts[account_number] = account
        customer.add_account(account)
        return account

    def issue_card(self, customer: Customer, account: Account, pin: str) -> Card:
        card_number = str(next(self._card_seq))
        card = Card(card_number, account, pin)
        customer.add_card(card)
        return card

    def find_account(self, account_number: str) -> Account:
        if account_number not in self._accounts:
            raise InvalidAccountError(f"No such account: {account_number}")
        return self._accounts[account_number]
