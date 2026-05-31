import re
from datetime import UTC, datetime
from urllib.parse import quote_plus

from bs4 import BeautifulSoup

from app.agents.base import NormalizedOpportunity, PlatformAgent
from app.database.models import PlatformName
from app.utils.hashing import stable_hash
from app.utils.sanitize import sanitize_text


class UpworkAgent(PlatformAgent):
    platform = PlatformName.UPWORK

    def build_search_url(self, query: str) -> str:
        encoded = quote_plus(query.strip())
        return f"https://www.upwork.com/nx/search/jobs/?q={encoded}&sort=recency"

    def search_urls(self, keywords: list[str]) -> list[str]:
        query = " ".join(keywords[:8])
        return [self.build_search_url(query)]

    def parse(self, html: str, source_url: str) -> list[NormalizedOpportunity]:
        soup = BeautifulSoup(html, "html.parser")
        cards = soup.select(
            "[data-test='job-tile'], [data-test='JobTile'], article[data-test], article, section"
        )
        opportunities: list[NormalizedOpportunity] = []
        for card in cards[:50]:
            title_node = card.select_one(
                "[data-test='job-tile-title-link'], [data-test='UpLink'], h2 a, h3 a, h2, h3, a"
            )
            description_node = card.select_one(
                "[data-test='job-description-text'], [data-test='Description'], p"
            )
            link_node = card.select_one("a[href]")
            title = sanitize_text(title_node.get_text(" ", strip=True), 300) if title_node else ""
            description = (
                sanitize_text(description_node.get_text(" ", strip=True), 3000)
                if description_node
                else title
            )
            if len(title) < 3 or len(description) < 10:
                continue
            href = link_node.get("href", "") if link_node else source_url
            url = href if href.startswith("http") else f"https://www.upwork.com{href}"
            budget, currency = self._extract_budget(card.get_text(" ", strip=True))
            proposal_count = self._extract_proposals(card.get_text(" ", strip=True))
            skills = [
                sanitize_text(skill.get_text(" ", strip=True), 80)
                for skill in card.select("[data-test='token'], .air3-token, .up-skill-badge")
                if skill.get_text(" ", strip=True)
            ][:12]
            external_id = stable_hash({"platform": self.platform.value, "url": url, "title": title})
            opportunities.append(
                NormalizedOpportunity(
                    platform=self.platform,
                    external_id=external_id,
                    title=title,
                    description=description,
                    budget=budget,
                    currency=currency,
                    url=url,
                    posted_at=datetime.now(UTC),
                    proposal_count=proposal_count,
                    skills=skills,
                    raw_data={"source_url": source_url},
                )
            )
        return opportunities

    @staticmethod
    def _extract_budget(text: str) -> tuple[float | None, str | None]:
        hourly = re.search(r"\$([\d,.]+)\s*-\s*\$([\d,.]+)\s*/?\s*hr", text, flags=re.I)
        fixed = re.search(r"\$([\d,.]+)\s*(?:fixed|Fixed-price|budget)", text, flags=re.I)
        plain = re.search(r"Budget:\s*\$([\d,.]+)", text, flags=re.I)
        match = hourly or fixed or plain
        if not match:
            return None, "USD"
        raw = match.group(2 if hourly else 1).replace(",", "")
        try:
            return float(raw), "USD"
        except ValueError:
            return None, "USD"

    @staticmethod
    def _extract_proposals(text: str) -> int | None:
        match = re.search(r"Proposals?:\s*(?:Less than\s*)?(\d+)", text, flags=re.I)
        if not match:
            return None
        return int(match.group(1))
