#!/usr/bin/env python3
"""Generate the HedgeUSD-on-Stellar static site.

Skin follows SealedPay (sealedpay.cmd.page): dark emerald/cyan, grouped
top-right MENU, one page per menu item, Connect Wallet button. Content is
HedgeUSD: synthetic dollar hedged on Stellar. Run: python3 tools/build-site.py
"""
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

GROUPS = [
    ("Produk", [
        ("vault", "Vault", "Deposit XLM, mint hUSD"),
        ("proof", "Proof of Hedge", "Backing ratio, recomputed onchain"),
        ("keeper", "Keeper", "Attest short, settle PnL, rebalance"),
        ("risk", "Risk", "Shock simulator, limits, failure modes"),
    ]),
    ("Token & Dana", [
        ("husd", "hUSD Token", "Supply, ratio, contract IDs"),
        ("faucet", "Faucet", "Free testnet XLM (friendbot)"),
        ("swap", "Swap", "SOON — not live yet", True),
        ("transfer", "Transfer", "Send hUSD to a wallet"),
    ]),
    ("Akun", [
        ("profile", "Profile", "Wallet & HedgeUSD ID status"),
        ("wallet", "Wallet", "Freighter / Varial connection"),
        ("settings", "Settings", "Network, RPC, local data"),
        ("connect", "Connect Wallet", "Stellar wallet, testnet"),
        ("connect-discord", "Connect Discord", "SOON — not live yet", True),
    ]),
    ("Developer", [
        ("api", "API", "HedgeUSD ID, API key, Agent API"),
    ]),
    ("Bantuan", [
        ("guide", "How to Use", "Deposit · hedge · prove · redeem"),
        ("security", "Security Rules", "What users must obey"),
        ("roadmap", "Roadmap", "Done, in progress, next"),
        ("whitepaper", "Whitepaper", "Design, math, honest limits"),
        ("architecture", "Architecture", "Vault, keeper adapter, proof"),
    ]),
]

CSS = """
@font-face{font-family:"Plus Jakarta Sans";src:url("fonts/PlusJakartaSans-Variable.ttf") format("truetype");font-weight:200 800;font-display:swap}
@font-face{font-family:"JetBrains Mono";src:url("fonts/JetBrainsMono-Variable.ttf") format("truetype");font-weight:100 800;font-display:swap}
:root{--bg:#070d1a;--card:rgba(255,255,255,.04);--line:rgba(255,255,255,.10);--txt:#e2e8f0;--mut:#94a3b8;--acc:#34d399;--acc2:#22d3ee;--warn:#fbbf24}
*{box-sizing:border-box;margin:0}
html,body{overflow-x:clip}
body{background:var(--bg);color:var(--txt);font-family:"Plus Jakarta Sans",system-ui,sans-serif;line-height:1.6}
a{color:var(--acc2)}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
header.top{position:sticky;top:0;z-index:20;background:rgba(7,13,26,.92);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.nav{display:flex;align-items:center;gap:12px;padding:12px 0;flex-wrap:wrap}
.logo{display:flex;align-items:center;gap:10px;font-size:20px;font-weight:800;color:#fff;text-decoration:none}
.logo img{width:36px;height:36px;border-radius:9px}
.logo span{color:var(--acc)}
.logo small{color:var(--mut);font-size:13px;font-weight:600}
.nav .sp{margin-left:auto;display:flex;gap:10px;align-items:center;position:relative}
.btn{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:9px 16px;border-radius:12px;font-weight:800;text-decoration:none;font-size:14px;border:1px solid var(--line);background:#0f172a;color:#fff;cursor:pointer}
.btn.primary{background:linear-gradient(90deg,#059669,#0891b2);border:0;color:#fff}
.btn:disabled{opacity:.45;cursor:not-allowed}
.menu{position:absolute;right:0;top:52px;width:288px;max-width:calc(100vw - 2rem);max-height:80vh;overflow-y:auto;border-radius:16px;border:1px solid #334155;background:#0f172a;padding:4px 0;box-shadow:0 24px 60px rgba(0,0,0,.6);display:none;z-index:50}
.menu.open{display:block}
.menu h4{padding:10px 16px 4px;font-size:11px;font-weight:800;letter-spacing:.12em;color:var(--acc);text-transform:uppercase}
.menu .grp+.grp{border-top:1px solid #1e293b;margin-top:4px}
.menu a{display:block;padding:9px 16px;text-decoration:none;color:#fff}
.menu a:hover{background:rgba(255,255,255,.08)}
.menu a b{font-size:14px}
.menu a small{display:block;color:var(--mut);font-size:12px}
.menu a.soon{opacity:.55;pointer-events:none}
.soon-tag{background:var(--warn);color:#0f172a;border-radius:999px;padding:1px 8px;font-size:10px;font-weight:800;margin-left:6px}
.hero-shell{position:relative;overflow:hidden;border:1px solid rgba(52,211,153,.2);border-radius:32px;padding:36px 32px;margin:28px 0;
 background:radial-gradient(900px 480px at 85% -20%,rgba(16,185,129,.28),transparent 60%),radial-gradient(700px 420px at 0% 110%,rgba(34,211,238,.18),transparent 55%),linear-gradient(145deg,#0a1628,#071120 55%,#05140f)}
.hero-grid{position:absolute;inset:0;pointer-events:none;opacity:.5;background-image:linear-gradient(rgba(148,163,184,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(148,163,184,.07) 1px,transparent 1px);background-size:44px 44px}
.hero-shell>*{position:relative}
.badge{display:inline-flex;border:1px solid rgba(52,211,153,.35);background:rgba(16,185,129,.10);color:#6ee7b7;border-radius:999px;padding:4px 12px;font-size:11px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;margin:0 6px 8px 0}
.badge.b2{border-color:rgba(34,211,238,.35);background:rgba(34,211,238,.10);color:#67e8f9}
.badge.b3{border-color:rgba(251,191,36,.35);background:rgba(251,191,36,.10);color:#fcd34d}
h1{font-size:clamp(38px,7vw,64px);line-height:1.02;letter-spacing:-1.5px;color:#fff}
h1 .grad{background:linear-gradient(90deg,#6ee7b7,#5eead4,#67e8f9);-webkit-background-clip:text;background-clip:text;color:transparent}
.lead{font-size:clamp(16px,2.4vw,20px);color:#cbd5e1;max-width:760px;margin:18px 0 24px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin-top:28px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px}
.stat b{font-family:"JetBrains Mono",monospace;font-size:24px;color:var(--acc)}
.stat p{color:var(--mut);font-size:13px}
section{padding:36px 0}
h2{font-size:clamp(26px,4vw,36px);letter-spacing:-.8px;color:#fff;margin-bottom:12px}
.sub{color:var(--mut);max-width:800px;margin-bottom:24px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:24px}
.card h3{color:#fff;margin-bottom:8px}
.card p,.card li{color:var(--mut);font-size:15px}
.num{width:38px;height:38px;border-radius:10px;background:linear-gradient(135deg,var(--acc),var(--acc2));color:#052e22;font-weight:800;display:flex;align-items:center;justify-content:center;margin-bottom:14px}
.panel{background:rgba(2,6,23,.7);border:1px solid var(--line);border-radius:24px;padding:26px}
.tag{display:inline-block;background:var(--acc);color:#052e22;font-weight:800;font-size:12px;letter-spacing:.08em;padding:3px 12px;border-radius:999px;text-transform:uppercase}
.tag.demo{background:var(--warn);color:#3a2a00}
.rows{margin-top:18px;display:grid;gap:12px}
.row{display:flex;justify-content:space-between;gap:16px;border-bottom:1px dashed var(--line);padding-bottom:10px;flex-wrap:wrap}
.row span{color:var(--mut)} .row b{font-variant-numeric:tabular-nums;color:#fff}
.bar{height:14px;background:#12303f;border-radius:999px;overflow:hidden;margin-top:18px}
.bar i{display:block;height:100%;background:linear-gradient(90deg,var(--acc),var(--acc2))}
code{background:#12303f;padding:2px 8px;border-radius:6px;font-size:13px;word-break:break-all;font-family:"JetBrains Mono",monospace}
.mono{font-family:"JetBrains Mono",monospace;font-size:13px;word-break:break-all}
table{width:100%;border-collapse:collapse;font-size:15px}
th,td{text-align:left;padding:12px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--acc)} td{color:var(--mut)} td:first-child{color:var(--txt)}
.arch{font-family:"JetBrains Mono",monospace;font-size:13px;background:#081a25;border:1px solid var(--line);border-radius:16px;padding:22px;overflow-x:auto;white-space:pre;color:var(--mut)}
details{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 22px;margin-bottom:12px}
summary{font-weight:700;cursor:pointer;color:#fff}
details p{color:var(--mut);margin-top:10px}
input[type=range]{width:100%}
input[type=number],input[type=text]{background:#0f172a;border:1px solid var(--line);border-radius:10px;color:#fff;padding:10px 12px;font-size:15px;width:100%}
label{color:var(--mut);font-size:14px;display:block;margin:12px 0 6px}
footer{border-top:1px solid var(--line);padding:32px 0 44px;color:var(--mut);font-size:14px}
.quick{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
.quick a{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px;text-decoration:none}
.quick b{color:#fff;display:block}.quick small{color:var(--mut)}
"""

JS = r"""
(function(){
  var base = document.body.dataset.base || './';
  var btn=document.getElementById('menu-btn'), menu=document.getElementById('menu');
  if(btn&&menu){btn.addEventListener('click',function(e){e.stopPropagation();menu.classList.toggle('open');});
    document.addEventListener('click',function(e){if(!menu.contains(e.target))menu.classList.remove('open');});
    document.addEventListener('keydown',function(e){if(e.key==='Escape')menu.classList.remove('open');});}
  function fmt(n,d){return n.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});}
  window.HUSD={fmt:fmt,base:base};
  // Wallet: Freighter/Varial detection only — never fake a connection.
  var wbtn=document.getElementById('wallet-btn');
  function setWallet(txt){if(wbtn)wbtn.textContent=txt;
    document.querySelectorAll('[data-wallet-status]').forEach(function(el){el.textContent=txt;});}
  window.HUSD.connectWallet=async function(){
    try{
      var api=window.freighterApi||window.freighter;
      if(!api||!api.requestAccess){setWallet('No Stellar wallet detected');return null;}
      var r=await api.requestAccess(); var addr=(r&&r.address)||r;
      if(addr){localStorage.setItem('husd-wallet',addr);setWallet(addr.slice(0,6)+'…'+addr.slice(-4));
        document.querySelectorAll('[data-needs-wallet]').forEach(function(el){el.disabled=false;});
        return addr;}
      setWallet('Wallet not connected');return null;
    }catch(e){setWallet('Wallet connection rejected');return null;}
  };
  if(wbtn)wbtn.addEventListener('click',window.HUSD.connectWallet);
  var saved=localStorage.getItem('husd-wallet');
  if(saved){setWallet(saved.slice(0,6)+'…'+saved.slice(-4));
    document.querySelectorAll('[data-needs-wallet]').forEach(function(el){el.disabled=false;});}
  document.querySelectorAll('[data-copy]').forEach(function(el){
    el.addEventListener('click',function(){navigator.clipboard&&navigator.clipboard.writeText(el.dataset.copy);
      var t=el.textContent;el.textContent='Copied';setTimeout(function(){el.textContent=t;},1200);});});
  // Proof snapshot from config.json (recorded testnet exercise)
  var rows=document.getElementById('proof-rows');
  fetch(base+'config.json').then(function(r){return r.json();}).then(function(cfg){
    window.HUSD.cfg=cfg; var p=cfg.proof; if(!p)return;
    var a=p.proof_after_shock,S=1e7;
    function row(k,v){return '<div class="row"><span>'+k+'</span><b>'+v+'</b></div>';}
    if(rows){rows.innerHTML=
      row('Vault contract','<span class="mono">'+cfg.vault+'</span>')+
      row('XLM collateral in vault',fmt(a.collateral_xlm/S,0)+' XLM')+
      row('Attested perp short','−'+fmt(a.hedge_short_xlm/S,0)+' XLM @ $'+fmt(a.hedge_entry_price/S,4))+
      row('Mark price after simulated −20% shock','$'+fmt(a.mark_price/S,4)+' (source: '+p.price_source+')')+
      row('Collateral value','$'+fmt(a.collateral_usd/S,2))+
      row('Hedge PnL','+$'+fmt(a.hedge_pnl_usd/S,2))+
      row('Net backing','$'+fmt(a.net_backing_usd/S,2))+
      row('hUSD supply',fmt(a.husd_supply/S,2)+' hUSD')+
      row('Backing ratio',fmt(a.backing_ratio_bps/100,2)+'%')+
      row('Delta drift',fmt(a.delta_bps/100,2)+'%')+
      row('PnL settled into vault',fmt(p.settled_xlm_stroops/S,0)+' XLM')+
      row('Alice redeemed',fmt(p.redeemed_xlm_stroops/S,0)+' XLM');
      var bar=document.getElementById('proof-bar'); if(bar)bar.style.width=Math.min(100,a.backing_ratio_bps/100-5)+'%';
      var tag=document.getElementById('proof-tag'); if(tag)tag.textContent='Testnet proof · ledger '+p.ledger;
      var note=document.getElementById('proof-note');
      if(note)note.innerHTML='Verify: <a href="'+cfg.deployment.explorer+'">contract on stellar.expert</a> · or run <code>stellar contract invoke --id '+cfg.vault+' --network testnet -- proof_of_hedge</code>. '+p.hedge_label+'.';
    }
    document.querySelectorAll('[data-vault-id]').forEach(function(el){el.textContent=cfg.vault;});
    document.querySelectorAll('[data-supply]').forEach(function(el){el.textContent=fmt(p.proof_final.husd_supply/S,2)+' hUSD';});
    document.querySelectorAll('[data-ratio]').forEach(function(el){el.textContent=fmt(p.proof_final.backing_ratio_bps/100,2)+'%';});
    var priceEl=document.getElementById('calc-price'); if(priceEl&&!priceEl.value)priceEl.value=(p.initial_price_scaled/S).toFixed(4);
    if(window.HUSD.onConfig)window.HUSD.onConfig(cfg);
  }).catch(function(){var t=document.getElementById('proof-tag');if(t)t.textContent='Proof snapshot unavailable — see proof.json in repo';});
  // Shock simulator (local math, labeled)
  var range=document.getElementById('s-range');
  if(range){var entry=0.113033,coll=6000,supply=coll*entry*0.95;
    var tick=function(){var move=+range.value,px=entry*(1+move/100),cu=coll*px,pnl=(entry-px)*coll,net=cu+pnl;
      document.getElementById('s-move').textContent=(move>0?'+':'')+move+'% ($'+fmt(px,4)+')';
      document.getElementById('s-coll').textContent='$'+fmt(cu,0);
      document.getElementById('s-pnl').textContent=(pnl>=0?'+$':'−$')+fmt(Math.abs(pnl),0);
      document.getElementById('s-ratio').textContent='$'+fmt(net,0)+' / '+fmt(supply,0)+' hUSD = '+fmt(net/supply*100,1)+'%';};
    range.addEventListener('input',tick);tick();}
  // Deposit calculator (simulation)
  var amt=document.getElementById('calc-amount');
  if(amt){var calc=function(){var a=+amt.value||0,pr=+document.getElementById('calc-price').value||0;
      document.getElementById('calc-out').textContent=fmt(a*pr*0.95,2)+' hUSD (95% of $'+fmt(a*pr,2)+')';};
    amt.addEventListener('input',calc);document.getElementById('calc-price').addEventListener('input',calc);
    window.HUSD.onConfig=calc;calc();}
  // HedgeUSD ID + API key: local generation, wallet-gated, hash only stored
  var genId=document.getElementById('gen-id'), genKey=document.getElementById('gen-key');
  function rand(n){var b=new Uint8Array(n);crypto.getRandomValues(b);return b;}
  function hex(b){return Array.from(b).map(function(x){return x.toString(16).padStart(2,'0');}).join('');}
  if(genId)genId.addEventListener('click',function(){
    var id='HUSD-'+hex(rand(2)).toUpperCase()+'-'+hex(rand(2)).toUpperCase()+'-'+hex(rand(2)).toUpperCase();
    localStorage.setItem('husd-id',id);localStorage.setItem('husd-id-wallet',localStorage.getItem('husd-wallet')||'');
    document.getElementById('id-out').textContent=id;});
  if(genKey)genKey.addEventListener('click',async function(){
    var key='hsk_live_'+hex(rand(32));
    var hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(key));
    localStorage.setItem('husd-key-hash',hex(new Uint8Array(hash)));
    document.getElementById('key-out').textContent=key+'  (shown once — save it now)';});
  var idOut=document.getElementById('id-out');
  if(idOut&&localStorage.getItem('husd-id'))idOut.textContent=localStorage.getItem('husd-id');
})();
"""

def menu_html(base):
    out = []
    for group, items in GROUPS:
        out.append('<div class="grp"><h4>%s</h4>' % group)
        for item in items:
            slug, label, sub = item[0], item[1], item[2]
            soon = len(item) > 3
            if soon:
                out.append('<a class="soon" aria-disabled="true"><b>%s<span class="soon-tag">SOON</span></b><small>%s</small></a>' % (label, sub))
            else:
                out.append('<a href="%s%s/"><b>%s</b><small>%s</small></a>' % (base, slug, label, sub))
        out.append('</div>')
    return "".join(out)

def page(title, desc, base, body):
    return f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — HedgeUSD on Stellar</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title} — HedgeUSD on Stellar">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:image" content="{base}assets/banner-1280x640.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{base}assets/banner-x-1500x500.png">
<link rel="icon" type="image/png" href="{base}assets/favicon.png">
<link rel="stylesheet" href="{base}style.css">
</head>
<body data-base="{base}">
<header class="top"><div class="wrap nav">
<a class="logo" href="{base}"><img src="{base}assets/logo-512.png" alt="HedgeUSD logo">Hedge<span>USD</span><small>on Stellar</small></a>
<div class="sp">
<a class="btn primary" href="{base}api/">API</a>
<button class="btn" id="menu-btn" aria-haspopup="menu">☰ MENU ▾</button>
<button class="btn" id="wallet-btn">Connect Wallet</button>
<div class="menu" id="menu" role="menu" aria-label="Site menu">{menu_html(base)}</div>
</div></div></header>
<div class="wrap">{body}</div>
<footer><div class="wrap">
<p><b>HedgeUSD on Stellar</b> — Proof-of-Hedge Synthetic Dollar. Built for Stellar Hacks: Full Orbit (DoraHacks). Testnet only; nothing here is financial advice.</p>
<p style="margin-top:8px">Repo: <a href="https://github.com/Simplemon-41/hedgeusd-stellar">github.com/Simplemon-41/hedgeusd-stellar</a> · Vault: <span class="mono" data-vault-id>loading…</span></p>
</div></footer>
<script src="{base}app.js"></script>
</body></html>
"""

PROOF_PANEL = """
<div class="panel"><span class="tag" id="proof-tag">Loading testnet proof…</span>
<div class="rows" id="proof-rows"></div>
<div class="bar"><i id="proof-bar" style="width:0%"></i></div>
<p style="color:var(--mut);font-size:14px;margin-top:14px" id="proof-note"></p></div>
"""

SIM_PANEL = """
<div class="panel"><span class="tag demo">Simulation — local math, not chain data</span>
<div class="rows">
<div class="row"><span>XLM price move</span><b id="s-move">0%</b></div>
<div class="row"><span>Collateral value (6,000 XLM)</span><b id="s-coll">—</b></div>
<div class="row"><span>Hedge PnL (short 6,000 XLM)</span><b id="s-pnl">—</b></div>
<div class="row"><span>Net backing / hUSD supply</span><b id="s-ratio">—</b></div>
</div>
<input type="range" id="s-range" min="-60" max="60" value="0" step="1" aria-label="XLM price move percent">
</div>
"""

PAGES = {
"vault": ("Vault", "Deposit XLM into the HedgeUSD Soroban vault and mint hUSD at 95% of collateral value.", f"""
<section><h2>Vault — deposit XLM, mint hUSD</h2>
<p class="sub">XLM moves into the Soroban vault (native asset SAC custody). The vault mints hUSD at 95% of the collateral's USD value at the keeper-posted mark price — a 5% buffer, so backing starts at 105.26%.</p>
<div class="grid">
<div class="card"><h3>Deposit calculator</h3><p>Simulation of the contract math. Real deposits are signed by your wallet via the contract call below.</p>
<label>XLM amount</label><input type="number" id="calc-amount" value="4000" min="0">
<label>XLM price (USD)</label><input type="number" id="calc-price" step="0.0001" min="0">
<div class="rows"><div class="row"><span>You mint</span><b id="calc-out">—</b></div></div></div>
<div class="card"><h3>Deposit on testnet</h3><p>Vault contract:</p><p class="mono" data-vault-id>loading…</p>
<p style="margin-top:10px"><code>stellar contract invoke --id &lt;vault&gt; --source &lt;you&gt; --network testnet -- deposit --user &lt;you&gt; --amount 40000000000</code></p>
<p style="margin-top:10px">Amount is in stroops (1 XLM = 10,000,000). Get free testnet XLM from the <a href="../faucet/">Faucet</a> page.</p></div>
<div class="card"><h3>Redeem</h3><p>Burn hUSD and release a proportional share of vault collateral at net backing value. In the recorded exercise Alice redeemed half her hUSD and received 2,500 XLM after PnL settlement.</p>
<p style="margin-top:10px"><code>… -- redeem --user &lt;you&gt; --husd_amount &lt;units&gt;</code></p></div>
</div></section>"""),
"proof": ("Proof of Hedge", "Backing ratio recomputed onchain by proof_of_hedge(): collateral, attested short, PnL, net backing, delta.", f"""
<section><h2>Proof of Hedge</h2>
<p class="sub">Snapshot of the real Stellar testnet exercise recorded in <code>proof.json</code>: deposits, hedge attestation, a simulated −20% price shock, PnL settlement, redemption, rebalance. The ratio held at 105.26% and delta returned to 0 — computed by the contract, not by this page.</p>
{PROOF_PANEL}
<div class="grid" style="margin-top:16px">
<div class="card"><h3>The math</h3><p><code>net = collateral·mark + (entry−mark)·short</code><br><code>ratio = net / supply</code><br><code>delta = (short−collateral)/collateral</code></p></div>
<div class="card"><h3>Verify it yourself</h3><p>One command, no trust in us:</p><p><code>stellar contract invoke --id &lt;vault&gt; --network testnet -- proof_of_hedge</code></p></div>
<div class="card"><h3>Honest boundary</h3><p>Collateral, supply, records and proof are real Soroban state. The perp venue is simulated on testnet and the short is keeper-attested — labeled everywhere, never hidden.</p></div>
</div></section>"""),
"keeper": ("Keeper", "The keeper attests the delta-neutral short, posts mark prices, settles PnL and rebalances. It cannot withdraw collateral or mint.", """
<section><h2>Keeper — attest, settle, rebalance</h2>
<p class="sub">Stellar has no perp precompile, so the hedge short lives on an external venue and the keeper attests it onchain. The attestation is public: delta drift versus collateral shows in <code>proof_of_hedge()</code>, so under-hedging cannot hide.</p>
<div class="grid">
<div class="card"><div class="num">1</div><h3>Post mark price</h3><p><code>update_price(keeper, price)</code> — USD ×1e7, with the ledger sequence recorded. Demo price source (CoinGecko live XLM/USD) is recorded in <code>proof.json</code>.</p></div>
<div class="card"><div class="num">2</div><h3>Attest the short</h3><p><code>attest_hedge(keeper, short_xlm, entry_price)</code> — the rebalance record. Each attestation increments the public rebalance counter.</p></div>
<div class="card"><div class="num">3</div><h3>Settle PnL</h3><p><code>settle_hedge(keeper)</code> — profit flows keeper → vault in XLM, loss flows vault → keeper as margin; entry resets to mark.</p></div>
<div class="card"><h3>What the keeper cannot do</h3><p>Withdraw collateral. Mint hUSD. Change balances. Only the three functions above, enforced by stored keeper address + auth. Production still needs a bonded keeper or a venue with onchain position reads — stated plainly.</p></div>
</div></section>"""),
"risk": ("Risk", "Shock simulator, mint buffer, delta drift, funding and keeper risks — and what the contract does about each.", f"""
<section><h2>Risk — what can break, and the guardrails</h2>
<p class="sub">Drag the XLM price: collateral value and hedge PnL cancel while delta is neutral. Then read the failure modes we do not hide.</p>
{SIM_PANEL}
<table style="margin-top:24px">
<tr><th>Risk</th><th>Guardrail in this build</th><th>Residual</th></tr>
<tr><td>XLM price crash</td><td>Delta-neutral short; PnL offsets collateral loss; 95% mint buffer</td><td>Gap risk if hedge is under-attested between rebalances</td></tr>
<tr><td>Delta drift</td><td>Public <code>delta_bps</code> in every proof; keeper rebalances after deposit/redeem</td><td>Drift visible, not auto-fixed onchain</td></tr>
<tr><td>Keeper dishonesty</td><td>Keeper cannot withdraw/mint; attestation + counter public</td><td>False attestation possible — bonded keeper needed for mainnet</td></tr>
<tr><td>Funding bleed</td><td>Short funding cost is a real carry cost, disclosed</td><td>Long-run ratio decays without yield offset</td></tr>
<tr><td>Price source</td><td>Keeper-posted mark, source recorded in proof.json</td><td>Production should read Reflector/Pyth oracle onchain</td></tr>
</table></section>"""),
"husd": ("hUSD Token", "hUSD supply, backing ratio, vault and collateral contract IDs on Stellar testnet.", """
<section><h2>hUSD Token</h2>
<p class="sub">hUSD is the synthetic dollar minted by the vault: 7 decimals, transferable internal ledger, redeemable for a proportional share of collateral at net backing value.</p>
<div class="stats">
<div class="stat"><b data-supply>—</b><p>hUSD supply (final proof)</p></div>
<div class="stat"><b data-ratio>—</b><p>Backing ratio</p></div>
<div class="stat"><b>95%</b><p>Mint ratio vs collateral USD value</p></div>
<div class="stat"><b>7</b><p>Decimals (1e7 units per dollar)</p></div>
</div>
<div class="panel" style="margin-top:20px"><div class="rows">
<div class="row"><span>Vault contract</span><b class="mono" data-vault-id>loading…</b></div>
<div class="row"><span>Collateral</span><b>Native XLM (Stellar Asset Contract)</b></div>
<div class="row"><span>Network</span><b>Stellar testnet</b></div>
</div></div></section>"""),
"faucet": ("Faucet", "Get free Stellar testnet XLM from friendbot to try the HedgeUSD vault.", """
<section><h2>Faucet — free testnet XLM</h2>
<p class="sub">Stellar testnet accounts are funded by friendbot with 10,000 testnet XLM. No real money, ever.</p>
<div class="grid">
<div class="card"><div class="num">1</div><h3>Create a testnet account</h3><p>Install Freighter/Varial, switch to Testnet, copy your <code>G…</code> address. Or with the CLI: <code>stellar keys generate me --fund</code></p></div>
<div class="card"><div class="num">2</div><h3>Fund it</h3><p><code>curl "https://friendbot.stellar.org?addr=&lt;your-address&gt;"</code></p></div>
<div class="card"><div class="num">3</div><h3>Deposit</h3><p>Head to the <a href="../vault/">Vault</a> and deposit — the recorded exercise used 4,000 + 2,000 XLM.</p></div>
</div></section>"""),
"swap": ("Swap", "Swap is not live yet.", """
<section><h2>Swap — SOON</h2>
<p class="sub">Not live yet, and we will not fake it. hUSD today is minted/redeemed through the vault and transferred wallet-to-wallet. A DEX pool (e.g. Soroswap/Aquarius) is on the roadmap after the hackathon.</p></section>"""),
"transfer": ("Transfer", "Send hUSD to another Stellar wallet with the vault transfer function.", """
<section><h2>Transfer hUSD</h2>
<p class="sub">hUSD moves on the vault's internal ledger: instant, one Soroban call, sender-authorized.</p>
<div class="panel"><p><code>stellar contract invoke --id &lt;vault&gt; --source &lt;you&gt; --network testnet -- transfer --from &lt;you&gt; --to &lt;recipient&gt; --amount &lt;units&gt;</code></p>
<p style="color:var(--mut);margin-top:12px">Units are 1e7 per dollar (100 hUSD = 1000000000). Double-check the recipient <code>G…</code> address — testnet transfers are still irreversible.</p></div></section>"""),
"profile": ("Profile", "Your wallet and HedgeUSD ID status, stored only in this browser.", """
<section><h2>Profile</h2>
<p class="sub">Everything here is local to your browser. HedgeUSD has no account server and collects nothing.</p>
<div class="panel"><div class="rows">
<div class="row"><span>Wallet</span><b data-wallet-status>Not connected</b></div>
<div class="row"><span>HedgeUSD ID</span><b class="mono" id="id-out">Not generated — see API page</b></div>
<div class="row"><span>Network</span><b>Stellar testnet</b></div>
</div></div></section>"""),
"wallet": ("Wallet", "Connect Freighter or Varial on Stellar testnet. No wallet detected means we say so — never a fake connection.", """
<section><h2>Wallet</h2>
<p class="sub">Connect Freighter/Varial to use wallet-gated features (HedgeUSD ID + API key generation). If no Stellar wallet extension is detected, the button says so plainly.</p>
<div class="panel"><div class="rows">
<div class="row"><span>Status</span><b data-wallet-status>Not connected</b></div>
</div>
<button class="btn primary" style="margin-top:16px" onclick="HUSD.connectWallet()">Connect Wallet</button>
<p style="color:var(--mut);margin-top:12px">Testnet only. HedgeUSD never asks for your secret key or seed phrase — signing belongs to your wallet.</p></div></section>"""),
"settings": ("Settings", "Network, RPC and local data controls.", """
<section><h2>Settings</h2>
<div class="panel"><div class="rows">
<div class="row"><span>Network</span><b>Stellar testnet</b></div>
<div class="row"><span>RPC</span><b class="mono">https://soroban-testnet.stellar.org</b></div>
<div class="row"><span>Explorer</span><b>stellar.expert (testnet)</b></div>
</div>
<button class="btn" style="margin-top:16px" onclick="localStorage.removeItem('husd-wallet');localStorage.removeItem('husd-id');localStorage.removeItem('husd-key-hash');location.reload()">Delete local data</button>
<p style="color:var(--mut);margin-top:12px">Deletes wallet address, HedgeUSD ID and API-key hash from this browser. Nothing was ever sent to a server.</p></div></section>"""),
"connect": ("Connect Wallet", "Connect a Stellar wallet (Freighter/Varial) on testnet.", """
<section><h2>Connect Wallet</h2>
<p class="sub">One wallet, testnet only. Connection is reported only when the extension itself returns your address.</p>
<div class="panel"><div class="rows"><div class="row"><span>Status</span><b data-wallet-status>Not connected</b></div></div>
<button class="btn primary" style="margin-top:16px" onclick="HUSD.connectWallet()">Connect Freighter / Varial</button></div></section>"""),
"api": ("API", "HedgeUSD ID and API key generation (wallet-gated, local), plus the Agent API manifest.", """
<section><h2>API — HedgeUSD ID, API key, Agent API</h2>
<p class="sub">Generate a HedgeUSD ID and API key for your own agent/SDK. Generation requires a connected wallet, like SealedPay. Honest limit: this is a static site with no server, so the key is a local identity for your own tooling — only its SHA-256 hash is stored, in your browser. Onchain actions still use your own wallet.</p>
<div class="grid">
<div class="card"><h3>HedgeUSD ID</h3><p class="mono" id="id-out">Not generated</p>
<button class="btn primary" id="gen-id" data-needs-wallet disabled style="margin-top:12px">Generate ID (connect wallet first)</button></div>
<div class="card"><h3>API key</h3><p class="mono" id="key-out">Not generated</p>
<button class="btn primary" id="gen-key" data-needs-wallet disabled style="margin-top:12px">Generate API key (connect wallet first)</button></div>
<div class="card"><h3>Agent API</h3><p>Machine manifest: <a href="../api/agent.json"><code>api/agent.json</code></a> · LLM brief: <a href="../llms.txt"><code>llms.txt</code></a></p>
<p style="margin-top:8px">Actions: <code>hedge.proof</code> (read-only), <code>hedge.deposit</code>, <code>hedge.redeem</code> — fund-moving actions require human approval and wallet signature.</p></div>
</div></section>"""),
"guide": ("How to Use", "Deposit, hedge, prove, redeem — step by step.", """
<section><h2>How to Use</h2>
<div class="grid">
<div class="card"><div class="num">1</div><h3>Get testnet XLM</h3><p>Friendbot funds 10,000 XLM — see <a href="../faucet/">Faucet</a>.</p></div>
<div class="card"><div class="num">2</div><h3>Deposit &amp; mint</h3><p>Deposit XLM in the <a href="../vault/">Vault</a>; receive hUSD at 95% of USD value.</p></div>
<div class="card"><div class="num">3</div><h3>Check the proof</h3><p>Open <a href="../proof/">Proof of Hedge</a> or call <code>proof_of_hedge()</code> yourself. Ratio ≥100% and delta near 0 means the dollar is backed and hedged.</p></div>
<div class="card"><div class="num">4</div><h3>Transfer or redeem</h3><p><a href="../transfer/">Send hUSD</a> to any wallet, or redeem for proportional XLM collateral.</p></div>
</div></section>"""),
"security": ("Security Rules", "Rules every HedgeUSD user must obey: testnet only, never share secrets, verify the proof.", """
<section><h2>Security Rules</h2>
<div class="grid">
<div class="card"><h3>Never share secrets</h3><p>HedgeUSD never asks for secret keys, seed phrases or OTP codes. Anyone who does is scamming you.</p></div>
<div class="card"><h3>Testnet only</h3><p>This build runs on Stellar testnet with friendbot XLM. Never send mainnet funds to testnet contracts.</p></div>
<div class="card"><h3>Verify, don't trust</h3><p>Check <code>proof_of_hedge()</code> and delta drift yourself before trusting any backing claim — including ours.</p></div>
<div class="card"><h3>Keeper trust</h3><p>The hedge is keeper-attested in this build. A bonded keeper / onchain venue reads are required before mainnet. Unaudited hackathon code.</p></div>
</div></section>"""),
"roadmap": ("Roadmap", "HedgeUSD on Stellar roadmap: done, in progress, next, long term — no fake dates.", """
<section><h2>Roadmap</h2>
<table>
<tr><th>Stage</th><th>What</th></tr>
<tr><td>Done</td><td>Soroban vault (deposit/mint/redeem/transfer), keeper attestation + PnL settlement, proof_of_hedge, testnet exercise through −20% shock, grouped-menu site, agent manifest</td></tr>
<tr><td>In progress</td><td>Stellar Hacks: Full Orbit submission, demo video, wallet-signed browser deposit flow</td></tr>
<tr><td>Next</td><td>Reflector/Pyth oracle price reads, bonded keeper, DEX pool for hUSD, external audit</td></tr>
<tr><td>Long term</td><td>Mainnet launch, yield-bearing collateral, cross-chain hUSD, Elysium/Hyperliquid HedgeUSD with precompile hedge reads</td></tr>
</table></section>"""),
"whitepaper": ("Whitepaper", "HedgeUSD design, backing math, keeper model and honest limits.", """
<section><h2>Whitepaper</h2>
<p class="sub">A synthetic dollar is only as good as its hedge. HedgeUSD makes the hedge a public onchain record and the backing ratio a recomputable function.</p>
<div class="grid">
<div class="card"><h3>Design</h3><p>Deposit volatile collateral (XLM), short the same asset delta-neutral, mint dollars at 95% of collateral value. Price moves cancel between long collateral and short hedge; the 5% buffer absorbs drift and funding.</p></div>
<div class="card"><h3>Math</h3><p><code>net = collateral·mark + (entry−mark)·short</code><br><code>ratio = net / supply</code><br><code>delta = (short−collateral)/collateral</code><br>All computed in the Soroban contract with checked i128 math.</p></div>
<div class="card"><h3>Keeper model</h3><p>Keeper posts mark price, attests short size/entry, settles PnL in XLM. Keeper cannot withdraw or mint. Attestations and rebalance count are public.</p></div>
<div class="card"><h3>Honest limits</h3><p>Perp venue simulated on testnet; keeper honesty is a trust assumption; funding bleed is real carry; unaudited. Mainnet requires audit, bonded keeper, oracle reads and a real venue.</p></div>
</div></section>"""),
"architecture": ("Architecture", "One Soroban vault, one keeper adapter boundary — same HedgeUSD design on Stellar and Elysium.", """
<section><h2>Architecture</h2>
<p class="sub">One vault contract, one adapter boundary. On Elysium the hedge is read through HyperCore precompiles; on Stellar the keeper attests it. Vault accounting and proof stay identical.</p>
<div class="arch">User ──deposit XLM──▶ HedgeVault (Soroban, Stellar testnet)
                         │  mint / redeem hUSD (95% ratio)
                         ├─ collateral ─▶ native XLM SAC custody
                         ├─ keeper ─────▶ mark price + hedge attestation
                         │                  (perp venue simulated on testnet)
                         ├─ settle ─────▶ hedge PnL in XLM into vault
                         └─ proof_of_hedge() ─▶ backing ratio + delta,
                                                recomputed onchain
Frontend: static grouped-menu site · Agent API manifest in api/agent.json</div>
</section>"""),
}

HOME = f"""
<div class="hero-shell"><div class="hero-grid"></div>
<span class="badge">Stellar Hacks: Full Orbit</span><span class="badge b2">Stellar · Soroban testnet</span><span class="badge b3">Proof-of-Hedge</span>
<h1>Hedge<span class="grad">USD</span>.<br><span style="font-size:.52em">A dollar whose hedge is proven onchain.</span></h1>
<p class="lead">Deposit XLM into the Soroban vault. A keeper attests the matching XLM perp short that neutralizes price risk, the vault mints hUSD at 95% of collateral value, and <code>proof_of_hedge()</code> recomputes net backing from onchain records — verify the dollar is backed instead of trusting a report.</p>
<div style="display:flex;gap:12px;flex-wrap:wrap"><a class="btn primary" href="proof/">See the testnet proof</a><a class="btn" href="vault/">Deposit &amp; mint</a><a class="btn" href="https://github.com/Simplemon-41/hedgeusd-stellar">GitHub repo</a></div>
<div class="stats">
<div class="stat"><b>105.26%</b><p>Backing ratio — held through a simulated −20% shock</p></div>
<div class="stat"><b>0%</b><p>Delta drift after keeper rebalance</p></div>
<div class="stat"><b>95%</b><p>Mint ratio, 5% buffer</p></div>
<div class="stat"><b>Onchain</b><p>Collateral, supply, hedge record, proof in Soroban</p></div>
</div></div>
<section><h2>Start here</h2><div class="quick">
<a href="vault/"><b>Deposit XLM</b><small>Mint hUSD at 95% of value</small></a>
<a href="proof/"><b>Proof of Hedge</b><small>Ratio, PnL, delta — from testnet</small></a>
<a href="keeper/"><b>Keeper</b><small>Attest, settle, rebalance</small></a>
<a href="risk/"><b>Risk simulator</b><small>Drag the price, watch it cancel</small></a>
<a href="api/"><b>Build with API</b><small>HedgeUSD ID, API key, Agent API</small></a>
<a href="guide/"><b>How to use</b><small>Deposit · hedge · prove · redeem</small></a>
</div></section>
<section><h2>Proof of hedge — Stellar testnet</h2>
<p class="sub">Recorded exercise: 6,000 XLM deposited, delta-neutral short attested, simulated −20% shock, PnL settled, redemption, rebalance.</p>
{PROOF_PANEL}</section>
<section><h2>How it works</h2><div class="grid">
<div class="card"><div class="num">1</div><h3>Deposit XLM</h3><p>Collateral into the Soroban vault; mint hUSD at 95% of USD value.</p></div>
<div class="card"><div class="num">2</div><h3>Attest the short</h3><p>Keeper records the matching perp short onchain; drift is public.</p></div>
<div class="card"><div class="num">3</div><h3>Prove backing</h3><p><code>proof_of_hedge()</code> recomputes ratio and delta in the contract.</p></div>
<div class="card"><div class="num">4</div><h3>Settle &amp; redeem</h3><p>PnL settles in XLM; redeem burns hUSD for proportional collateral.</p></div>
</div></section>
"""

def main():
    (ROOT / "style.css").write_text(CSS)
    (ROOT / "app.js").write_text(JS)
    (ROOT / "index.html").write_text(page(
        "HedgeUSD on Stellar",
        "Proof-of-hedge synthetic dollar on Stellar: XLM collateral, keeper-attested delta-neutral hedge, onchain backing proof.",
        "./", HOME))
    for slug, (title, desc, body) in PAGES.items():
        d = ROOT / slug
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(page(title, desc, "../", body))
    print("pages:", 1 + len(PAGES))

if __name__ == "__main__":
    main()
