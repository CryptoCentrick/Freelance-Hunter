class BudgetFilter:
    def __init__(self, min_budget_usd: float) -> None:
        self.min_budget_usd = min_budget_usd

    def accepted(self, budget: float | None, currency: str | None) -> tuple[bool, str | None, float]:
        if budget is None:
            return True, None, 35.0
        normalized_currency = (currency or "USD").upper()
        if normalized_currency != "USD":
            return True, None, 45.0
        if budget < self.min_budget_usd:
            return False, f"Budget {budget:.2f} USD is below minimum {self.min_budget_usd:.2f} USD", 0
        if budget >= self.min_budget_usd * 10:
            return True, None, 100.0
        return True, None, min(100.0, 40.0 + (budget / max(self.min_budget_usd, 1)) * 15.0)

