"""Weighted risk score (Equation 1 form): R = sum_i w_i * x_i, capped at 1. Weights are expert judgement, NOT fitted to any data set."""
WEIGHTS = {
    "lookalike_domain": 0.40, "link_text_mismatch": 0.35, "sender_mismatch": 0.30, "ip_host": 0.30, "punycode_or_at": 0.30,
    "dmarc_fail": 0.25, "new_domain": 0.20, "risky_attachment": 0.20, "reply_to_mismatch": 0.20,
    "urgency": 0.15, "credential_request": 0.15, "url_shortener": 0.10, "off_domain_link": 0.10, "payment_request": 0.10, "generic_greeting": 0.05,
}
AUTH_INDICATORS = {"dmarc_fail"}          # used for the ablation 'no authentication headers'
THRESHOLD = 0.5

def risk(ind: dict, weights=WEIGHTS, drop=()) -> float:
    return round(min(1.0, sum(w for k, w in weights.items() if ind.get(k) and k not in drop)), 2)

def flag(ind: dict, theta=THRESHOLD, drop=()) -> bool:
    return risk(ind, drop=drop) >= theta

def baseline_dmarc_fail(ind: dict) -> bool:
    """Baseline from the report: flag a message only when DMARC fails."""
    return bool(ind["dmarc_fail"])
