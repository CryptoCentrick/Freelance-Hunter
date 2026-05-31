import re
from urllib.parse import urlparse


class ScamDetector:
    suspicious_phrases = {
        "kindly send money": 35,
        "pay a registration fee": 45,
        "wire transfer": 30,
        "guaranteed daily income": 35,
        "too good to be true": 25,
        "contact me on telegram only": 20,
        "crypto wallet seed": 60,
        "upfront payment required": 45,
        "whatsapp only": 20,
    }
    suspicious_tlds = {".zip", ".mov", ".click", ".rest", ".country"}
    url_re = re.compile(r"https?://[^\s)]+", re.IGNORECASE)

    def score(self, title: str, description: str, budget: float | None) -> tuple[float, list[str]]:
        text = f"{title}\n{description}".lower()
        score = 0.0
        reasons: list[str] = []

        for phrase, weight in self.suspicious_phrases.items():
            if phrase in text:
                score += weight
                reasons.append(f"suspicious phrase: {phrase}")

        if budget and budget > 5000 and len(description) < 180:
            score += 25
            reasons.append("high budget with very short description")

        if len(description.split()) < 20:
            score += 15
            reasons.append("low-detail description")

        for match in self.url_re.findall(description):
            host = urlparse(match).hostname or ""
            if any(host.endswith(tld) for tld in self.suspicious_tlds):
                score += 20
                reasons.append(f"suspicious URL host: {host}")

        return min(100.0, score), reasons

