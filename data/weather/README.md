Weather station Beutenberg (roof of the Max Planck Institute for Biogeochemistry, Jena), 10-minute records of 2020:
the original source of the "Weather" long-horizon benchmark (21 variables, 52,696 time steps; Wu, Xu, Wang and Long
2021; Zeng, Chen, Zhang and Xu 2023, Table 1). Data of the Max Planck Institute for Biogeochemistry,
https://www.bgc-jena.mpg.de/wetter/ (terms of use: Creative Commons CC BY 4.0), downloaded once on 12 December 2026
from https://www.bgc-jena.mpg.de/wetter/data/mpi_roof_2020a.zip and mpi_roof_2020b.zip.
- mpi_roof_2020.csv.gz: the two half-year files joined without any change (52,696 rows, from 1 January 2020 00:10 to
  1 January 2021 00:00, column "Date Time" in DD.MM.YYYY hh:mm:ss, then the 21 variables with their units as in the
  original header). Missing records are coded -9999 in the original files and are kept: 1 value of wv (m/s),
  30 values of max. PAR and 50 values of CO2 (ppm), all in the first 70% of the rows.

Hourly 2-metre temperature in Romania (ERA5 reanalysis, Hersbach et al. 2020, through the Open-Meteo historical
weather API, https://open-meteo.com/en/docs/historical-weather-api, models=era5, timezone Europe/Bucharest; data
licence CC BY 4.0), downloaded on 12 December 2026 for Chapter 11.
- ro_temperature_hourly.csv.gz: 33,888 hourly rows from 1 January 2023 00:00 to 12 November 2026 23:00 (local time),
  column "time" and one column per city in degrees Celsius: Bucharest, Cluj-Napoca, Iasi, Timisoara, Constanta,
  Craiova, Brasov (grid points at the city coordinates). Chapter 11 uses the mean of the seven columns as the
  temperature covariate of the Romanian load. ERA5 is a reanalysis: the values are observed-quality temperatures,
  not forecasts available on the day before.
