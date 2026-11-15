M4 competition data, hourly series (official copy: https://github.com/Mcompetitions/M4-methods), saved once on 15 November 2026.
- Hourly-train.csv, Hourly-test.csv: the 414 hourly series (training parts of 700 or 960 hours, 48 test hours).
- M4-info-hourly.csv: the hourly rows of Dataset/M4-info.csv (category, frequency 24, horizon 48).
- Hourly-official-benchmark-forecasts.csv: hourly rows of the official forecasts of Naive2, SES, Holt, Damped, Theta,
  ETS and ARIMA (folder "Point Forecasts", files submission-<method>.rar), first 48 columns.
- _cache/: forecasts recomputed by Quantlets/Ch_02/generate_all_charts.py (git-ignored).
