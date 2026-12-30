import json, os, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import datetime, timezone
COINS={"bitcoin":"BTC","ethereum":"ETH","solana":"SOL","chainlink":"LINK","uniswap":"UNI"}
HOLDINGS={"bitcoin":0.05,"ethereum":0.8,"solana":12,"chainlink":40,"uniswap":25}
GATEWAY="http://sprite.internal/v1/gateway/github/FPQ5wr4kTXLechbHTAaT2A"
def fetch(url):
 req=urllib.request.Request(url,headers={"User-Agent":"satoshi-sprite/1.0","Accept":"application/json"})
 with urllib.request.urlopen(req,timeout=10) as r: return json.loads(r.read().decode())
def prices():
 try: return fetch("https://api.coingecko.com/api/v3/simple/price?ids="+",".join(COINS)+"&vs_currencies=usd&include_24hr_change=true"),"CoinGecko live"
 except Exception: return {k:{"usd":0,"usd_24h_change":0} for k in COINS},"CoinGecko unavailable"
def github():
 # Sprites connector: GitHub token never lives on this machine; gateway injects it server-side.
 try:
  u=fetch(GATEWAY+"/user"); repos=fetch(GATEWAY+"/user/repos?per_page=5&sort=updated")
  return {"connected":True,"login":u.get("login"),"repos":[r.get("full_name") for r in repos]}
 except Exception as e: return {"connected":False,"note":"Connector reachable only from a satoshi-* Sprite","error":str(e)[:120]}
def brief():
 data,source=prices(); rows=[]; total=0.0
 for cid,sym in COINS.items():
  p=float(data.get(cid,{}).get("usd",0) or 0); ch=float(data.get(cid,{}).get("usd_24h_change",0) or 0); val=p*HOLDINGS[cid]; total+=val
  rows.append({"coin":cid,"symbol":sym,"price_usd":p,"change_24h":round(ch,2),"holding":HOLDINGS[cid],"value_usd":round(val,2)})
 for r in rows: r["allocation_pct"]=round(100*r["value_usd"]/total,1) if total else 0
 mover=max(rows,key=lambda r:abs(r["change_24h"])); avg=sum(r["change_24h"] for r in rows)/len(rows)
 mood="risk-on" if avg>1 else "risk-off" if avg<-1 else "sideways"
 alerts=[f"{r['symbol']} moved {r['change_24h']}% in 24h" for r in rows if abs(r["change_24h"])>=3]
 return {"agent":"Satoshi Sprite","generated_at":datetime.now(timezone.utc).isoformat(),"source":source,"mood":mood,"portfolio_usd":round(total,2),"biggest_mover":mover,"alerts":alerts or ["No 3%+ moves on your watchlist"],"watchlist":rows,"github_connector":github(),"summary":f"Market mood is {mood}. Tracked portfolio ${total:,.2f}; {mover['symbol']} is the biggest mover at {mover['change_24h']}% (24h)."}
PAGE="""<!doctype html><meta name=viewport content='width=device-width,initial-scale=1'><title>Satoshi Sprite</title><style>body{font-family:system-ui;background:#0b1020;color:#e8ecff;margin:0;padding:24px}main{max-width:860px;margin:auto}.card{background:#151b33;border:1px solid #2a3560;border-radius:16px;padding:20px;margin:14px 0}h1{font-size:42px;margin:0}.big{font-size:34px;font-weight:800}table{width:100%;border-collapse:collapse}td,th{padding:9px;text-align:left;border-bottom:1px solid #2a3560}.up{color:#4ade80}.down{color:#fb7185}button{background:#f7931a;border:0;padding:11px 18px;border-radius:10px;font-weight:700}</style><main><h1>₿ Satoshi Sprite</h1><p>Your personal crypto agent on a Fly.io Sprite. It watches your coins, values your portfolio, flags big moves, and checks GitHub through a Sprites connector, so the GitHub token never touches this machine.</p><button onclick=load()>Refresh brief</button><div class=card id=out>Asking the agent...</div><p><a style=color:#93c5fd href=/api/brief>/api/brief</a> - Built for Fly.io Hack-mas</p></main><script>async function load(){let d=await(await fetch('/api/brief')).json();out.innerHTML='<div class=big>$'+d.portfolio_usd.toLocaleString()+'</div><p>'+d.summary+'</p><p>Mood: <b>'+d.mood+'</b> - '+d.source+'</p><table><tr><th>Coin<th>Price<th>24h<th>Holding<th>Value<th>Alloc</tr>'+d.watchlist.map(r=>'<tr><td>'+r.symbol+'<td>$'+r.price_usd.toLocaleString()+'<td class='+(r.change_24h>=0?'up':'down')+'>'+r.change_24h+'%<td>'+r.holding+'<td>$'+r.value_usd.toLocaleString()+'<td>'+r.allocation_pct+'%</tr>').join('')+'</table><h3>Alerts</h3><ul>'+d.alerts.map(a=>'<li>'+a).join('')+'</ul><h3>GitHub connector</h3><pre>'+JSON.stringify(d.github_connector,null,2)+'</pre>'}load()</script>"""
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path.startswith("/api/brief"): body=json.dumps(brief(),indent=2).encode(); ctype="application/json"
  elif self.path.startswith("/health"): body=b'{"ok":true}'; ctype="application/json"
  else: body=PAGE.encode(); ctype="text/html; charset=utf-8"
  self.send_response(200); self.send_header("Content-Type",ctype); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
 def log_message(self,*a): pass
if __name__=="__main__":
 port=int(os.environ.get("PORT","8080")); print("Satoshi Sprite on",port,flush=True); ThreadingHTTPServer(("0.0.0.0",port),H).serve_forever()
