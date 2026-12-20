# Task 3.2 — Development clustering summary

Versions: {'python': '3.13.1', 'numpy': '2.5.5', 'pandas': '3.1.1', 'scikit_learn': '1.9.1'}
Development rows: 782; participants: 25
Seeds: (42, 43, 44); n_init=20; candidates k=(2, 3, 4, 5, 6, 7, 8)
Selected k by feature set: {'A': 4, 'B': 2, 'C': 2}

Selection: within feature set; >=5% smallest cluster, all clusters occupied, all silhouettes defined, mean seed ARI >=0.80; smallest k within 0.02 of best eligible silhouette. Model A primary.

## Candidate summary
```
feature_set  k  folds  valid_silhouette_folds  silhouette_mean  silhouette_sd  train_inertia_mean  validation_inertia_mean  min_train_share  min_validation_share  min_train_occupied  min_validation_occupied  seed_ari_mean  worst_seed_ari  eligible
          A  2      5                       5           0.2387         0.0677              2.2478                   2.5789           0.2930                0.2273                   2                        2         0.9899          0.9497      True
          A  3      5                       5           0.2482         0.0400              1.7066                   1.9903           0.2389                0.1392                   3                        3         0.9788          0.9181      True
          A  4      5                       5           0.2791         0.0711              1.3015                   1.5152           0.1782                0.1169                   4                        4         1.0000          1.0000      True
          A  5      5                       5           0.2674         0.0729              1.1352                   1.4194           0.0494                0.0380                   5                        5         0.9769          0.9330     False
          A  6      5                       5           0.2431         0.0608              1.0115                   1.2689           0.0717                0.0316                   6                        6         0.8926          0.7982     False
          A  7      5                       5           0.2521         0.0552              0.9087                   1.1420           0.0382                0.0064                   7                        7         0.9333          0.7423     False
          A  8      5                       5           0.2477         0.0513              0.8314                   1.0388           0.0382                0.0063                   8                        8         0.8806          0.7032     False
          B  2      5                       5           0.1881         0.0392              4.7111                   5.2431           0.2946                0.2278                   2                        2         0.9891          0.9184      True
          B  3      5                       5           0.1797         0.0293              3.7928                   4.4659           0.2627                0.1329                   3                        3         0.9890          0.9578      True
          B  4      5                       5           0.1854         0.0482              3.2756                   3.7643           0.2070                0.0886                   4                        4         0.9793          0.9077      True
          B  5      5                       5           0.1727         0.0404              2.9768                   3.4509           0.1330                0.0633                   5                        5         0.8402          0.5393      True
          B  6      5                       5           0.1548         0.0284              2.7436                   3.3373           0.1003                0.0455                   6                        6         0.6785          0.3495     False
          B  7      5                       5           0.1439         0.0456              2.5646                   3.0796           0.0637                0.0325                   7                        7         0.6924          0.3348     False
          B  8      5                       5           0.1291         0.0289              2.4168                   2.9736           0.0770                0.0191                   8                        8         0.6370          0.3198     False
          C  2      5                       5           0.2493         0.0302              2.7850                   3.1475           0.4140                0.3439                   2                        2         0.9966          0.9746      True
          C  3      5                       5           0.2574         0.0323              2.1170                   2.2928           0.3050                0.2038                   3                        3         0.9925          0.9588      True
          C  4      5                       5           0.2313         0.0199              1.7783                   1.9567           0.1895                0.1169                   4                        4         0.9935          0.9798      True
          C  5      5                       5           0.1903         0.0260              1.5902                   1.8649           0.1146                0.0519                   5                        5         0.9188          0.7312      True
          C  6      5                       5           0.1850         0.0209              1.4241                   1.6924           0.0780                0.0000                   6                        5         0.9144          0.6990     False
          C  7      5                       5           0.1959         0.0285              1.2962                   1.5472           0.0626                0.0000                   7                        6         0.8547          0.5879     False
          C  8      5                       5           0.1891         0.0283              1.1923                   1.4472           0.0385                0.0000                   8                        7         0.9351          0.7980     False
```

## Model A profiles (development refit)
```
 cluster  observations  share  participants  daily_steps  sleep_score  stress_score  anxiety_score  deep_sleep_minutes  active_ratio
       0           177 0.2263            21    9873.6780      76.2260       72.3616        62.1186             74.8644        0.3834
       1           252 0.3223            23    5731.8611      80.8135       26.2302        26.4048             87.3254        0.3235
       2           169 0.2161            21    9132.6095      63.8402       27.1834        33.1420             60.4970        0.3590
       3           184 0.2353            17   15486.2174      77.1304       20.6739        26.4728             70.7989        0.4736
```

## Model B profiles (development refit)
```
 cluster  observations  share  participants  daily_steps  sleep_score  stress_score  anxiety_score  deep_sleep_minutes  active_ratio
       0           294  0.376            23   11051.6633      72.0850       58.2143        61.4354             62.8095        0.3913
       1           488  0.624            24    8884.7459      77.1414       21.9283        20.6127             82.0533        0.3733
```

## Model C profiles (development refit)
```
 cluster  observations  share  participants  daily_steps  sleep_score  stress_score  anxiety_score  deep_sleep_minutes  active_ratio
       0           433 0.5537            24    6353.8684       77.097       36.3372        34.3857             83.5866         0.318
       1           349 0.4463            23   13850.2006       72.937       34.6189        37.9140             63.9398         0.457
```

No held-out evaluation or model persistence. Cluster labels are arbitrary; profiles are descriptive, not causal or diagnostic.
Compare results with Task 3.1 local fold manifest and record any differences. Seed stability tests initialization sensitivity, not stability across new participant samples.
