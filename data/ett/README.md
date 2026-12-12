Electricity Transformer Temperature (ETT) data sets of Zhou et al. (2021, Informer), the long-horizon benchmark of
Chapters 7–10. Source: https://github.com/zhouhaoyi/ETDataset (files ETT-small/ETTh1.csv and ETT-small/ETTm2.csv,
downloaded from https://raw.githubusercontent.com/zhouhaoyi/ETDataset/main/ETT-small/). Licence: CC BY-ND 4.0
(redistributed unchanged).
- ETTh1.csv: hourly, 17,420 rows from 1 July 2016 00:00; column "date" and seven variables (HUFL, HULL, MUFL, MULL,
  LUFL, LULL and the target OT, oil temperature).
- ETTm2.csv: 15-minute, 69,680 rows from 1 July 2016 00:00; same columns.
The chapters use the first 14,400 rows of ETTh1 and the first 57,600 rows of ETTm2, split 12/4/4 months into
training, validation and test (see Quantlets/Ch_07/ch7_nets.py, ett_data and SPLITS).
