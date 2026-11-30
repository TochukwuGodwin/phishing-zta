"""Command line: python -m prototype.phishscan.cli message.eml [more.eml ...]  -> prints indicators and risk score."""
import sys, json
from .parse import parse_eml
from .indicators import extract
from .scoring import risk, THRESHOLD
for path in sys.argv[1:]:
    ind = extract(parse_eml(path)); r = risk(ind)
    print(f"{path}: risk={r:.2f} -> {'FLAG' if r >= THRESHOLD else 'ok'}")
    print("  indicators:", [k for k, v in ind.items() if v is True])
