import re
from dataclasses import dataclass


@dataclass(frozen=True)
class KeywordMatch:
    keyword: str
    occurrences: int


class KeywordFilter:
    def __init__(self, keywords: list[str]) -> None:
        self.keywords = [keyword.strip().lower() for keyword in keywords if keyword.strip()]

    def evaluate(self, title: str, description: str, skills: list[str]) -> tuple[float, list[KeywordMatch]]:
        text = " ".join([title, description, " ".join(skills)]).lower()
        matches: list[KeywordMatch] = []
        for keyword in self.keywords:
            pattern = r"\b" + re.escape(keyword).replace(r"\ ", r"\s+") + r"\b"
            occurrences = len(re.findall(pattern, text, flags=re.IGNORECASE))
            if occurrences:
                matches.append(KeywordMatch(keyword=keyword, occurrences=occurrences))
        if not self.keywords:
            return 0, []
        raw_score = sum(min(match.occurrences, 4) for match in matches) / max(len(self.keywords), 1)
        return min(100.0, raw_score * 45.0), matches

