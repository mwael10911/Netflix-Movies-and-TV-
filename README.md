# Netflix Content Catalog Dashboard

A Python recreation of a Tableau-style **Netflix Content Catalog** dashboard: it cleans the public
Netflix titles dataset, computes the KPIs and chart tables with pandas, and renders a single
dashboard image with matplotlib. Filters (Type, Maturity Group, Year Added) are available from the
command line.

![Dashboard preview](images/dashboard.png)

**Author:** Mohamed Wael Fawzy

## What the dashboard shows
| Section | Description |
|---|---|
| KPI cards | Total titles, average / median movie runtime, TV-show share, adult-rated share |
| Titles by Country | Top 7 primary production countries with the Top-7 average line |
| Maturity Group | Movies vs. TV shows split into Kids / Teens / Adults |
| Runtime vs. Release Year | Movie scatter plot (1990-2021) with a linear trend line |
| Titles Added per Year | Titles added per year (2014-2021) and the TV-show share, 2021 flagged as partial |
| Key Insights | Text generated automatically from the filtered data |

**Maturity groups** &nbsp;Kids: TV-Y, TV-Y7, TV-Y7-FV, TV-G, G &nbsp;|&nbsp; Teens: TV-PG, TV-14, PG, PG-13
&nbsp;|&nbsp; Adults: TV-MA, R, NC-17 (NR / UR / missing ratings are left out of the groups).

## Project structure
```
netflix-content-catalog-dashboard/
├── data/raw/netflix_titles.csv     # source data (Netflix Movies and TV Shows)
├── src/
│   ├── config.py                   # paths, colours, rating -> maturity mapping
│   ├── clean_data.py               # cleaning + feature engineering
│   ├── metrics.py                  # KPIs, chart tables, filters, insights
│   └── dashboard.py                # matplotlib dashboard layout
├── tests/test_metrics.py           # checks the numbers above
├── images/dashboard.png            # generated output
├── main.py                         # command line interface
└── requirements.txt
```

## Quick start
```bash
git clone https://github.com/<your-username>/netflix-content-catalog-dashboard.git
cd netflix-content-catalog-dashboard
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python main.py                                          # full catalog -> images/dashboard.png
python main.py --type Movie --maturity Adults           # with filters
python main.py --years 2016 2021 -o images/2016_2021.png
pytest                                                  # run the tests
```

## Cleaning steps
1. Trim whitespace and turn blanks into missing values.
2. Fix 3 rows where the movie duration was typed into the `rating` column.
3. Parse `date_added` and derive `year_added`.
4. Use the first listed country as `primary_country`.
5. Map ratings to a maturity group; split `duration` into `runtime_min` (movies) and `seasons` (TV shows).

## Use your own data
Replace `data/raw/netflix_titles.csv` with a file that has the same columns (or edit
`src/clean_data.py` and `src/config.py`) and run `python main.py --rebuild`.

## Data
Netflix Movies and TV Shows dataset (8,807 titles, added up to September 2021), distributed on Kaggle.

## License
MIT - see [LICENSE](LICENSE).
