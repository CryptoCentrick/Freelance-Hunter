from app.database.models import Job, PlatformName
from app.filters.engine import FilterDecision
from app.scoring.engine import ScoringEngine


def test_scoring_generates_bounded_score() -> None:
    job = Job(
        platform=PlatformName.UPWORK,
        external_id="1",
        title="Build AI automation",
        description="Build an AI automation workflow.",
        budget=1000,
        currency="USD",
        url="https://example.com/job",
        client_rating=4.8,
        proposal_count=3,
        skills=["AI", "automation"],
        content_hash="hash",
    )
    decision = FilterDecision(
        accepted=True,
        reason=None,
        keyword_score=80,
        budget_score=90,
        scam_score=5,
    )

    result = ScoringEngine.default().score(job, decision)

    assert 0 <= result.score <= 100
    assert result.score > 70
    assert "keyword" in result.explanation

