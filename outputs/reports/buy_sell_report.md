# Historical buy/sell analysis (HINDSIGHT ORACLE)

> These trades assume the future was known. They are an upper benchmark on past spreads, **not** a strategy and not achievable income. Modal prices are not guaranteed quotes.

Window: 2026-07-23 to 2026-11-29 (partial year). Illustrative cost assumptions, not measured: `Costs(storage_per_qtl_month=15, transport_per_qtl=40, handling_per_qtl=20, weight_loss_pct_month=0.5, interest_pct_year=12)`.

Medians below cover only series where a positive trade existed.

## Summary

| holding | policy | series | series_with_positive_trade | median_net_per_qtl | median_holding_days | pct_using_flagged_price |
|---|---|---|---|---|---|---|
| no holding limit | gross | 111 | 99 | 137.5 | 65.0 | 28.3 |
| no holding limit | net_of_costs | 111 | 76 | 145.6 | 8.0 | 35.5 |
| hold <= 30 days | gross | 111 | 98 | 139.2 | 27.0 | 25.5 |
| hold <= 30 days | net_of_costs | 111 | 76 | 138.4 | 5.0 | 31.6 |

## Largest per variety label

| District | Market | Variety | Grade | Period | Policy | buy_date | buy_price | sell_date | sell_price | gross_spread | net_profit | return_pct | holding_days | Uses_Flagged_Price |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Chittor | Rompicherla APMC | BPT | Local | 2026 | gross | 2026-07-25 | 1950.0 | 2026-07-27 | 4400.0 | 2450.0 | 2450.0 | 125.64 | 2.0 | True |
| Chittor | Rompicherla APMC | BPT | Local | 2026 | net_of_costs | 2026-07-25 | 1950.0 | 2026-07-27 | 4400.0 | 2450.0 | 2386.25 | 122.37 | 2.0 | True |
| NTR | Tiruvuru APMC | Sona | Local | 2026 | gross | 2026-07-24 | 2450.0 | 2026-11-13 | 4700.0 | 2250.0 | 2250.0 | 91.84 | 112.0 | False |
| NTR | Tiruvuru APMC | Sona | Local | 2026 | net_of_costs | 2026-07-24 | 2450.0 | 2026-11-13 | 4700.0 | 2250.0 | 1956.65 | 79.86 | 112.0 | False |
| Anakapally | Yellamanchili APMC | 1001 | Local | 2026 | gross | 2026-07-23 | 2400.0 | 2026-08-05 | 4000.0 | 1600.0 | 1600.0 | 66.67 | 13.0 | True |
| Anakapally | Yellamanchili APMC | 1001 | Local | 2026 | net_of_costs | 2026-08-04 | 2400.0 | 2026-08-05 | 4000.0 | 1600.0 | 1538.04 | 64.09 | 1.0 | True |
| YSR Kadapa | Mydukur APMC | Masuri | Local | 2026 | gross | 2026-07-23 | 2300.0 | 2026-09-24 | 3800.0 | 1500.0 | 1500.0 | 65.22 | 63.0 | True |
| Palnadu | Vinukonda APMC | Paddy | FAQ | 2026 | gross | 2026-08-01 | 2300.0 | 2026-11-06 | 3800.0 | 1500.0 | 1500.0 | 65.22 | 97.0 | True |
| YSR Kadapa | Mydukur APMC | Masuri | Local | 2026 | net_of_costs | 2026-07-30 | 2300.0 | 2026-09-24 | 3800.0 | 1500.0 | 1334.26 | 58.01 | 56.0 | True |
| Palnadu | Vinukonda APMC | Paddy | FAQ | 2026 | net_of_costs | 2026-10-29 | 2400.0 | 2026-11-06 | 3800.0 | 1400.0 | 1324.61 | 55.19 | 8.0 | True |
| Tirupathi | Naidupet APMC | MTU-1010 | Local | 2026 | gross | 2026-09-29 | 2050.0 | 2026-10-29 | 3240.0 | 1190.0 | 1190.0 | 58.05 | 30.0 | True |
| Tirupathi | Naidupet APMC | MTU-1010 | Local | 2026 | net_of_costs | 2026-09-29 | 2050.0 | 2026-10-29 | 3240.0 | 1190.0 | 1078.58 | 52.61 | 30.0 | True |
| Tirupathi | Srikalahasti APMC | Paddy Medium | Local | 2026 | gross | 2026-07-24 | 2500.0 | 2026-07-25 | 3333.33 | 833.33 | 833.33 | 33.33 | 1.0 | True |
| Tirupathi | Srikalahasti APMC | Paddy Medium | Local | 2026 | net_of_costs | 2026-07-24 | 2500.0 | 2026-07-25 | 3333.33 | 833.33 | 771.45 | 30.86 | 1.0 | True |
| Krishna | Pedana APMC | NO. 2716 | Local | 2026 | gross | 2026-07-25 | 2380.0 | 2026-11-12 | 2900.0 | 520.0 | 520.0 | 21.85 | 110.0 | False |
| Krishna | Pedana APMC | NO. 2716 | Local | 2026 | net_of_costs | 2026-10-12 | 2450.0 | 2026-11-12 | 2900.0 | 450.0 | 334.55 | 13.66 | 31.0 | False |

## Largest per variety label, excluding trades that touch a flagged price
Many of the largest spreads above depend on outlier or conflicting records. This table is the more cautious view (unflagged does not mean verified).

| District | Market | Variety | Grade | Period | Policy | buy_date | buy_price | sell_date | sell_price | gross_spread | net_profit | return_pct | holding_days | Uses_Flagged_Price |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NTR | Tiruvuru APMC | Sona | Local | 2026 | gross | 2026-07-24 | 2450.0 | 2026-11-13 | 4700.0 | 2250.0 | 2250.0 | 91.84 | 112.0 | False |
| NTR | Tiruvuru APMC | Sona | Local | 2026 | net_of_costs | 2026-07-24 | 2450.0 | 2026-11-13 | 4700.0 | 2250.0 | 1956.65 | 79.86 | 112.0 | False |
| Palnadu | Macharla APMC | BPT | Grade Range-1 | 2026 | gross | 2026-07-29 | 2350.0 | 2026-09-01 | 3500.0 | 1150.0 | 1150.0 | 48.94 | 34.0 | False |
| Palnadu | Macharla APMC | BPT | Grade Range-1 | 2026 | net_of_costs | 2026-07-29 | 2350.0 | 2026-09-01 | 3500.0 | 1150.0 | 1026.9 | 43.7 | 34.0 | False |
| Krishna | Pedana APMC | NO. 2716 | Local | 2026 | gross | 2026-07-25 | 2380.0 | 2026-11-12 | 2900.0 | 520.0 | 520.0 | 21.85 | 110.0 | False |
| Krishna | Pedana APMC | NO. 2716 | Local | 2026 | net_of_costs | 2026-10-12 | 2450.0 | 2026-11-12 | 2900.0 | 450.0 | 334.55 | 13.66 | 31.0 | False |
| Palnadu | Rajupalem APMC | Common | Non-FAQ | 2026 | gross | 2026-07-25 | 1980.0 | 2026-11-25 | 2300.0 | 320.0 | 320.0 | 16.16 | 123.0 | False |
| Nandyal | Banaganapalli APMC | Sona Mahsuri | FAQ | 2026 | gross | 2026-07-23 | 2200.0 | 2026-10-18 | 2500.0 | 300.0 | 300.0 | 13.64 | 87.0 | False |
| Prakasam | Addanki APMC | Paddy | FAQ | 2026 | gross | 2026-08-01 | 2390.0 | 2026-10-19 | 2600.0 | 210.0 | 210.0 | 8.79 | 79.0 | False |
| Nandyal | Banaganapalli APMC | Sona Mahsuri | FAQ | 2026 | net_of_costs | 2026-08-08 | 2200.0 | 2026-10-18 | 2500.0 | 300.0 | 123.66 | 5.62 | 71.0 | False |
| Eluru | Bhimadole APMC | 1001 | FAQ | 2026 | gross | 2026-07-29 | 2370.0 | 2026-10-01 | 2490.0 | 120.0 | 120.0 | 5.06 | 64.0 | False |
| Palnadu | Rajupalem APMC | Common | Non-FAQ | 2026 | net_of_costs | 2026-09-07 | 2000.0 | 2026-11-25 | 2300.0 | 300.0 | 118.39 | 5.92 | 79.0 | False |
| Prakasam | Addanki APMC | Paddy | FAQ | 2026 | net_of_costs | 2026-10-01 | 2400.0 | 2026-10-19 | 2600.0 | 200.0 | 108.99 | 4.54 | 18.0 | False |
| Prakasam | Kandukur APMC | Other | Local | 2026 | gross | 2026-07-23 | 2400.0 | 2026-09-12 | 2500.0 | 100.0 | 100.0 | 4.17 | 51.0 | False |
| Srikakulam | Etcherla APMC | 1121 | FAQ | 2026 | gross | 2026-07-27 | 2369.0 | 2026-11-12 | 2461.0 | 92.0 | 92.0 | 3.88 | 108.0 | False |
| YSR Kadapa | Badvel APMC | Masuri | Local | 2026 | gross | 2026-07-29 | 2350.0 | 2026-10-01 | 2440.0 | 90.0 | 90.0 | 3.83 | 64.0 | False |

## Largest per market (top 10)

| District | Market | Variety | Grade | Period | Policy | buy_date | buy_price | sell_date | sell_price | gross_spread | net_profit | return_pct | holding_days | Uses_Flagged_Price |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Chittor | Rompicherla APMC | BPT | Local | 2026 | gross | 2026-07-25 | 1950.0 | 2026-07-27 | 4400.0 | 2450.0 | 2450.0 | 125.64 | 2.0 | True |
| Chittor | Rompicherla APMC | BPT | Local | 2026 | net_of_costs | 2026-07-25 | 1950.0 | 2026-07-27 | 4400.0 | 2450.0 | 2386.25 | 122.37 | 2.0 | True |
| Krishna | Divi (HQ-Avanigadda) APMC | BPT | FAQ | 2026 | gross | 2026-07-24 | 2500.0 | 2026-11-25 | 4800.0 | 2300.0 | 2300.0 | 92.0 | 124.0 | True |
| Sri Sathya Sai | Dharmavaram APMC | BPT | FAQ | 2026 | gross | 2026-07-23 | 2100.0 | 2026-10-13 | 4400.0 | 2300.0 | 2300.0 | 109.52 | 82.0 | True |
| Bapatla | Bapatla APMC | BPT | Local | 2026 | gross | 2026-07-24 | 2450.0 | 2026-10-15 | 4700.0 | 2250.0 | 2250.0 | 91.84 | 83.0 | True |
| NTR | Tiruvuru APMC | Sona | Local | 2026 | gross | 2026-07-24 | 2450.0 | 2026-11-13 | 4700.0 | 2250.0 | 2250.0 | 91.84 | 112.0 | False |
| Sri Sathya Sai | Dharmavaram APMC | BPT | FAQ | 2026 | net_of_costs | 2026-09-11 | 2100.0 | 2026-10-13 | 4400.0 | 2300.0 | 2178.44 | 103.74 | 32.0 | True |
| Bapatla | Bapatla APMC | BPT | Local | 2026 | net_of_costs | 2026-08-05 | 2450.0 | 2026-10-15 | 4700.0 | 2250.0 | 2041.88 | 83.34 | 71.0 | True |
| Krishna | Divi (HQ-Avanigadda) APMC | BPT | FAQ | 2026 | net_of_costs | 2026-08-01 | 2500.0 | 2026-11-25 | 4800.0 | 2300.0 | 1994.52 | 79.78 | 116.0 | True |
| NTR | Tiruvuru APMC | Sona | Local | 2026 | net_of_costs | 2026-07-24 | 2450.0 | 2026-11-13 | 4700.0 | 2250.0 | 1956.65 | 79.86 | 112.0 | False |

## Largest per season window

| District | Market | Variety | Grade | Period | Policy | buy_date | buy_price | sell_date | sell_price | gross_spread | net_profit | return_pct | holding_days | Uses_Flagged_Price |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Anakapally | Yellamanchili APMC | 1001 | Local | Rabi window 2026 | gross | 2026-07-23 | 2400.0 | 2026-08-05 | 4000.0 | 1600.0 | 1600.0 | 66.67 | 13.0 | True |
| Anakapally | Yellamanchili APMC | 1001 | Local | Rabi window 2026 | net_of_costs | 2026-08-04 | 2400.0 | 2026-08-05 | 4000.0 | 1600.0 | 1538.04 | 64.09 | 1.0 | True |
| Palnadu | Vinukonda APMC | Paddy | FAQ | Kharif window 2026-27 | gross | 2026-10-01 | 2400.0 | 2026-11-06 | 3800.0 | 1400.0 | 1400.0 | 58.33 | 36.0 | True |
| Palnadu | Vinukonda APMC | Paddy | FAQ | Kharif window 2026-27 | net_of_costs | 2026-10-29 | 2400.0 | 2026-11-06 | 3800.0 | 1400.0 | 1324.61 | 55.19 | 8.0 | True |

## Largest with a 30-day holding limit

| District | Market | Variety | Grade | Period | Policy | buy_date | buy_price | sell_date | sell_price | gross_spread | net_profit | return_pct | holding_days | Uses_Flagged_Price |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Chittor | Rompicherla APMC | BPT | Local | 2026 | gross | 2026-07-25 | 1950.0 | 2026-07-27 | 4400.0 | 2450.0 | 2450.0 | 125.64 | 2.0 | True |
| Chittor | Rompicherla APMC | BPT | Local | 2026 | net_of_costs | 2026-07-25 | 1950.0 | 2026-07-27 | 4400.0 | 2450.0 | 2386.25 | 122.37 | 2.0 | True |
| NTR | Tiruvuru APMC | Sona | Local | 2026 | gross | 2026-10-14 | 3000.0 | 2026-11-13 | 4700.0 | 1700.0 | 1700.0 | 56.67 | 30.0 | False |
| Anakapally | Yellamanchili APMC | 1001 | Local | 2026 | gross | 2026-07-23 | 2400.0 | 2026-08-05 | 4000.0 | 1600.0 | 1600.0 | 66.67 | 13.0 | True |
| NTR | Tiruvuru APMC | Sona | Local | 2026 | net_of_costs | 2026-10-22 | 3000.0 | 2026-11-13 | 4700.0 | 1700.0 | 1590.06 | 53.0 | 22.0 | False |
| Anakapally | Yellamanchili APMC | 1001 | Local | 2026 | net_of_costs | 2026-08-04 | 2400.0 | 2026-08-05 | 4000.0 | 1600.0 | 1538.04 | 64.09 | 1.0 | True |
| Palnadu | Vinukonda APMC | Paddy | FAQ | 2026 | gross | 2026-10-16 | 2400.0 | 2026-11-06 | 3800.0 | 1400.0 | 1400.0 | 58.33 | 21.0 | True |
| Palnadu | Vinukonda APMC | Paddy | FAQ | 2026 | net_of_costs | 2026-10-29 | 2400.0 | 2026-11-06 | 3800.0 | 1400.0 | 1324.61 | 55.19 | 8.0 | True |

## Recurring buy/sell months

Not reported: needs complete series-years from at least 5 different years.

All per-series results: `outputs/predictions/buy_sell_all.csv`.
