"""Prints the numbers to copy into Table 5 and the text of the report (usage: python prototype/show_results.py results_real)."""
import json, os, sys
d = sys.argv[1] if len(sys.argv) > 1 else "results_real"
m = json.load(open(os.path.join(d, "metrics.json")))
print(f"Samples: {m['n_phishing']} phishing, {m['n_legitimate']} legitimate (unreadable files skipped: {m['skipped_unreadable']})")
print(f"Messages with SPF/DKIM/DMARC headers: phishing {m['auth_headers_present']['phishing']}, legitimate {m['auth_headers_present']['legitimate']}\n")
print("| Method | TP | FP | FN | TN | Precision | Recall | F1 |\n|---|---|---|---|---|---|---|---|")
for k, name in (("prototype", "Prototype (all indicators)"), ("prototype_no_auth_headers", "Prototype without DMARC indicator"), ("baseline_dmarc_fail", "Baseline: flag if DMARC fails")):
    x = m[k]; print(f"| {name} | {x['TP']} | {x['FP']} | {x['FN']} | {x['TN']} | {x['precision']:.2f} | {x['recall']:.2f} | {x['f1']:.2f} |")
a = m["auth_headers_present"]
if a["phishing"] + a["legitimate"] < 0.5 * (m["n_phishing"] + m["n_legitimate"]):
    print("\nNOTE: most messages have no authentication headers, so the DMARC baseline cannot work on this data. Say so in the report; do not present it as a fair comparison.")
print("\nTop indicators in phishing messages:")
import csv
for r in list(csv.DictReader(open(os.path.join(d, "indicator_prevalence.csv"))))[:6]:
    print(f"  {r['indicator']}: {r['phishing_pct']}% of phishing, {r['legitimate_pct']}% of legitimate")
