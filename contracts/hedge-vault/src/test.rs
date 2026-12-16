use super::*;
use soroban_sdk::testutils::Address as _;
use soroban_sdk::token::{StellarAssetClient, TokenClient};

const XLM: i128 = 10_000_000; // stroops per XLM
const P30: i128 = 3_000_000; // $0.30 scaled 1e7
const P24: i128 = 2_400_000; // $0.24 (-20% shock)

fn setup() -> (Env, HedgeVaultClient<'static>, Address, Address, Address, Address) {
    let e = Env::default();
    e.mock_all_auths();
    let admin = Address::generate(&e);
    let keeper = Address::generate(&e);
    let alice = Address::generate(&e);
    let bob = Address::generate(&e);
    let sac = e.register_stellar_asset_contract_v2(admin.clone());
    let token_addr = sac.address();
    let sac_admin = StellarAssetClient::new(&e, &token_addr);
    sac_admin.mint(&alice, &(10_000 * XLM));
    sac_admin.mint(&bob, &(10_000 * XLM));
    sac_admin.mint(&keeper, &(10_000 * XLM));
    let vault_id = e.register(HedgeVault, (admin.clone(), keeper.clone(), token_addr.clone(), P30));
    let client = HedgeVaultClient::new(&e, &vault_id);
    (e, client, keeper, alice, bob, token_addr)
}

#[test]
fn deposit_mints_95_percent_and_proof_holds_after_shock() {
    let (_e, vault, keeper, alice, bob, _t) = setup();
    // Alice 4,000 XLM @ $0.30 = $1,200 -> 1,140 hUSD; Bob 2,000 -> 570 hUSD
    assert_eq!(vault.deposit(&alice, &(4_000 * XLM)), 1_140 * XLM);
    assert_eq!(vault.deposit(&bob, &(2_000 * XLM)), 570 * XLM);
    assert_eq!(vault.total_supply(), 1_710 * XLM);
    // Keeper attests delta-neutral short: 6,000 XLM @ $0.30
    vault.attest_hedge(&keeper, &(6_000 * XLM), &P30);
    let p = vault.proof_of_hedge();
    assert_eq!(p.collateral_usd, 1_800 * XLM);
    assert_eq!(p.net_backing_usd, 1_800 * XLM);
    assert_eq!(p.backing_ratio_bps, 10_526); // 1800/1710
    assert_eq!(p.delta_bps, 0);
    // -20% price shock: collateral falls, hedge PnL offsets exactly
    vault.update_price(&keeper, &P24);
    let p = vault.proof_of_hedge();
    assert_eq!(p.collateral_usd, 1_440 * XLM);
    assert_eq!(p.hedge_pnl_usd, 360 * XLM);
    assert_eq!(p.net_backing_usd, 1_800 * XLM);
    assert_eq!(p.backing_ratio_bps, 10_526);
    assert_eq!(p.delta_bps, 0);
}

#[test]
fn settle_and_redeem_at_backing_value() {
    let (e, vault, keeper, alice, bob, token_addr) = setup();
    vault.deposit(&alice, &(4_000 * XLM));
    vault.deposit(&bob, &(2_000 * XLM));
    vault.attest_hedge(&keeper, &(6_000 * XLM), &P30);
    vault.update_price(&keeper, &P24);
    // PnL $360 settled in XLM at $0.24 = 1,500 XLM keeper -> vault
    assert_eq!(vault.settle_hedge(&keeper), 1_500 * XLM);
    assert_eq!(vault.collateral_total(), 7_500 * XLM);
    let p = vault.proof_of_hedge();
    assert_eq!(p.hedge_entry_price, P24);
    assert_eq!(p.hedge_pnl_usd, 0);
    assert_eq!(p.net_backing_usd, 1_800 * XLM);
    // Alice redeems half her hUSD (570): share = 7500 * 570/1710 = 2,500 XLM = $600
    let xlm = TokenClient::new(&e, &token_addr);
    let before = xlm.balance(&alice);
    assert_eq!(vault.redeem(&alice, &(570 * XLM)), 2_500 * XLM);
    assert_eq!(xlm.balance(&alice) - before, 2_500 * XLM);
    assert_eq!(vault.balance_of(&alice), 570 * XLM);
    assert_eq!(vault.total_supply(), 1_140 * XLM);
}

#[test]
fn transfer_and_guards() {
    let (_e, vault, keeper, alice, bob, _t) = setup();
    vault.deposit(&alice, &(1_000 * XLM)); // 285 hUSD
    vault.transfer(&alice, &bob, &(85 * XLM));
    assert_eq!(vault.balance_of(&alice), 200 * XLM);
    assert_eq!(vault.balance_of(&bob), 85 * XLM);
    assert!(vault.try_deposit(&alice, &0).is_err());
    assert!(vault.try_redeem(&bob, &(1_000 * XLM)).is_err());
    assert!(vault.try_update_price(&alice, &P24).is_err()); // not keeper
    assert!(vault.try_attest_hedge(&alice, &(1_000 * XLM), &P30).is_err());
    vault.attest_hedge(&keeper, &(900 * XLM), &P30);
    let p = vault.proof_of_hedge();
    assert_eq!(p.delta_bps, -1_000); // 10% under-hedged, visible in proof
}
