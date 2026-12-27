# Task-01: Global Population Distribution Analysis (2024)

**Prodigy InfoTech — Data Science & Analytics Task 01**

> **Objective:** Create a bar chart or histogram to visualize the distribution of a categorical or continuous variable.

Using the World Bank `SP.POP.TOTL` dataset (1960–2024), this project creates:
- **1 Bar Chart** (categorical variable: `Region`)
- **1 Histogram** (continuous variable: `2024 Total Population`)

---

## Key Summary (2024)

| Metric | Value |
| --- | --- |
| Countries / economies analyzed | **217** (49 regional/income aggregates excluded) |
| Combined 2024 population | **8,118,643,547** |
| Median / Mean population | **6.59M** / **37.41M** (5.7× mean-to-median skew) |
| Smallest / Largest | **Tuvalu** (9,646) / **India** (1,450,935,791) |

- East Asia & Pacific (2.36B, **29.1%**) and South Asia (1.68B, **20.7%**) hold **49.8%** of the global population across 43 countries.
- Country populations span five orders of magnitude, showing strong right-skew on a linear scale.

---

## Visualizations

### Bar Chart — 2024 Population by Region
![2024 Total Population by World Bank Region](charts/population_by_region_bar.svg)

### Histogram — 2024 Country Population Distribution (Log Scale)
![Distribution of Country Populations in 2024](charts/population_distribution_histogram.svg)

---

## Files

```text
Task 1/
├── API_SP.POP.TOTL_DS2_en_csv_v2_38144.csv                 # Population data (1960–2024)
├── Metadata_Country_API_SP.POP.TOTL_DS2_en_csv_v2_38144.csv # Region & income metadata
├── Metadata_Indicator_API_SP.POP.TOTL_DS2_en_csv_v2_38144.csv # Indicator description
├── task1_analysis.py                                       # Generates both charts (stdlib only)
├── charts/
│   ├── population_by_region_bar.svg
│   └── population_distribution_histogram.svg
└── README.md
```

## How to Run

No external packages required:

```bash
python task1_analysis.py
```

**Data Cleaning:** Skipped the 4 metadata header rows in the population CSV, joined with `Metadata_Country` on `Country Code`, and excluded 49 aggregate rows (empty `Region`) to avoid double-counting.

**Source:** [World Bank — Population, total (`SP.POP.TOTL`)](https://data.worldbank.org/indicator/SP.POP.TOTL)
