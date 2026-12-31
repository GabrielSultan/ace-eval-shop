"""Promotion eligibility and discount amounts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from northline.errors import PromotionError
from northline.money import ZERO, money
from northline.pricing.discounts import line_amount_after_tier
from northline.pricing.models import QuoteLine
from northline.promotions.models import Promotion, normalize_code
from northline.promotions.repository import PromotionRepository


class PromotionService:
    def __init__(self, repository: PromotionRepository) -> None:
        self._repository = repository

    def get_promotion(self, code: str) -> Promotion:
        return self._repository.get(code)

    def require_applicable(
        self,
        code: str,
        today: date,
        merchandise_after_tier: Decimal,
    ) -> Promotion:
        promotion = self.get_promotion(code)
        if not promotion.active:
            raise PromotionError(f"Promotion {promotion.code} is inactive")
        if promotion.is_expired(today):
            raise PromotionError(f"Promotion {promotion.code} expired on {promotion.expires_on.isoformat()}")
        if promotion.max_uses is not None and promotion.uses >= promotion.max_uses:
            raise PromotionError(f"Promotion {promotion.code} has no remaining uses")
        if money(merchandise_after_tier) < promotion.min_subtotal:
            raise PromotionError(
                f"Promotion {promotion.code} requires a subtotal of {promotion.min_subtotal}"
            )
        return promotion

    def eligible_amount(
        self,
        promotion: Promotion,
        lines: list[QuoteLine],
        tier_rate: Decimal,
    ) -> Decimal:
        total = ZERO
        for line in lines:
            if promotion.categories and line.category not in promotion.categories:
                continue
            total += line_amount_after_tier(line.subtotal, tier_rate)
        return money(total)

    def compute_discount(
        self,
        promotion: Promotion,
        lines: list[QuoteLine],
        tier_rate: Decimal,
    ) -> Decimal:
        eligible = self.eligible_amount(promotion, lines, tier_rate)
        if eligible <= ZERO:
            raise PromotionError(f"Promotion {promotion.code} does not apply to this order")
        if promotion.kind == "percent":
            return money(eligible * promotion.amount / Decimal("100"))
        return min(promotion.amount, eligible)

    def record_use(self, code: str) -> Promotion:
        promotion = self.get_promotion(code)
        promotion.uses += 1
        return promotion

    def normalize_code(self, code: str) -> str:
        return normalize_code(code)
