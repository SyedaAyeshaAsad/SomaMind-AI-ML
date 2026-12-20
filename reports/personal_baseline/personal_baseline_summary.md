# Task 3.4 — Personal baseline development experiments
Versions: {'python': '3.13.1', 'numpy': '2.5.5', 'pandas': '3.1.1', 'scikit_learn': '1.9.1', 'scipy': '1.18.1'}
Development: 782 days, 25 participants; no held-out scoring.
Configuration: {'min_history': 14, 'max_history': 30, 'lookback_days': 60, 'threshold': 3.5}; MAD scale 1.4826. Strict prior eligible days only.
Daily result: any flagged feature => flagged; all features determinate and none flagged => not flagged; otherwise unavailable.

## History sensitivity
```
 min_history  max_history  lookback_days  threshold  total_days  history_ready_days  history_ready_participants  fully_assessed_days  decided_days  flagged_days  flag_rate_decided  indeterminate_ready_days
           7           30             60        3.5         782                 605                          22                  594           595            60           0.100840                        10
          14           30             60        3.5         782                 427                          17                  422           422            37           0.087678                         5
          30           30             60        3.5         782                 175                           9                  175           175            19           0.108571                         0
          14           30             30        3.5         782                 324                          13                  321           321            37           0.115265                         3
          14           30             90        3.5         782                 459                          19                  454           454            39           0.085903                         5
```

## Day status counts
```
status
not_flagged             385
insufficient_history    355
flagged                  37
indeterminate             5
```

## Feature summary
```
     feature  history_ready  assessed  flagged  above  below  zero_mad_match  zero_mad_change  flag_rate_assessed
 daily_steps            427       427       10      7      3               0                0            0.023419
 sleep_score            427       427        4      1      3               0                0            0.009368
stress_score            427       422       26     26      0               1                5            0.061611
```

## Population comparison (out of fold)
```
                                  category  days
                              Both flagged    11
                             Personal only    26
                           Population only    20
                           Neither flagged   365
  Personal unavailable, population flagged    32
Personal unavailable, population unflagged   328
```

Population OOF flags: 63; personal flags: 37; determinate personal days: 422.
No known anomaly labels. The comparison is descriptive; personal baseline has access to earlier days of the scored participant, unlike population training. No medical or causal claims. Task 4.3 must assess history/threshold sensitivity and controlled perturbations on development evidence before held-out evaluation.
