# Security

- Secrets are loaded only from environment variables.
- Passwords use bcrypt through Passlib.
- JWT tokens include subject, role, and expiry.
- RBAC protects admin-only ingestion.
- Scraped text is sanitized before storage.
- SQLAlchemy parameterized queries protect database access.
- Request throttling is enabled globally through SlowAPI.
- Telegram webhooks validate `X-Telegram-Bot-Api-Secret-Token` when configured.
- Audit logs record registration and login events.
- Security headers are applied to every HTTP response.

Production deployments should use managed secret storage, TLS termination, restricted network policies, least-privilege database users, Redis authentication, and encrypted volumes.

