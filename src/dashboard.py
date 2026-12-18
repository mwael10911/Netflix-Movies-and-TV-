"""Render the Netflix Content Catalog dashboard as a single PNG (matplotlib)."""
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
from matplotlib.patches import Rectangle

from . import config, metrics

W, H = 200, 134          # layout units (1 unit = 0.1 inch on a 20 x 13.4 inch figure)
C = config

def _pick_font():
    available = {f.name for f in font_manager.fontManager.ttflist}
    return next((f for f in ("Lato", "Inter", "Roboto", "Arial") if f in available), "DejaVu Sans")


plt.rcParams.update({
    "font.family": [_pick_font(), "DejaVu Sans"],
    "axes.edgecolor": "#999999",
    "axes.labelcolor": C.DARK,
    "xtick.color": C.DARK,
    "ytick.color": C.DARK,
})


def _style(ax, grid="y"):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_facecolor(C.CARD)
    ax.tick_params(length=0)
    if grid:
        ax.grid(axis=grid, color="#E6E6E6", lw=0.8)
        ax.set_axisbelow(True)


class _Canvas:
    """Draws cards in layout units (origin top-left) and places chart axes inside them."""

    def __init__(self):
        self.fig = plt.figure(figsize=(W / 10, H / 10), dpi=110, facecolor=C.BG)
        self.bg = self.fig.add_axes([0, 0, 1, 1])
        self.bg.set_xlim(0, W)
        self.bg.set_ylim(H, 0)
        self.bg.axis("off")

    def card(self, x, y, w, h, accent=None):
        self.bg.add_patch(Rectangle((x, y), w, h, fc=C.CARD, ec=C.BORDER, lw=1))
        if accent:
            self.bg.add_patch(Rectangle((x, y), 1.3, h, fc=accent, ec="none"))

    def text(self, x, y, s, **kw):
        kw.setdefault("va", "center")
        kw.setdefault("color", C.DARK)
        return self.bg.text(x, y, s, **kw)

    def axes(self, x, y, w, h):
        return self.fig.add_axes([x / W, 1 - (y + h) / H, w / W, h / H])

    def width_of(self, artist):
        """Width of a text artist in layout units."""
        self.fig.canvas.draw()
        box = artist.get_window_extent(self.fig.canvas.get_renderer())
        return box.width / self.fig.dpi * 10


def _chart_card(cv, x, y, w, h, title, subtitle=""):
    cv.card(x, y, w, h)
    cv.text(x + 3.5, y + 4.5, title, fontsize=17, fontweight="bold")
    if subtitle:
        cv.text(x + 3.5, y + 8.3, subtitle, fontsize=10, color=C.MID_GREY)


def _empty(ax, msg="No data for the selected filters"):
    ax.axis("off")
    ax.text(0.5, 0.5, msg, ha="center", va="center", color=C.MID_GREY, fontsize=12,
            transform=ax.transAxes)


# ------------------------------------------------------------------ header + KPIs
def _header(cv, filters):
    cv.card(4, 3, 192, 14, accent=C.RED)
    cv.text(10, 8.5, "Netflix Content Catalog", fontsize=27, fontweight="bold")
    cv.text(10, 13.5, "Catalog composition, maturity mix, movie runtimes, and annual additions "
            f"({C.CHART_YEARS[0]}\u2013{C.CHART_YEARS[1]})", fontsize=12.5, color=C.MID_GREY)
    boxes = [("Type", filters.get("type") or "(All)", 120, 28),
             ("Maturity Group", filters.get("maturity") or "(All)", 152, 29),
             ("Year Added", filters.get("years") or "(All)", 184 - 0.5, 0)]
    # three evenly spaced filter boxes on the right
    xs = [120, 148, 176]
    ws = [25, 25, 18]
    for (label, value, _, _), x, w in zip(boxes, xs, ws):
        cv.text(x, 7, label, fontsize=11, color=C.MID_GREY)
        cv.bg.add_patch(Rectangle((x, 9), w, 5.2, fc="white", ec="#BBBBBB", lw=1))
        cv.text(x + 1.5, 11.6, value, fontsize=11.5)
        cv.text(x + w - 2, 11.6, "\u25be", fontsize=11, ha="center")


def _kpi_cards(cv, k):
    y, h, w = 20, 15, 62
    # 1) total titles
    cv.card(4, y, w, h, accent=C.DARK)
    cv.text(10, y + 3.5, "Total Titles", fontsize=15, fontweight="bold")
    cv.text(10, y + 8.2, f"{k['total']:,}", fontsize=36, fontweight="bold")
    cv.text(10, y + 12.8, f"{k['movies']:,} Movies ({k['movie_pct']:.0f}%)  \u2022  "
            f"{k['tv_shows']:,} TV Shows ({k['tv_pct']:.0f}%)", fontsize=11, color=C.MID_GREY)
    # 2) average runtime
    x = 69
    cv.card(x, y, w, h, accent=C.RED)
    cv.text(x + 6, y + 3.5, "Avg. Movie Runtime", fontsize=15, fontweight="bold")
    avg = "n/a" if np.isnan(k["avg_runtime"]) else f"{k['avg_runtime']:.0f} min"
    cv.text(x + 6, y + 8.2, avg, fontsize=36, fontweight="bold")
    med = "n/a" if np.isnan(k["median_runtime"]) else f"{k['median_runtime']:.0f} min"
    sea = "n/a" if np.isnan(k["avg_seasons"]) else f"{k['avg_seasons']:.1f} seasons"
    cv.text(x + 6, y + 12.8, f"Median: {med}  \u2022  Avg. TV Show: {sea}", fontsize=11,
            color=C.MID_GREY)
    # 3) TV share
    x = 134
    cv.card(x, y, w, h, accent=C.MID_GREY)
    cv.text(x + 6, y + 3.5, "TV Shows Share", fontsize=15, fontweight="bold")
    big = cv.text(x + 6, y + 8.2, f"{k['tv_pct']:.1f}%", fontsize=36, fontweight="bold")
    cv.text(x + 6 + cv.width_of(big) + 2, y + 9, f"({k['tv_shows']:,} titles)", fontsize=17,
            color=C.MID_GREY)
    cv.text(x + 6, y + 12.8, f"Adult-rated ({C.ADULT_RATINGS}): {k['adult_pct']:.1f}% of catalog",
            fontsize=11, color=C.MID_GREY)


# ------------------------------------------------------------------ chart row
def _country_chart(cv, df, x, y, w, h):
    _chart_card(cv, x, y, w, h, f"Titles by Country (Top {C.TOP_N_COUNTRIES})",
                "Primary production country  \u2022  Dashed line = Top 7 avg")
    ax = cv.axes(x + 24, y + 13, w - 24 - 6, h - 13 - 9)
    top = metrics.titles_by_country(df)
    if top.empty:
        return _empty(ax)
    _style(ax, grid="x")
    ypos = np.arange(len(top))[::-1]
    colors = [C.RED if i < 2 else C.GREY for i in range(len(top))]
    ax.barh(ypos, top.values, color=colors, height=0.55)
    for yy, v in zip(ypos, top.values):
        ax.text(v + top.max() * 0.015, yy, f"{v:,}", va="center", fontsize=11)
    avg = top.mean()
    ax.axvline(avg, color=C.DARK, ls="--", lw=1.3)
    ax.text(avg + top.max() * 0.02, -0.55, f"Avg: {avg:,.0f}", fontsize=10, va="center",
            bbox=dict(fc="white", ec="#CCCCCC", pad=2))
    ax.set_yticks(ypos, top.index, fontsize=12)
    ax.set_xlim(0, top.max() * 1.22)
    ax.set_ylim(-0.9, len(top) - 0.4)
    ax.set_xlabel("Number of Titles", fontsize=12)
    ax.spines["left"].set_color("#999999")
    ax.spines["bottom"].set_color("#999999")


def _maturity_chart(cv, df, x, y, w, h):
    _chart_card(cv, x, y, w, h, "Maturity Group: Movies vs. TV Shows")
    ax = cv.axes(x + 13, y + 13, w - 13 - 4, h - 13 - 9)
    table = metrics.maturity_by_type(df)
    if table.values.sum() == 0:
        return _empty(ax)
    _style(ax)
    pos = np.arange(len(table))
    bw = 0.36
    for off, col, colour in ((-bw / 2, "Movie", C.RED), (bw / 2, "TV Show", C.DARK)):
        ax.bar(pos + off, table[col], width=bw, color=colour, label=col)
        for p, v in zip(pos + off, table[col]):
            ax.text(p, v + table.values.max() * 0.015, f"{v:,}", ha="center", fontsize=11)
    ax.set_xticks(pos, table.index, fontsize=14, fontweight="bold")
    ax.set_ylim(0, table.values.max() * 1.15)
    ax.set_ylabel("Titles", fontsize=12)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v / 1000:g}K" if v >= 1000 else f"{v:g}")
    ax.legend(loc="lower left", bbox_to_anchor=(-0.02, 1.0), ncol=2, frameon=False,
              fontsize=11, handlelength=1, handleheight=1)


def _runtime_chart(cv, df, x, y, w, h):
    movies, trend = metrics.runtime_vs_year(df)
    lo, hi = C.RUNTIME_YEARS
    _chart_card(cv, x, y, w, h, "Movie Runtime vs. Release Year",
                f"Movies {lo}\u2013{hi} (n = {len(movies):,})  \u2022  Linear trend line shown")
    ax = cv.axes(x + 13, y + 13, w - 13 - 4, h - 13 - 9)
    if trend is None:
        return _empty(ax)
    _style(ax)
    ax.scatter(movies["release_year"], movies["runtime_min"].astype(float), s=22,
               color=C.RED, alpha=0.18, linewidths=0)
    xs = np.array([lo, hi])
    ax.plot(xs, trend[0] * xs + trend[1], color=C.DARK, lw=2.4)
    ax.text(lo + 0.6, trend[0] * lo + trend[1] + 17, f"Trend: {trend[0]:+.2f} min/yr",
            fontsize=10, fontweight="bold",
            bbox=dict(fc="white", ec="#CCCCCC", pad=2))
    ax.set_xlim(lo - 1.5, hi + 1)
    ax.set_ylim(30, 215)
    ax.set_xticks(range(lo, hi + 1, 5))
    ax.set_xlabel("Release Year", fontsize=12)
    ax.set_ylabel("Runtime (min)", fontsize=12)
    ax.spines["left"].set_color("#999999")
    ax.spines["bottom"].set_color("#999999")


# ------------------------------------------------------------------ bottom row
def _yearly_chart(cv, df, x, y, w, h):
    cv.card(x, y, w, h)
    cv.text(x + 3.5, y + 4.5, "Titles Added per Year & TV Show Share", fontsize=17,
            fontweight="bold")
    ax = cv.axes(x + 14, y + 13, w - 14 - 15, h - 13 - 11)
    data = metrics.yearly_additions(df)
    if data["titles"].sum() == 0:
        return _empty(ax)
    _style(ax)
    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.tick_params(length=0)

    # legend row
    cv.bg.plot([x + 4, x + 9], [y + 9, y + 9], color=C.RED, lw=3, marker="o", ms=7)
    cv.text(x + 10.5, y + 9, "Titles added (left axis)", fontsize=11)
    cv.bg.plot([x + 40, x + 45], [y + 9, y + 9], color=C.DARK, lw=3, marker="s", ms=7)
    cv.text(x + 46.5, y + 9, "TV Show share % (right axis)", fontsize=11)

    years = data.index.to_numpy()
    top_left = max(500, np.ceil(data["titles"].max() * 1.25 / 500) * 500)
    ax.set_ylim(0, top_left)
    ax2.set_ylim(0, 60)
    ax.plot(years, data["titles"], color=C.RED, lw=3, marker="o", ms=8, zorder=3)
    ax2.plot(years, data["tv_share"], color=C.DARK, lw=3, marker="s", ms=7, zorder=3)

    for yr, t, s in zip(years, data["titles"], data["tv_share"]):
        share_frac = (s / 60) if not np.isnan(s) else 0
        title_frac = t / top_left
        share_above = share_frac >= title_frac
        title_below = share_above and title_frac > 0.12   # keep low values above the axis
        ax.annotate(f"{t:,}", (yr, t), xytext=(0, -16 if title_below else 11),
                    textcoords="offset points", ha="center", fontsize=11,
                    fontweight="bold", color="#B00010")
        if not np.isnan(s):
            ax2.annotate(f"{s:.0f}%", (yr, s), xytext=(0, 11 if share_above else -16),
                         textcoords="offset points", ha="center", fontsize=11)

    last = int(years[-1])
    max_date = df["date_added"].max()
    partial = (df["year_added"] == last).any() and max_date.year == last and \
        (max_date.month, max_date.day) < (12, 15)
    note = ""
    if partial:
        ax.axvspan(last - 0.5, last + 0.5, color="#F0F0F0", zorder=0)
        ax.text(last, top_left * 0.97, "Partial yr*", ha="center", va="top", fontsize=9.5,
                style="italic", color=C.MID_GREY)
        note = f"  (*{last} covers Jan\u2013{max_date.strftime('%b')})"
    ax.set_xlim(years[0] - 0.5, last + 0.5)
    ax.set_xticks(years, [str(v) for v in years], fontsize=12)
    ax.set_xlabel(f"Year Added{note}", fontsize=12)
    ax.set_ylabel("Titles Added", fontsize=12, color=C.RED, fontweight="bold")
    ax.tick_params(axis="y", colors=C.RED, labelsize=11)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v / 1000:g}K" if v >= 1000 else f"{v:g}")
    ax2.set_ylabel("TV Show Share (%)", fontsize=12)
    ax2.set_yticks([0, 15, 30, 45, 60], ["0%", "15%", "30%", "45%", "60%"], fontsize=11)
    ax.spines["left"].set_color("#999999")
    ax.spines["bottom"].set_color("#999999")


def _insights_panel(cv, df, x, y, w, h):
    cv.card(x, y, w, h, accent=C.RED)
    cv.text(x + 6, y + 6, "Key Insights", fontsize=20, fontweight="bold")
    cv.bg.plot([x + 6, x + w - 5], [y + 11, y + 11], color="#DDDDDD", lw=1)
    cy = y + 14
    for line in metrics.insights(df):
        wrapped = textwrap.wrap(line, width=46)
        cv.bg.add_patch(Rectangle((x + 6, cy - 0.6), 1.3, 1.3, fc=C.RED, ec="none"))
        for i, part in enumerate(wrapped):
            cv.text(x + 10, cy + i * 2.1, part, fontsize=11)
        cy += len(wrapped) * 2.1 + 1.6


# ------------------------------------------------------------------ public API
def build(df, filters=None, output=C.DEFAULT_OUTPUT):
    """Render the dashboard for `df` (already filtered) and save it to `output`."""
    filters = filters or {}
    cv = _Canvas()
    k = metrics.kpis(df)

    _header(cv, filters)
    _kpi_cards(cv, k)

    cy, ch = 38, 44
    _country_chart(cv, df, 4, cy, 62, ch)
    _maturity_chart(cv, df, 69, cy, 62, ch)
    _runtime_chart(cv, df, 134, cy, 62, ch)

    by, bh = 85, 44
    _yearly_chart(cv, df, 4, by, 132, bh)
    _insights_panel(cv, df, 139, by, 57, bh)

    latest = df["date_added"].max()
    updated = latest.strftime("%b %Y") if latest == latest else "n/a"
    cv.text(4, 131.3, "Data Source: netflix_titles.csv (Netflix Movies and TV Shows)  |  "
            "Primary country used for geographic counts", fontsize=10.5, color=C.MID_GREY, ha="left")
    cv.text(100, 131.3, f"Built by {C.AUTHOR}", fontsize=10.5, color=C.MID_GREY, ha="center")
    cv.text(196, 131.3, f"{len(df):,} total records  \u2022  Updated through {updated}",
            fontsize=10.5, color=C.MID_GREY, ha="right")

    output = type(C.DEFAULT_OUTPUT)(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    cv.fig.savefig(output, dpi=110, facecolor=C.BG)
    plt.close(cv.fig)
    return output
