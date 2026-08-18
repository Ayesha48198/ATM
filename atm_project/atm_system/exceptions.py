"""Custom exceptions used across the ATM system."""


class ATMError(Exception):
    """Base class for all ATM-related exceptions."""


class InvalidPINError(ATMError):
    pass


class CardBlockedError(ATMError):
    pass


class InsufficientBalanceError(ATMError):
    pass


class InsufficientATMFundsError(ATMError):
    pass


class InvalidAmountError(ATMError):
    pass


class AccountInactiveError(ATMError):
    pass


class DailyLimitExceededError(ATMError):
    pass


class InvalidAccountError(ATMError):
    pass


class DenominationError(ATMError):
    """Raised when the requested amount cannot be built from available notes."""
