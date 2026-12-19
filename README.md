# SubnetPulse — Bittensor Subnet Risk & Opportunity Radar

**2026 Bittensor Global Hackathon · Track 3: Build with Bittensor Subnets**

SubnetPulse turns live Bittensor subnet signals into one ranked, explainable
watchlist: which subnets are gaining emission share, which are drifting toward
deregistration risk, and where validator concentration makes staking fragile.
Every score shows its inputs — no black-box "buy" signal, no financial advice.

## Why this fits Track 3

The track explicitly lists *"Financial and analytics products: Convert
decentralized signals and predictions into actionable trading or risk tools"*
and *"Multi-subnet products"* (HackQuest hackathon page). SubnetPulse is built
on subnet services, not just about them:

| Layer | Service | NetUID | Access | Cost |
|---|---|---|---|---|
| Chain reads (finalized head, health, runtime) | blockmachine decentralized RPC | SN19 | Keyless public endpoint `https://rpc.blockmachine.io`, 60 RU/min/IP, no signup | $0 |
| Subnet market data (price, emission, validators, trades) | Taoswap free Bittensor API | all | No key, no account, `https://api.taoswap.org` | $0 |
| AI brief (optional adapter, off by default) | Chutes inference | SN64 | `CHUTES_API_KEY` env only; pay-as-you-go, **no free tier** | only if user supplies key |
| Research context (optional adapter, off by default) | Desearch search | SN22 | `DESEARCH_API_KEY` env only; usage-based, card required for credits | only if user supplies key |

Honest scope note: the zero-cost core runs entirely on SN19 + the free data
API. SN64/SN22 adapters are code-complete but dormant until a key is provided;
the app never calls them without one and labels mock output as mock.

## What it does

1. **Live pulse** — finalized block + node health via SN19 blockmachine RPC.
2. **Subnet radar** — every subnet ranked by a transparent composite:
   emission share, alpha price momentum (7d candles), liquidity depth,
   validator count/concentration proxy, and deregistration-risk distance.
3. **Explainable cards** — each subnet card lists the exact inputs behind its
   score and flags: `RISING`, `FRAGILE`, `DEREG-RISK`, `ILLIQUID`.
4. **Watchlist alerts (local)** — pin subnets; the UI re-scores on refresh and
   highlights flag changes. No account, no tracking, state in `localStorage`.
5. **Optional AI brief** — one-paragraph plain-English summary per subnet via
   Chutes (SN64) when a key exists; deterministic template summary otherwise.

## Architecture

```
Browser (static UI, no build step)
   │  fetch /api/pulse, /api/subnets, /api/brief?netuid=
Python stdlib server (app/server.py, zero dependencies)
   ├─ SN19 blockmachine JSON-RPC  (keyless, cached 30s)
   ├─ Taoswap free API            (keyless, cached 120s)
   ├─ scoring.py                  (pure functions, unit-tested)
   └─ optional adapters           (Chutes SN64 / Desearch SN22, env-gated)
Mock mode: MOCK=1 serves bundled fixtures — full UI demo with no network.
```

Zero dependencies is deliberate: judges can run it anywhere with Python 3.10+,
and there is no build, no database, and no secret required for the core demo.

## Run it

```bash
cd app
python3 server.py            # live zero-cost mode → http://localhost:8787
MOCK=1 python3 server.py     # offline demo with fixtures
python3 -m unittest discover -s tests -v
```

Optional paid adapters (never required):
`CHUTES_API_KEY=... DESEARCH_API_KEY=... python3 server.py`

## Roadmap to submission (internal deadline: 12 Jan 2027)

The HackQuest page currently shows 27 Nov 2026 – 19 Jan 2027 with rosters
locking 19 Jan 2027 23:59 (UTC+8), while secondary listings say final
submission 12 Jan 2027. We build to the earlier date and confirm in the
HackQuest dashboard after registration.

- **19–22 Dec 2026** — Register on HackQuest; submit working-prototype
  checkpoint (window 14–22 Dec per secondary listings; the public page does
  not state checkpoints as an eligibility gate, so treat it as
  do-it-if-registered, not as a blocker). Publish public GitHub repo.
- **23 Dec – 3 Jan** — Holiday break window: polish scoring, add validator
  concentration from metagraph data, record demo script.
- **4–9 Jan 2027** — Demo video (≤3 min walkthrough), pitch summary,
  README screenshots, final QA in mock + live mode.
- **10–12 Jan 2027** — Final submission on HackQuest, buffer day included.

## Submission checklist (Track 3)

- [ ] HackQuest registration + team roster (1–5 members, 18+, worldwide)
- [ ] Project overview + track selection: Build with Bittensor Subnets
- [ ] Public open-source GitHub repo with setup instructions (this README)
- [ ] Working prototype (live zero-cost mode + mock fallback)
- [ ] Demo video / live walkthrough of core functionality
- [ ] Short pitch / go-to-market summary (`docs/PITCH.md`)
- [ ] Disclosure: built during the hackathon; no pre-existing project reused
- [ ] Testnet NetUID — **not required** (Track 1 only)
- [ ] Payout readiness: USDC wallet address + KYC/sanctions verification
      (prizes paid on-chain within 30 days of winner announcement)

## Go-to-market sketch

Free radar for TAO stakers and subnet teams; revenue later via alert
subscriptions (Telegram/email digests) and API access for dashboards.
Distribution: Bittensor community channels, subnet team partnerships,
open-source credibility. Full pitch in `docs/PITCH.md`.

## Disclaimer

Analytics only. Scores describe observable network/market state; they are
not investment advice and do not predict returns.
