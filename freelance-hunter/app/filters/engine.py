from dataclasses import dataclass, field

from app.core.config import get_settings
from app.database.models import Job
from app.filters.budget import BudgetFilter
from app.filters.keyword import KeywordFilter, KeywordMatch
from app.filters.scam import ScamDetector


@dataclass(frozen=True)
class FilterDecision:
    accepted: bool
    reason: str | None
    keyword_score: float
    budget_score: float
    scam_score: float
    keyword_matches: list[KeywordMatch] = field(default_factory=list)
    scam_reasons: list[str] = field(default_factory=list)


class FilteringEngine:
    def __init__(self, keywords: list[str], min_budget: float) -> None:
        self.keyword_filter = KeywordFilter(keywords)
        self.budget_filter = BudgetFilter(min_budget)
        self.scam_detector = ScamDetector()

    @classmethod
    def default(cls) -> "FilteringEngine":
        settings = get_settings()
        return cls(settings.keyword_list, settings.min_budget_usd)

    def evaluate(self, job: Job) -> FilterDecision:
        keyword_score, keyword_matches = self.keyword_filter.evaluate(
            job.title, job.description, job.skills
        )
        budget_ok, budget_reason, budget_score = self.budget_filter.accepted(
            job.budget, job.currency
        )
        scam_score, scam_reasons = self.scam_detector.score(job.title, job.description, job.budget)

        if not budget_ok:
            return FilterDecision(
                accepted=False,
                reason=budget_reason,
                keyword_score=keyword_score,
                budget_score=budget_score,
                scam_score=scam_score,
                keyword_matches=keyword_matches,
                scam_reasons=scam_reasons,
            )
        if scam_score >= 65:
            return FilterDecision(
                accepted=False,
                reason="High scam risk: " + "; ".join(scam_reasons[:3]),
                keyword_score=keyword_score,
                budget_score=budget_score,
                scam_score=scam_score,
                keyword_matches=keyword_matches,
                scam_reasons=scam_reasons,
            )
        if keyword_score <= 0:
            return FilterDecision(
                accepted=False,
                reason="No configured keyword match",
                keyword_score=keyword_score,
                budget_score=budget_score,
                scam_score=scam_score,
                keyword_matches=keyword_matches,
                scam_reasons=scam_reasons,
            )
        return FilterDecision(
            accepted=True,
            reason=None,
            keyword_score=keyword_score,
            budget_score=budget_score,
            scam_score=scam_score,
            keyword_matches=keyword_matches,
            scam_reasons=scam_reasons,
        )

