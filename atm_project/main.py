"""
ATM System — Class-Based OOP Assignment
=========================================
Entry point for the console-based ATM system.

Run:
    python main.py            -> interactive console demo
    python main.py --auto     -> non-interactive scripted demo (no input() needed)
"""

from __future__ import annotations

import sys

from atm_system import (
    ATM,
    ATMCash,
    Bank,
    CardBlockedError,
    ATMError,
    CurrentAccount,
    SavingsAccount,
)

MENU_TEXT = """
====== ATM ======
1. Check Balance
2. Deposit
3. Withdraw
4. Transfer Money
5. Change PIN
6. Mini Statement
7. Exit
"""


def run_session(atm: ATM, account) -> None:
    while True:
        print(MENU_TEXT)
        choice = input("Select an option: ").strip()
        try:
            if choice == "1":
                atm.check_balance(account)
            elif choice == "2":
                amount = float(input("Enter deposit amount: Rs. "))
                atm.deposit(account, amount)
            elif choice == "3":
                amount = float(input("Enter withdrawal amount: Rs. "))
                atm.withdraw(account, amount)
            elif choice == "4":
                receiver_number = input("Receiver account number: ").strip()
                amount = float(input("Enter transfer amount: Rs. "))
                atm.transfer(account, receiver_number, amount)
            elif choice == "5":
                old_pin = input("Current PIN: ").strip()
                new_pin = input("New PIN: ").strip()
                atm.change_pin(account, old_pin, new_pin)
            elif choice == "6":
                atm.mini_statement(account)
            elif choice == "7":
                print("Thank you for using the ATM. Goodbye!")
                break
            else:
                print("Invalid option, please try again.")
        except ATMError as e:
            print(f"\n! {e}")
        except ValueError:
            print("\n! Please enter a valid number.")


def build_demo_bank():
    bank = Bank("Global Trust Bank")
    cash = ATMCash({500: 20, 1000: 30, 5000: 10})
    atm = ATM(bank, cash)

    customer = bank.register_customer("Aisha Khan", "aisha@example.com")
    savings = bank.open_account(customer, "savings", pin="1234", initial_balance=75000)
    current = bank.open_account(customer, "current", pin="4321", initial_balance=20000)
    bank.issue_card(customer, savings, pin="1234")
    bank.issue_card(customer, current, pin="4321")

    return bank, atm, customer


def interactive_main() -> None:
    bank, atm, customer = build_demo_bank()
    print(f"Welcome to {bank.name}")
    print(f"Demo customer: {customer.name} ({customer.customer_id})")
    for acc in customer.accounts:
        print(f"  {type(acc).__name__}: {acc.account_number}  PIN hint: "
              f"{'1234' if isinstance(acc, SavingsAccount) else '4321'}")

    card = customer.cards[0]
    print("\nInsert Card -> Enter PIN")
    try:
        account = atm.authenticate(card, lambda: input("Enter PIN: ").strip())
    except CardBlockedError as e:
        print(f"! {e}")
        return

    print(f"\nAuthenticated. Welcome, {account.holder.name}!")
    run_session(atm, account)


def scripted_demo() -> None:
    """Runs a non-interactive walkthrough that exercises every requirement
    (useful for grading without needing to type input)."""
    bank, atm, customer = build_demo_bank()
    savings: SavingsAccount = customer.accounts[0]
    current: CurrentAccount = customer.accounts[1]
    card = customer.cards[0]

    print(f"Welcome to {bank.name}")
    print(f"Savings account: {savings.account_number}  Balance: Rs. {savings.balance:,.0f}")
    print(f"Current account: {current.account_number}  Balance: Rs. {current.balance:,.0f}")

    # authentication with a wrong PIN then a correct one
    attempts = iter(["0000", "1234"])
    account = atm.authenticate(card, lambda: next(attempts))
    print(f"\nAuthenticated as {account.holder.name} on account {account.account_number}")

    atm.deposit(savings, 20000)
    atm.withdraw(savings, 7500)
    atm.transfer(savings, current.account_number, 15000)
    atm.mini_statement(savings)
    atm.change_pin(savings, "1234", "5678")
    print("\nATM cash remaining:")
    print(atm.cash)

    print("\n--- Demonstrating polymorphism ---")
    for acc in (savings, current):
        print(f"{type(acc).__name__} per-transaction withdrawal limit: "
              f"Rs. {acc.calculate_withdrawal_limit():,.0f}")

    print("\n--- Demonstrating blocked card after 3 wrong PINs ---")
    bad_card = bank.issue_card(customer, current, pin="9999")
    wrong = iter(["0001", "0002", "0003"])
    try:
        atm.authenticate(bad_card, lambda: next(wrong))
    except CardBlockedError as e:
        print(f"! {e}")
    print(f"Current account status is now: {current.status.value}")


if __name__ == "__main__":
    if "--auto" in sys.argv:
        scripted_demo()
    else:
        interactive_main()
