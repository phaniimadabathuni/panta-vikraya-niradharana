# Seasonal analysis

**INSUFFICIENT DATA: every calendar month needs at least 5 years of observations. No recurring seasonal pattern can be claimed from the loaded data.**

STL decomposition available: False (needs 36 months). Rows deflated to real prices: 0 (CPI file ends 2025). Rows with arrivals: 0, so arrival effects cannot be examined.

## Monthly values observed (descriptive only)

| Variety | Year | Month | mean | median | std | records |
|---|---|---|---|---|---|---|
| 1001 | 2026 | 7 | 2378.65 | 2369.5 | 73.42 | 130 |
| 1001 | 2026 | 8 | 2392.09 | 2379.0 | 167.2 | 261 |
| 1001 | 2026 | 9 | 2382.4 | 2379.0 | 53.17 | 460 |
| 1001 | 2026 | 10 | 2405.24 | 2400.0 | 58.34 | 473 |
| 1001 | 2026 | 11 | 2433.06 | 2446.0 | 50.2 | 32 |
| BPT | 2026 | 7 | 2569.12 | 2450.0 | 358.35 | 122 |
| BPT | 2026 | 8 | 2580.77 | 2471.0 | 327.54 | 227 |
| BPT | 2026 | 9 | 2659.2 | 2500.0 | 395.26 | 425 |
| BPT | 2026 | 10 | 2793.03 | 2600.0 | 554.48 | 459 |
| BPT | 2026 | 11 | 2744.68 | 2700.0 | 447.89 | 72 |
| Common | 2026 | 7 | 2288.98 | 2369.0 | 180.29 | 25 |
| Common | 2026 | 8 | 2333.91 | 2369.0 | 133.77 | 66 |
| Common | 2026 | 9 | 2355.29 | 2369.0 | 117.08 | 117 |
| Common | 2026 | 10 | 2368.47 | 2369.0 | 139.49 | 115 |
| Common | 2026 | 11 | 2381.56 | 2369.0 | 69.49 | 16 |
| MTU-1001 | 2026 | 7 | 2413.52 | 2440.0 | 36.63 | 31 |
| MTU-1001 | 2026 | 8 | 2430.05 | 2440.0 | 26.43 | 39 |
| MTU-1001 | 2026 | 9 | 2429.79 | 2440.0 | 27.05 | 92 |
| MTU-1001 | 2026 | 10 | 2432.25 | 2440.0 | 34.83 | 140 |
| MTU-1001 | 2026 | 11 | 2428.37 | 2440.0 | 134.92 | 345 |
| MTU-1010 | 2026 | 7 | 2415.04 | 2415.0 | 40.93 | 26 |
| MTU-1010 | 2026 | 8 | 2415.75 | 2430.0 | 34.98 | 56 |
| MTU-1010 | 2026 | 9 | 2410.6 | 2440.0 | 60.22 | 107 |
| MTU-1010 | 2026 | 10 | 2411.14 | 2420.0 | 98.61 | 127 |
| MTU-1010 | 2026 | 11 | 2443.75 | 2440.0 | 5.18 | 8 |
| Paddy | 2026 | 7 | 2393.44 | 2369.0 | 197.69 | 162 |
| Paddy | 2026 | 8 | 2406.44 | 2369.0 | 199.64 | 271 |
| Paddy | 2026 | 9 | 2421.05 | 2369.0 | 282.01 | 499 |
| Paddy | 2026 | 10 | 2466.83 | 2441.0 | 302.33 | 676 |
| Paddy | 2026 | 11 | 2531.26 | 2441.0 | 384.56 | 1058 |

## Matched-series month-on-month change
Only series seen in both months. Compare with the simple averages above: differences there can come from a change in which markets reported.

| variety | from | to | matched_series | median_change_pct |
|---|---|---|---|---|
| Paddy | 2026-07 | 2026-08 | 32 | 0.0 |
| Paddy | 2026-08 | 2026-09 | 31 | 0.0 |
| Paddy | 2026-09 | 2026-10 | 33 | 0.0 |
| Paddy | 2026-10 | 2026-11 | 51 | 0.0 |
| 1001 | 2026-07 | 2026-08 | 26 | 0.0 |
| 1001 | 2026-08 | 2026-09 | 28 | 0.0 |
| 1001 | 2026-09 | 2026-10 | 27 | 0.0 |
| 1001 | 2026-10 | 2026-11 | 7 | 0.82 |
| BPT | 2026-07 | 2026-08 | 24 | 0.0 |
| BPT | 2026-08 | 2026-09 | 23 | 0.0 |
| BPT | 2026-09 | 2026-10 | 23 | 1.47 |
| BPT | 2026-10 | 2026-11 | 12 | 0.0 |
| MTU-1001 | 2026-07 | 2026-08 | 5 | 0.0 |
| MTU-1001 | 2026-08 | 2026-09 | 5 | 0.0 |
| MTU-1001 | 2026-09 | 2026-10 | 6 | 0.0 |
| MTU-1001 | 2026-10 | 2026-11 | 16 | 0.0 |
| Common | 2026-07 | 2026-08 | 5 | 0.0 |
| Common | 2026-08 | 2026-09 | 6 | 0.0 |
| Common | 2026-09 | 2026-10 | 6 | 0.0 |
| Common | 2026-10 | 2026-11 | 3 | 0.0 |
| MTU-1010 | 2026-07 | 2026-08 | 5 | 0.0 |
| MTU-1010 | 2026-08 | 2026-09 | 5 | 0.72 |
| MTU-1010 | 2026-09 | 2026-10 | 7 | 0.0 |
| MTU-1010 | 2026-10 | 2026-11 | 2 | 1.47 |

## Position relative to MSP (% of records)
This is descriptive. A price below MSP may reflect quality or moisture; the data cannot say why.

| variety_label | records | more_than_2pct_below_msp | within_2pct | more_than_2pct_above |
|---|---|---|---|---|
| ALL | 8192 | 18.0 | 49.6 | 32.4 |
| Paddy | 2666 | 23.9 | 51.4 | 24.8 |
| 1001 | 1356 | 18.7 | 67.8 | 13.4 |
| BPT | 1305 | 10.3 | 24.9 | 64.8 |
| MTU-1001 | 647 | 16.5 | 61.7 | 21.8 |
| Common | 339 | 30.4 | 46.9 | 22.7 |
| MTU-1010 | 324 | 13.3 | 50.6 | 36.1 |
