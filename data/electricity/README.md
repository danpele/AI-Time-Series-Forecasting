UCI ElectricityLoadDiagrams20112014 (Trindade 2015, UCI Machine Learning Repository, https://doi.org/10.24432/C58C86,
licence CC BY 4.0), read through Hugging Face (autogluon/chronos_datasets, configuration electricity_15min) and saved
once on 28 November 2026.
- uci_electricity_hourly_2014.csv.gz: the 370 customers (columns MT_001 ... MT_370), hourly mean load in kW (mean of
  the four 15-minute values of each hour), from 1 January 2014 00:00 to 7 September 2014 23:00 (6,000 hours): the
  training range (1 January to 31 August 2014) and the seven test days (1 to 7 September 2014) of the electricity
  experiment of Salinas, Flunkert, Gasthaus and Januschowski (2020). Hours before the first record of a customer are
  zero, as in the UCI file.
