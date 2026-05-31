from dataclasses import dataclass

from app.database.models import Job
from app.filters.engine import FilterDecision


@dataclass(frozen=True)
class ScoreResult:
    score: float
    explanation: str


class ScoringEngine:
    weights = {
        "keyword": 0.32,
        "budget": 0.22,
        "client": 0.16,
        "competition": 0.12,
        "urgency": 0.08,
        "risk": 0.10,
    }

    @classmethod
    def default(cls) -> "ScoringEngine":
        return cls()

    def score(self, job: Job, decision: FilterDecision) -> ScoreResult:
        client_score = 50.0
        if job.client_rating is not None:
            client_score = min(100.0, max(0.0, job.client_rating / 5.0 * 100.0))

        competition_score = 70.0
        if job.proposal_count is not None:
            if job.proposal_count <= 5:
                competition_score = 100.0
            elif job.proposal_count <= 20:
                competition_score = 70.0
            else:
                competition_score = max(15.0, 70.0 - (job.proposal_count - 20) * 2.0)

        urgency_score = 75.0 if job.posted_at is None else 65.0
        risk_score = max(0.0, 100.0 - decision.scam_score)

        score = (
            decision.keyword_score * self.weights["keyword"]
            + decision.budget_score * self.weights["budget"]
            + client_score * self.weights["client"]
            + competition_score * self.weights["competition"]
            + urgency_score * self.weights["urgency"]
            + risk_score * self.weights["risk"]
        )
        score = round(min(100.0, max(0.0, score)), 2)
        explanation = (
            f"keyword={decision.keyword_score:.1f}, budget={decision.budget_score:.1f}, "
            f"client={client_score:.1f}, competition={competition_score:.1f}, "
            f"risk={risk_score:.1f}"
        )
        return ScoreResult(score=score, explanation=explanation)

