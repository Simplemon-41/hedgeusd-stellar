![HedgeUSD banner](assets/banner-1280x640.png)

# HedgeUSD on Stellar — Proof-of-Hedge Synthetic Dollar

Deposit XLM into a Soroban vault, mint **hUSD** at 95% of collateral value
against a delta-neutral hedge, and verify the backing onchain:
`proof_of_hedge()` recomputes net backing from collateral, the attested
perp short, and the mark price — by the contract, not by a website.

Built during **Stellar Hacks: Full Orbit** (DoraHacks; deadline
29 Dec 2026 20:00 UTC / 30 Dec 03:00 WIB). Same HedgeUSD product design as
our Kinetiq Elysium build; this Soroban implementation is new.

- Demo: https://simplemon-41.github.io/hedgeusd-stellar/ (grouped menu, one page per menu item, SealedPay-style skin)
- Testnet vault + proof snapshot: `deployment.json`, `proof.json`, `config.json`

## Run it (one command)

```sh
python3 -m http.server 8000   # then http://localhost:8000
```

## Verify the proof live (one command)

```sh
stellar contract invoke --id <vault-id-from-deployment.json> \
  --network testnet -- proof_of_hedge
```

## Redeploy + re-run the full exercise (one command)

```sh
bash scripts/deploy.sh
```

Installs stellar-cli/Rust if missing, funds throwaway testnet keys via
friendbot, builds, runs unit tests, deploys, then exercises:
alice deposits 4,000 XLM + bob 2,000 XLM → keeper attests a 6,000 XLM
short → simulated −20% price shock → `proof_of_hedge` (ratio holds at
105.26%, delta 0) → hedge PnL settled in XLM → alice redeems half.

## Contract (`contracts/hedge-vault`)

| Function | Who | What |
|---|---|---|
| `deposit(user, amount)` | anyone | XLM in (native SAC), mint hUSD at 95% of USD value |
| `redeem(user, husd)` | holder | burn hUSD, release proportional collateral |
| `transfer(from, to, amount)` | holder | hUSD internal ledger transfer |
| `update_price(keeper, price)` | keeper | post XLM mark price (USD ×1e7) |
| `attest_hedge(keeper, short, entry)` | keeper | record perp short size + entry (rebalance) |
| `settle_hedge(keeper)` | keeper | settle PnL in XLM, entry resets to mark |
| `proof_of_hedge()` | anyone | collateral, short, PnL, net backing, ratio, delta |

Math: `net = collateral·mark + (entry−mark)·short`;
`ratio = net / supply`; `delta = (short−collateral)/collateral`.
Units: XLM stroops, hUSD 1e7/$, price USD×1e7. Unit tests cover
deposit/mint, proof through a −20% shock, settle+redeem, transfer, guards.

## Honest status

- **Real on Stellar testnet:** collateral custody, mint/transfer/redeem,
  price + hedge records, PnL settlement transfers, backing proof.
- **Simulated, labeled:** the perp venue — Stellar has no perp precompile,
  so the short is **keeper-attested** (production needs a bonded keeper or
  a venue with onchain position reads); the demo's −20% shock price; the
  website shock simulator (local math). Mark price source is recorded in
  `proof.json` (CoinGecko live XLM/USD when reachable, else $0.30 demo).
- Keeper cannot withdraw collateral or mint; a false attestation shows up
  as public delta drift, but keeper honesty is still a trust assumption.
- Unaudited testnet hackathon build. No mainnet funds, not financial advice.

## Files

```
contracts/hedge-vault/   Soroban vault (Rust) + unit tests
scripts/deploy.sh        one-command deploy + proof exercise
index.html + */index.html  static grouped-menu site (19 pages, SealedPay-style skin)
tools/build-site.py      regenerates the site pages
config.json              deployment + proof snapshot the UI reads
deployment.json          contract IDs / accounts
proof.json               recorded testnet exercise with proof structs
api/agent.json           agent capability manifest (mirrored in .well-known/)
llms.txt                 plain-text brief for LLM agents
```

## Judging criteria → evidence (Stellar Hacks: Full Orbit)

Official criteria: Working product 30 · Innovation 25 · Market fit 25 ·
Code quality 20. Only work done during the hackathon is judged; anything
judges cannot confirm counts as not done — so every claim below points at
something verifiable.

| Criterion | Evidence in this repo |
|---|---|
| **Working product (30)** | Live Soroban vault on Stellar testnet (`deployment.json` contract ID + explorer link); full exercise recorded in `proof.json` (deposit 6,000 XLM → mint 644.29 hUSD → hedge attested → simulated −20% shock → ratio held 105.26%, delta 0 → PnL settled 1,500 XLM → redeem 2,500 XLM → rebalance); one-command verify (`proof_of_hedge` invoke) and one-command redeploy (`bash scripts/deploy.sh`); live demo site with proof panel, vault calculator, shock simulator |
| **Innovation (25)** | Proof-of-hedge as a contract function: backing ratio and delta drift recomputed onchain from collateral + attested short + mark price, instead of offchain attestations/reports. Same HedgeUSD design ports across chains via one adapter boundary (keeper attestation on Stellar, HyperCore precompile reads on Elysium) |
| **Market fit (25)** | Stablecoins are Stellar's core use case (USDC/EURC/PYUSD/USDT0/USDe in the 2026 mixtape); hUSD lets XLM holders get dollar stability without selling, and anyone can audit backing per ledger — relevant to remittance, treasury and emerging-market dollar access |
| **Code quality (20)** | Single focused Soroban contract, checked i128 math, auth-gated keeper, unit tests (deposit/mint, proof through −20% shock, settle+redeem, transfer, guards), reproducible deploy script, honest-status docs, agent manifest + llms.txt, grouped-menu static site with no trackers |

## Rules & policy compliance

- Built during the hackathon window; Soroban implementation is new work.
  The HedgeUSD *design* also exists in our Kinetiq Elysium build — disclosed
  here and on the site; no code is shared between the two implementations.
- Open-source public repo (MIT), README with what/for whom/how to run.
- Runs on Stellar testnet; contract ID in `deployment.json` for judge
  verification. No mainnet funds, no financial-advice claims.
- Mock/simulated parts declared honestly: perp venue (keeper-attested),
  demo price shock, website simulator. Nothing simulated is presented as live.
- No secret keys/seed phrases requested, stored or transmitted anywhere;
  demo keys are throwaway friendbot testnet keys generated by the deploy script.
- Prize/KYC: winner KYC + tax form per official rules to be completed by the
  project owner if placed; submission itself is made only on the owner's order.
