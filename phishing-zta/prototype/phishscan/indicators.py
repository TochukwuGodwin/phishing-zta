"""Indicator extraction (Section 7 of the Part 1 report). Every indicator is 0/1."""
import re
from urllib.parse import urlparse

def levenshtein(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]

def similarity(a: str, b: str) -> float:
    """Equation 6: s(a,b) = 1 - d_L(a,b) / max(|a|,|b|)."""
    return 1.0 if not a and not b else 1 - levenshtein(a, b) / max(len(a), len(b))

BRANDS = {  # brand -> official registrable domains
    "microsoft": ["microsoft.com", "office.com", "live.com"], "paypal": ["paypal.com"], "google": ["google.com", "gmail.com"],
    "amazon": ["amazon.com"], "apple": ["apple.com", "icloud.com"], "dhl": ["dhl.com"], "uefa": ["uefa.com"],
    "docusign": ["docusign.com", "docusign.net"], "linkedin": ["linkedin.com"], "netflix": ["netflix.com"],
    "exampleservice": ["exampleservice.example"],
}
TWO_LEVEL = {"co.uk", "com.br", "com.au", "org.uk", "co.jp", "com.pt"}
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "cutt.ly", "rb.gy"}
RISKY_EXT = (".html", ".htm", ".zip", ".iso", ".exe", ".js", ".scr", ".lnk", ".docm", ".xlsm", ".img")
URGENT = re.compile(r"urgent|immediately|within \d+ (hours?|minutes?)|suspend|expire|final notice|verify now|action required|as soon as possible|before \d", re.I)
GENERIC = re.compile(r"dear (user|customer|client|member|account holder|valued)", re.I)
CRED = re.compile(r"password|sign[- ]?in|log[- ]?in|verify your|confirm your (identity|account)|credentials|account (will|has been)", re.I)
PAY = re.compile(r"wire|bank details|transfer (the )?(funds|payment)|gift card|invoice|payment|remittance", re.I)

def registrable(host: str) -> str:
    host = host.lower().split(":")[0].strip(".")
    parts = host.split(".")
    if len(parts) >= 3 and ".".join(parts[-2:]) in TWO_LEVEL: return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else host

def host_of(url: str) -> str:
    return (urlparse(url).hostname or "").lower()

def _label(dom: str) -> str:
    return dom.split(".")[0]

def brand_check(display: str, address: str, internal_domain=None):
    """Returns (sender_mismatch, lookalike, best_score)."""
    dom = registrable(address.split("@")[-1]) if "@" in address else ""
    lab = _label(dom)
    mismatch = lookalike = False; best = 0.0
    for brand, officials in BRANDS.items():
        official = dom in officials
        if brand in display.lower() and not official: mismatch = True
        if official: continue
        score = max(similarity(lab, _label(o)) for o in officials)
        best = max(best, score)
        if score >= 0.8 or (brand in lab and lab != brand): lookalike = True
    return mismatch, lookalike, round(best, 2)

def extract(m: dict) -> dict:
    sender_dom = registrable(m["address"].split("@")[-1]) if "@" in m["address"] else ""
    text = m["subject"] + " " + m["body"]
    mismatch, lookalike, score = brand_check(m["display"], m["address"])
    link_text_mismatch = off_domain = shortener = ip_host = punycode = False
    for url, label in m["links"]:
        h = host_of(url)
        if not h: continue
        if registrable(h) != sender_dom: off_domain = True
        if registrable(h) in SHORTENERS: shortener = True
        if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", h): ip_host = True
        if "xn--" in h or "@" in url.split("//", 1)[-1].split("/")[0]: punycode = True
        lh = host_of(label if label.startswith("http") else "http://" + label) if re.match(r"^(https?://)?[\w.-]+\.[a-z]{2,}(/|$)", label, re.I) else ""
        if lh and registrable(lh) != registrable(h): link_text_mismatch = True
    reply_mismatch = bool(m["reply_to"]) and registrable(m["reply_to"].split("@")[-1]) != sender_dom
    return {
        "urgency": bool(URGENT.search(text)), "generic_greeting": bool(GENERIC.search(m["body"])),
        "credential_request": bool(CRED.search(text)), "payment_request": bool(PAY.search(text)),
        "sender_mismatch": mismatch, "lookalike_domain": lookalike, "lookalike_score": score,
        "link_text_mismatch": link_text_mismatch, "off_domain_link": off_domain, "url_shortener": shortener,
        "ip_host": ip_host, "punycode_or_at": punycode, "reply_to_mismatch": reply_mismatch,
        "risky_attachment": any(a.lower().endswith(RISKY_EXT) or "qr" in a.lower() for a in m["attachments"]),
        "new_domain": m["domain_age_days"] is not None and m["domain_age_days"] < 30,
        "dmarc_fail": m["dmarc"] == "fail", "auth_fail": "fail" in (m["spf"], m["dkim"], m["dmarc"]),
    }
