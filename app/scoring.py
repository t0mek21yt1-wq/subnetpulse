"""Transparent subnet scoring. Pure functions, no I/O, unit-tested.

Inputs are normalized dicts from the data layer:
  netuid, name, price_tao, emission_share (0..1), volume_24h_tao,
  liquidity_tao, validators, momentum_7d (fraction, e.g. 0.12 = +12%),
  dereg_rank_distance (0 = next to deregister, higher = safer; None if unknown)
Output: score 0..100, flags, and the exact component breakdown shown in the UI.
"""
import math


def _clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def score_subnet(s):
    emission = _clamp(math.sqrt(max(s.get("emission_share") or 0, 0)) * 2.2)
    momentum_raw = s.get("momentum_7d")
    momentum = 0.5 if momentum_raw is None else _clamp(0.5 + momentum_raw * 1.5)
    liquidity = _clamp(math.log10((s.get("liquidity_tao") or 0) + 1) / 5)
    volume = _clamp(math.log10((s.get("volume_24h_tao") or 0) + 1) / 4)
    validators = _clamp((s.get("validators") or 0) / 64)

    parts = {
        "emission": round(emission * 30, 1),
        "momentum": round(momentum * 25, 1),
        "liquidity": round(liquidity * 20, 1),
        "volume": round(volume * 15, 1),
        "validators": round(validators * 10, 1),
    }
    score = round(sum(parts.values()), 1)

    flags = []
    if momentum_raw is not None and momentum_raw > 0.15 and emission > 0.3:
        flags.append("RISING")
    if (s.get("liquidity_tao") or 0) < 50:
        flags.append("ILLIQUID")
    if (s.get("validators") or 0) > 0 and (s.get("validators") or 0) < 8:
        flags.append("FRAGILE")
    dist = s.get("dereg_rank_distance")
    if dist is not None and dist <= 5:
        flags.append("DEREG-RISK")
    return {"score": score, "parts": parts, "flags": flags}


def rank_subnets(subnets):
    ranked = []
    for s in subnets:
        r = score_subnet(s)
        ranked.append({**s, **r})
    return sorted(ranked, key=lambda x: x["score"], reverse=True)


def template_brief(s):
    """Deterministic summary used when no SN64 inference key is configured."""
    flags = ", ".join(s.get("flags") or []) or "no risk flags"
    mom = s.get("momentum_7d")
    mom_txt = "unknown 7d momentum" if mom is None else f"7d momentum {mom:+.1%}"
    return (
        f"SN{s['netuid']} {s.get('name') or ''} scores {s['score']}/100 "
        f"({flags}); {mom_txt}, emission share "
        f"{(s.get('emission_share') or 0):.2%}, liquidity "
        f"{(s.get('liquidity_tao') or 0):,.0f} TAO. Analytics only, not advice."
    )
