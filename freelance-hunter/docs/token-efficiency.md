# Token Efficiency

OpenAI calls are intentionally late in the pipeline.

- Duplicate jobs are skipped by external ID and content hash.
- Keyword, budget, and scam checks happen locally.
- Jobs below `AI_MIN_LOCAL_SCORE` do not reach AI.
- Prompt payloads include only compact structured fields.
- Full HTML and full webpages are never sent to OpenAI.
- Descriptions are condensed before model calls.
- Responses are cached in Redis and PostgreSQL by content hash and model.
- Fallback deterministic analysis keeps development and tests free from API cost.

The target operating model is that at least 80 percent of discovered jobs are rejected or served from cache before any model request.

