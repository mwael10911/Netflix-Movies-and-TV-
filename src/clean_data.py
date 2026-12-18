"""Load and clean the raw Netflix titles file."""
import pandas as pd

from . import config

TEXT_COLUMNS = ["show_id", "type", "title", "director", "cast", "country",
                "date_added", "rating", "duration", "listed_in", "description"]


def _first_country(value):
    """First listed country = primary production country."""
    if pd.isna(value):
        return pd.NA
    parts = [p.strip() for p in str(value).split(",") if p.strip()]
    return parts[0] if parts else pd.NA


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()

    # 1. trim whitespace, blanks -> NA
    for col in TEXT_COLUMNS:
        df[col] = df[col].astype("string").str.strip().replace("", pd.NA)

    # 2. a few rows have the movie duration typed into the `rating` column
    misplaced = df["rating"].str.fullmatch(r"\d+\s*min", na=False)
    df.loc[misplaced, "duration"] = df.loc[misplaced, "rating"]
    df.loc[misplaced, "rating"] = pd.NA

    # 3. dates
    df["date_added"] = pd.to_datetime(df["date_added"], format="%B %d, %Y", errors="coerce")
    df["year_added"] = df["date_added"].dt.year.astype("Int64")

    # 4. primary country
    df["primary_country"] = df["country"].map(_first_country).astype("string")

    # 5. maturity group (NR / UR / missing stay empty)
    df["maturity_group"] = df["rating"].map(config.MATURITY_MAP).astype("string")

    # 6. numeric duration: minutes for movies, seasons for TV shows
    minutes = df["duration"].str.extract(r"(\d+)\s*min", expand=False).astype("Float64")
    seasons = df["duration"].str.extract(r"(\d+)\s*Season", expand=False).astype("Float64")
    df["runtime_min"] = minutes.where(df["type"] == "Movie")
    df["seasons"] = seasons.where(df["type"] == "TV Show")

    df = df.drop_duplicates(subset="show_id").reset_index(drop=True)
    return df


def load_clean(rebuild: bool = False) -> pd.DataFrame:
    """Return the cleaned dataset, building (and caching) it if needed."""
    if rebuild or not config.CLEAN_CSV.exists():
        df = clean(pd.read_csv(config.RAW_CSV))
        config.CLEAN_CSV.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(config.CLEAN_CSV, index=False)
        return df
    return pd.read_csv(config.CLEAN_CSV, parse_dates=["date_added"]).astype(
        {"year_added": "Int64", "runtime_min": "Float64", "seasons": "Float64"}
    )


if __name__ == "__main__":
    data = load_clean(rebuild=True)
    print(f"Saved {len(data):,} rows to {config.CLEAN_CSV}")
