# Egypt labour market analysis

A short analysis of Egypt's labour market against five MENA peers, built from
World Bank open data with Python, pandas and matplotlib. The script downloads
the indicators itself, cleans them into one CSV, prints the headline numbers,
saves three charts and writes an Excel summary.

![Egypt unemployment](egypt_unemployment.png)

## What the data says

All figures are the latest World Bank year, 2024, computed by `analysis.py`.

- **Youth unemployment is 17.3%, against 6.8% for the whole labour force.** It is
  about two and a half times the headline rate. It peaked at 34.4% in 2012 and
  has roughly halved since.
- **Women's labour force participation is 18.5%, against 70.6% for men.** It fell
  from about 23% in 2007 to 14.6% in 2020 and has only partly recovered.
- **Against peers, Egypt's youth unemployment is mid-table.** Jordan (39.0%) and
  Tunisia (38.9%) are far higher, Morocco (22.4%) is higher, and Saudi Arabia
  (11.5%) and the UAE (6.4%) are lower.
- **GDP per capita went from $1,106 in 2005 to $3,338 in 2024**, after peaking at
  $4,233 in 2022. That fall is in current US dollars, so part of it is the 2023-24
  Egyptian pound devaluation rather than a fall in real output.

![Egypt participation by sex](egypt_participation.png)

![Youth unemployment against peers](youth_unemployment_peers.png)

## Data

World Bank Open Data, indicator API, series 2005-2024 for Egypt, Morocco, Jordan,
Tunisia, Saudi Arabia and the UAE. Licence CC BY 4.0.

| Indicator | World Bank code |
| --- | --- |
| Unemployment, total (% of labour force) | `SL.UEM.TOTL.ZS` |
| Unemployment, youth 15-24 (% of labour force ages 15-24) | `SL.UEM.1524.ZS` |
| Labour force participation, total | `SL.TLF.CACT.ZS` |
| Labour force participation, female | `SL.TLF.CACT.FE.ZS` |
| Labour force participation, male | `SL.TLF.CACT.MA.ZS` |
| GDP per capita, current US$ | `NY.GDP.PCAP.CD` |
| Population, total | `SP.POP.TOTL` |

Two things to keep in mind when reading it. The unemployment and participation
series are modelled ILO estimates, not national survey counts, so small
year-to-year moves mean little. GDP per capita is in current US dollars, which
mixes real growth with exchange-rate movement.

## Run it

```bash
pip install -r requirements.txt
python analysis.py
```

The script needs an internet connection for the World Bank API. It writes:

- `mena_labour_indicators.csv` - 120 rows, one per country and year
- `egypt_unemployment.png`, `egypt_participation.png`, `youth_unemployment_peers.png` - the three charts above
- `egypt_labour_summary.xlsx` - Egypt's indicators by year, one sheet

## Files

| File | What it does |
| --- | --- |
| `analysis.py` | downloads the indicators, builds the dataset, charts it, writes the Excel summary |
| `requirements.txt` | pandas, matplotlib, openpyxl |
| `mena_labour_indicators.csv` | the cleaned dataset the charts are built from |
| `egypt_labour_summary.xlsx` | Egypt only, by year |
