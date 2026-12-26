# Femicides in Türkiye: Data, Maps and an Interactive Atlas

**Live atlas:** https://ozguregemen.github.io/Predictive-Modeling-and-Geographic-Mapping-of-Femicides-in-Turkey/

This repository gathers public records of femicides in Türkiye for 2008–2024 from two archives, merges them into one table and publishes aggregate statistics as a bilingual (Turkish/English) interactive atlas. It is an independent project. The figures are not official statistics and the archives do not cover every case.

## Contents

| Path | Purpose |
|---|---|
| `anitsayac_web_scraping.py`, `kadincinayetleriorg_web_scraping.ipynb` | Collect the records from the two source archives |
| `merging_femicide_df_turkish.py` | Clean both sources, match records that describe the same person and write `merged_femicide_df_fixed_turkish.csv` |
| `translate_merged_dataset.ipynb` | Translate the labels into English: `merged_translated_femicide_df.csv` and `.xlsx` |
| `geographic_mapping_of_femicides_in_turkey.py` | Province charts and maps (PNG), province-year counts and rates per 100,000 inhabitants |
| `advanced_femicide_data_visualization.py` | Dash dashboard that runs on your own computer |
| `top10_city_method_of_killing_seaborn_plotly.py` | Plotly chart of killing methods in the ten most populous provinces |
| `predicting_request_for_protection.ipynb` | Classification experiment on the protection-request field |
| `scripts/`, `tests/`, `reports/` | Build, validate and document the data behind the atlas |
| `docs/` | The static site published with GitHub Pages |

## Data

- **Sources:** [Anıt Sayaç](https://anitsayac.com/) (2008–2024) and the Kadın Cinayetleri archive (kadincinayetleri.org, 2010–2019 in this copy). Population figures come from TurkStat (ADNKS, 2008–2023). Province boundaries come from [tr-geojson](https://github.com/cihadturhan/tr-geojson), © OpenStreetMap contributors, ODbL.
- **Size:** 5,853 records in 81 provinces; the province is unknown for 311 of them (December 2026). Current counts are in [reports/VALIDATION.md](reports/VALIDATION.md).
- **Matching:** records from the two archives are joined when their dates are at most two days apart and the names agree (identical, reduced to initials on one side, or a spelling variant). Pairs that were checked by hand are listed in `manual_match_decisions.csv` and override the rule. Rules of this kind can still merge two people or keep one person twice.
- **Coverage changes over time.** Two archives cover 2010–2019 and only one covers the other years, so a rise or fall in records between years does not by itself show a change in the number of killings.

## Running the pipeline

Tested with Python 3.15 and the package versions in `requirements.txt`.

```bash
git clone https://github.com/ozguregemen/Predictive-Modeling-and-Geographic-Mapping-of-Femicides-in-Turkey.git
cd Predictive-Modeling-and-Geographic-Mapping-of-Femicides-in-Turkey
python -m pip install -r requirements.txt
```

Run the steps in this order. Each step reads the files written by the previous one.

```bash
python merging_femicide_df_turkish.py
python -m jupyter nbconvert --to notebook --execute --inplace translate_merged_dataset.ipynb
python geographic_mapping_of_femicides_in_turkey.py
python -B scripts/prepare_web_data.py
python -B scripts/validate_web_data.py --report
python -B tests/privacy.py
```

- Dashboard: `python advanced_femicide_data_visualization.py`, then open http://127.0.0.1:8050/.
- Site preview: `python -m http.server 8765 --bind 127.0.0.1 --directory docs`, then open http://127.0.0.1:8765/.

The scraping scripts contact the source archives and are not needed to reproduce the results; the collected tables are already in the repository. [DEPLOYMENT.md](DEPLOYMENT.md) describes the site build, the browser tests and publishing.

## Findings and limits

- **Rates.** For 2008–2023 the highest numbers of records per 100,000 inhabitants per year are in Iğdır, Adana, Antalya, Muğla and Kırşehir. The denominator is the total population, not the female population.
- **Protection requests.** Among records with a known answer, about 4 % mention a request for protection. The classification experiment does not predict this field: a decision tree is no better than always answering "No" (about 96 % accuracy), and a class-weighted random forest finds about two thirds of the requests only by also flagging about 30 % of the other records. The notebook explains the evaluation.
- **No forecasting.** The repository contains no time-series forecast and no model of individual risk. Nothing here can tell how likely a person is to be harmed.

## Privacy

The source tables in the repository root contain the names of victims as published by the archives. The atlas in `docs/` publishes aggregates only and withholds small groups. See [reports/REVIEW.md](reports/REVIEW.md).

## Support

If you are in danger in Türkiye, call 112. ALO 183 is a free 24-hour line for reporting violence and getting guidance. The atlas lists further services.

## Authors

- Özgür Egemen · [GitHub](https://github.com/ozguregemen)
- Muhammed Koç · [GitHub](https://github.com/muhammedkocc45)

Issues and pull requests are welcome.