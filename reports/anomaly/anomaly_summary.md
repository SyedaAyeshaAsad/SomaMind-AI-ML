# Task 3.3 — Development anomaly experiments

Versions: {'python': '3.13.1', 'numpy': '2.5.5', 'pandas': '3.1.1', 'scikit_learn': '1.9.1', 'scipy': '1.18.1'}
Development: 782 rows, 25 participants; exact Task 3.2 folds reused.
45 forest fits; 135 threshold/seed evaluations; no held-out scoring.
Model A primary; contamination 0.05 predefined, not estimated prevalence or accuracy.

## Candidate results
```
feature_set  contamination  folds  train_flag_rate_mean  validation_flag_rate_mean  validation_flag_rate_sd  validation_flag_count  validation_rows  seed_spearman_mean  seed_spearman_defined_pairs  seed_jaccard_mean  seed_jaccard_defined_pairs  validation_flag_rate_pooled
          A           0.02      5                0.0208                     0.0394                   0.0362                     31              782              0.9808                           15             0.6682                          14                       0.0396
          A           0.05      5                0.0512                     0.0799                   0.0689                     63              782              0.9808                           15             0.8653                          15                       0.0806
          A           0.10      5                0.1007                     0.1347                   0.0792                    106              782              0.9808                           15             0.7882                          15                       0.1355
          B           0.02      5                0.0208                     0.0329                   0.0385                     26              782              0.9790                           15             0.6255                          15                       0.0332
          B           0.05      5                0.0512                     0.0786                   0.0747                     62              782              0.9790                           15             0.7584                          15                       0.0793
          B           0.10      5                0.1007                     0.1358                   0.1003                    107              782              0.9790                           15             0.7933                          15                       0.1368
          C           0.02      5                0.0208                     0.0268                   0.0121                     21              782              0.9808                           15             0.7422                          15                       0.0269
          C           0.05      5                0.0512                     0.0624                   0.0297                     49              782              0.9808                           15             0.7447                          15                       0.0627
          C           0.10      5                0.1007                     0.1237                   0.0830                     97              782              0.9808                           15             0.7822                          15                       0.1240
```

## Development refits (in-sample descriptions)
```
feature_set  threshold  observations  flagged  flag_rate  participants_flagged
          A     0.5785           782       40     0.0512                    11
          B     0.5515           782       40     0.0512                    13
          C     0.5582           782       40     0.0512                    17
```

## K-Means comparison (development refit)
```
 cluster  observations  flagged  flag_rate  mean_score  daily_steps  sleep_score  stress_score
       0           177       16     0.0904      0.4908    9873.6780      76.2260       72.3616
       1           252        0     0.0000      0.4527    5731.8611      80.8135       26.2302
       2           169       14     0.0828      0.4796    9132.6095      63.8402       27.1834
       3           184       10     0.0543      0.4709   15486.2174      77.1304       20.6739
```

## Quality summary (means/medians)
```
           daily_steps          sleep_score        stress_score        recorded_activity_minutes        step_record_count        step_recording_span_hours        
                  mean   median        mean median         mean median                      mean median              mean median                      mean  median
is_anomaly                                                                                                                                                        
False         9390.380   8829.0      75.740   77.0       34.396   29.0                   760.340  762.0           266.620  261.0                    21.656  23.008
True         15432.075  17365.0      65.975   67.5       57.350   51.5                   861.775  919.5           362.575  377.5                    22.027  23.292
```

Rank correlations and Jaccard assess seed sensitivity, not accuracy or generalization.
Contamination fixes a training-score cutoff; validation flag rates need not match it. Neither flagged nor unflagged observations have ground-truth labels. No clinical or causal interpretation. Controlled anomaly injection and comparison with a simple statistical baseline remain Task 4.2; freeze configuration before held-out evaluation. No models persisted.
