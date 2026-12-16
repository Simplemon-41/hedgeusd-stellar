# AGENTS.md — HedgeUSD on Stellar

Human overview: `README.md`. Manifest: `api/agent.json`. LLM brief: `llms.txt`.

- Run demo: `python3 -m http.server 8000`. Static only, no trackers/cookies.
- Source of truth: `deployment.json` / `proof.json` / `config.json`, written
  only by `scripts/deploy.sh` from real testnet output. Never invent a
  contract ID, tx hash, or "live" claim.
- Honesty: perp venue is simulated and keeper-attested; the −20% shock and
  the website simulator are labeled simulations. Keep labels visible.
- Keeper trust assumption must stay documented. Testnet only; never request
  or handle secret keys/seed phrases in UI, docs, or API schemas.
- `api/agent.json` and `.well-known/agent.json` must stay identical.
