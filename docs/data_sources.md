# Data sources: what was tried, what worked (checked 30 November 2026)

## Price data
| Source | Result in the build environment | Used |
|---|---|---|
| [AGMARKNET](https://agmarknet.gov.in/) | Shell blocked; web reader failed at the site | No (not verified directly) |
| [data.gov.in catalog](https://data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi) | Page readable; listed no downloads. Shell could not reach api.data.gov.in. Per the vivekg7/mandi and herrrickshaw READMEs, the API serves a current-day feed and uses a key | No (directly) |
| [Hugging Face long-history set](https://huggingface.co/datasets/DHIVAKARNAIDUSUNKARI/mandi-india-daily-prices-2001-2026) | Card readable: 11 columns (State, District, Market, Commodity, Variety, Grade, Arrival_Date, Min/Max/Modal_Price, Commodity_Code), about 76M rows, 26 yearly Parquet files (853 MB), 2001-2026, licence "other" citing GODL-India, compiled from a Kaggle set, **no arrivals**. File download blocked. AP coverage and completeness NOT verified | Import script only |
| [Kaggle original](https://www.kaggle.com/datasets/khandelwalmanas/daily-commodity-prices-india) | Seen in search results; not accessed | No |
| [IEEE DataPort, three AP markets](https://ieee-dataport.org/documents/deterministic-record-linkage-archived-paddy-prices-three-andhra-pradesh-markets-2025-2026) | Subscription required | No |
| [herrrickshaw/agri-commodity-tracker](https://github.com/herrrickshaw/agri-commodity-tracker) | Cloned. Pulls of data.gov.in resource 9ef84268; Jul-Sep 2026. Repository Apache-2.0; data GODL-India | **Yes (mirror A)** |
| [yadulsthiray99/aajkamandi](https://github.com/yadulsthiray99/aajkamandi) | Cloned. Daily files Sep-Nov 2026; date comes from file name, consistent with mirror A on all shared keys. No repository licence seen: confirm before redistributing | **Yes (mirror B)** |
| [vivekg7/mandi](https://github.com/vivekg7/mandi), `data` branch | Cloned. Rolling history, modal only. MIT | **Yes (mirror C)** |
| Other GitHub projects screened | Contained rows labelled "sample", other states, no AP paddy, or only current snapshots | No |
| eNAM, CFPP, RBI, AP Marketing Department | Not retrieved; nothing from them is used | No |

Exact commits, row counts and SHA-256 checksums: `data/raw/manifest.json`.
Raw extracts are the Andhra Pradesh rows containing paddy or rice, values unchanged. Mirror B gained a `file_date` column; mirror C was reshaped from JSON to one row per price.

**Attribution:** Price data originates from AGMARKNET, Directorate of Marketing & Inspection, Government of India, via data.gov.in, under the Government Open Data License - India. No government endorsement is implied.

## Units
The mirror documentation states Rs per quintal. Observed paddy modal prices are consistent with that unit (see the plausibility flags).

## MSP (`data/external/msp_paddy.csv`)
Only values seen on retrieved pages: 2013-14, 2020-21, 2024-25 and 2025-26 from PIB; 2026-27 from a news report (Daily Pioneer; AIR News separately reported the Grade A figure). Other years are intentionally absent. Add them from official releases before using long-history MSP comparisons.

## Inflation (`data/external/cpi_inflation_india.csv`)
[FRED FPCPITOTLZGIND](https://fred.stlouisfed.org/data/FPCPITOTLZGIND.txt) (World Bank, India consumer price inflation, annual %), 2001-2025, transcribed through a web reader. The index is chained from these rates. It is annual and national.

## Procurement context
[Deccan Chronicle, 26 Sep 2026](https://www.deccanchronicle.com/southern-states/andhra-pradesh/ap-targets-37-lakh-tonnes-of-paddy-procurement-in-kharif-1990648): 37 lakh tonne target for Kharif 2026-27, starting 1 November. This is a news report of an announcement and says nothing about any particular centre.

## Not available
Market arrivals, rainfall, moisture and quality measurements, storage tariffs, freight rates.
