# Synthetic MVP checkpoint — 31 December 2026

Single and batch deterministic exact-match, citation, entity-set groundedness proxy, latency budget and safety equality scorers.

## Not yet implemented or verified

No durable runs, model invocation/judging, real token/cost tracking or PostgreSQL integration yet.

## Deployment gate

The existing OIDC federation is main-only; PR workflows remain keyless. Cloud deployment requires an owner-reviewed main promotion and confirmation of an existing app target or approval for new paid resources. Do not broaden federation, provision resources or deploy unreviewed PR code. Existing Bicep is staged, not proof of a live app.
