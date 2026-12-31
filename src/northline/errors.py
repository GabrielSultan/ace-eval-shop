"""Domain errors raised by Northline services."""


class NorthlineError(Exception):
    """Base error for domain failures."""


class NotFoundError(NorthlineError):
    """A requested record does not exist."""


class ValidationError(NorthlineError):
    """Input failed a domain check."""


class InsufficientStockError(NorthlineError):
    """Available stock cannot cover the requested quantity."""


class CreditLimitExceeded(NorthlineError):
    """Checkout total is above the customer credit limit."""


class PromotionError(NorthlineError):
    """A promotion cannot be applied."""
