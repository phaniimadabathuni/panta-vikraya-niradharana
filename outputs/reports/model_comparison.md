# Model comparison

## Horizon eligibility

| horizon_days | eligible | reason |
|---|---|---|
| 7 | True | evaluable |
| 15 | True | evaluable |
| 30 | False | not evaluable: 28-day windows leave 0 origin days (need 10) |
| 60 | False | not evaluable: 28-day windows leave 0 origin days (need 10) |

## Chronological splits

| horizon | train_rows | validation_rows | test_rows | train_target_end | validation_target_end | test_target_end |
|---|---|---|---|---|---|---|
| 7 | 2666 | 1415 | 771 | 2026-10-04 | 2026-11-01 | 2026-11-29 |
| 15 | 2109 | 832 | 473 | 2026-10-04 | 2026-11-01 | 2026-11-29 |

## Selection (made on validation only; test reported afterwards)

| horizon | selected_model | best_validation_model | validation_gain_vs_last_value_pct | test_MAE | test_MAE_last_value | test_MAPE_pct | nominal_interval_pct | test_interval_coverage_pct | test_share_price_unchanged_pct | non_overlapping_test_windows | test_window_days | passed_safety_check | reliability |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 7 | Last value | Last value | 0.0 | 42.5 | 42.5 | 1.63 | 80 | 83.1 | 75.0 | 4.0 | 28 | True | limited (test shorter than a year) |
| 15 | Last value | Last value | 0.0 | 70.01 | 70.01 | 2.67 | 80 | 81.6 | 64.3 | 1.9 | 28 | True | weak |

## All baselines and ML models, full panel

R2_level is inflated by price differences between series; R2_change measures skill at predicting movement. The seasonal-average baseline has n=0 when there is no prior year.

| model | n | MAE | RMSE | MAPE_pct | R2_level | R2_change | skill_vs_last_value_pct | horizon | split |
|---|---|---|---|---|---|---|---|---|---|
| Last value | 1415 | 36.966 | 139.441 | 1.216 | 0.875 | -0.024 | 0.0 | 7 | validation |
| Moving average (7 obs) | 1415 | 45.302 | 143.707 | 1.447 | 0.867 | -0.088 | -22.552 | 7 | validation |
| Seasonal average (prior years) | 0 |  |  |  |  |  |  | 7 | validation |
| Linear trend (28 days) | 1415 | 54.698 | 145.022 | 1.807 | 0.865 | -0.108 | -47.97 | 7 | validation |
| Linear regression | 1415 | 43.519 | 140.146 | 1.431 | 0.874 | -0.034 | -17.729 | 7 | validation |
| Random forest | 1415 | 46.658 | 139.042 | 1.555 | 0.876 | -0.018 | -26.219 | 7 | validation |
| Gradient boosting | 1415 | 40.879 | 133.314 | 1.339 | 0.886 | 0.064 | -10.587 | 7 | validation |
| XGBoost | 1415 | 43.51 | 133.46 | 1.446 | 0.886 | 0.062 | -17.703 | 7 | validation |
| Last value | 771 | 42.497 | 159.931 | 1.627 | 0.707 | -0.002 | 0.0 | 7 | test |
| Moving average (7 obs) | 771 | 51.024 | 163.071 | 1.905 | 0.696 | -0.042 | -20.066 | 7 | test |
| Seasonal average (prior years) | 0 |  |  |  |  |  |  | 7 | test |
| Linear trend (28 days) | 771 | 61.373 | 193.246 | 2.299 | 0.572 | -0.463 | -44.418 | 7 | test |
| Linear regression | 771 | 46.193 | 160.963 | 1.775 | 0.703 | -0.015 | -8.697 | 7 | test |
| Random forest | 771 | 53.96 | 165.06 | 2.043 | 0.688 | -0.067 | -26.975 | 7 | test |
| Gradient boosting | 771 | 48.164 | 162.164 | 1.832 | 0.699 | -0.03 | -13.336 | 7 | test |
| XGBoost | 771 | 55.808 | 166.774 | 2.113 | 0.682 | -0.09 | -31.323 | 7 | test |
| Last value | 832 | 63.4 | 201.006 | 1.954 | 0.776 | -0.068 | 0.0 | 15 | validation |
| Moving average (7 obs) | 832 | 69.229 | 197.067 | 2.135 | 0.785 | -0.026 | -9.195 | 15 | validation |
| Seasonal average (prior years) | 0 |  |  |  |  |  |  | 15 | validation |
| Linear trend (28 days) | 832 | 88.171 | 213.757 | 2.803 | 0.747 | -0.207 | -39.071 | 15 | validation |
| Linear regression | 832 | 69.823 | 202.488 | 2.163 | 0.773 | -0.083 | -10.131 | 15 | validation |
| Random forest | 832 | 78.871 | 202.589 | 2.527 | 0.772 | -0.085 | -24.402 | 15 | validation |
| Gradient boosting | 832 | 71.561 | 197.281 | 2.267 | 0.784 | -0.028 | -12.872 | 15 | validation |
| XGBoost | 832 | 80.536 | 203.866 | 2.563 | 0.77 | -0.098 | -27.029 | 15 | validation |
| Last value | 473 | 70.013 | 219.442 | 2.668 | 0.452 | -0.005 | 0.0 | 15 | test |
| Moving average (7 obs) | 473 | 69.204 | 194.957 | 2.641 | 0.568 | 0.207 | 1.155 | 15 | test |
| Seasonal average (prior years) | 0 |  |  |  |  |  |  | 15 | test |
| Linear trend (28 days) | 473 | 97.606 | 274.751 | 3.681 | 0.141 | -0.576 | -39.411 | 15 | test |
| Linear regression | 473 | 90.692 | 243.364 | 3.498 | 0.326 | -0.236 | -29.537 | 15 | test |
| Random forest | 473 | 85.059 | 218.227 | 3.257 | 0.458 | 0.006 | -21.491 | 15 | test |
| Gradient boosting | 473 | 76.752 | 214.22 | 2.926 | 0.478 | 0.042 | -9.626 | 15 | test |
| XGBoost | 473 | 89.845 | 211.994 | 3.399 | 0.489 | 0.062 | -28.327 | 15 | test |

## Statistical models: common subset of well-observed series (same rows for every model)

| model | n | MAE | RMSE | MAPE_pct | R2_level | R2_change | skill_vs_last_value_pct | horizon | split |
|---|---|---|---|---|---|---|---|---|---|
| Last value | 462 | 20.768 | 65.119 | 0.76 | 0.923 | -0.025 | 0.0 | 7 | validation |
| Moving average (7 obs) | 462 | 22.709 | 65.573 | 0.834 | 0.922 | -0.039 | -9.343 | 7 | validation |
| Seasonal average (prior years) | 0 |  |  |  |  |  |  | 7 | validation |
| Linear trend (28 days) | 462 | 32.159 | 80.662 | 1.174 | 0.881 | -0.572 | -54.846 | 7 | validation |
| Linear regression | 462 | 23.997 | 65.274 | 0.888 | 0.922 | -0.03 | -15.544 | 7 | validation |
| Random forest | 462 | 30.497 | 67.154 | 1.14 | 0.918 | -0.09 | -46.842 | 7 | validation |
| Gradient boosting | 462 | 23.327 | 62.787 | 0.864 | 0.928 | 0.047 | -12.322 | 7 | validation |
| XGBoost | 462 | 28.336 | 64.073 | 1.049 | 0.925 | 0.008 | -36.44 | 7 | validation |
| ARIMA(1,1,1) | 462 | 22.673 | 65.322 | 0.834 | 0.922 | -0.031 | -9.17 | 7 | validation |
| SARIMA(1,1,1)(1,0,0,7) | 462 | 22.622 | 63.286 | 0.844 | 0.927 | 0.032 | -8.926 | 7 | validation |
| Exponential smoothing (damped) | 462 | 26.698 | 67.629 | 0.992 | 0.917 | -0.105 | -28.551 | 7 | validation |
| Last value | 489 | 34.767 | 126.46 | 1.391 | 0.797 | -0.011 | 0.0 | 7 | test |
| Moving average (7 obs) | 489 | 40.844 | 127.53 | 1.622 | 0.794 | -0.028 | -17.48 | 7 | test |
| Seasonal average (prior years) | 0 |  |  |  |  |  |  | 7 | test |
| Linear trend (28 days) | 489 | 50.302 | 141.807 | 1.934 | 0.745 | -0.271 | -44.684 | 7 | test |
| Linear regression | 489 | 37.745 | 127.284 | 1.51 | 0.795 | -0.024 | -8.565 | 7 | test |
| Random forest | 489 | 46.763 | 132.035 | 1.83 | 0.779 | -0.102 | -34.504 | 7 | test |
| Gradient boosting | 489 | 39.165 | 123.335 | 1.562 | 0.807 | 0.039 | -12.65 | 7 | test |
| XGBoost | 489 | 47.319 | 133.023 | 1.878 | 0.776 | -0.118 | -36.103 | 7 | test |
| ARIMA(1,1,1) | 489 | 37.007 | 126.133 | 1.475 | 0.798 | -0.006 | -6.443 | 7 | test |
| SARIMA(1,1,1)(1,0,0,7) | 489 | 38.91 | 126.56 | 1.547 | 0.797 | -0.012 | -11.917 | 7 | test |
| Exponential smoothing (damped) | 489 | 40.269 | 130.055 | 1.607 | 0.786 | -0.069 | -15.826 | 7 | test |
| Last value | 293 | 35.352 | 100.586 | 1.248 | 0.848 | -0.073 | 0.0 | 15 | validation |
| Moving average (7 obs) | 293 | 37.478 | 98.164 | 1.339 | 0.856 | -0.022 | -6.015 | 15 | validation |
| Seasonal average (prior years) | 0 |  |  |  |  |  |  | 15 | validation |
| Linear trend (28 days) | 293 | 59.841 | 137.048 | 2.138 | 0.719 | -0.992 | -69.274 | 15 | validation |
| Linear regression | 293 | 40.994 | 102.381 | 1.466 | 0.843 | -0.111 | -15.96 | 15 | validation |
| Random forest | 293 | 58.232 | 111.994 | 2.12 | 0.812 | -0.33 | -64.723 | 15 | validation |
| Gradient boosting | 293 | 46.896 | 101.831 | 1.698 | 0.845 | -0.1 | -32.655 | 15 | validation |
| XGBoost | 293 | 60.738 | 126.523 | 2.19 | 0.76 | -0.697 | -71.811 | 15 | validation |
| ARIMA(1,1,1) | 293 | 38.595 | 100.448 | 1.393 | 0.849 | -0.07 | -9.174 | 15 | validation |
| SARIMA(1,1,1)(1,0,0,7) | 293 | 40.185 | 100.325 | 1.457 | 0.849 | -0.067 | -13.672 | 15 | validation |
| Exponential smoothing (damped) | 293 | 45.842 | 106.585 | 1.643 | 0.83 | -0.205 | -29.675 | 15 | validation |
| Last value | 295 | 57.525 | 158.872 | 2.318 | 0.659 | -0.02 | 0.0 | 15 | test |
| Moving average (7 obs) | 295 | 58.885 | 154.777 | 2.371 | 0.676 | 0.032 | -2.364 | 15 | test |
| Seasonal average (prior years) | 0 |  |  |  |  |  |  | 15 | test |
| Linear trend (28 days) | 295 | 81.872 | 184.694 | 3.107 | 0.539 | -0.379 | -42.324 | 15 | test |
| Linear regression | 295 | 75.938 | 173.093 | 3.042 | 0.595 | -0.211 | -32.008 | 15 | test |
| Random forest | 295 | 73.348 | 178.053 | 2.916 | 0.571 | -0.281 | -27.505 | 15 | test |
| Gradient boosting | 295 | 66.316 | 163.506 | 2.656 | 0.639 | -0.081 | -15.282 | 15 | test |
| XGBoost | 295 | 84.203 | 181.691 | 3.288 | 0.554 | -0.334 | -46.375 | 15 | test |
| ARIMA(1,1,1) | 295 | 57.564 | 156.86 | 2.317 | 0.667 | 0.005 | -0.068 | 15 | test |
| SARIMA(1,1,1)(1,0,0,7) | 295 | 63.307 | 160.287 | 2.529 | 0.653 | -0.038 | -10.05 | 15 | test |
| Exponential smoothing (damped) | 295 | 69.348 | 171.029 | 2.786 | 0.605 | -0.182 | -20.552 | 15 | test |

## Test error by variety and market (groups with >= 20 test rows)

| horizon | group_type | group | n | model | MAE | MAPE_pct | MAE_last_value |
|---|---|---|---|---|---|---|---|
| 7 | Market | Gudur APMC | 21 | Last value | 3.57 | 0.14 | 3.57 |
| 7 | Market | Sampara (Kakinada Rural) APMC | 21 | Last value | 11.43 | 0.48 | 11.43 |
| 7 | Market | Kothabommali APMC | 20 | Last value | 320.0 | 13.05 | 320.0 |
| 7 | Market | Kovur APMC | 20 | Last value | 23.15 | 0.94 | 23.15 |
| 7 | Market | Narasannapet APMC | 20 | Last value | 23.65 | 0.98 | 23.65 |
| 7 | Market | Rajahmundry APMC | 20 | Last value | 0.0 | 0.0 | 0.0 |
| 7 | Market | Samalkot APMC | 20 | Last value | 35.0 | 1.43 | 35.0 |
| 7 | Variety | Paddy | 507 | Last value | 55.2 | 2.14 | 55.2 |
| 7 | Variety | MTU-1001 | 82 | Last value | 2.96 | 0.13 | 2.96 |
| 7 | Variety | Other | 57 | Last value | 6.58 | 0.27 | 6.58 |
| 7 | Variety | BPT | 30 | Last value | 45.03 | 1.26 | 45.03 |
| 15 | Variety | Paddy | 307 | Last value | 79.76 | 3.08 | 79.76 |
| 15 | Variety | MTU-1001 | 44 | Last value | 5.52 | 0.24 | 5.52 |
| 15 | Variety | Other | 36 | Last value | 15.03 | 0.61 | 15.03 |
| 15 | Variety | BPT | 21 | Last value | 100.05 | 2.72 | 100.05 |

## LSTM

Not run. About four months of irregular series is too little to train or fairly evaluate a recurrent network.
