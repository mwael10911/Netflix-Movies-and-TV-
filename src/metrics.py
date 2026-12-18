"""All numbers shown on the dashboard. Every function takes a (filtered) DataFrame."""
import numpy as np
import pandas as pd

from . import config


def apply_filters(df, type_=None, maturity=None, years=None):
    """Mimic the three dashboard filters: Type, Maturity Group, Year Added."""
    out = df
    if type_:
        out = out[out["type"] == type_]
    if maturity:
        out = out[out["maturity_group"] == maturity]
    if years:
        out = out[out["year_added"].between(years[0], years[1])]
    return out


def kpis(df) -> dict:
    total = len(df)
    movies = int((df["type"] == "Movie").sum())
    shows = int((df["type"] == "TV Show").sum())
    runtimes = df.loc[df["type"] == "Movie", "runtime_min"].dropna().astype(float)
    seasons = df.loc[df["type"] == "TV Show", "seasons"].dropna().astype(float)
    adults = int((df["maturity_group"] == "Adults").sum())
    return {
        "total": total,
        "movies": movies,
        "tv_shows": shows,
        "movie_pct": movies / total * 100 if total else 0.0,
        "tv_pct": shows / total * 100 if total else 0.0,
        "avg_runtime": runtimes.mean() if len(runtimes) else float("nan"),
        "median_runtime": runtimes.median() if len(runtimes) else float("nan"),
        "avg_seasons": seasons.mean() if len(seasons) else float("nan"),
        "adult_pct": adults / total * 100 if total else 0.0,
    }


def titles_by_country(df, n=config.TOP_N_COUNTRIES) -> pd.Series:
    return df["primary_country"].value_counts().head(n)


def maturity_by_type(df) -> pd.DataFrame:
    table = pd.crosstab(df["maturity_group"], df["type"])
    return table.reindex(index=config.GROUP_ORDER, columns=["Movie", "TV Show"], fill_value=0)


def runtime_vs_year(df, years=config.RUNTIME_YEARS):
    """Movies released in `years` with a known runtime + linear trend (slope, intercept)."""
    movies = df[(df["type"] == "Movie") & df["runtime_min"].notna()
                & df["release_year"].between(*years)]
    if len(movies) < 2:
        return movies, None
    slope, intercept = np.polyfit(movies["release_year"], movies["runtime_min"].astype(float), 1)
    return movies, (float(slope), float(intercept))


def yearly_additions(df, years=config.CHART_YEARS) -> pd.DataFrame:
    """Titles added per year and the TV-show share of those additions."""
    idx = pd.Index(range(years[0], years[1] + 1), name="year_added")
    g = df.dropna(subset=["year_added"]).groupby(df["year_added"].astype("Int64"))
    titles = g.size().reindex(idx, fill_value=0)
    shows = df[df["type"] == "TV Show"].dropna(subset=["year_added"]) \
        .groupby("year_added").size().reindex(idx, fill_value=0)
    share = (shows / titles.replace(0, np.nan) * 100)
    return pd.DataFrame({"titles": titles, "tv_share": share})


def insights(df) -> list[str]:
    k = kpis(df)
    out = [f"Movies make up {k['movie_pct']:.0f}% ({k['movies']:,}) of the catalog; "
           f"TV Shows account for {k['tv_pct']:.0f}% ({k['tv_shows']:,})."]

    countries = titles_by_country(df, 2)
    if len(countries) == 2:
        out.append(f"{countries.index[0]} leads with {countries.iloc[0]:,} titles \u2014 over "
                   f"{int(countries.iloc[0] // countries.iloc[1])}\u00d7 {countries.index[1]} "
                   f"({countries.iloc[1]:,}) in second place.")

    yearly = yearly_additions(df)
    if yearly["titles"].sum():
        peak = int(yearly["titles"].idxmax())
        last = int(yearly.index.max())
        tail = f"{peak + 1}\u2013{last}" if peak + 1 < last else str(last)
        text = f"Annual additions peaked in {peak} at {int(yearly['titles'].max()):,} titles"
        out.append(text + (f" before dipping in {tail}." if peak < last else "."))

    out.append(f"Adult-rated titles ({config.ADULT_RATINGS}) make up {k['adult_pct']:.0f}% "
               f"of the total catalog.")
    if not np.isnan(k["median_runtime"]) and not np.isnan(k["avg_seasons"]):
        out.append(f"Median movie runtime is {k['median_runtime']:.0f} min; the average TV show "
                   f"runs for {k['avg_seasons']:.1f} seasons.")
    return out
