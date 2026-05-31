from urllib.parse import quote_plus

from bs4 import BeautifulSoup

from app.agents.base import NormalizedOpportunity, PlatformAgent
from app.database.models import PlatformName
from app.utils.hashing import stable_hash
from app.utils.sanitize import sanitize_text


class LinkedInAgent(PlatformAgent):
    platform = PlatformName.LINKEDIN

    def search_urls(self, keywords: list[str]) -> list[str]:
        query = quote_plus(" ".join(keywords[:6]))
        return [f"https://www.linkedin.com/jobs/search/?keywords={query}&sortBy=DD"]

    def parse(self, html: str, source_url: str) -> list[NormalizedOpportunity]:
        soup = BeautifulSoup(html, "html.parser")
        cards = soup.select(".base-card, .job-search-card, li")
        opportunities: list[NormalizedOpportunity] = []
        for card in cards[:50]:
            title_node = card.select_one("h3, .base-search-card__title, a")
            company_node = card.select_one(".base-search-card__subtitle, h4")
            location_node = card.select_one(".job-search-card__location")
            link_node = card.select_one("a[href]")
            title = sanitize_text(title_node.get_text(" ", strip=True), 300) if title_node else ""
            if len(title) < 3:
                continue
            href = link_node.get("href", "") if link_node else source_url
            url = href if href.startswith("http") else f"https://www.linkedin.com{href}"
            external_id = stable_hash({"platform": self.platform.value, "url": url, "title": title})
            company = (
                sanitize_text(company_node.get_text(" ", strip=True), 200) if company_node else None
            )
            location = (
                sanitize_text(location_node.get_text(" ", strip=True), 200) if location_node else None
            )
            opportunities.append(
                NormalizedOpportunity(
                    platform=self.platform,
                    external_id=external_id,
                    title=title,
                    description=title,
                    budget=None,
                    currency=None,
                    url=url,
                    client_name=company,
                    location=location,
                    raw_data={"source_url": source_url},
                )
            )
        return opportunities

