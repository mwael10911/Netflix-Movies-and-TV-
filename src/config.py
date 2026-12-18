"""Project-wide settings: paths, colours and business rules."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_CSV = ROOT / "data" / "raw" / "netflix_titles.csv"
CLEAN_CSV = ROOT / "data" / "processed" / "netflix_clean.csv"
DEFAULT_OUTPUT = ROOT / "images" / "dashboard.png"

AUTHOR = "Mohamed Wael Fawzy"

# Maturity groups (rating -> audience)
MATURITY_MAP = {
    "TV-Y": "Kids", "TV-Y7": "Kids", "TV-Y7-FV": "Kids", "TV-G": "Kids", "G": "Kids",
    "TV-PG": "Teens", "TV-14": "Teens", "PG": "Teens", "PG-13": "Teens",
    "TV-MA": "Adults", "R": "Adults", "NC-17": "Adults",
}
GROUP_ORDER = ["Kids", "Teens", "Adults"]
ADULT_RATINGS = "R, TV-MA, NC-17"

# Chart settings
TOP_N_COUNTRIES = 7
RUNTIME_YEARS = (1990, 2021)      # release years used in the scatter plot
CHART_YEARS = (2014, 2021)        # years shown in the "titles added" line chart

# Palette (Netflix red / charcoal / warm grey)
RED = "#E50914"
DARK = "#2B2B2B"
GREY = "#B8ADA8"
MID_GREY = "#666666"
BG = "#F2F2F2"
CARD = "#FFFFFF"
BORDER = "#DDDDDD"
