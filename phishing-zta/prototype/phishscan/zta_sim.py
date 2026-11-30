"""Monte Carlo simulation of phishing spreading from one compromised device (Section 5.3 of the report).
All parameters are ASSUMPTIONS for illustration, not measurements."""
import csv, json, os, random, sys
from dataclasses import dataclass

@dataclass
class Params:
    users: int = 500            # employees
    hours: int = 24
    mails_per_hour: int = 20    # phishing mails sent per hour by each compromised account/device
    p_deliver: float = 0.95     # P_d, internal mail rarely filtered
    p_click: float = 0.15       # P_c, internal mail is trusted
    p_submit: float = 0.30      # P_s, probability a clicker enters credentials
    p_deliver_filtered: float = 0.50   # internal mail filtered like external mail (Zero Trust)
    p_detect: float = 0.30      # hourly chance that containment starts for a compromised sender
    e_mfa: float = 0.99         # E_m with phishing-resistant MFA

SETUPS = {
    "A: no controls": dict(e_m=0.0, filt=False, contain=False),
    "B: phishing-resistant MFA only": dict(e_m=None, filt=False, contain=False),
    "C: MFA + Zero Trust containment": dict(e_m=None, filt=True, contain=True),
}

def simulate(setup, p: Params, runs=1000, seed=7):
    cfg = SETUPS[setup]; rng = random.Random(seed)
    e_m = p.e_mfa if cfg["e_m"] is None else cfg["e_m"]
    pd = p.p_deliver_filtered if cfg["filt"] else p.p_deliver
    curves = [0.0] * (p.hours + 1); contained_at = []; finals = []; sent_total = 0
    for _ in range(runs):
        compromised = {0}; active = {0}; t_contained = None
        curves[0] += 1
        for h in range(1, p.hours + 1):
            new = set(); sent_total += len(active) * p.mails_per_hour
            for s in list(active):
                for _m in range(p.mails_per_hour):
                    r = rng.randrange(p.users)
                    if r in compromised or r in new: continue
                    if rng.random() < pd and rng.random() < p.p_click and rng.random() < p.p_submit and rng.random() >= e_m:
                        new.add(r)
            compromised |= new; active |= new
            if cfg["contain"]:
                active = {s for s in active if rng.random() >= p.p_detect}
                if not active and t_contained is None: t_contained = h
            curves[h] += len(compromised)
        finals.append(len(compromised)); contained_at.append(t_contained)
    done = [c for c in contained_at if c is not None]
    return dict(setup=setup, mean_compromised_24h=round(sum(finals) / runs, 2), mean_phishing_mails_sent=round(sent_total / runs),
                share_runs_contained=round(len(done) / runs, 3),
                mean_hours_to_containment=round(sum(done) / len(done), 2) if done else None,
                curve=[round(c / runs, 2) for c in curves])

def run_all(out="results", runs=1000):
    p = Params(); res = [simulate(s, p, runs) for s in SETUPS]
    os.makedirs(out, exist_ok=True)
    json.dump(dict(params=p.__dict__, runs=runs, results=res), open(os.path.join(out, "zta_simulation.json"), "w"), indent=2)
    with open(os.path.join(out, "zta_simulation.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["setup", "mean_compromised_24h", "mean_phishing_mails_sent", "share_runs_contained", "mean_hours_to_containment"])
        for r in res: w.writerow([r["setup"], r["mean_compromised_24h"], r["mean_phishing_mails_sent"], r["share_runs_contained"], r["mean_hours_to_containment"]])
    return p, res

if __name__ == "__main__":
    p, res = run_all(sys.argv[1] if len(sys.argv) > 1 else "results")
    for r in res: print({k: v for k, v in r.items() if k != "curve"})
