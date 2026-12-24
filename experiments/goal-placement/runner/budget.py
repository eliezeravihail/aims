"""The spending limit. No paid session starts unless its worst case still fits under the approved amount."""
import json
import threading


class BudgetReached(Exception):
    """The next session could exceed the approved amount."""


class Budget:
    """Every session's cost, kept in one file so that the limit also holds across restarts."""

    def __init__(self, ledger, limit_usd):
        self._ledger = ledger
        self._limit = limit_usd
        self._reserved = 0.0
        self._lock = threading.Lock()

    def spent(self):
        if not self._ledger.exists():
            return 0.0
        return sum(json.loads(line)["usd"] for line in self._ledger.read_text().splitlines())

    def reserve(self, usd):
        with self._lock:
            if self.spent() + self._reserved + usd > self._limit:
                raise BudgetReached(
                    f"${self.spent():.2f} spent and ${self._reserved:.2f} held by running sessions; "
                    f"another ${usd:.2f} would pass the limit of ${self._limit:.2f}")
            self._reserved += usd

    def settle(self, reserved, usd, session):
        """Replace a reservation with what the session really cost."""
        with self._lock:
            self._reserved -= reserved
            with self._ledger.open("a") as f:
                f.write(json.dumps({"session": session, "usd": usd}) + "\n")
