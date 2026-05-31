from prometheus_client import Counter, Histogram

SCRAPER_JOBS_DISCOVERED = Counter(
    "freelance_hunter_scraper_jobs_discovered_total",
    "Total opportunities discovered by scrapers.",
    ["platform"],
)
AI_ANALYSIS_REQUESTS = Counter(
    "freelance_hunter_ai_analysis_requests_total",
    "Total OpenAI analysis requests made.",
    ["model"],
)
ALERTS_SENT = Counter(
    "freelance_hunter_alerts_sent_total",
    "Total alerts sent.",
    ["channel"],
)
API_REQUEST_TIME = Histogram(
    "freelance_hunter_api_request_seconds",
    "API request latency.",
    ["method", "path"],
)

