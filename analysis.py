"""
Egypt labour market analysis
============================

Pulls open indicators from the World Bank API for Egypt and five MENA peers,
cleans them into one tidy CSV, prints the headline findings, and saves three
charts plus an Excel summary.

Data source: World Bank Open Data (https://data.worldbank.org), CC BY 4.0.
No API key needed.

Run:
    pip install -r requirements.txt
    python analysis.py
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

COUNTRIES = {
    "EGY": "Egypt",
    "MAR": "Morocco",
    "JOR": "Jordan",
    "TUN": "Tunisia",
    "SAU": "Saudi Arabia",
    "ARE": "UAE",
}

INDICATORS = {
    "SL.UEM.TOTL.ZS": "unemployment_total_pct",
    "SL.UEM.1524.ZS": "unemployment_youth_pct",
    "SL.TLF.CACT.ZS": "participation_total_pct",
    "SL.TLF.CACT.FE.ZS": "participation_female_pct",
    "SL.TLF.CACT.MA.ZS": "participation_male_pct",
    "NY.GDP.PCAP.CD": "gdp_per_capita_usd",
    "SP.POP.TOTL": "population",
}

START_YEAR = 2005
END_YEAR = 2024

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
CHART_DIR = ROOT / "charts"
OUT_DIR = ROOT / "output"


def fetch_indicator(indicator_code: str) -> list[dict]:
    """Download every yearly value for one indicator across the six countries."""
    countries = ";".join(COUNTRIES)
    url = (
        "https://api.worldbank.org/v2/country/"
        f"{countries}/indicator/{indicator_code}"
        f"?format=json&per_page=20000&date={START_YEAR}:{END_YEAR}"
    )
    with urllib.request.urlopen(url, timeout=60) as response:
        payload = json.loads(response.read().decode("utf-8"))
    # The API returns [metadata, rows]; a bad request returns a single dict.
    if not isinstance(payload, list) or len(payload) < 2:
        raise RuntimeError(f"unexpected World Bank response for {indicator_code}")
    return payload[1]


def build_dataset() -> pd.DataFrame:
    frames = []
    for code, column in INDICATORS.items():
        rows = fetch_indicator(code)
        frame = pd.DataFrame(
            {
                "country_code": [r["countryiso3code"] for r in rows],
                "year": [int(r["date"]) for r in rows],
                column: [r["value"] for r in rows],
            }
        )
        frames.append(frame.set_index(["country_code", "year"]))

    wide = pd.concat(frames, axis=1).reset_index()
    wide["country"] = wide["country_code"].map(COUNTRIES)
    wide = wide.sort_values(["country", "year"]).reset_index(drop=True)

    # The API returns None for years a country did not report. Keep the gap
    # visible as an empty cell rather than filling it with an invented number.
    numeric = list(INDICATORS.values())
    wide[numeric] = wide[numeric].astype(float).round(2)
    return wide


def load_egypt(data: pd.DataFrame) -> pd.DataFrame:
    return data[data["country_code"] == "EGY"].set_index("year")


def latest_complete(series: pd.Series, max_year: int = END_YEAR) -> tuple[int, float]:
    """Most recent year with a real value, so a partial year is not reported as a drop."""
    usable = series.loc[:max_year].dropna()
    if usable.empty:
        raise ValueError("no data")
    return int(usable.index[-1]), float(usable.iloc[-1])


def chart_unemployment(egypt: pd.DataFrame) -> Path:
    year, total = latest_complete(egypt["unemployment_total_pct"])
    _, youth = latest_complete(egypt["unemployment_youth_pct"])
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=150)
    ax.plot(egypt.index, egypt["unemployment_total_pct"], marker="o", ms=3,
            color="#0F7F6C", label="All ages (15+)")
    ax.plot(egypt.index, egypt["unemployment_youth_pct"], marker="o", ms=3,
            color="#B3543E", label="Youth (15-24)")
    ax.set_title(
        f"Egypt: youth unemployment is {youth / total:.1f}x the headline rate "
        f"({youth:.1f}% vs {total:.1f}% in {year})"
    )
    ax.set_ylabel("% of labour force")
    ax.set_xlabel("Year")
    ax.set_xticks(range(int(egypt.index.min()), int(egypt.index.max()) + 1, 2))
    ax.grid(alpha=0.25)
    ax.legend(frameon=False)
    fig.tight_layout()
    path = CHART_DIR / "egypt_unemployment.png"
    fig.savefig(path)
    plt.close(fig)
    return path


def chart_participation(egypt: pd.DataFrame) -> Path:
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=150)
    ax.plot(egypt.index, egypt["participation_male_pct"], marker="o", ms=3,
            color="#2C5F8A", label="Men")
    ax.plot(egypt.index, egypt["participation_female_pct"], marker="o", ms=3,
            color="#C08A2E", label="Women")
    year, female = latest_complete(egypt["participation_female_pct"])
    _, male = latest_complete(egypt["participation_male_pct"])
    ax.set_title(
        f"Egypt: labour force participation by sex "
        f"({male:.1f}% of men, {female:.1f}% of women in {year})"
    )
    ax.set_ylabel("% of population aged 15+")
    ax.set_xlabel("Year")
    ax.set_ylim(0, 100)
    ax.grid(alpha=0.25)
    ax.legend(frameon=False)
    fig.tight_layout()
    path = CHART_DIR / "egypt_participation.png"
    fig.savefig(path)
    plt.close(fig)
    return path


def chart_peers(data: pd.DataFrame) -> Path:
    year = END_YEAR
    while year >= START_YEAR:
        slice_ = data[data["year"] == year].dropna(subset=["unemployment_youth_pct"])
        if len(slice_) >= 5:
            break
        year -= 1
    slice_ = slice_.sort_values("unemployment_youth_pct")
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=150)
    colors = ["#B3543E" if c == "EGY" else "#9AA5A1" for c in slice_["country_code"]]
    ax.barh(slice_["country"], slice_["unemployment_youth_pct"], color=colors)
    for y, value in zip(slice_["country"], slice_["unemployment_youth_pct"]):
        ax.text(value + 0.4, y, f"{value:.1f}%", va="center", fontsize=9)
    ax.set_title(f"Youth unemployment, {year}: Egypt against five MENA peers")
    ax.set_xlabel("% of youth labour force")
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    path = CHART_DIR / "youth_unemployment_peers.png"
    fig.savefig(path)
    plt.close(fig)
    return path


def write_excel(egypt: pd.DataFrame) -> Path:
    path = OUT_DIR / "egypt_labour_summary.xlsx"
    summary = egypt[[
        "unemployment_total_pct",
        "unemployment_youth_pct",
        "participation_total_pct",
        "participation_female_pct",
        "participation_male_pct",
        "gdp_per_capita_usd",
        "population",
    ]].copy()
    summary.index.name = "year"
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        summary.to_excel(writer, sheet_name="Egypt")
    return path


def main() -> None:
    for folder in (DATA_DIR, CHART_DIR, OUT_DIR):
        folder.mkdir(parents=True, exist_ok=True)

    data = build_dataset()
    csv_path = DATA_DIR / "mena_labour_indicators.csv"
    data.to_csv(csv_path, index=False)

    egypt = load_egypt(data)

    charts = [
        chart_unemployment(egypt),
        chart_participation(egypt),
        chart_peers(data),
    ]
    excel_path = write_excel(egypt)

    # Headline numbers, computed from the downloaded data.
    y_year, y_total = latest_complete(egypt["unemployment_total_pct"])
    _, y_youth = latest_complete(egypt["unemployment_youth_pct"])
    _, y_female = latest_complete(egypt["participation_female_pct"])
    _, y_male = latest_complete(egypt["participation_male_pct"])
    gdp_start_year, gdp_start = latest_complete(egypt["gdp_per_capita_usd"], 2005)
    gdp_year, gdp_now = latest_complete(egypt["gdp_per_capita_usd"])

    print(f"rows written: {len(data)} -> {csv_path}")
    print(f"Egypt {y_year}: unemployment {y_total:.1f}% overall, {y_youth:.1f}% for youth")
    print(f"Egypt {y_year}: participation {y_male:.1f}% men vs {y_female:.1f}% women")
    print(f"Egypt GDP per capita: ${gdp_start:,.0f} in {gdp_start_year} -> ${gdp_now:,.0f} in {gdp_year}")
    print("charts:")
    for chart in charts:
        print(f"  {chart}")
    print(f"excel: {excel_path}")


if __name__ == "__main__":
    main()
