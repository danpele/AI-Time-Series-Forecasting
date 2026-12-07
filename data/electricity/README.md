UCI ElectricityLoadDiagrams20112014 (Trindade 2015, UCI Machine Learning Repository, https://doi.org/10.24432/C58C86,
licence CC BY 4.0), read through Hugging Face (autogluon/chronos_datasets, configuration electricity_15min) and saved
once on 28 November 2026.
- uci_electricity_hourly_2014.csv.gz: the 370 customers (columns MT_001 ... MT_370), hourly mean load in kW (mean of
  the four 15-minute values of each hour), from 1 January 2014 00:00 to 7 September 2014 23:00 (6,000 hours): the
  training range (1 January to 31 August 2014) and the seven test days (1 to 7 September 2014) of the electricity
  experiment of Salinas, Flunkert, Gasthaus and Januschowski (2020). Hours before the first record of a customer are
  zero, as in the UCI file.

epf_lago/: open-access benchmark of day-ahead electricity prices (Lago, Marcjasz, De Schutter and Weron 2021,
Applied Energy 293, 116983, https://doi.org/10.1016/j.apenergy.2021.116983; data on Zenodo, record 4624805, open licence),
saved once in December 2026.
- FR.csv, BE.csv: hourly day-ahead price (EUR/MWh) of France and Belgium, with the French generation forecast and the French
  system load forecast (the Belgian file repeats the French forecasts), 9 January 2011 to 31 December 2016.
- forecasts/ch1_crosslearning.npz: median Chronos-2 forecasts of every day of 2016 for the three cross-learning designs of
  Chapter 1 (off, 8 consecutive days per call, 8 days 46 days apart), with the realised prices.
