"""Draws the figures of the Part 2 report from the files in results/ (needs matplotlib)."""
import csv, json, os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
R = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "results")
F = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "figures")
os.makedirs(F, exist_ok=True)
NAVY, BLUE, LB, RED, GREY = "#1F3864", "#2F5496", "#9DB4DB", "#C0392B", "#8C8C8C"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
m = json.load(open(os.path.join(R, "metrics.json")))
fig, ax = plt.subplots(figsize=(6.2, 3.0), dpi=200)
names = [("prototype", "Prototype (all indicators)", NAVY), ("prototype_no_auth_headers", "Prototype without DMARC indicator", BLUE), ("baseline_dmarc_fail", "Baseline: flag if DMARC fails", GREY)]
x = np.arange(3); w = 0.26
for i, (k, lab, c) in enumerate(names):
    vals = [m[k]["precision"], m[k]["recall"], m[k]["f1"]]
    b = ax.bar(x + (i - 1) * w, vals, w, label=lab, color=c)
    for rect, v in zip(b, vals): ax.text(rect.get_x() + rect.get_width() / 2, v + 0.015, f"{v:.2f}", ha="center", fontsize=7, color="#444")
ax.set_xticks(x); ax.set_xticklabels(["Precision", "Recall", "F1"]); ax.set_ylim(0, 1.15); ax.legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, 1.22), ncol=1)
for s in ("top", "right"): ax.spines[s].set_visible(False)
plt.savefig(os.path.join(F, "fig4_metrics.png"), bbox_inches="tight", facecolor="white"); plt.close()
rows = list(csv.DictReader(open(os.path.join(R, "indicator_prevalence.csv"))))
rows = [r for r in rows if r["indicator"] != "auth_fail"][:10][::-1]
fig, ax = plt.subplots(figsize=(6.2, 3.3), dpi=200); y = np.arange(len(rows))
ax.barh(y + 0.19, [float(r["phishing_pct"]) for r in rows], 0.38, color=NAVY, label=f"Phishing (n = {m['n_phishing']})")
ax.barh(y - 0.19, [float(r["legitimate_pct"]) for r in rows], 0.38, color=LB, label=f"Legitimate (n = {m['n_legitimate']})")
ax.set_yticks(y); ax.set_yticklabels([r["indicator"].replace("_", " ") for r in rows]); ax.set_xlabel("Messages showing the indicator (%)"); ax.legend(frameon=False, fontsize=7.5)
for s in ("top", "right"): ax.spines[s].set_visible(False)
plt.savefig(os.path.join(F, "fig5_prevalence.png"), bbox_inches="tight", facecolor="white"); plt.close()
zp = os.path.join(R, "zta_simulation.json")
z = json.load(open(zp)) if os.path.exists(zp) else json.load(open(os.path.join(HERE, "..", "results", "zta_simulation.json")))
fig, ax = plt.subplots(figsize=(6.2, 3.0), dpi=200)
for r, c, ls in zip(z["results"], (RED, BLUE, NAVY), ("-", "--", "-")):
    ax.plot(range(len(r["curve"])), r["curve"], color=c, ls=ls, lw=1.8, label=r["setup"])
ax.set_yscale("log"); ax.set_xlabel("Hours after the first compromise"); ax.set_ylabel("Mean compromised accounts (log scale)")
ax.legend(frameon=False, fontsize=7.5)
for s in ("top", "right"): ax.spines[s].set_visible(False)
plt.savefig(os.path.join(F, "fig6_zta_sim.png"), bbox_inches="tight", facecolor="white"); plt.close()
print("figures ok")
