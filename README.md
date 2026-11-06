# Faulty Towers? Why World Bank infrastructure projects fall short

A Quarto website that studies all 2,890 rated World Bank infrastructure investment projects (1987-2024, 148 countries). It combines the Independent Evaluation Group's ratings, the Bank's full project records (disbursements, cancellations, sites, milestones, results frameworks) and the text of 2,870 completion reviews to find out how often projects fall short, why, and how early it can be seen.

## Data sources

All public World Bank APIs, no keys needed.

- IEG World Bank Project Performance Ratings (Finances One, dataset DS00053)
- Projects API (`fl=*` for full records) and Documents & Reports API
- Indicators API (Worldwide Governance Indicators, GDP per capita, electricity access, population, income groups)

## Layout

- `index.qmd`, `report/report.qmd`, `about.qmd`, `references.qmd`: landing page, non-technical report, about page, bibliography
- `technical-details/*/main.ipynb`: data collection, cleaning, EDA, unsupervised and supervised learning
- `src/wbinfra/`: API clients (`api.py`), shared config and Plotly template (`config.py`), review-text parsing and cause descriptions (`text.py`)
- `assets/theme.scss`: site theme
- `data/raw-data` (about 280 MB) and `data/processed-data`: created by the notebooks
- `report/figures`: interactive figures saved as Plotly JSON by the notebooks and loaded by the report and landing page

## How to run

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m ipykernel install --sys-prefix --name sea-infra
for nb in data-collection data-cleaning eda unsupervised-learning supervised-learning; do
  .venv/bin/jupyter nbconvert --to notebook --execute --inplace \
    --ExecutePreprocessor.kernel_name=sea-infra --ExecutePreprocessor.timeout=7000 \
    technical-details/$nb/main.ipynb
done
QUARTO_PYTHON=.venv/bin/python quarto render
```

Run the notebooks in order. The first run downloads about 280 MB and takes roughly an hour, mostly for the review texts. Later runs read the cache. The unsupervised page embeds about 27,000 sentences on the CPU, and the supervised page tunes several models, so each takes a few minutes. On macOS the sentence-transformer model runs on the CPU because the Apple GPU backend crashes on some versions.

## Dependencies

Python 3.11 or later, the packages in `requirements.txt`, and Quarto 1.5 or later.
