Australian domestic tourism, visitor nights (Chapter 14), saved once on 12 December 2026.

- TourismData_v3.csv: 228 monthly rows (January 1998 to December 2016) and 304 bottom-level series of visitor nights
  (thousands), one column per region and purpose of travel. The code of a column is three letters for the region
  (state, zone, region: for example AAA) followed by the purpose: Hol (holiday), Vis (visiting friends and
  relatives), Bus (business), Oth (other). The first two columns are the year and the month.
- Source: National Visitor Survey of Tourism Research Australia, as distributed with the replication material of
  Wickramasuriya, Athanasopoulos and Hyndman (2019), "Optimal forecast reconciliation for hierarchical and grouped
  time series through trace minimization", Journal of the American Statistical Association 114(526), 804-819,
  doi:10.1080/01621459.2018.1448825. File downloaded from https://robjhyndman.com/data/TourismData_v3.csv (linked
  from https://robjhyndman.com/publications/mint/); the same file is used by the Nixtla datasetsforecast package.
- Licence: the download page states no licence. Tourism Research Australia publishes its statistics under the
  Creative Commons Attribution 4.0 International licence (CC BY 4.0); credit: Tourism Research Australia, National
  Visitor Survey. The file is used here for teaching and research, with that attribution.
- Size: about 0.4 MB, the whole file is used (no subset). The 555 series of the grouped structure (Australia, 7 states,
  27 zones, 76 regions, 4 purposes and their crossings) are built by Quantlets/Ch_14/ch14_data.py.
- Forecast caches of Chapter 14 (AutoETS and Chronos-2 on 132 rolling windows) are in Quantlets/Ch_14/cache/
  (git-ignored).
