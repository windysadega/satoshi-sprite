# Satoshi Sprite

A personal crypto agent that lives on a Fly.io Sprite, built for Hack-mas.

It watches BTC, ETH, SOL, LINK and UNI, values a tracked portfolio, flags 3%+ moves, summarises market mood, and checks your GitHub account through a Sprites connector. The GitHub OAuth token never lives on the Sprite: calls go through http://sprite.internal/v1/gateway/github/FPQ5wr4kTXLechbHTAaT2A, which injects credentials server-side.

## Run on a Sprite

sprite create satoshi-agent, then sprite console -s satoshi-agent. Inside: git clone https://github.com/windysadega/satoshi-sprite.git, cd satoshi-sprite, PORT=8080 python3 agent.py. Then open the Sprite URL. JSON brief at /api/brief, health at /health.

Prices come from the public CoinGecko API. No keys are stored in this repo or on the machine.
