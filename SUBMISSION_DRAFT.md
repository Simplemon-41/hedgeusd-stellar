# DoraHacks submission draft — HedgeUSD on Stellar (DO NOT SUBMIT without damin's order)

**Project:** HedgeUSD on Stellar — Proof-of-Hedge Synthetic Dollar
**Demo:** https://simplemon-41.github.io/hedgeusd-stellar/
**Repo:** https://github.com/Simplemon-41/hedgeusd-stellar
**Contract (Stellar testnet):** CCB5G3GAVNAGZRYFWXYL5SXGW3WO72G37AQWR2U6KGIDENJXFZMZCVEO
**Explorer:** https://stellar.expert/explorer/testnet/contract/CCB5G3GAVNAGZRYFWXYL5SXGW3WO72G37AQWR2U6KGIDENJXFZMZCVEO

## What it is
Deposit XLM into a Soroban vault, mint hUSD at 95% of collateral value
against a delta-neutral hedge, and verify backing onchain:
`proof_of_hedge()` recomputes net backing, backing ratio and delta drift
from collateral + attested short + mark price, in the contract.

## Proof it works (testnet exercise, proof.json)
6,000 XLM deposited (alice 4,000 + bob 2,000) at CoinGecko XLM $0.113033 →
644.29 hUSD minted → keeper attested −6,000 XLM short → simulated −20%
shock ($0.090426): collateral $542.56 + hedge PnL $135.64 = net $678.20,
ratio held 105.26%, delta 0 → PnL settled 1,500 XLM into vault → alice
redeemed half for 2,500 XLM → keeper rebalanced, delta back to 0.
Verify: `stellar contract invoke --id <vault> --network testnet -- proof_of_hedge`
Redeploy: `bash scripts/deploy.sh` (one command, includes unit tests).

## Honest limits
Perp venue simulated on testnet (Stellar has no perp precompile; short is
keeper-attested, keeper cannot withdraw/mint, drift is public). Demo shock
and website simulator labeled. Unaudited, testnet only.

## Criteria mapping
Working 30: live contract + recorded exercise + one-command verify/redeploy + demo site.
Innovation 25: proof-of-hedge as a contract function; one adapter boundary ports the design across chains.
Market 25: stablecoins are Stellar's core; dollar stability without selling XLM, auditable per ledger.
Code 20: focused Soroban contract, checked math, auth-gated keeper, unit tests, reproducible scripts, honest docs.

## Still needed before submit
- Demo video (optional but helps Working/Market)
- DoraHacks registration + submission — only on damin's explicit order
- Verify official rules/KYC text at registration (rules page was HTTP 405 from our network)
