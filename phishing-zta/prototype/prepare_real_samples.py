"""Builds data/samples/real/{phishing,legitimate}/ from two downloaded collections.
  --phishing : folder with real phishing .eml files (e.g. the Phishing Pot repository)
  --ham      : folder with legitimate mail (e.g. the extracted SpamAssassin easy_ham / hard_ham folders)
  --n        : messages per class (default 30). One third of the legitimate sample comes from 'hard_ham' folders if present."""
import argparse, os, random, shutil, glob, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from prototype.phishscan.parse import parse_eml

def candidates(root, only_eml):
    out = []
    for dp, _, fs in os.walk(root):
        for f in fs:
            if f in ("cmds", ".gitkeep", "README.md", "LICENSE") or f.startswith("."): continue
            if only_eml and not f.lower().endswith(".eml"): continue
            p = os.path.join(dp, f)
            if os.path.getsize(p) > 2_000_000 or "/.git/" in p: continue
            out.append(p)
    return sorted(out)

def usable(p):
    try:
        m = parse_eml(p); return bool(m["address"])
    except Exception:
        return False

def pick(files, n, rng):
    rng.shuffle(files); chosen = []
    for p in files:
        if usable(p): chosen.append(p)
        if len(chosen) == n: break
    return chosen

def prepare(phishing, ham, dest, n=30, seed=1):
    rng = random.Random(seed)
    ph = pick(candidates(phishing, True), n, rng)
    hams = candidates(ham, False)
    hard = [p for p in hams if "hard_ham" in p]; easy = [p for p in hams if "hard_ham" not in p]
    nh = n // 3 if hard else 0
    lg = pick(hard, nh, rng) + pick(easy, n - nh, rng)
    for sub, files in (("phishing", ph), ("legitimate", lg)):
        d = os.path.join(dest, sub); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
        for i, p in enumerate(files, 1): shutil.copy(p, os.path.join(d, f"{sub[:1].upper()}{i:03d}.eml"))
    return len(ph), len(lg)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--phishing", required=True); ap.add_argument("--ham", required=True)
    ap.add_argument("--dest", default="data/samples/real"); ap.add_argument("--n", type=int, default=30); ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args(); np_, nl = prepare(a.phishing, a.ham, a.dest, a.n, a.seed)
    print(f"Prepared {np_} phishing and {nl} legitimate messages in {a.dest}")
