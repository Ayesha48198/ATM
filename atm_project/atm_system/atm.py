"""ATM — orchestrates authentication + menu actions."""

from __future__ import annotations

from typing import Callable

from .accounts import Account
from .atm_cash import ATMCash
from .bank import Bank
from .card import Card
from .exceptions import (
    CardBlockedError,
    DenominationError,
    InsufficientATMFundsError,
    InvalidAmountError,
    InvalidPINError,
)


class ATM:
    MIN_WITHDRAWAL = 500
    MAX_WITHDRAWAL_PER_TXN = 50000
    DAILY_WITHDRAWAL_LIMIT = 100000

    def __init__(self, bank: Bank, cash: ATMCash):
        self._bank = bank
        self.cash = cash

    # ---- authentication ----
    def authenticate(self, card: Card, pin_provider: Callable[[], str]) -> Account:
        """pin_provider is a zero-arg callable that returns the entered PIN
        (lets the same code work for input() or a scripted demo)."""
        for _ in range(Card.MAX_PIN_ATTEMPTS):
            pin = pin_provider()
            try:
                if card.validate_pin(pin):
                    return card.account
            except InvalidPINError as e:
                print(f"  ! {e}")
            except CardBlockedError as e:
                print(f"  ! {e}")
                raise
        raise CardBlockedError("Too many failed attempts.")

    # ---- menu actions ----
    def check_balance(self, account: Account) -> None:
        print(f"\nCurrent Balance: Rs. {account.balance:,.0f}")

    def deposit(self, account: Account, amount: float) -> None:
        txn = account.deposit(amount)
        print("\nDeposit")
        print("--------------------------------")
        print(f"Amount: Rs. {amount:,.0f}")
        print(f"Transaction ID: {txn.transaction_id}")
        print(f"New Balance: Rs. {account.balance:,.0f}")

    def withdraw(self, account: Account, amount: float) -> None:
        # ATM-level checks first
        if amount < self.MIN_WITHDRAWAL:
            raise InvalidAmountError(f"Minimum withdrawal is Rs. {self.MIN_WITHDRAWAL:,.0f}.")
        if amount > self.MAX_WITHDRAWAL_PER_TXN:
            raise InvalidAmountError(
                f"Maximum withdrawal per transaction is Rs. {self.MAX_WITHDRAWAL_PER_TXN:,.0f}.")
        if not self.cash.can_dispense(amount):
            if amount > self.cash.total_cash:
                raise InsufficientATMFundsError(
                    "ATM has insufficient cash.\nPlease try another amount.")
            raise DenominationError(
                "ATM cannot dispense that amount with current notes.\n"
                "Please try another amount.")

        # account-level checks + balance deduction happen inside withdraw()
        txn = account.withdraw(amount)
        notes = self.cash.dispense(amount)
        print("\nWithdrawal")
        print("--------------------------------")
        print(f"Amount: Rs. {amount:,.0f}")
        print(f"Transaction ID: {txn.transaction_id}")
        print("Notes dispensed: " +
              ", ".join(f"{c}x{n}" for n, c in sorted(notes.items(), reverse=True)))
        print(f"New Balance: Rs. {account.balance:,.0f}")

    def transfer(self, sender: Account, receiver_number: str, amount: float) -> None:
        receiver = self._bank.find_account(receiver_number)
        txn = sender.transfer_out(amount, receiver)
        print("\nTransfer")
        print("--------------------------------")
        print(f"Transaction ID: {txn.transaction_id}")
        print(f"{sender.account_number} -> Rs. {sender.balance:,.0f}")
        print(f"{receiver.account_number} -> +Rs. {amount:,.0f}")

    def change_pin(self, account: Account, old_pin: str, new_pin: str) -> None:
        account.change_pin(old_pin, new_pin)
        print("\nPIN changed successfully.")

    def mini_statement(self, account: Account) -> None:
        print("\n========== MINI STATEMENT ==========")
        print(f"Account: {account.account_number}")
        print(f"{'Date':<8}{'Type':<12}{'Amount'}")
        print("-" * 36)
        for txn in account.mini_statement(5):
            print(txn)
        print(f"\nCurrent Balance: Rs. {account.balance:,.0f}")
