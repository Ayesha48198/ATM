"""Transaction hierarchy — abstraction, inheritance, polymorphism."""

from __future__ import annotations

import itertools
from abc import ABC, abstractmethod
from datetime import datetime
from typing import TYPE_CHECKING

from .enums import TransactionStatus

if TYPE_CHECKING:
    from .accounts import Account


class Transaction(ABC):
    """Abstract base class for all transaction types."""

    _id_counter = itertools.count(1001)

    def __init__(self, account: "Account", amount: float,
                 status: TransactionStatus = TransactionStatus.SUCCESS):
        self._transaction_id = f"TXN-{next(Transaction._id_counter)}"
        self._amount = amount
        self._timestamp = datetime.now()
        self._account = account
        self._status = status

    @property
    def transaction_id(self) -> str:
        return self._transaction_id

    @property
    def amount(self) -> float:
        return self._amount

    @property
    def timestamp(self) -> datetime:
        return self._timestamp

    @property
    def status(self) -> TransactionStatus:
        return self._status

    @abstractmethod
    def get_type(self) -> str:
        """Return a human-readable transaction type name."""

    @abstractmethod
    def signed_amount(self) -> float:
        """Return the amount signed (+credit / -debit) for statements."""

    def __str__(self) -> str:
        sign = "+" if self.signed_amount() >= 0 else "-"
        return (f"{self._timestamp.strftime('%d-%b'):<8}"
                f"{self.get_type():<12}{sign}{abs(self.signed_amount()):,.0f}")


class DepositTransaction(Transaction):
    def get_type(self) -> str:
        return "Deposit"

    def signed_amount(self) -> float:
        return self._amount


class WithdrawalTransaction(Transaction):
    def get_type(self) -> str:
        return "Withdrawal"

    def signed_amount(self) -> float:
        return -self._amount


class TransferTransaction(Transaction):
    """direction: 'DEBIT' for the sender's record, 'CREDIT' for the receiver's."""

    def __init__(self, account: "Account", amount: float, counterparty: "Account",
                 direction: str, status: TransactionStatus = TransactionStatus.SUCCESS):
        super().__init__(account, amount, status)
        self._counterparty = counterparty
        self._direction = direction

    def get_type(self) -> str:
        return "Transfer"

    def signed_amount(self) -> float:
        return self._amount if self._direction == "CREDIT" else -self._amount
