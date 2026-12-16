#!/usr/bin/env bash
# HedgeUSD Stellar — one-command testnet deploy + proof exercise.
# Installs stellar-cli + Rust if missing, creates friendbot-funded testnet
# keys, builds + deploys the Soroban vault, then runs the full demo:
# deposit (alice+bob) -> attest hedge -> -20% price shock -> proof ->
# settle PnL -> redeem. Writes deployment.json + proof.json.
# Testnet only. Keys generated here are throwaway demo keys.
set -euo pipefail
export PATH="$HOME/.cargo/bin:$HOME/.local/bin:$PATH"
cd "$(dirname "$0")/.."

command -v stellar >/dev/null || {
  curl -fsSL -o /tmp/stellar.tar.gz https://github.com/stellar/stellar-cli/releases/download/v28.1.0/stellar-cli-28.1.0-x86_64-unknown-linux-gnu.tar.gz
  mkdir -p "$HOME/.local/bin" && tar --no-same-owner -xzf /tmp/stellar.tar.gz -C "$HOME/.local/bin"
}
stellar --version >/dev/null 2>&1 || { command -v apt-get >/dev/null && apt-get update -qq && apt-get install -y -qq libdbus-1-3; }
command -v cargo >/dev/null || curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal
rustup target add wasm32v1-none >/dev/null 2>&1 || true

echo "== build =="
stellar contract build --package hedge-vault
cargo test --package hedge-vault 2>&1 | tail -5

stellar network use testnet
for k in admin keeper alice bob; do
  stellar keys generate "hedge-$k" --fund --overwrite >/dev/null 2>&1 || stellar keys fund "hedge-$k" || true
done
ADMIN=$(stellar keys address hedge-admin)
KEEPER=$(stellar keys address hedge-keeper)
ALICE=$(stellar keys address hedge-alice)
BOB=$(stellar keys address hedge-bob)
XLM_SAC=$(stellar contract id asset --asset native --network testnet)
echo "admin=$ADMIN keeper=$KEEPER alice=$ALICE bob=$BOB xlm_sac=$XLM_SAC"

# Keeper-posted mark price: live XLM/USD from CoinGecko if reachable,
# else $0.30 demo price. Source is recorded in proof.json either way.
PRICE_JSON=$(curl -s --max-time 15 "https://api.coingecko.com/api/v3/simple/price?ids=stellar&vs_currencies=usd" || true)
read -r PRICE PRICE_SRC <<<"$(python3 -c "
import json,sys
try:
    p=json.loads('''$PRICE_JSON''')['stellar']['usd']
    print(int(round(p*10_000_000)), 'coingecko')
except Exception:
    print(3000000, 'demo-fallback-0.30')
")"
SHOCK=$(( PRICE * 80 / 100 ))   # simulated -20% shock, labelled as such
echo "price=$PRICE ($PRICE_SRC) shock_price=$SHOCK"

echo "== deploy =="
VAULT=$(stellar contract deploy --alias hedge-vault \
  --wasm target/wasm32v1-none/release/hedge_vault.wasm \
  --source hedge-admin --network testnet -- \
  --admin "$ADMIN" --keeper "$KEEPER" --collateral_token "$XLM_SAC" \
  --initial_price "$PRICE" | tail -1)
echo "vault=$VAULT"

inv() { stellar contract invoke --id "$VAULT" --network testnet "$@"; }
X=10000000
echo "== deposit alice 4000 XLM, bob 2000 XLM =="
MINT_A=$(inv --source hedge-alice -- deposit --user "$ALICE" --amount $((4000*X)) | tail -1)
MINT_B=$(inv --source hedge-bob -- deposit --user "$BOB" --amount $((2000*X)) | tail -1)
echo "minted alice=$MINT_A bob=$MINT_B"
echo "== keeper attests delta-neutral short 6000 XLM =="
inv --source hedge-keeper -- attest_hedge --keeper "$KEEPER" --short_xlm $((6000*X)) --entry_price "$PRICE" >/dev/null
PROOF_BEFORE=$(inv --source hedge-admin -- proof_of_hedge | tail -1)
echo "proof_before=$PROOF_BEFORE"
echo "== simulated -20% price shock =="
inv --source hedge-keeper -- update_price --keeper "$KEEPER" --price "$SHOCK" >/dev/null
PROOF_SHOCK=$(inv --source hedge-admin -- proof_of_hedge | tail -1)
echo "proof_shock=$PROOF_SHOCK"
echo "== settle hedge PnL in XLM =="
SETTLED=$(inv --source hedge-keeper -- settle_hedge --keeper "$KEEPER" | tail -1)
echo "settled_xlm_stroops=$SETTLED"
echo "== alice redeems half her hUSD =="
HALF=$(( ${MINT_A//\"/} / 2 ))
REDEEMED=$(inv --source hedge-alice -- redeem --user "$ALICE" --husd_amount "$HALF" | tail -1)
echo "redeemed_xlm_stroops=$REDEEMED"
echo "== keeper rebalances hedge to remaining collateral 5000 XLM =="
inv --source hedge-keeper -- attest_hedge --keeper "$KEEPER" --short_xlm $((5000*X)) --entry_price "$SHOCK" >/dev/null
PROOF_FINAL=$(inv --source hedge-admin -- proof_of_hedge | tail -1)
echo "proof_final=$PROOF_FINAL"
LEDGER=$(curl -s -X POST -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"getLatestLedger"}' \
  https://soroban-testnet.stellar.org | python3 -c 'import sys,json;print(json.load(sys.stdin)["result"]["sequence"])' || echo 0)

python3 - <<PY
import json, time
dep = {"network":"testnet","vault":"$VAULT","collateral_token":"$XLM_SAC",
 "admin":"$ADMIN","keeper":"$KEEPER","alice":"$ALICE","bob":"$BOB",
 "explorer":"https://stellar.expert/explorer/testnet/contract/$VAULT"}
proof = {"network":"testnet","vault":"$VAULT","ledger":$LEDGER,
 "recorded_at_unix":int(time.time()),"price_source":"$PRICE_SRC",
 "initial_price_scaled":$PRICE,"shock_price_scaled":$SHOCK,
 "shock_label":"simulated -20% price shock posted by keeper",
 "hedge_label":"keeper-attested short; perp venue simulated on testnet",
 "minted_alice":$MINT_A,"minted_bob":$MINT_B,
 "proof_before_shock":json.loads('''$PROOF_BEFORE'''),
 "proof_after_shock":json.loads('''$PROOF_SHOCK'''),
 "settled_xlm_stroops":$SETTLED,"redeemed_xlm_stroops":$REDEEMED,
 "proof_final":json.loads('''$PROOF_FINAL''')}
json.dump(dep, open("deployment.json","w"), indent=2)
json.dump(proof, open("proof.json","w"), indent=2)
json.dump({"network":"testnet","vault":"$VAULT","deployment":dep,"proof":proof},
          open("config.json","w"), indent=2)
print("WROTE deployment.json proof.json config.json")
PY
echo "===DEPLOYMENT==="; cat deployment.json
echo "===PROOF==="; cat proof.json
