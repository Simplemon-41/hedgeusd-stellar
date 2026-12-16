//! HedgeUSD on Stellar — Proof-of-Hedge Synthetic Dollar (Soroban).
//!
//! Deposit XLM collateral, mint hUSD (95% of collateral USD value), and a
//! keeper attests the matching XLM perp short that delta-neutralizes the
//! position. `proof_of_hedge` recomputes net backing onchain from stored
//! collateral, the attested hedge, and the keeper-posted mark price:
//!
//!   net_backing = collateral * mark + (hedge_entry - mark) * hedge_short
//!   backing_ratio = net_backing / hUSD_supply
//!
//! Honest boundary: Stellar has no perp precompile, so the short itself lives
//! on an external venue (simulated in this testnet demo) and is attested by
//! the keeper; hedge PnL is settled into the vault in XLM by `settle_hedge`.
//! Collateral custody, mint/redeem, price/hedge records, settlement transfers
//! and the backing proof are all real Soroban state. Testnet only.
#![no_std]

use soroban_sdk::{
    contract, contracterror, contractimpl, contracttype, symbol_short, token, Address, Env,
};

const SCALE: i128 = 10_000_000; // 1e7: stroops per XLM, hUSD units per $, price scale
const MINT_BPS: i128 = 9_500; // mint 95% of collateral USD value (5% buffer)
const BPS: i128 = 10_000;

#[contracterror]
#[derive(Copy, Clone, Debug, Eq, PartialEq)]
#[repr(u32)]
pub enum Error {
    InvalidAmount = 1,
    InvalidPrice = 2,
    InsufficientBalance = 3,
    NoSupply = 4,
    Overflow = 5,
    Unauthorized = 6,
}

#[contracttype]
#[derive(Clone)]
enum DataKey {
    Admin,
    Keeper,
    CollateralToken,
    Price,          // USD per XLM, scaled 1e7
    PriceLedger,    // ledger sequence of last price update
    CollateralTotal, // stroops held by vault (tracked)
    Supply,         // hUSD units (1e7 per $)
    HedgeShort,     // attested short size, stroops-equivalent XLM
    HedgeEntry,     // attested short entry price, scaled 1e7
    HedgeLedger,    // ledger sequence of last hedge attestation
    Rebalances,     // count of hedge attestations
    Balance(Address),
}

#[contracttype]
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct Proof {
    pub collateral_xlm: i128,      // stroops
    pub hedge_short_xlm: i128,     // stroops-equivalent
    pub hedge_entry_price: i128,   // scaled 1e7
    pub mark_price: i128,          // scaled 1e7
    pub collateral_usd: i128,      // scaled 1e7
    pub hedge_pnl_usd: i128,       // scaled 1e7, signed
    pub net_backing_usd: i128,     // scaled 1e7
    pub husd_supply: i128,         // scaled 1e7
    pub backing_ratio_bps: i128,   // 10_000 = 100%
    pub delta_bps: i128,           // (short - collateral)/collateral, signed bps
    pub price_ledger: u32,
    pub hedge_ledger: u32,
    pub rebalances: u32,
}

#[contract]
pub struct HedgeVault;

fn get_i128(e: &Env, k: &DataKey) -> i128 {
    e.storage().instance().get(k).unwrap_or(0)
}
fn set_i128(e: &Env, k: &DataKey, v: i128) {
    e.storage().instance().set(k, &v);
}
fn checked_mul_div(a: i128, b: i128, d: i128) -> Result<i128, Error> {
    a.checked_mul(b)
        .and_then(|x| x.checked_div(d))
        .ok_or(Error::Overflow)
}

#[contractimpl]
impl HedgeVault {
    pub fn __constructor(
        e: Env,
        admin: Address,
        keeper: Address,
        collateral_token: Address,
        initial_price: i128,
    ) -> Result<(), Error> {
        if initial_price <= 0 {
            return Err(Error::InvalidPrice);
        }
        let s = e.storage().instance();
        s.set(&DataKey::Admin, &admin);
        s.set(&DataKey::Keeper, &keeper);
        s.set(&DataKey::CollateralToken, &collateral_token);
        set_i128(&e, &DataKey::Price, initial_price);
        s.set(&DataKey::PriceLedger, &e.ledger().sequence());
        Ok(())
    }

    /// Deposit XLM collateral, mint hUSD at 95% of its USD value.
    /// Returns hUSD minted (1e7 units per dollar).
    pub fn deposit(e: Env, user: Address, amount: i128) -> Result<i128, Error> {
        user.require_auth();
        if amount <= 0 {
            return Err(Error::InvalidAmount);
        }
        let price = get_i128(&e, &DataKey::Price);
        let collateral_usd = checked_mul_div(amount, price, SCALE)?;
        let minted = checked_mul_div(collateral_usd, MINT_BPS, BPS)?;
        if minted <= 0 {
            return Err(Error::InvalidAmount);
        }
        let token_addr: Address = e.storage().instance().get(&DataKey::CollateralToken).unwrap();
        token::TokenClient::new(&e, &token_addr).transfer(
            &user,
            &e.current_contract_address(),
            &amount,
        );
        let bal_key = DataKey::Balance(user.clone());
        set_i128(&e, &bal_key, get_i128(&e, &bal_key) + minted);
        set_i128(&e, &DataKey::Supply, get_i128(&e, &DataKey::Supply) + minted);
        set_i128(
            &e,
            &DataKey::CollateralTotal,
            get_i128(&e, &DataKey::CollateralTotal) + amount,
        );
        e.events()
            .publish((symbol_short!("deposit"), user), (amount, minted));
        Ok(minted)
    }

    /// Burn hUSD, release a proportional share of vault collateral
    /// (redeem at net backing value). Returns XLM stroops released.
    pub fn redeem(e: Env, user: Address, husd_amount: i128) -> Result<i128, Error> {
        user.require_auth();
        if husd_amount <= 0 {
            return Err(Error::InvalidAmount);
        }
        let bal_key = DataKey::Balance(user.clone());
        let bal = get_i128(&e, &bal_key);
        if bal < husd_amount {
            return Err(Error::InsufficientBalance);
        }
        let supply = get_i128(&e, &DataKey::Supply);
        if supply <= 0 {
            return Err(Error::NoSupply);
        }
        let collateral = get_i128(&e, &DataKey::CollateralTotal);
        let released = checked_mul_div(collateral, husd_amount, supply)?;
        set_i128(&e, &bal_key, bal - husd_amount);
        set_i128(&e, &DataKey::Supply, supply - husd_amount);
        set_i128(&e, &DataKey::CollateralTotal, collateral - released);
        let token_addr: Address = e.storage().instance().get(&DataKey::CollateralToken).unwrap();
        token::TokenClient::new(&e, &token_addr).transfer(
            &e.current_contract_address(),
            &user,
            &released,
        );
        e.events()
            .publish((symbol_short!("redeem"), user), (husd_amount, released));
        Ok(released)
    }

    /// Transfer hUSD between accounts (internal ledger).
    pub fn transfer(e: Env, from: Address, to: Address, amount: i128) -> Result<(), Error> {
        from.require_auth();
        if amount <= 0 {
            return Err(Error::InvalidAmount);
        }
        let from_key = DataKey::Balance(from.clone());
        let bal = get_i128(&e, &from_key);
        if bal < amount {
            return Err(Error::InsufficientBalance);
        }
        set_i128(&e, &from_key, bal - amount);
        let to_key = DataKey::Balance(to.clone());
        set_i128(&e, &to_key, get_i128(&e, &to_key) + amount);
        e.events()
            .publish((symbol_short!("transfer"), from, to), amount);
        Ok(())
    }

    /// Keeper posts the XLM mark price (USD, scaled 1e7).
    pub fn update_price(e: Env, keeper: Address, price: i128) -> Result<(), Error> {
        Self::require_keeper(&e, &keeper)?;
        if price <= 0 {
            return Err(Error::InvalidPrice);
        }
        set_i128(&e, &DataKey::Price, price);
        e.storage()
            .instance()
            .set(&DataKey::PriceLedger, &e.ledger().sequence());
        e.events().publish((symbol_short!("price"),), price);
        Ok(())
    }

    /// Keeper attests the external perp short: size (XLM stroops-equivalent)
    /// and entry price. This is the rebalance record; delta vs collateral is
    /// exposed in `proof_of_hedge` for anyone to check.
    pub fn attest_hedge(
        e: Env,
        keeper: Address,
        short_xlm: i128,
        entry_price: i128,
    ) -> Result<(), Error> {
        Self::require_keeper(&e, &keeper)?;
        if short_xlm < 0 || entry_price <= 0 {
            return Err(Error::InvalidAmount);
        }
        set_i128(&e, &DataKey::HedgeShort, short_xlm);
        set_i128(&e, &DataKey::HedgeEntry, entry_price);
        e.storage()
            .instance()
            .set(&DataKey::HedgeLedger, &e.ledger().sequence());
        let n: u32 = e
            .storage()
            .instance()
            .get(&DataKey::Rebalances)
            .unwrap_or(0);
        e.storage().instance().set(&DataKey::Rebalances, &(n + 1));
        e.events()
            .publish((symbol_short!("hedge"),), (short_xlm, entry_price));
        Ok(())
    }

    /// Settle hedge PnL in XLM at the current mark: profit flows keeper ->
    /// vault, loss flows vault -> keeper (margin). Entry resets to mark.
    /// Returns signed XLM stroops moved into the vault.
    pub fn settle_hedge(e: Env, keeper: Address) -> Result<i128, Error> {
        Self::require_keeper(&e, &keeper)?;
        let mark = get_i128(&e, &DataKey::Price);
        let entry = get_i128(&e, &DataKey::HedgeEntry);
        let short = get_i128(&e, &DataKey::HedgeShort);
        if short == 0 || entry == 0 {
            return Ok(0);
        }
        let pnl_usd = checked_mul_div(entry - mark, short, SCALE)?;
        // Convert USD PnL to XLM stroops at mark: pnl_xlm = pnl_usd / mark * SCALE
        let pnl_xlm = checked_mul_div(pnl_usd, SCALE, mark)?;
        let token_addr: Address = e.storage().instance().get(&DataKey::CollateralToken).unwrap();
        let client = token::TokenClient::new(&e, &token_addr);
        if pnl_xlm > 0 {
            client.transfer(&keeper, &e.current_contract_address(), &pnl_xlm);
            set_i128(
                &e,
                &DataKey::CollateralTotal,
                get_i128(&e, &DataKey::CollateralTotal) + pnl_xlm,
            );
        } else if pnl_xlm < 0 {
            let out = -pnl_xlm;
            if out > get_i128(&e, &DataKey::CollateralTotal) {
                return Err(Error::InsufficientBalance);
            }
            client.transfer(&e.current_contract_address(), &keeper, &out);
            set_i128(
                &e,
                &DataKey::CollateralTotal,
                get_i128(&e, &DataKey::CollateralTotal) - out,
            );
        }
        set_i128(&e, &DataKey::HedgeEntry, mark);
        e.storage()
            .instance()
            .set(&DataKey::HedgeLedger, &e.ledger().sequence());
        e.events().publish((symbol_short!("settle"),), pnl_xlm);
        Ok(pnl_xlm)
    }

    /// The proof: net backing recomputed from onchain records.
    pub fn proof_of_hedge(e: Env) -> Result<Proof, Error> {
        let collateral = get_i128(&e, &DataKey::CollateralTotal);
        let short = get_i128(&e, &DataKey::HedgeShort);
        let entry = get_i128(&e, &DataKey::HedgeEntry);
        let mark = get_i128(&e, &DataKey::Price);
        let supply = get_i128(&e, &DataKey::Supply);
        let collateral_usd = checked_mul_div(collateral, mark, SCALE)?;
        let hedge_pnl_usd = if short > 0 && entry > 0 {
            checked_mul_div(entry - mark, short, SCALE)?
        } else {
            0
        };
        let net = collateral_usd + hedge_pnl_usd;
        let ratio = if supply > 0 {
            checked_mul_div(net, BPS, supply)?
        } else {
            0
        };
        let delta = if collateral > 0 {
            checked_mul_div(short - collateral, BPS, collateral)?
        } else {
            0
        };
        Ok(Proof {
            collateral_xlm: collateral,
            hedge_short_xlm: short,
            hedge_entry_price: entry,
            mark_price: mark,
            collateral_usd,
            hedge_pnl_usd,
            net_backing_usd: net,
            husd_supply: supply,
            backing_ratio_bps: ratio,
            delta_bps: delta,
            price_ledger: e.storage().instance().get(&DataKey::PriceLedger).unwrap_or(0),
            hedge_ledger: e.storage().instance().get(&DataKey::HedgeLedger).unwrap_or(0),
            rebalances: e.storage().instance().get(&DataKey::Rebalances).unwrap_or(0),
        })
    }

    pub fn balance_of(e: Env, user: Address) -> i128 {
        get_i128(&e, &DataKey::Balance(user))
    }
    pub fn total_supply(e: Env) -> i128 {
        get_i128(&e, &DataKey::Supply)
    }
    pub fn price(e: Env) -> i128 {
        get_i128(&e, &DataKey::Price)
    }
    pub fn collateral_total(e: Env) -> i128 {
        get_i128(&e, &DataKey::CollateralTotal)
    }
    pub fn keeper(e: Env) -> Address {
        e.storage().instance().get(&DataKey::Keeper).unwrap()
    }

    fn require_keeper(e: &Env, keeper: &Address) -> Result<(), Error> {
        keeper.require_auth();
        let stored: Address = e.storage().instance().get(&DataKey::Keeper).unwrap();
        if *keeper != stored {
            return Err(Error::Unauthorized);
        }
        Ok(())
    }
}

#[cfg(test)]
mod test;
