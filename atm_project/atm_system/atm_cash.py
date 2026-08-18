"""ATM's own cash / denomination management."""

from __future__ import annotations

from typing import Dict, Optional

from .exceptions import DenominationError, InsufficientATMFundsError


class ATMCash:
    def __init__(self, denominations: Optional[Dict[int, int]] = None):
        # e.g. {500: 20, 1000: 30, 5000: 10}
        self._notes: Dict[int, int] = dict(denominations or {})

    @property
    def total_cash(self) -> float:
        return sum(note * count for note, count in self._notes.items())

    def load_notes(self, denomination: int, count: int) -> None:
        self._notes[denomination] = self._notes.get(denomination, 0) + count

    def _combination_for(self, amount: float) -> Optional[Dict[int, int]]:
        """Greedy largest-denomination-first search for whether `amount`
        can be built from the notes currently available."""
        remaining = int(amount)
        plan: Dict[int, int] = {}
        for note in sorted(self._notes.keys(), reverse=True):
            available = self._notes[note]
            take = min(available, remaining // note)
            if take > 0:
                plan[note] = take
                remaining -= note * take
        if remaining != 0:
            return None
        return plan

    def can_dispense(self, amount: float) -> bool:
        return self._combination_for(amount) is not None

    def dispense(self, amount: float) -> Dict[int, int]:
        if amount > self.total_cash:
            raise InsufficientATMFundsError(
                "ATM has insufficient cash. Please try another amount.")
        plan = self._combination_for(amount)
        if plan is None:
            raise DenominationError(
                "Requested amount cannot be dispensed with available denominations. "
                "Please try another amount.")
        for note, count in plan.items():
            self._notes[note] -= count
        return plan

    def __str__(self) -> str:
        lines = [f"{note} x {count}" for note, count in
                  sorted(self._notes.items(), reverse=True)]
        lines.append(f"Total Cash: Rs. {self.total_cash:,.0f}")
        return "\n".join(lines)
