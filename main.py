"""Command line entry point.

Examples
--------
python main.py                                   # full catalog
python main.py --type Movie --maturity Adults    # with filters
python main.py --years 2016 2021 -o images/2016_2021.png
"""
import argparse

from src import config, dashboard, metrics
from src.clean_data import load_clean


def parse_args():
    p = argparse.ArgumentParser(description="Netflix Content Catalog dashboard")
    p.add_argument("--type", choices=["Movie", "TV Show"], help="filter by content type")
    p.add_argument("--maturity", choices=config.GROUP_ORDER, help="filter by maturity group")
    p.add_argument("--years", nargs=2, type=int, metavar=("FROM", "TO"),
                   help="filter by year added, e.g. --years 2014 2021")
    p.add_argument("-o", "--output", default=str(config.DEFAULT_OUTPUT), help="output PNG path")
    p.add_argument("--rebuild", action="store_true", help="re-clean the raw CSV first")
    return p.parse_args()


def main():
    args = parse_args()
    df = load_clean(rebuild=args.rebuild)
    years = tuple(args.years) if args.years else None
    filtered = metrics.apply_filters(df, args.type, args.maturity, years)
    filters = {"type": args.type, "maturity": args.maturity,
               "years": f"{years[0]} \u2013 {years[1]}" if years else None}
    out = dashboard.build(filtered, filters, args.output)
    print(f"Dashboard saved to {out}  ({len(filtered):,} titles)")


if __name__ == "__main__":
    main()
