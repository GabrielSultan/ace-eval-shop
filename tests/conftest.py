from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from northline.app import NorthlineApp, create_app
from northline.clock import FrozenClock

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
FROZEN_DAY = date(2026, 6, 15)


@pytest.fixture
def app() -> NorthlineApp:
    return create_app(data_dir=DATA_DIR, clock=FrozenClock(FROZEN_DAY))
