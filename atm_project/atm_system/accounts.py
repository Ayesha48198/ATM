"""Account hierarchy — encapsulation, abstraction, inheritance, polymorphism."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date
from typing import TYPE_CHECKING, List

from .enums import AccountStatus
from .exceptions import (
    AccountInactiveError,
    DailyLimitExceededError,
    InsufficientBalanceError,
    InvalidAmountError,
    InvalidAccountError,
    InvalidPINError,
)
from .transactions import DepositTransaction, Transaction, TransferTransaction, WithdrawalTransaction

if TYPE_CHECKING:
    from .customer import Customer


class Account(ABC):
    """Abstract base class holding behavior common to all account types."""

    WITHDRAWAL_FEE: float = 0
    TRANSFER_FEE: float = 0

    def __init__(self, account_number: str, holder: "Customer", pin: str,
                 initial_balance: float = 0.0):
        self._account_number = account_number
        self._holder = holder
        self.__balance = initial_balance            # private -> encapsulated
        self.__pin = self._validate_pin_format(pin)  # private -> encapsulated
        self._status = AccountStatus.ACTIVE
        self._transactions: List[Transaction] = []
        self._daily_withdrawn = 0.0
        self._daily_transferred = 0.0
        self._last_reset_date = date.today()

    # ---- read-only / controlled access (encapsulation) ----
    @property
    def account_number(self) -> str:
        return self._account_number

    @property
    def holder(self) -> "Customer":
        return self._holder

    @property
    def balance(self) -> float:
        return self.__balance

    @property
    def status(self) -> AccountStatus:
        return self._status

    def is_active(self) -> bool:
        return self._status == AccountStatus.ACTIVE

    def block(self) -> None:
        self._status = AccountStatus.BLOCKED

    # ---- PIN handling ----
    @staticmethod
    def _validate_pin_format(pin: str) -> str:
        if not (isinstance(pin, str) and pin.isdigit() and len(pin) == 4):
            raise InvalidPINError("PIN must be exactly 4 digits.")
        return pin

    def verify_pin(self, pin: str) -> bool:
        return pin == self.__pin

    def change_pin(self, old_pin: str, new_pin: str) -> None:
        if not self.verify_pin(old_pin):
            raise InvalidPINError("Current PIN is incorrect.")
        self.__pin = self._validate_pin_format(new_pin)

    # ---- helpers ----
    def _ensure_active(self) -> None:
        if not self.is_active():
            raise AccountInactiveError(f"Account {self._account_number} is not active.")

    @staticmethod
    def _validate_amount(amount: float) -> None:
        if amount is None or amount <= 0:
            raise InvalidAmountError("Amount must be a positive number.")

    def _reset_daily_if_needed(self) -> None:
        if self._last_reset_date != date.today():
            self._daily_withdrawn = 0.0
            self._daily_transferred = 0.0
            self._last_reset_date = date.today()

    def _record(self, txn: Transaction) -> None:
        self._transactions.append(txn)

    # ---- abstract, subclass-specific rules (polymorphism) ----
    @abstractmethod
    def calculate_withdrawal_limit(self) -> float:
        """Per-transaction withdrawal limit — differs by account type."""

    @abstractmethod
    def _check_sufficient_funds(self, amount: float) -> bool:
        """Whether `amount` can be withdrawn given the account's own rules
        (e.g. minimum balance for savings, overdraft for current)."""

    @property
    @abstractmethod
    def daily_withdrawal_limit(self) -> float:
        ...

    @property
    @abstractmethod
    def daily_transfer_limit(self) -> float:
        ...

    # ---- core operations (shared logic, template-method style) ----
    def deposit(self, amount: float) -> DepositTransaction:
        self._ensure_active()
        self._validate_amount(amount)
        self.__balance += amount
        txn = DepositTransaction(self, amount)
        self._record(txn)
        return txn

    def withdraw(self, amount: float) -> WithdrawalTransaction:
        self._ensure_active()
        self._validate_amount(amount)
        self._reset_daily_if_needed()

        if amount > self.calculate_withdrawal_limit():
            raise InvalidAmountError(
                f"Amount exceeds per-transaction limit of "
                f"Rs. {self.calculate_withdrawal_limit():,.0f} for this account type.")

        if self._daily_withdrawn + amount > self.daily_withdrawal_limit:
            raise DailyLimitExceededError(
                f"Daily withdrawal limit of Rs. {self.daily_withdrawal_limit:,.0f} exceeded.")

        total_deduction = amount + self.WITHDRAWAL_FEE
        if not self._check_sufficient_funds(total_deduction):
            raise InsufficientBalanceError("Insufficient balance for this withdrawal.")

        self.__balance -= total_deduction
        self._daily_withdrawn += amount
        txn = WithdrawalTransaction(self, amount)
        self._record(txn)
        return txn

    def transfer_out(self, amount: float, receiver: "Account") -> TransferTransaction:
        self._ensure_active()
        receiver._ensure_active()
        self._validate_amount(amount)
        self._reset_daily_if_needed()

        if self.account_number == receiver.account_number:
            raise InvalidAccountError("Sender and receiver cannot be the same account.")

        if self._daily_transferred + amount > self.daily_transfer_limit:
            raise DailyLimitExceededError(
                f"Daily transfer limit of Rs. {self.daily_transfer_limit:,.0f} exceeded.")

        total_deduction = amount + self.TRANSFER_FEE
        if not self._check_sufficient_funds(total_deduction):
            raise InsufficientBalanceError("Insufficient balance for this transfer.")

        self.__balance -= total_deduction
        self._daily_transferred += amount
        debit_txn = TransferTransaction(self, amount, receiver, "DEBIT")
        self._record(debit_txn)

        receiver._receive_transfer(amount, self)
        return debit_txn

    def _receive_transfer(self, amount: float, sender: "Account") -> None:
        self.__balance += amount
        credit_txn = TransferTransaction(self, amount, sender, "CREDIT")
        self._record(credit_txn)

    def mini_statement(self, n: int = 5) -> List[Transaction]:
        return self._transactions[-n:][::-1]


class SavingsAccount(Account):
    MIN_BALANCE = 5000
    WITHDRAWAL_LIMIT_PER_TXN = 50000
    DAILY_WITHDRAWAL_LIMIT = 100000
    DAILY_TRANSFER_LIMIT = 200000
    WITHDRAWAL_FEE = 50
    TRANSFER_FEE = 100

    def calculate_withdrawal_limit(self) -> float:
        return self.WITHDRAWAL_LIMIT_PER_TXN

    def _check_sufficient_funds(self, amount: float) -> bool:
        return (self.balance - amount) >= self.MIN_BALANCE

    @property
    def daily_withdrawal_limit(self) -> float:
        return self.DAILY_WITHDRAWAL_LIMIT

    @property
    def daily_transfer_limit(self) -> float:
        return self.DAILY_TRANSFER_LIMIT


class CurrentAccount(Account):
    OVERDRAFT_LIMIT = 50000
    WITHDRAWAL_LIMIT_PER_TXN = 75000       # different rule than savings
    DAILY_WITHDRAWAL_LIMIT = 150000
    DAILY_TRANSFER_LIMIT = 300000
    WITHDRAWAL_FEE = 50
    TRANSFER_FEE = 100

    def calculate_withdrawal_limit(self) -> float:
        return self.WITHDRAWAL_LIMIT_PER_TXN

    def _check_sufficient_funds(self, amount: float) -> bool:
        # current accounts may dip into the overdraft
        return (self.balance - amount) >= -self.OVERDRAFT_LIMIT

    @property
    def daily_withdrawal_limit(self) -> float:
        return self.DAILY_WITHDRAWAL_LIMIT

    @property
    def daily_transfer_limit(self) -> float:
        return self.DAILY_TRANSFER_LIMIT
