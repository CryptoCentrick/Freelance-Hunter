from app.ai.service import AIAnalysisService
from app.database.models import Job, PlatformName


def test_ai_fallback_is_token_free() -> None:
    service = AIAnalysisService()
    job = Job(
        platform=PlatformName.UPWORK,
        external_id="1",
        title="Telegram bot",
        description="Build a Telegram bot for automation.",
        budget=500,
        currency="USD",
        url="https://example.com/job",
        local_score=80,
        scam_score=3,
        content_hash="hash",
    )

    result = service._deterministic_fallback(job)

    assert result.opportunity_score == 80
    assert result.token_input_estimate == 0
    assert "Telegram bot" in result.proposal_draft

