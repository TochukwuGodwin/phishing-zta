"""Run the prototype and baselines on a labelled folder (phishing/ and legitimate/) and write the result files."""
import csv, glob, json, os, sys
from .parse import parse_eml
from .indicators import extract
from .scoring import risk, flag, baseline_dmarc_fail, THRESHOLD, AUTH_INDICATORS

def metrics(y, pred):
    tp = sum(a and b for a, b in zip(y, pred)); fp = sum((not a) and b for a, b in zip(y, pred))
    fn = sum(a and (not b) for a, b in zip(y, pred)); tn = sum((not a) and (not b) for a, b in zip(y, pred))
    p = tp / (tp + fp) if tp + fp else 0.0; r = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return dict(TP=tp, FP=fp, FN=fn, TN=tn, precision=round(p, 3), recall=round(r, 3), f1=round(f1, 3))

SKIPPED = []

def load(folder):
    rows = []
    for label, sub in ((1, "phishing"), (0, "legitimate")):
        for path in sorted(glob.glob(os.path.join(folder, sub, "*.eml"))):
            try:
                m = parse_eml(path); ind = extract(m)
            except Exception as e:
                SKIPPED.append(f"{path}: {e}"); continue
            rows.append(dict(id=os.path.basename(path)[:-4], label=label, has_auth_headers=any(x != "none" for x in (m["spf"], m["dkim"], m["dmarc"])), **ind,
                             risk=risk(ind), risk_no_auth=risk(ind, drop=AUTH_INDICATORS)))
    return rows

def run(folder, out):
    rows = load(folder); y = [bool(r["label"]) for r in rows]
    res = {
        "n_phishing": sum(y), "n_legitimate": len(y) - sum(y), "threshold": THRESHOLD,
        "prototype": metrics(y, [r["risk"] >= THRESHOLD for r in rows]),
        "prototype_no_auth_headers": metrics(y, [r["risk_no_auth"] >= THRESHOLD for r in rows]),
        "baseline_dmarc_fail": metrics(y, [baseline_dmarc_fail(r) for r in rows]),
        "auth_headers_present": {"phishing": sum(r["has_auth_headers"] for r in rows if r["label"]),
                                 "legitimate": sum(r["has_auth_headers"] for r in rows if not r["label"])},
        "skipped_unreadable": len(SKIPPED),
    }
    inds = [k for k in rows[0] if isinstance(rows[0][k], bool) and k not in ("label", "has_auth_headers")]
    prev = []
    for k in inds:
        a = sum(r[k] for r in rows if r["label"]); b = sum(r[k] for r in rows if not r["label"])
        prev.append(dict(indicator=k, phishing_n=a, phishing_pct=round(100 * a / res["n_phishing"], 1),
                         legitimate_n=b, legitimate_pct=round(100 * b / res["n_legitimate"], 1)))
    prev.sort(key=lambda d: -d["phishing_pct"])
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "per_message.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    with open(os.path.join(out, "indicator_prevalence.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(prev[0].keys())); w.writeheader(); w.writerows(prev)
    json.dump(res, open(os.path.join(out, "metrics.json"), "w"), indent=2)
    return rows, res, prev

if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else "data/samples/demo"
    out = sys.argv[2] if len(sys.argv) > 2 else "results"
    rows, res, prev = run(folder, out)
    print(json.dumps(res, indent=2))
    for r in rows:
        print(f"{r['id']:5} label={r['label']} risk={r['risk']:.2f} flagged={r['risk']>=THRESHOLD} baseline={r['dmarc_fail']}")
