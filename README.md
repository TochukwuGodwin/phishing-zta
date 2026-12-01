# Why Phishing Still Works: Analysing Modern Attacks and Evaluating Defences
Note: all paths below are relative to the phishing-zta/ folder.

Project for **Network and Information Systems Security** (Iscte – Instituto Universitário de Lisboa).
This repository holds the material behind both parts of the project:

* **Part 1 (theoretical):** a systematic literature review on phishing and its defences, with a Zero Trust perspective on phishing that spreads from a compromised device.
* **Part 2 (practical):** a working prototype (`phishscan`) that scores emails for phishing indicators, tested on real emails, plus a Zero Trust simulation.

**Research question:** why do phishing attacks keep working despite technical protections and user awareness, and which defences are most effective?

## What was done

### Part 1: literature review
* Searched **IEEE Xplore** and the **ACM Digital Library** on 4 November 2026 (84 + 445 = 529 records).
* Screening: 529 → 528 after removing 1 duplicate → 78 after title/abstract screening → **51 studies selected** for data extraction.
* Findings: awareness training shows little measurable effect in large field studies; email authentication (SPF, DKIM, DMARC) covers only exact-domain spoofing; one-time codes can be relayed in real time; phishing-resistant authentication closes the biggest gap. Of the 51 studies, 18 evaluate training, 6 evaluate MFA, 4 evaluate email authentication and none evaluates Zero Trust.
* Two incident case studies (Manchester City 2017, based on press reports; Twilio and Cloudflare 2022), a Zero Trust analysis of lateral phishing from a compromised device, and a comparison of defences.
* **Limitation:** the second screening used titles, abstracts and metadata only; the full texts were not read.

### Part 2: prototype and evaluation
* **Prototype `phishscan`** (Python, standard library only): reads an `.eml` file, extracts **16 indicators** (lookalike domain, link text that differs from the real link, display-name impersonation, failed DMARC, urgent wording, and others), and combines them into a weighted risk score `R = min(1, Σ wᵢxᵢ)`. A message is flagged at `R ≥ 0.5`. Weights and threshold were fixed before testing.
* **Real-data evaluation:** a random sample of **60 real emails** (30 phishing from the Phishing Pot collection, 30 legitimate from the SpamAssassin public corpus), compared with a baseline that flags a message only when DMARC fails.
* **Zero Trust simulation:** a Monte Carlo model of a compromised device sending phishing to colleagues under three set-ups (no controls; phishing-resistant MFA only; MFA plus Zero Trust containment). Parameters are assumptions, so it illustrates the argument and does not measure reality.
* **Quality checks:** 16 automated unit tests, a constructed demonstration set of 24 emails (for tests only), and a Google Colab notebook that reproduces the whole evaluation.

### Results at a glance

| Method (60 real emails) | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|
| Prototype (threshold 0.5) | 14 | 1 | 16 | 29 | 0.93 | 0.47 | 0.62 |
| Baseline: flag if DMARC fails | 1 | 0 | 29 | 30 | 1.00 | 0.03 | 0.07 |

* **Main finding and caveat:** 12 of the 14 detections came from one pattern, senders at `onmicrosoft.com` (a free Microsoft 365 tenant domain that attackers abuse); without that rule the tool finds only 2 of 30. Many missed emails are casino and bonus scams, often not in English (the wording rules are English only).
* **Simulation (500 users, 24 hours):** with no controls the spread reaches about 500 accounts; with phishing-resistant MFA only, about 1.2 accounts, but the infected device keeps sending; with MFA plus containment, sending stops in about 3.2 hours in 99.9% of runs.
* **Limits:** only 60 emails; the two email sets come from different sources and eras; English-only keyword rules; results are indicative, not a measure of real-world accuracy.

## Repository structure

| Path | Content |
|---|---|
| `protocol/protocol.md` | Research questions, PICOC, search strings, databases, dates, criteria, screening stages, limitations |
| `screening/screening_log.csv` | All 529 retrieved records with stage decisions and exclusion criterion |
| `extraction/selected_studies.csv` | The 51 selected studies (attack type, defence evaluated, method) |
| `prototype/` | Part 2 prototype `phishscan`, tests, demo-data generator, sample-preparation script, Colab notebook (see `prototype/README.md`) |
| `data/samples/demo/` | Constructed demonstration emails (not real phishing; used for tests) |
| `data/samples/real/` | Empty: real emails are not stored; the notebook downloads and samples them |
| `results/` | Outputs on the demonstration set and the Zero Trust simulation |
| `results_real/` | Outputs on the 60 real emails (metrics, per-message indicators without sender or subject text, prevalence) |
| `analysis/` | Part 1 helper scripts (`reproduce_counts.py`, `levenshtein.py`, `risk_model.py`, `indicators.py`) |
| `figures/`, `figures_real/` | Figures used in the reports and charts produced in Colab |
| `docs/` | Demonstration video script |
| `report/` | Final reports: Part 1 and Part 2 (Word) |

## Reproducing the results

Run the commands below from the project folder.

```bash
# Part 1: record counts and statistics
cd analysis && python reproduce_counts.py && cd ..

# Part 2: tests, demo evaluation, Zero Trust simulation
python -m unittest discover -s prototype/tests -t .      # 16 tests
python -m prototype.phishscan.evaluate data/samples/demo results
python -m prototype.phishscan.zta_sim results
python -m prototype.phishscan.cli data/samples/demo/phishing/P01.eml
```

**Real-email evaluation (easiest):** open `prototype/Part2_Run_in_Colab.ipynb` in Google Colab and run the cells from top to bottom. It downloads the Phishing Pot and SpamAssassin collections, draws a random sample of 30 + 30 emails with a fixed seed, runs the evaluation and prints the results table.

Python 3.9+ and the standard library are enough (matplotlib is needed only to redraw figures).

## Ethics and safe handling

* No real phishing payloads, credentials or personal data are stored in this repository. The real emails are downloaded in Colab and are not uploaded; the per-message results contain only indicator values.
* Never open links in real phishing emails. The tool only reads the files.
* The raw ACM/IEEE exports are not included because they contain publisher abstracts. To rebuild them, rerun the search strings in `protocol/protocol.md` (results will differ over time).

## Licence

Code and documentation: MIT licence (see `LICENSE`). Papers listed in the CSV files remain the property of their authors and publishers; only bibliographic metadata is listed.

## Authors

Author 1 - Tochukwu Godwin Ugwuozor | 136439
Author 2 - João Copeto | 110867
Author 3 - Valerim da Silva | 142563

