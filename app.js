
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
