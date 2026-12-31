"""Clock protocol used for promotion expiry and invoice dates."""

from __future__ import annotations

from datetime import date, datetime, timezone


class Clock:
    def today(self) -> date:
        raise NotImplementedError


class SystemClock(Clock):
    def today(self) -> date:
        return datetime.now(timezone.utc).date()


class FrozenClock(Clock):
    def __init__(self, day: date) -> None:
        self._day = day

    def today(self) -> date:
        return self._day
