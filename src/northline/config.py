"""Runtime settings for pricing, shipping, and sample data."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from northline.money import money

PACKAGE_ROOT = Path(__file__).resolve().parent
REPO_ROOT = PACKAGE_ROOT.parents[1]
DEFAULT_DATA_DIR = REPO_ROOT / "data"


@dataclass(frozen=True)
class Settings:
    currency: str = "EUR"
    warehouse: str = "LYON"
    free_shipping_threshold: Decimal = money("250.00")
    gold_free_shipping: bool = True
    data_dir: Path = DEFAULT_DATA_DIR
