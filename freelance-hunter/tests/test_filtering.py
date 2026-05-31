from app.database.models import Job, PlatformName
from app.filters.engine import FilteringEngine


def test_filter_accepts_relevant_safe_job() -> None:
    engine = FilteringEngine(["telegram", "automation"], 75)
    job = Job(
        platform=PlatformName.UPWORK,
        external_id="1",
        title="Build Telegram automation bot",
        description="Need a Telegram bot for workflow automation and reporting.",
        budget=500,
        currency="USD",
        url="https://example.com/job",
        skills=["Python", "Telegram"],
        content_hash="hash",
    )

    decision = engine.evaluate(job)

    assert decision.accepted is True
    assert decision.keyword_score > 0
    assert decision.scam_score < 65


def test_filter_rejects_low_budget() -> None:
    engine = FilteringEngine(["ai"], 100)
    job = Job(
        platform=PlatformName.UPWORK,
        external_id="2",
        title="AI research task",
        description="Research AI tools and summarize findings for a report.",
        budget=10,
        currency="USD",
        url="https://example.com/job",
        skills=["AI"],
        content_hash="hash",
    )

    decision = engine.evaluate(job)

    assert decision.accepted is False
    assert "below minimum" in (decision.reason or "")

