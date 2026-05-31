from urllib.parse import quote_plus

from bs4 import BeautifulSoup

from app.agents.base import NormalizedOpportunity, PlatformAgent
from app.database.models import PlatformName
from app.utils.hashing import stable_hash
from app.utils.sanitize import sanitize_text


class FiverrAgent(PlatformAgent):
    platform = PlatformName.FIVERR

    def search_urls(self, keywords: list[str]) -> list[str]:
        query = quote_plus(" ".join(keywords[:6]))
        return [f"https://www.fiverr.com/search/gigs?query={query}&source=top-bar"]

    def parse(self, html: str, source_url: str) -> list[NormalizedOpportunity]:
        soup = BeautifulSoup(html, "html.parser")
        cards = soup.select("article, [data-testid*='gig'], .gig-card-layout")
        opportunities: list[NormalizedOpportunity] = []
        for card in cards[:50]:
            title_node = card.select_one("h3, a, p")
            link_node = card.select_one("a[href]")
            title = sanitize_text(title_node.get_text(" ", strip=True), 300) if title_node else ""
            if len(title) < 3:
                continue
            href = link_node.get("href", "") if link_node else source_url
            url = href if href.startswith("http") else f"https://www.fiverr.com{href}"
            external_id = stable_hash({"platform": self.platform.value, "url": url, "title": title})
            opportunities.append(
                NormalizedOpportunity(
                    platform=self.platform,
                    external_id=external_id,
                    title=title,
                    description=title,
                    budget=None,
                    currency="USD",
                    url=url,
                    raw_data={"source_url": source_url},
                )
            )
        return opportunities

