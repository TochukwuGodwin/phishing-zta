# Phishing samples (Part 2)

Add collected samples to `samples.csv` using the columns in `samples_template.csv`.
`samples_example.csv` contains one constructed teaching example (reserved `.example` domain).

Rules: all URLs defanged (`hxxps://`, `[.]`); no credentials, tracking identifiers or personal data; record the public source and
collection date; keep raw `.eml` files out of the repository (they are ignored by `.gitignore`).
From the `analysis/` folder run `python indicators.py ../data/samples/samples.csv` to code the indicators.
