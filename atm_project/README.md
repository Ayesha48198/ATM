# ATM System — Class-Based OOP Assignment

## Project structure

```
atm_project/
├── main.py                  # console entry point (menu + demo)
└── atm_system/               # the OOP package
    ├── __init__.py           # public API exports
    ├── enums.py               # AccountStatus, CardStatus, TransactionStatus
    ├── exceptions.py          # all custom exceptions
    ├── transactions.py        # Transaction (ABC), Deposit/Withdrawal/TransferTransaction
    ├── accounts.py            # Account (ABC), SavingsAccount, CurrentAccount
    ├── card.py                # Card (PIN attempts, blocking)
    ├── customer.py            # Customer (owns accounts + cards)
    ├── bank.py                # Bank (registers customers, opens accounts, issues cards)
    ├── atm_cash.py             # ATMCash (denomination management)
    └── atm.py                  # ATM (authentication + menu operations)
```

## How to run

```bash
cd atm_project
python main.py            # interactive console ATM
python main.py --auto     # scripted demo, no typing required (good for a quick walkthrough)
```

Demo customer: **Aisha Khan**
- Savings account, PIN `1234`
- Current account, PIN `4321`

## OOP concepts demonstrated

- **Encapsulation** — `balance` and PIN are private (`__balance`, `__pin`) and only
  change through controlled methods (`deposit()`, `withdraw()`, `transfer_out()`,
  `change_pin()`).
- **Inheritance** — `Account` → `SavingsAccount` / `CurrentAccount`;
  `Transaction` → `DepositTransaction` / `WithdrawalTransaction` / `TransferTransaction`.
- **Polymorphism** — `calculate_withdrawal_limit()` and `_check_sufficient_funds()`
  behave differently per account type (min-balance rule for savings vs. overdraft
  for current).
- **Abstraction** — `Account` and `Transaction` are abstract base classes
  (`abc.ABC`) and cannot be instantiated directly.

## Business rules implemented

- 3 incorrect PIN attempts → card and account BLOCKED
- Minimum/maximum per-transaction withdrawal + daily withdrawal/transfer limits
  (reset automatically on a new day)
- ATM note-denomination feasibility check before dispensing cash
- Transfer validation (self-transfer, inactive account, insufficient funds)
- Withdrawal/transfer fees per account type
- Auto-generated transaction IDs and mini-statement (last 5 transactions)
- Custom exceptions: `InvalidPINError`, `CardBlockedError`, `InsufficientBalanceError`,
  `InsufficientATMFundsError`, `InvalidAmountError`, `AccountInactiveError`,
  `DailyLimitExceededError`, `InvalidAccountError`, `DenominationError`
