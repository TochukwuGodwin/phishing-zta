# phishscan: research prototype (Part 2)

Indicator-based phishing triage for `.eml` files, plus a Monte Carlo simulation of phishing spreading from a compromised
device under three set-ups (no controls; phishing-resistant MFA only; MFA plus Zero Trust containment).
Python 3.9+, standard library only (matplotlib is needed only for `make_figures.py`).

## Run (from the repository root)

```bash
python -m unittest discover -s prototype/tests -t .        # 14 tests
python prototype/make_demo_data.py                         # regenerates the constructed demonstration set
python -m prototype.phishscan.cli data/samples/demo/phishing/P01.eml
python -m prototype.phishscan.evaluate data/samples/demo results
python -m prototype.phishscan.zta_sim results
python prototype/make_figures.py                           # figures/fig4..fig6
```

## IMPORTANT: demonstration data

`data/samples/demo/` is a constructed set of 24 messages (12 phishing, 12 legitimate) written for this project.
It uses reserved `.example` domains and was designed to exercise every indicator and several hard cases.
Results on it show that the pipeline works; they are **not** an estimate of accuracy on real mail.

## Run on real samples (easiest: Google Colab)

Open `Part2_Run_in_Colab.ipynb` in Google Colab and run the cells from top to bottom. It downloads the Phishing Pot repository
(real phishing emails) and the SpamAssassin public corpus (legitimate mail), samples 30 of each with `prepare_real_samples.py`,
runs the evaluation and prints the numbers for the report (`show_results.py`).

Manual alternative:

1. Put `.eml` files in `data/samples/real/phishing/` and `data/samples/real/legitimate/` (or build them with `python prototype/prepare_real_samples.py --phishing <folder> --ham <folder> --n 30`).
2. `python -m prototype.phishscan.evaluate data/samples/real results_real`
3. `python prototype/show_results.py results_real` prints the table; use `results_real/metrics.json` and `indicator_prevalence.csv` for the report tables and figures.

Optional: add an `X-Domain-Age-Days: <n>` header to a message to activate the new-domain indicator (look the age up with WHOIS/RDAP;
the tool itself makes no network calls). Weights and the 0.5 threshold are in `phishscan/scoring.py` and are expert judgement,
not fitted to data.

## Files

`phishscan/parse.py` (parser), `indicators.py` (16 indicators, Levenshtein similarity), `scoring.py` (risk score, baseline),
`evaluate.py` (metrics and prevalence), `zta_sim.py` (simulation), `cli.py` (single message), `tests/`, `make_demo_data.py`, `make_figures.py`.
