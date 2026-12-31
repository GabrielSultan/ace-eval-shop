"""In-memory promotion store."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from northline.errors import NotFoundError
from northline.promotions.models import Promotion, normalize_code


class PromotionRepository:
    def __init__(self) -> None:
        self._promotions: dict[str, Promotion] = {}

    def add(self, promotion: Promotion) -> None:
        self._promotions[promotion.code] = promotion

    def get(self, code: str) -> Promotion:
        key = normalize_code(code)
        try:
            return self._promotions[key]
        except KeyError as exc:
            raise NotFoundError(f"Unknown promotion: {key}") from exc

    def list_all(self) -> list[Promotion]:
        return [self._promotions[code] for code in sorted(self._promotions)]

    @classmethod
    def from_json_file(cls, path: Path) -> PromotionRepository:
        payload = json.loads(path.read_text(encoding="utf-8"))
        repo = cls()
        for row in payload:
            repo.add(
                Promotion(
                    code=row["code"],
                    kind=row["kind"],
                    amount=row["amount"],
                    min_subtotal=row["min_subtotal"],
                    expires_on=date.fromisoformat(row["expires_on"]),
                    categories=tuple(row.get("categories") or ()),
                    max_uses=row.get("max_uses"),
                    uses=int(row.get("uses", 0)),
                    active=bool(row.get("active", True)),
                )
            )
        return repo
