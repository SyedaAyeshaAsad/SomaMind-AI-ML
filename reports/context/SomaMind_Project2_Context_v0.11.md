# SomaMind Project 2 — Living technical context and handover

**Version:** 0.11 | **Updated:** 2026-12-13 | **Resume at:** Task 4.1 — K-Means evaluation

## 0. Instructions for a new ChatGPT conversation

This file is the canonical project handover. The user wants to build SomaMind Project 2 incrementally, with numbered tasks and step-by-step implementation instructions. Read this entire file before continuing. Do not restart the project, repeat dataset exploration or change the agreed design without a reason. Keep the existing task numbers and code interfaces. Explain the implementation, provide complete copy-pasteable code for new files and tests, state expected outputs, and ask for only the specific outputs needed to verify each task. Do not claim to have executed local code or inspected a file unless actually done. If a necessary local source is missing, request the specific file or provide clearly labeled proposed code. Use the actual project files over this summary if they differ; record the difference rather than silently reconciling it.

**Milestones 1–3 are complete (local tests and experiments verified).** All code through Task 3.4 committed per user; Task 3.5 commit not yet confirmed. Primary K-Means A=4 (B/C=2); primary Isolation Forest A, contamination 0.05 provisional, seed 42, 200 trees, 256 samples. Personal baseline Model A, min14/max30, 60 calendar days, threshold 3.5, MAD scale 1.4826. Task 3.5 local training, repeat-load and inference verification passed; local results in Section 22 supersede temporary results in Section 21. No held-out scoring reported. Resume at Task 4.1, use development-only selection before held-out evaluation. Read Sections 13–22 for contracts and evidence.

Two living files should be updated after each completed task:
- `SomaMind_Project2_Academic_Report.docx`: academic evidence, methodology, real plots/tables, findings, interpretation, limitations, references and future report material.
- `SomaMind_Project2_Context.md`: technical state, implementation contracts, decisions, corrected reference outputs, open issues and next task.

Append dated updates after verifying the user's outputs; update current status at the top and correct earlier facts transparently if necessary. Keep planned work separate from completed work. If starting a new chat, upload the latest versions of both files and relevant code/data artifacts as needed. Do not assume chat history, sandbox files or GitHub access persist. These files are local working documents, not public releases.

## 1. Scope and academic objective

**Project 2 title:** Personal Wellness Pattern and Anomaly Discovery (also described as wellness pattern discovery and personalized insights).

Build an independent ML prototype on repeated daily observations: (1) K-Means population pattern discovery, (2) Isolation Forest population unusual-day detection, (3) personal historical baseline deviations using median/MAD. Provide descriptive visualizations, interpretable clusters in original units and a local daily-log demonstration in Streamlit. The system does not diagnose illness, establish causes of stress, prescribe treatment or prove improved health. Population anomalies and personal deviations are different concepts; a day can be ordinary for the population but unusual for an individual.

SomaMind has two independent projects. Project 1 (context-aware wellness activity recommendation) is separate and not the current implementation; it is planned to use free-text input, a separate 2/5/10-minute selector and TF-IDF + logistic regression for predefined activity categories. Do not mix its labels or models into Project 2. A joint optional Streamlit launcher can come later. Project 2 starts first, in its own project branch within one GitHub repository. The original proposal describes the two projects; later implementation choices supersede early proposal suggestions where explicitly documented.

Academic questions (working formulation): Can daily routines form interpretable clusters? How do population-level unusual-day scores compare with personal deviations? How robust are findings to feature sets, recording coverage and participant-disjoint validation?

## 2. Technical stack and repository

Python 3, VS Code, Jupyter, pandas, NumPy, scikit-learn, Matplotlib, Plotly, Streamlit, SQLite, joblib, pytest. Windows/PowerShell in the user's environment. No paid APIs/GPU required. Existing virtual environment and kernel (initial instructions `.venv-project2`, `somamind-project2`); reuse actual local setup. `requirements.txt` lists dependencies; `requirements-lock.txt` captures installed versions if created. Execute modules from repository root with `python -m src.<module>`; use `python -m pytest tests/ -v` for tests. Use `Path(__file__).resolve().parents[1]` in configuration rather than depending on working directory. Do not add a new dependency unnecessarily.

Expected tree (planned modules shown as pending, not asserted to exist):

```text
SomaMind/
  data/
    raw/ssaqs/                   # original extracted dataset; unchanged
    interim/                     # optional local artifacts
    processed/
      daily_observations.csv     # generated, verified
      participant_split.json     # generated by EDA, reuse locally
  notebooks/
    01_dataset_inspection.ipynb
    02_data_cleaning_validation.ipynb
    03_data_aggregation_validation.ipynb
    04_final_dataset_validation.ipynb
    05_exploratory_data_analysis.ipynb
  src/
    __init__.py
    config.py
    data_loader.py
    data_cleaning.py
    data_aggregation.py
    data_validation.py
    prepare_dataset.py
    preprocessing.py             # implemented and locally verified, Task 3.1
    clustering.py                # supplied, 3.2 local verification pending
    anomaly_detection.py         # planned, 3.3
    personal_baseline.py         # planned, 3.4
    train.py                     # planned, 3.5
    database.py                  # planned, M5
  tests/
    test_data_loader.py
    test_data_cleaning.py
    test_data_aggregation.py
    test_data_validation.py
    test_preprocessing.py        # next
  reports/
    data_quality_summary.json
    data_preparation_summary.md  # suggested earlier; existence not confirmed
    eda/
      eda_summary.md
      descriptive_statistics.csv
      pearson.csv
      spearman.csv
      within_participant_pearson.csv
      between_participant_pearson.csv
      association_comparison.csv
      individual_correlation_summary.csv
      coverage_sensitivity.csv
      extreme_observation_summary.csv
      feature_redundancy.csv
    SomaMind_Project2_Academic_Report.docx  # suggested local placement
    SomaMind_Project2_Context.md            # suggested local placement
  models/                        # future joblib and metadata
  app/                           # future Streamlit pages
  requirements.txt
  requirements-lock.txt
  .gitignore
  README.md
```

Keep raw, interim and processed participant data and generated participant-level reports out of public Git pending reuse/privacy review. Keep split file local under processed data; clear notebook outputs before committing. User has not explicitly confirmed all commits, exact branch name or directory locations beyond agreed structure. Do not infer repository access. Suggested report/context placement is `reports/` (local only unless reviewed).

## 3. Roadmap — preserve numbering

| Milestone | Tasks | Status |
|---|---|---|
| 1 Setup and feasibility | 1.1 repository; 1.2 environment; 1.3 dataset inspection; 1.4 dataset/feature schema | Complete for MVP |
| 2 Data preparation and exploration | 2.1 loader; 2.2 cleaning; 2.3 aggregation; 2.4 validation; 2.5 EDA | Complete |
| 3 ML implementation | 3.1 preprocessing; 3.2 K-Means; 3.3 Isolation Forest; 3.4 personal baseline; 3.5 training/persistence | 3.1 complete; next: 3.2 |
| 4 Evaluation and validation | 4.1 clustering; 4.2 population anomalies; 4.3 personal baseline | Pending |
| 5 Streamlit application | 5.1 navigation; 5.2 personal overview; 5.3 Discover Patterns; 5.4 Daily Log; 5.5 Unusual Day Check | Pending |
| 6 Documentation/demo | 6.1 final tests; 6.2 report/presentation | Pending |

## 4. Dataset feasibility and original measurements

SSAQS (Zenodo record 18706837) is the selected dataset. StudentLife is the fallback; no full empirical StudentLife comparison was completed. The proposal references the SSAQS Scientific Data descriptor (2026) and StudentLife documentation. Reuse/redistribution terms still need verification. Data inspection found 35 questionnaire participants, 32 with wearable data, data recorded during 2025. All 32 wearable participants appear in final data. Participants with IDs 3, 12, 14 had no wearable files according to inspection; do not assume future dataset revisions are identical.

Participant folders discovered recursively by `daily_questions.csv`; attach folder name as string `participant_id`. Other files not used (HRV, oxygen, wearable stress etc.) must not be confused with the selected questionnaire stress target. No total sleep duration, screen time, break count or symptom variables in the selected schema. Source columns:

| Key | File | Source columns (before participant_id) |
|---|---|---|
| sleep | sleep.csv | timestamp, overall_score, deep_sleep_in_minutes |
| steps | steps.csv | timestamp, steps |
| questions | daily_questions.csv | timeStampScheduled, timeStampSent, timeStampStart, timeStampStop, originalTimeStampSent, timeZoneOffset, deltaUTC, stress, anxiety |
| activity | activity_level.csv | timestamp, level |

| Dataset | Raw rows | Clean rows | Unique daily keys | Participants |
|---|---:|---:|---:|---:|
| sleep | 1829 | 1829 | 1644 | 32 |
| steps | 658894 | 658894 | 2703 | 32 |
| questions | 3133 | 3104 | 3101 | 35 |
| activity | 1766244 | 1766244 | 2746 | 32 |
| Total | 2430100 | 2430071 | — | — |

Raw inspection: zero exact duplicate rows and repeated participant timestamps; zero missing fields in present records does not mean all days or intervals are recorded. Steps intervals predominantly 60 seconds (~68.2%); gaps can span ~20 days. Counts are summed as recorded interval counts; missing intervals are not automatically zeros. Activity levels: `SEDENTARY`, `LIGHTLY_ACTIVE`, `MODERATELY_ACTIVE`, `VERY_ACTIVE`.

## 5. Agreed preprocessing and important debugging history

### 5.1 Timestamp convention

- Wearable timestamps include explicit timezone (usually Z). Parse `pd.to_datetime(df['timestamp'], format='ISO8601', utc=True, errors='coerce')`. Reject NaT. Convert to fixed UTC−6 (`timezone(timedelta(hours=-6))`), remove timezone preserving local wall clock, normalize to midnight and cast date to `datetime64[ns]`.
- m-Path questionnaire `timeStampScheduled` is encoded local wall-clock reading in seconds. Use `pd.to_datetime(..., unit='s', errors='coerce')` directly for local time. Reconstruct actual UTC as `(datetime_local - pd.to_timedelta(timeZoneOffset, unit='s')).dt.tz_localize('UTC')`. Date = scheduled local date, not completion date. Do not apply offset twice.
- Filter questionnaires to `timeZoneOffset == -21600` (3104 retained, 29 excluded). Other offsets do not imply invalid measurements; fixed UTC−6 is a pragmatic reference because wearable timezone history is unavailable.
- Earlier notebook mistakenly subtracted offset from local questionnaire timestamp and localized date as UTC to force a merge. Corrected. Example `1739999335` with −21600 → local 2025-02-19 21:08:55, actual UTC 2025-02-20 03:08:55. Direct conversion puts most schedules around 20–22 hours, consistent with intended evening collection.
- Critical bug: pandas default inferred format failed seven sleep timestamps with fractional seconds (e.g. `2025-05-28T10:58:05.456Z`). ISO8601 recovered all seven. Five new unique local sleep days, two already existing daily keys. Old counts 1371 merged /1193 coverage /1047 eligible are OBSOLETE; corrected counts 1376/1198/1050. Regression test added. Do not tune code to match obsolete counts.
- Sleep timestamp meaning (onset, wake or other event) remains uncertain. Local midnight grouping can place two consecutive-night records on the same calendar day. Conservative MVP excludes ambiguous days; noon-to-noon grouping is a possible sensitivity experiment, not approved as the main policy. Retrospective same-day analysis only; do not assume sleep scores were available at questionnaire time.

### 5.2 Cleaning, aggregation and validation

- Strict required-field, numeric/finite/range, timestamp uniqueness checks; invalid records raise errors, not silent imputation. Activity level strips whitespace and uppercases then validates known categories. Sleep/stress/anxiety scores 0–100; deep sleep 0–1440 minutes; step values nonnegative integer (no arbitrary max). Clean functions copy inputs.
- Aggregate by `KEY_COLUMNS = ['participant_id','date']`. Sleep/questionnaire: count all daily records, retain single record values; if count >1 set associated features to NaN and preserve day + count for later filtering. No averaging or arbitrary choice. Step totals sum intervals; `step_record_count` counts rows and `step_recording_span_hours` = UTC max−min seconds / 3600.
- Activity: floor UTC instant to minute, key by participant/date/minute; deduplicate same category within minute; if multiple categories conflict, exclude entire minute and count `conflicting_activity_minutes`; all-conflict days remain with zero valid minutes and undefined ratio. Count valid distinct bins by category and reindex all four categories. Actual SSAQS conflicts = 0. Zeros mean no recorded valid minutes in category, not full-day inactivity.
- `recorded_activity_minutes` = sum four category counts; `active_ratio` = (lightly + moderately + very active) / recorded minutes; `activity_coverage_ratio` = recorded / 1440. These are recording proxies, not verified wear time.
- Inner merge all four daily tables using `validate='one_to_one'`; retain 1376 candidate rows with 19 columns. 160 ambiguous sleep days and 2 ambiguous questionnaire days in merged table (may overlap); these intentionally introduce NaNs in respective features.
- Task 2.4 filter in order: valid activity minutes >=480 (178 excluded), then sleep_record_count ==1 and questionnaire_record_count ==1 (148 additional excluded). Final 1050 rows, 16 columns. Do not impute missing days or remove valid outliers. Validate schema, unique daily keys, timezone-naive midnight dates, finite numeric values, count integrality/ranges, no missing values, math consistency, span 0 to <24 h; if only one step record then span 0. Derived ratios verified with `np.allclose(..., rtol=0, atol=1e-9)` in supplied code. If using a higher coverage threshold, apply explicitly and document it.

### 5.3 Final validated report (actual uploaded JSON)

```json
{
  "minimum_activity_minutes": 480,
  "initial_observations": 1376,
  "coverage_qualified_observations": 1198,
  "excluded_low_coverage": 178,
  "excluded_ambiguous_measurements": 148,
  "final_observations": 1050,
  "total_excluded": 326,
  "represented_participants": 32,
  "retention_percent": 76.31,
  "final_columns": 16,
  "missing_values": 0,
  "duplicate_daily_keys": 0,
  "first_date": "2025-02-18",
  "last_date": "2025-06-29",
  "minimum_personal_history_days": 14,
  "participants_with_sufficient_history": 25,
  "participants_with_additional_test_day": 24
}
```

Saved CSV verified as 1050 × 16, 32 participants, no NaNs or duplicate daily keys, activity formula consistency, minimum observed coverage 481 minutes, date range above. User reported all pytest cases pass through 2.4, but exact pytest summary not supplied; do not claim independent execution of local suite or exact actual test count. 46 was the earlier expected count assuming every proposed test was added. Full-dataset histories: 4–78 eligible days/person, median 31; 7/14/30 history thresholds yield 29/25/17 eligible people, 28/24/17 with >=1 additional test day. Prior days are eligible observations, not necessarily consecutive calendar days.

## 6. Implementation contracts through Task 2.4

These are the interfaces from the instructions, not a byte-for-byte copy of the user's code. Inspect actual source if exact implementation matters.

| Module | Key functions / contract |
|---|---|
| `data_loader.py` | `discover_participants(data_dir=RAW_DATA_DIR) -> dict[str, Path]`; `load_measurement_data(participants, measurement_type) -> DataFrame`; `load_all_datasets(data_dir=RAW_DATA_DIR) -> dict[str, DataFrame]`; `get_dataset_summary(datasets)` |
| `data_cleaning.py` | `validate_required_fields`, `validate_numeric_column`, `validate_duplicates`; `convert_fitbit_timestamps`, `convert_questionnaire_timestamps`; `clean_sleep_data`, `clean_steps_data`, `clean_activity_data`, `clean_questionnaire_data`; `clean_all_datasets(datasets) -> dict`; `get_cleaning_summary(raw_datasets, cleaned_datasets)` |
| `data_aggregation.py` | `aggregate_single_record_data(df, measurement_mapping, count_column)`; `aggregate_sleep_data`, `aggregate_steps_data`, `aggregate_questionnaire_data`, `aggregate_activity_data`; `aggregate_all_datasets(cleaned_datasets) -> dict`; `merge_daily_datasets(daily_datasets) -> DataFrame`; `get_aggregation_summary(cleaned_datasets,daily_datasets)` |
| `data_validation.py` | `validate_aggregated_schema`, `validate_daily_keys`, `validate_numeric_features`, `validate_range`, `validate_integer_features`, `validate_quality_indicators`, `validate_ambiguity_markers`, `validate_feature_consistency`; `filter_eligible_days(df,min_activity_minutes=480) -> (DataFrame,dict)`; `validate_final_dataset(df,min_activity_minutes=480) -> None`; `prepare_final_dataset(aggregated_dataset,min_activity_minutes=480) -> (DataFrame,dict)` |
| `prepare_dataset.py` | `main()`: orchestrates above, saves CSV + JSON; `python -m src.prepare_dataset` |

Expected `config.py` constants:

```python
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / 'data'
RAW_DATA_DIR = DATA_DIR / 'raw' / 'ssaqs'
INTERIM_DATA_DIR = DATA_DIR / 'interim'
PROCESSED_DATA_DIR = DATA_DIR / 'processed'
REPORTS_DIR = PROJECT_ROOT / 'reports'
MODELS_DIR = PROJECT_ROOT / 'models'
PROCESSED_DATA_FILE = PROCESSED_DATA_DIR / 'daily_observations.csv'
DATA_QUALITY_REPORT_FILE = REPORTS_DIR / 'data_quality_summary.json'
STUDY_TIMEZONE_OFFSET_HOURS = -6
STUDY_TIMEZONE = timezone(timedelta(hours=-6))
STANDARD_QUESTIONNAIRE_OFFSET = -21600
MIN_ACTIVITY_MINUTES = 480
MINUTES_PER_DAY = 1440
MIN_PERSONAL_HISTORY_DAYS = 14
RANDOM_STATE = 42
KEY_COLUMNS = ['participant_id', 'date']
BASIC_FEATURES = ['daily_steps','sleep_score','stress_score']
EXTENDED_FEATURES = ['daily_steps','sleep_score','stress_score','anxiety_score','deep_sleep_minutes','active_ratio']
BEHAVIOR_FEATURES = ['daily_steps','sleep_score','deep_sleep_minutes','active_ratio']
ACTIVITY_LEVELS = ['SEDENTARY','LIGHTLY_ACTIVE','MODERATELY_ACTIVE','VERY_ACTIVE']
ACTIVITY_COLUMN_MAPPING = {
    'SEDENTARY':'sedentary_minutes', 'LIGHTLY_ACTIVE':'lightly_active_minutes',
    'MODERATELY_ACTIVE':'moderately_active_minutes', 'VERY_ACTIVE':'very_active_minutes'
}
AGGREGATION_QUALITY_COLUMNS = ['sleep_record_count','questionnaire_record_count','conflicting_activity_minutes']
SCORE_FEATURES = ['sleep_score','stress_score','anxiety_score']
INTEGER_FEATURES = ['daily_steps','sedentary_minutes','lightly_active_minutes','moderately_active_minutes','very_active_minutes','recorded_activity_minutes','step_record_count']
DATASET_FILES = {'sleep':'sleep.csv','steps':'steps.csv','questions':'daily_questions.csv','activity':'activity_level.csv'}
```

Final column order (strict validator expects this exact list):

```python
FINAL_DATASET_COLUMNS = [
    'participant_id','date','daily_steps','sleep_score','deep_sleep_minutes',
    'stress_score','anxiety_score','sedentary_minutes','lightly_active_minutes',
    'moderately_active_minutes','very_active_minutes','active_ratio',
    'recorded_activity_minutes','activity_coverage_ratio','step_record_count',
    'step_recording_span_hours'
]
```

`participant_id` must be read as a string and `date` parsed as datetime. Load via `pd.read_csv(PROCESSED_DATA_FILE, dtype={'participant_id':'string'}, parse_dates=['date'])`; call `validate_final_dataset(df)`. Keep original units in saved CSV, never store globally scaled features as final data. The three temporary aggregation quality fields do not exist in final CSV.

## 7. Task 2.5 — EDA notebook and split contract

`notebooks/05_exploratory_data_analysis.ipynb` was supplied to the user, and the user executed it and uploaded `eda_summary.md`. Notebook has 13 code cells: (1) load, (2) split, (3) stats, (4) hist/box, (5) Pearson/Spearman, (6) scatter, (7) participant-level, (8) within-person, (9) temporal, (10) coverage, (11) IQR flags, (12) redundancy, (13) report generation. No new dependency required beyond existing stack. The report summary explicitly states no detailed EDA on held-out participants; full-dataset summary stats were examined before the split, disclose this.

The split is saved under `data/processed/participant_split.json` and reused, not regenerated in Milestone 3. Exact notebook contract:

```python
ids = sorted(full_df['participant_id'].unique().tolist())
fingerprint = hashlib.sha256(PROCESSED_DATA_FILE.read_bytes()).hexdigest()
# On first EDA execution only:
development_ids, held_out_ids = train_test_split(ids, test_size=0.2, random_state=42)
split = {
    'dataset_sha256': fingerprint,
    'random_state': 42,
    'requested_test_fraction': 0.2,
    'development_ids': sorted(development_ids),
    'held_out_ids': sorted(held_out_ids)
}
```

Check disjoint and complete ID sets, duplicate IDs and dataset fingerprint. **Do not create a replacement split silently if missing/mismatched; stop and inspect or intentionally regenerate with documented version change.** The CSV uploaded by user had SHA-256 `e6a9c17ace968ae77f71d7b8ef8ef874bac42b716937fcc7f155464ce98b1445` as independently computed during creation of these living files. Local CSV hash can differ if regenerated with different serialization; compare against the existing local split, not hardcode this hash. The actual saved split JSON was not uploaded, but deterministic split was reconstructed using notebook algorithm, reproducing the user EDA results. Store exact local JSON and reuse it.

Development: 25 people, 782 rows (74.48%); held-out: 7 people, 268 rows (25.52%). The 20% fraction is requested at participant level, not row level. Split is lexicographically sorted string IDs, not sorted numerically. Do not peek at held-out data during model selection or fit any scaler/threshold on it. Development participants only for model-selection-oriented EDA, five-fold GroupKFold planned; groups=participant_id. Use validation fold predictions from training-fitted pipeline. Final selected model fit on all 25 development participants; final evaluation on seven held-out participants in M4. If final evaluation influences model decisions, disclose that the test set is no longer an independent final test.

## 8. EDA results (development subset only unless stated)

Actual uploaded EDA summary and reproducible calculations from supplied CSV:

| Feature | Mean | SD | Median | Min | Max |
|---|---:|---:|---:|---:|---:|
| daily_steps | 9699.42 | 5008 (approx.) | 9067 | 1119 | 29267 |
| sleep_score | 75.24 | 8.47 | 76 | 45 | 93 |
| stress_score | 35.57 | 25.50 | 30 | 0 | 100 |
| anxiety_score | 35.96 | 27.44 | 29 | 0 | 100 |
| deep_sleep_minutes | 74.82 | 25.45 | 75 | 5 | 155 |
| active_ratio | 0.3800 | 0.1045 | 0.3769 | 0.116 | 0.818 |

| Relationship | Pooled Pearson | Within-person centered Pearson |
|---|---:|---:|
| daily_steps / stress_score | 0.030 | -0.055 |
| sleep_score / stress_score | -0.006 | -0.106 |
| active_ratio / stress_score | -0.011 | -0.145 |
| sleep_score / anxiety_score | -0.090 | -0.114 |

Within-person centered = each feature minus that person's mean (retrospective EDA only); pooled correlations combine between- and within-person variation. Between-person correlations = correlation across participant means, equal person weighting. Individual correlations also examined for people with ≥7 nonconstant paired observations. Weak negative centered associations motivate personal analysis but do not prove causation or superior detector accuracy. No inferential p-values reported. Repeated measures not independent, participant histories unequal (dev 4–78 days, median 26, mean 31.28).

Feature associations: Spearman steps/active ratio 0.774; stress/anxiety 0.668; sleep/deep sleep 0.538. Potential redundancy and domain weighting in distance models. Do not remove variables solely on correlation. Quality associations: recorded activity minutes/steps Spearman 0.417; step_record_count/steps 0.851; recording span/steps 0.033. Activity and record completeness may both drive these relationships. Quality indicators are not initial model inputs.

| Coverage threshold (minutes) | Dev rows | Participants | Median steps | Mean stress | Steps/stress Spearman |
|---|---:|---:|---:|---:|---:|
| 480 | 782 | 25 | 9067 | 35.57 | 0.010 |
| 600 | 662 | 25 | 9998 | 35.63 | -0.030 |
| 720 | 487 | 25 | 10647 | 36.50 | -0.029 |

Stricter threshold changes data composition; retain 480 for initial models, assess 600/720 sensitivity in M4 using same participant split. Do not confuse step span with wear time. IQR univariate flags: sleep 10, steps 8, active ratio 6, deep sleep 2, stress 0, anxiety 0; 21 unique dev observations (2.7%). Keep valid extremes. IQR flags are not true anomaly labels. Temporal plots average within each participant per period then average across observed people, count participants per period; no missing-day interpolation, changing participant composition limits interpretation. Plots/reports in academic file derived from actual CSV, not fictional data.

## 9. Modeling decisions (planned, not implemented)

- Model A (MVP): `BASIC_FEATURES`, 3 variables. Model B: `EXTENDED_FEATURES`, 6 variables. Model C: `BEHAVIOR_FEATURES`, 4 variables with stress/anxiety held out for post-hoc interpretation. Retain all feature sets, compare on development folds only. A/B/C refer to feature sets, not different algorithms. ID/date and recording-quality indicators excluded. No missing-value imputation initially.
- StandardScaler for K-Means; apply training-fitted transformer to validation/test. Isolation Forest does not inherently require scaling, but consistent preprocessing pipeline can be used and rationale documented. Do not fit one scaler on all development rows before CV; fit separately on training portion of each fold. For final deployment fit on all development rows after selection.
- K-Means candidate k=2..8, assess silhouette, elbow/inertia, cluster sizes, stability across seeds, interpretability, held-out assignments. Choose settings based on dev validation not held-out. Explain clusters via actual feature means/medians in original units; descriptive names not clinical labels.
- Isolation Forest population anomalies: choose contamination/threshold policy on development, analyze score conventions (`predict` returns +1/-1; document score direction), compare synthetic injected anomalies and simple statistical method, unmodified records not confirmed normal. Avoid claiming diagnostic accuracy or treating IQR as labels. Test coverage sensitivity, inspect edge cases.
- Personal baseline: median and MAD using strictly earlier eligible observations per person; initial min 14 valid days. Candidate 7,14,30 minimum/window policies evaluated later. Handle zero MAD and sparse/old history explicitly. No use of future rows or same-day value in baseline. Personal chronology separate from population split; choose thresholds on development, final assessment on held-out participants' prior histories if feasible, report limitations. No definitive window size/threshold/zero-MAD fallback agreed yet.
- `train.py` orchestrates after implementations: `models/clustering_pipeline.joblib`, `models/anomaly_pipeline.joblib`, `models/model_metadata.json` proposed; metadata record features/order, parameters, seed, source dataset hash, training partition, validation approach, versions. No models trained/saved yet.
- Streamlit: standalone `app/Home.py`, pages `1_Personal_Overview.py`, `2_Discover_Patterns.py`, `3_Daily_Log.py`, `4_Unusual_Day_Check.py` (proposed). Historical overview, cluster profiles, local fictional daily logs in SQLite, show population score and personal deviation, distinguish insufficient history, separate explicit retraining only (no automatic retraining). `src/database.py` later. Use measurement definitions consistent with CSV; no pretend scores or fabricated source fields.

## 10. Completed task — 3.1 Feature preparation, splitting and scaling

Original Task 3.1 plan, retained for traceability. The implementation is supplied and locally verified; see Sections 13–14 for historical and final verification status. Proposed subtasks:

| Subtask | Deliverable |
|---|---|
| 3.1.1 | Load and validate processed CSV with existing `validate_final_dataset` |
| 3.1.2 | Load and verify saved participant split JSON; SHA-256 and exact ID membership |
| 3.1.3 | Configurable feature selection for Models A/B/C, consistent ordering |
| 3.1.4 | Separate numeric feature matrix from participant/date metadata without losing row alignment |
| 3.1.5 | Participant-disjoint cross-validation (`GroupKFold(n_splits=5)`) on development only |
| 3.1.6 | Feature standardization; train-only fit and transform validation/held-out (held-out evaluation deferred) |
| 3.1.7 | Verify no leakage, no participant overlap, no fit on test or globally pre-scaled data |
| 3.1.8 | Automated tests (synthetic data, split hash and membership, feature names/order, folds, scaler mean from training, unknown/invalid inputs) |
| 3.1.9 | Verification notebook, report actual shapes and fold counts |

Expected new files `src/preprocessing.py`, `tests/test_preprocessing.py`, possibly `notebooks/06_preprocessing_validation.ipynb` (filename recommendation, not yet committed). Extend config with split path and CV folds if helpful, but preserve existing constants. Avoid hardcoding dataset-specific row counts in reusable functions; verify reference counts in regression notebook. Suggested expected shapes (unscaled): A development 782×3, B 782×6, C 782×4; held-out 268×3/6/4 (shape checks only before final evaluation). Verify no test rows used for selection. Five folds will have varying row counts because groups differ in size; calculate actual counts rather than assuming equal rows. Use group-aware training and keep metadata, indices aligned. A/B/C feature values are numerical, nonmissing. Do not fit actual K-Means/Isolation Forest yet.

## 11. Remaining caveats and source references

- Fixed timezone and uncertain sleep timestamp semantics; conservative ambiguity exclusion may omit useful days. Future sensitivity to alternate sleep-day policy must be justified and separately versioned.
- Incomplete device recordings; coverage threshold is not validated wear time; step totals are recorded, not guaranteed true totals. Recording span is elapsed first-to-last, not continuous wear.
- Complete-case filtering and unequal histories can bias sample; only 32 independent people, limited generalization. No causal/diagnostic/medical assertions. Use descriptive nonclinical wording.
- Unverified redistribution permissions; local-first, pseudonymous, no publishable raw personal logs; no identifying metadata in plots. Report and context are working files, review before sharing externally.
- Original source materials and links (bibliography verification pending): `SomaMind_Two_Independent_Project_Proposals (1).docx`, Project 2 section 3; SSAQS https://zenodo.org/records/18706837 ; Scientific Data descriptor https://www.nature.com/articles/s41597-026-07085-7 ; m-Path https://m-path.io/manual/knowledge-base/export-data/ ; pandas datetime https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html ; StudentLife https://studentlife.cs.dartmouth.edu/ and https://studentlife.cs.dartmouth.edu/studentlife.pdf ; scikit-learn https://scikit-learn.org/stable/ ; Streamlit https://docs.streamlit.io/ . Source links from earlier proposal/discussion; not newly verified for this handover.
- User-provided evidence inspected when creating this handover: `daily_observations.csv`, `data_quality_summary.json`, `eda_summary.md`, EDA notebook, original proposal DOCX. Final CSV and EDA values recalculated in a temporary environment. Local source Python files and actual saved participant_split.json were not uploaded; actual test suite pass is user-reported. No actual model training or final evaluation performed.

## 12. Append-only progress log

| Date/version | Milestone or task | Verified outcome / decision | Next |
|---|---|---|---|
| 2026-12-13 / 0.1 | M1, M2 | 1050 validated days; EDA summary received; corrected timestamp issue; 25/7 participant split; all local tests reported passing. Academic report and context files created. | 3.1 |
| 2026-12-13 / 0.2 | 3.1 | Implementation supplied, 20 new tests and 15 scaling checks passed in temporary harness. | Local verification |
| 2026-12-13 / 0.3 | 3.1 | User confirmed all pytest cases pass; saved split verified; five folds and all 15 scaling checks passed locally. | 3.2 |

### Template for the next update (copy, fill, append)

```text
Date / version:
Task completed:
Files added / modified:
Functions / interface changes:
Configuration / split / dataset changes:
Commands run and actual outputs:
Tests (actual result, source):
Key findings and decisions:
New limitations / unresolved issues:
Academic report sections / figures added:
Next task and exact starting point:
```


## 13. Task 3.1 implementation update — version 0.2 (2026-12-13)

**Historical v0.2 status: implementation supplied and verified in a temporary integration harness; local integration was pending at that point. Superseded by Section 14.** This section supersedes earlier statements that Task 3.1 has not started. Do not restart Task 3.1 or silently regenerate the saved split.

Delivered archive: `SomaMind_Task3_1_Implementation.zip` (contains `src/preprocessing.py`, `tests/test_preprocessing.py`, `notebooks/06_preprocessing_validation.ipynb`, `config_additions.txt`, `README.md`). Copy these into the existing project; append only the two config constants below. No new dependencies. The previously provided `src/data_validation.py` interface is reused.

```python
PARTICIPANT_SPLIT_FILE = PROCESSED_DATA_DIR / "participant_split.json"
CV_N_SPLITS = 5
```

### 13.1 New implementation contracts

- `ParticipantSplit` frozen dataclass: `development_ids` and `held_out_ids` tuples of strings, `dataset_sha256`, `random_state`, `requested_test_fraction`.
- `FeatureData` frozen dataclass: `X` DataFrame and `metadata` DataFrame; `groups` property returns participant ID series. Both aligned and reset to a positional index; do not mutate their row order independently.
- `load_processed_dataset(path=PROCESSED_DATA_FILE)`: read ID as string, parse date, call existing `validate_final_dataset`, sort by participant/date, reset index.
- `load_participant_split(df, dataset_path=PROCESSED_DATA_FILE, split_path=PARTICIPANT_SPLIT_FILE)`: load existing JSON, check required fields, string IDs, duplicates, nonempty/disjoint partitions, exact dataset membership, SHA-256 fingerprint, and valid metadata types. Missing split or mismatching CSV fails; no silent regeneration. Pass the same CSV path used to load `df`.
- `split_dataset(df, split) -> (development_df, held_out_df)`: checks membership, copies and sorts both partitions.
- `get_feature_columns(feature_set='A')`: ordered copy of config features; A/B/C only.
- `prepare_feature_data(df, feature_set='A') -> FeatureData`: checks required columns, valid keys/calendar dates, real numeric finite nonmissing features, retains metadata outside X.
- `iter_development_folds(data, split, n_splits=CV_N_SPLITS)`: yields positional training/validation indices from GroupKFold, requires exact development membership and no held-out IDs. Use `.iloc`, not `.loc`.
- `make_scaler() -> StandardScaler`: fresh, unfitted scaler; later put inside sklearn Pipeline with estimator. Never pre-scale all development data before CV.

### 13.2 Verification evidence

20 new unit test cases passed in temporary harness (`pytest tests/test_preprocessing.py -q`), using a reconstructed `config.py` and validator contract; local source files and actual saved split JSON were not provided. All six code cells of the validation notebook ran successfully against uploaded CSV and a reconstructed temporary EDA split (same lexicographically sorted string IDs, seed 42, requested fraction 0.2). Versions: pandas 2.2.3, NumPy 2.3.5, sklearn 1.8.0. Original CSV and split not modified. Held-out data used only for structural validation and shape checks. No K-Means/Isolation Forest or final evaluation.

| Feature set | Development X | Held-out X (shape only) |
|---|---|---|
| A | 782 × 3 | 268 × 3 |
| B | 782 × 6 | 268 × 6 |
| C | 782 × 4 | 268 × 4 |

| Fold | Training rows | Validation rows | Training participants | Validation participants | Overlap |
|---|---:|---:|---:|---:|---:|
| 1 | 623 | 159 | 20 | 5 | 0 |
| 2 | 628 | 154 | 20 | 5 | 0 |
| 3 | 625 | 157 | 20 | 5 | 0 |
| 4 | 628 | 154 | 20 | 5 | 0 |
| 5 | 624 | 158 | 20 | 5 | 0 |

Each development observation and participant appeared in validation exactly once; all 15 feature-set/fold scaling checks passed. Exact fold memberships/counts may vary across sklearn versions; verify the invariants. First-fold Model A training scaler means/scales: steps 9429.163724 / 4879.874385; sleep 75.282504 / 8.647203; stress 34.797753 / 24.461537. Scaled training means approx 0 and population standard deviations 1; validation means 0.272379, -0.023942, 0.155335 respectively, not forced to zero. Constant features handled by sklearn; no scaler saved.

### 13.3 Original local verification instructions (completed; historical)

1. Extract and copy the delivered files, append config additions.
2. Run `python -m pytest tests/test_preprocessing.py -v` and `python -m pytest tests/ -v` in existing environment.
3. Run all cells of `06_preprocessing_validation.ipynb`. Share local pytest summary and Cells 2, 4, 5, 6 results (or errors). Cell 3 checks feature ordering and shape. A missing/mismatched split must be investigated, not replaced to force success.
4. After confirming local results, update the living files, close Task 3.1 and start Task 3.2 `src/clustering.py`. Candidate k=2..8, fresh Pipeline(StandardScaler, KMeans) per training fold, model selection on development only, evaluate stability and interpretability; no held-out selection. This instruction was superseded by the local confirmation recorded in Section 14.

**Report update:** version 0.2 appends the grouped validation methodology and actual temporary-harness fold and scaling evidence, explicitly marking local verification as pending.


## 14. Task 3.1 local verification and closure — version 0.3 (2026-12-13)

**Status: complete. Next task: 3.2 — K-Means population clustering.** User confirmed all local pytest cases passed (exact count and pytest log not provided). Notebook `06_preprocessing_validation.ipynb` Cells 2, 4, 5 and 6 were supplied in chat. No population models have been fitted or evaluated on held-out data. No new code changes required for this closure. Git commit/push not confirmed.

### 14.1 Actual local results (authoritative)

Cell 2: dataset and saved split verified (SHA-256 and exact membership). Development: 25 participants, 782 observations. Held out: 7 participants, 268 observations. Reuse existing split JSON, not a fresh split.

Cell 4: same fold counts as Section 13.2; training/validation participants 20/5 in every fold, overlap zero. Validation row counts sum to 782. The exact local fold membership lists and environment versions were not supplied.

Cell 5: Model A, Fold 1, scaler fitted on training rows only (623). Population standard deviations (ddof=0).

| Feature | Training mean original | Training scale | Training mean scaled | Training SD scaled | Validation mean scaled | Validation SD scaled |
|---|---:|---:|---:|---:|---:|---:|
| daily_steps | 9384.420546 | 4866.268272 | -0.0 | 1.0 | 0.318362 | 1.096871 |
| sleep_score | 75.133226 | 8.823937 | 0.0 | 1.0 | 0.059741 | 0.778323 |
| stress_score | 34.552167 | 23.167131 | -0.0 | 1.0 | 0.216150 | 1.413134 |

Cell 6: Models A/B/C each passed all five fold checks (15/15 total). Notebook explicitly states no models fitted and no held-out evaluation performed.

**Reproducibility caveat:** local Fold 1 scaler statistics differ from the earlier temporary harness despite identical fold sizes. Exact reason not established; equal counts do not guarantee identical fold members. Library version, ordering, membership or input differences are possible. Use the actual local values above in academic reporting, not the provisional values in Section 13.2. Do not change the validated split to force agreement. Before running clustering experiments, record local package versions and the exact participant membership of each validation fold in a local-only manifest if practical, and reuse those folds across feature sets and k candidates. This is a recommended reproducibility improvement, not a blocker to Task 3.2.

### 14.2 Starting point for Task 3.2

Implement `src/clustering.py`, tests and a clustering experiment notebook. Reuse `src/preprocessing.py` interfaces, Model A first; investigate k=2..8 using development-only GroupKFold, fitting a fresh StandardScaler + KMeans Pipeline inside each fold. Compare validation silhouette (on training-scaled validation features, using predicted labels; undefined when fewer than two labels or as many labels as rows), cluster sizes and stability across seeds, plus original-unit interpretation. Avoid choosing k from held-out data; compare feature sets B/C on development after the basic pipeline works. Record random seeds, explicit n_init and library versions. Refit the chosen configuration on the full development set only after selection; final held-out evaluation belongs to Milestone 4 and persistence to Task 3.5. No specific k or cluster interpretation has yet been established. Record selection criteria and any new decisions; retain valid extreme observations and nonclinical language.

Academic report v0.3 replaces provisional headline scaler evidence with user-reported local results, preserves the earlier harness as historical evidence, and marks Task 3.1 complete. Update both living files after Task 3.2 is implemented and verified.


## 15. Task 3.2 implementation — version 0.4 (2026-12-13)

Status: supplied and verified in temporary harness, local verification pending. Archive `SomaMind_Task3_2_Implementation.zip` contains `src/clustering.py`, `tests/test_clustering.py`, `notebooks/07_clustering_experiments.ipynb`, README.md. No config edits or new dependencies. Preserve Task 3.1 code and saved split.

### Implementation contracts
- `make_clustering_pipeline(k, random_state=RANDOM_STATE)`: unfitted sklearn Pipeline steps `scaler`, `model`; KMeans n_init=20, max_iter=300, algorithm='lloyd'.
- `safe_silhouette(X_scaled, labels)`: returns NaN for undefined label cardinality. `cluster_counts(labels,k)` includes empty clusters.
- `evaluate_candidate(data,split,k,seeds=(42,43,44))`: calls existing `iter_development_folds`; one row per fold, primary seed supplies predicted validation silhouette in training-scaled space, train/validation squared-distance inertia per row, occupancy and minimum cluster shares. Pairwise seed ARI uses same validation rows.
- `run_clustering_experiments(development_df,split,feature_sets=('A','B','C'),k_values=2..8)` returns fold-level table. `summarize_experiments(fold_results)` returns candidate-level table; unweighted fold mean/SD, min shares and occupancy, mean and worst ARI.
- `select_candidate(summary,feature_set='A')`: require every silhouette defined, all k occupied, min primary-seed train/validation share >=0.05, mean seed ARI >=0.80. Choose smallest eligible k within 0.02 of best mean silhouette in the same feature set; fail explicitly if no eligible candidate. Thresholds pragmatic, not universal. A stays primary; B/C sensitivity experiments, not cross-space silhouette ranking.
- `fit_development_clustering(data,split,k,random_state=42)`: exact development membership guard then refit all development rows. `cluster_profiles(pipeline,data,development_df)`: original-unit means for all B features (unused inputs are post-hoc), counts, shares, unique participants. `original_centroids(pipeline,feature_columns)`: inverse scaled centers in fitted feature order.

### Verification and evidence (provisional)
15 new tests passed, nine notebook cells ran. Temporary harness reused delivered preprocessing.py, reconstructed split from EDA algorithm and minimal validator stub. Versions Python 3.13.5, pandas 2.2.3, NumPy 2.3.5, sklearn 1.8.0. 782 development rows, 25 participants; 21 candidates × five folds × three seeds = 315 grid fits. No held-out evaluation or model persistence. Local actual split/validator/versions not available. Exact local fold assignment may differ; local values supersede.

feature_set  k  silhouette_mean  silhouette_sd  min_validation_share  seed_ari_mean  eligible
          A  2           0.2568         0.0812                0.2273         0.9933      True
          A  3           0.2524         0.0526                0.1392         0.9919      True
          A  4           0.2735         0.0730                0.0779         1.0000      True
          A  5           0.2566         0.0762                0.0380         0.9838     False
          A  6           0.2437         0.0623                0.0195         0.9186     False
          A  7           0.2416         0.0655                0.0064         0.9097     False
          A  8           0.2420         0.0638                0.0000         0.8679     False
          B  2           0.1836         0.0330                0.2278         0.9858      True
          B  3           0.1817         0.0330                0.1329         0.9868      True
          B  4           0.1910         0.0455                0.0886         0.9857      True
          B  5           0.1721         0.0418                0.0584         0.9344      True
          B  6           0.1484         0.0278                0.0566         0.7549     False
          B  7           0.1436         0.0445                0.0325         0.7248     False
          B  8           0.1225         0.0329                0.0065         0.6930     False
          C  2           0.2498         0.0243                0.3439         0.9966      True
          C  3           0.2561         0.0359                0.2013         0.9493      True
          C  4           0.2311         0.0244                0.1132         0.9960      True
          C  5           0.1970         0.0124                0.0519         0.9071      True
          C  6           0.1890         0.0158                0.0000         0.9343     False
          C  7           0.1889         0.0243                0.0065         0.8972     False
          C  8           0.1891         0.0173                0.0000         0.9199     False

All A/B/C selected k=2 provisionally. A k=4 silhouette 0.2735 vs k=2 0.2568 (within 0.02). Modest silhouette, not strong natural classes. A cluster 0: 405 days, 25 participants, mean steps 6817, sleep 79.59, stress 42.88; cluster 1: 377 days, 24 participants, 12796 steps, sleep 70.57, stress 27.72. Labels arbitrary. B/C compare within feature space. C stress is post-hoc (36.34 vs 34.62). No causal/diagnostic claims. Seed stability is not robustness across participant resamples.

Notebook writes `reports/clustering/`: fold_manifest.json (versions, CSV/split fingerprints, exact fold IDs, selection parameters); fold_metrics.csv, candidate_summary.csv, selection.json, profiles_A/B/C.csv, centroids_A/B/C.csv for eligible feature sets, candidate_metrics.png, primary_pca.png, primary_centroid_profiles.png, clustering_summary.md. Keep generated reports local; clear notebook outputs before Git. PCA only for visualization, fitted development only.

### Local verification and next action
Copy files into existing project. Run `python -m pytest tests/test_clustering.py -v`, full pytest, and run all notebook cells. Send pytest summary, clustering_summary.md, candidate_summary.csv, selection.json, optionally plots and private fold manifest or just versions/fold counts. Investigate discrepancies without changing split. Confirm interpretability/selection before marking Task 3.2 complete; then update report/context and proceed to 3.3 Isolation Forest. Persist final models only in 3.5; held-out evaluation in Milestone 4. Academic report v0.4 appends provisional experiments and three plots.


## 16. Task 3.2 local experiment verification — version 0.5 (2026-12-13)

**Authoritative local model selection: A=4, B=2, C=2.** All supplied experiment artifacts reviewed; local pytest result for Task 3.2 not supplied (do not assume it passed). Git status not confirmed. Temporary experiment in Section 15 remains historical only. No code change or re-running of selection is required.

### Evidence and reproducibility
User supplied `candidate_summary(1).csv`, `clustering_summary(1).md`, `fold_manifest(1).json`, `selection(1).json`, `primary_centroid_profiles.webp`, `primary_pca(1).png`. Local package versions: Python 3.13.1, NumPy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1. Dataset SHA-256 matched the earlier supplied CSV exactly. The exact local split JSON was not supplied; its manifest checksum is recorded but not independently verified. All 21 candidate rows were checked, all eligibility flags and A/B/C selections independently recomputed; no individual-fit rerun in local version.

- Dataset SHA-256: `e6a9c17ace968ae77f71d7b8ef8ef874bac42b716937fcc7f155464ce98b1445`
- Split SHA-256 (reported by manifest): `2d2d77e37f889135749d80e1638e02fa68dc23ea32beadb6bdc782c6b2d377f3`

Validation ID lists (local-only pseudonymous metadata; training IDs are all other development IDs):

| Fold | Validation IDs | Train rows | Validation rows |
|---|---|---:|---:|
| 1 | 10, 15, 17, 22, 24 | 623 | 159 |
| 2 | 1, 11, 26, 5, 9 | 628 | 154 |
| 3 | 16, 28, 29, 32, 4 | 625 | 157 |
| 4 | 13, 18, 21, 30, 31 | 628 | 154 |
| 5 | 20, 23, 33, 35, 6 | 624 | 158 |

All training and validation memberships disjoint, each fold 20/5 participants, union of validation IDs 25 participants exactly once, 782 total validation rows. Recomputed Fold 1 statistics match Task 3.1 local values exactly. Reproduced prior harness using scikit-learn 1.8.0 on the same data and sorted IDs: Fold 1 validation IDs 15,17,22,24,9 and Fold 2 IDs 1,10,11,26,5; folds 3–5 identical. Participants 9 and 10 have equal observation counts and swap fold membership. This directly explains the earlier scaler discrepancy; version/tie handling is a plausible cause, not isolated from other environment differences. Use the local manifest/environment for later comparisons; no split change.

### Local candidate results

| Feature set | k | Silhouette mean | Fold SD | Min train share | Min val share | Mean seed ARI | Eligible |
|---|---:|---:|---:|---:|---:|---:|---|
| A | 2 | 0.238711 | 0.067663 | 0.2930 | 0.2273 | 0.989937 | True |
| A | 3 | 0.248164 | 0.040048 | 0.2389 | 0.1392 | 0.978758 | True |
| A | 4 | 0.279129 | 0.071104 | 0.1782 | 0.1169 | 1.000000 | True |
| A | 5 | 0.267402 | 0.072944 | 0.0494 | 0.0380 | 0.976879 | False |
| A | 6 | 0.243115 | 0.060811 | 0.0717 | 0.0316 | 0.892581 | False |
| A | 7 | 0.252122 | 0.055220 | 0.0382 | 0.0064 | 0.933324 | False |
| A | 8 | 0.247671 | 0.051330 | 0.0382 | 0.0063 | 0.880597 | False |
| B | 2 | 0.188074 | 0.039181 | 0.2946 | 0.2278 | 0.989120 | True |
| B | 3 | 0.179703 | 0.029277 | 0.2627 | 0.1329 | 0.988951 | True |
| B | 4 | 0.185433 | 0.048208 | 0.2070 | 0.0886 | 0.979321 | True |
| B | 5 | 0.172673 | 0.040390 | 0.1330 | 0.0633 | 0.840212 | True |
| B | 6 | 0.154819 | 0.028422 | 0.1003 | 0.0455 | 0.678466 | False |
| B | 7 | 0.143861 | 0.045609 | 0.0637 | 0.0325 | 0.692407 | False |
| B | 8 | 0.129112 | 0.028862 | 0.0770 | 0.0191 | 0.637047 | False |
| C | 2 | 0.249272 | 0.030238 | 0.4140 | 0.3439 | 0.996612 | True |
| C | 3 | 0.257404 | 0.032269 | 0.3050 | 0.2038 | 0.992506 | True |
| C | 4 | 0.231268 | 0.019914 | 0.1895 | 0.1169 | 0.993492 | True |
| C | 5 | 0.190324 | 0.026024 | 0.1146 | 0.0519 | 0.918771 | True |
| C | 6 | 0.185023 | 0.020876 | 0.0780 | 0.0000 | 0.914355 | False |
| C | 7 | 0.195894 | 0.028487 | 0.0626 | 0.0000 | 0.854705 | False |
| C | 8 | 0.189141 | 0.028312 | 0.0385 | 0.0000 | 0.935105 | False |

A best eligible silhouette 0.279129 at k=4; lower tolerance boundary 0.259129, k=2 (0.238711) and k=3 (0.248164) fail tolerance, k=5 fails share. All three seeds agree across all validation folds for A k=4 (mean and worst ARI 1). B k=2 silhouette 0.188074, ARI 0.989120; C k=2 silhouette 0.249272, ARI 0.996612. C k=3 score 0.257404 is within 0.02 of k=2. Selection heuristics unchanged, no claim of statistical equivalence or superiority across feature spaces.

### Local development refit profiles
Model A k=4, primary seed 42. Labels arbitrary and valid only with the corresponding fitted pipeline; descriptive names not diagnostic.

| Cluster | Days | Share | Participants | Steps mean | Sleep mean | Stress mean | Anxiety mean | Deep sleep min | Active ratio |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 177 | 22.63% | 21 | 9873.6780 | 76.2260 | 72.3616 | 62.1186 | 74.8644 | 0.3834 |
| 1 | 252 | 32.23% | 23 | 5731.8611 | 80.8135 | 26.2302 | 26.4048 | 87.3254 | 0.3235 |
| 2 | 169 | 21.61% | 21 | 9132.6095 | 63.8402 | 27.1834 | 33.1420 | 60.4970 | 0.3590 |
| 3 | 184 | 23.53% | 17 | 15486.2174 | 77.1304 | 20.6739 | 26.4728 | 70.7989 | 0.4736 |

0 high stress, average steps/sleep; 1 lower activity, higher sleep, lower stress; 2 lower sleep, near-average activity, lower stress; 3 higher activity, near-average/slightly higher sleep, lower stress. All four contain ≥169 observations and ≥17 participants. PCA PC1=36.9%, PC2=33.2%; overlap of green/red (2/3) in 2D; 29.9% variance omitted. KMeans trained in full standardized feature space. Silhouette modest, avoid claiming discrete natural types.

B profiles: cluster 0 294 days (23 participants), steps 11051.6633, sleep 72.0850, stress 58.2143, anxiety 61.4354, deep sleep 62.8095, active ratio 0.3913; cluster 1 488 days (24 participants), steps 8884.7459, sleep 77.1414, stress 21.9283, anxiety 20.6127, deep sleep 82.0533, active ratio 0.3733.
C profiles: cluster 0 433 days (24 participants), steps 6353.8684, sleep 77.0970, stress 36.3372, anxiety 34.3857, deep sleep 83.5866, active ratio 0.3180; cluster 1 349 days (23 participants), steps 13850.2006, sleep 72.9370, stress 34.6189, anxiety 37.9140, deep sleep 63.9398, active ratio 0.4570. Stress/anxiety post-hoc only in C; small stress contrast consistent with weak pooled association, not causal/predictive evidence.

### Next task and closure
Confirm `python -m pytest tests/test_clustering.py -v` and full suite (previous temporary tests 15 passed, local not yet confirmed). Local experiments complete; do not redo clustering unless a test or data issue is reported. Then Task 3.3: implement Isolation Forest population unusual-day scoring in `src/anomaly_detection.py`, development-only selection and participant-disjoint validation, no clinical labels. Reuse verified preprocessing and exact split/folds. Establish anomaly score direction and threshold interpretation; contamination is not actual anomaly prevalence. Plan controlled synthetic anomaly evaluation in Milestone 4; no held-out data during selection. Model A remains primary and B/C comparison feature sets. No model persistence until Task 3.5. Keep reports and manifest local; save local package versions and compare fold membership in future notebooks. Update both living files after each verified task. Academic report v0.5 appends local evidence and actual plots, explicitly superseding provisional selection.


## 17. Task 3.3 — Isolation Forest implementation (v0.6, 2026-12-13)

**Latest checkpoint supersedes older pending-status statements:** user confirmed all local pytest cases passed for Task 3.2. Task 3.2 closed; A=4/B=2/C=2 authoritative clustering selection. Git commit not confirmed. Task 3.3 implemented and temporary experiments complete; local integration pending. Next task after review is 3.4 personal baseline (median/MAD, strictly earlier eligible days).

### Implementation and integration
Copy `src/anomaly_detection.py`, `tests/test_anomaly_detection.py`, `notebooks/08_anomaly_experiments.ipynb` from `SomaMind_Task3_3_Implementation.zip`. No config changes or new direct dependencies (SciPy and threadpoolctl already dependencies of sklearn). Existing `data/processed/daily_observations.csv`, `participant_split.json`, `reports/clustering/fold_manifest.json` and `selection.json` required. `load_fold_manifest(path, split_path)` verifies original split bytes against recorded hash; `manifest_folds(data, split, manifest)` verifies dataset hash, exact membership, disjoint train/validation groups, row counts, five-fold validation coverage and excludes held-out IDs. Use original local fold memberships, not newly generated GroupKFold; prior equal-size tie discrepancy is avoided. If hash mismatch, investigate instead of bypassing or recreating split.

### Module interfaces and decisions
- `make_anomaly_pipeline(contamination=PRIMARY_CONTAMINATION, random_state=RANDOM_STATE)` returns fresh Pipeline with `scaler`, `model` (IsolationForest). N_ESTIMATORS=200, MAX_SAMPLES=256, max_features=1.0, bootstrap=False, n_jobs=1, SEEDS=(42,43,44), CONTAMINATIONS=(0.02,0.05,0.10), PRIMARY_CONTAMINATION=0.05. Model A remains primary, B/C comparisons. Scaling consistent with KMeans pipeline, not intrinsically required by IF.
- `score_observations(pipeline,X)` -> DataFrame aligned to X index with `anomaly_score=-score_samples` (higher more unusual), `decision_function=score_samples-offset_`, `is_anomaly=decision_function<0`. Scores not probabilities or diagnoses. `threshold_from_training_scores(scores, contamination)` -> `-np.percentile(-scores,100*c)`; `flag_scores(scores,threshold)` strict greater than. Contamination only changes cutoff, not ranking for fixed forest. Fit once per fold/seed, reuse for three thresholds.
- `flag_jaccard(a,b)` -> intersection/union, NaN if both sets empty. `evaluate_anomaly_candidate_grid(data,split,manifest,contaminations=CONTAMINATIONS,seeds=SEEDS)` -> one row per fold/threshold, primary seed flag metrics, mean pairwise validation Spearman and Jaccard, defined pair counts. `run_anomaly_experiments(development_df,split,manifest)` -> 45 fold/threshold rows for A/B/C (45 forest fits; 135 threshold/seed evaluations). `summarize_anomaly_experiments(fold_results)` -> nine candidate rows incl pooled primary-seed validation flag count/rate, equal-fold mean rates and SD, mean seed agreement. `fit_development_anomaly(data,split,contamination=PRIMARY_CONTAMINATION,random_state=RANDOM_STATE)` refits development only.
- A/5% provisional operational setting chosen a priori, not optimized or estimated anomaly prevalence. Controlled synthetic anomaly injection and simple statistical baseline comparison in Task 4.2; freeze model/threshold using development evidence before held-out evaluation. Preserve valid extremes and consider coverage sensitivity. No models persisted until 3.5; no held-out scoring.

### Temporary experiment evidence
Actual uploaded CSV SHA-256 matches manifest; exact local validation IDs from §16 used; reconstructed split JSON and matching temporary manifest hash (actual local split bytes unavailable), actual prior preprocessing/clustering modules, minimal validator stub. Python 3.13.5, numpy 2.3.5, pandas 2.2.3, sklearn 1.8.0, scipy 1.17.0. All 18 new tests passed, all nine code cells executed. Local versions/results take precedence.

| feature_set   |   contamination |   folds |   train_flag_rate_mean |   validation_flag_rate_mean |   validation_flag_rate_sd |   validation_flag_count |   validation_rows |   seed_spearman_mean |   seed_spearman_defined_pairs |   seed_jaccard_mean |   seed_jaccard_defined_pairs |   validation_flag_rate_pooled |
|:--------------|----------------:|--------:|-----------------------:|----------------------------:|--------------------------:|------------------------:|------------------:|---------------------:|------------------------------:|--------------------:|-----------------------------:|------------------------------:|
| A             |            0.02 |       5 |               0.02078  |                    0.039359 |                  0.036179 |                      31 |               782 |             0.980808 |                            15 |            0.668211 |                           14 |                      0.039642 |
| A             |            0.05 |       5 |               0.051151 |                    0.079893 |                  0.068923 |                      63 |               782 |             0.980808 |                            15 |            0.865326 |                           15 |                      0.080563 |
| A             |            0.1  |       5 |               0.100704 |                    0.134669 |                  0.079196 |                     106 |               782 |             0.980808 |                            15 |            0.788204 |                           15 |                      0.13555  |
| B             |            0.02 |       5 |               0.02078  |                    0.032907 |                  0.038499 |                      26 |               782 |             0.978974 |                            15 |            0.62549  |                           15 |                      0.033248 |
| B             |            0.05 |       5 |               0.051151 |                    0.078579 |                  0.07466  |                      62 |               782 |             0.978974 |                            15 |            0.758425 |                           15 |                      0.079284 |
| B             |            0.1  |       5 |               0.100704 |                    0.135847 |                  0.100277 |                     107 |               782 |             0.978974 |                            15 |            0.793277 |                           15 |                      0.136829 |
| C             |            0.02 |       5 |               0.02078  |                    0.026764 |                  0.012138 |                      21 |               782 |             0.980819 |                            15 |            0.742222 |                           15 |                      0.026854 |
| C             |            0.05 |       5 |               0.051151 |                    0.062389 |                  0.029697 |                      49 |               782 |             0.980819 |                            15 |            0.744688 |                           15 |                      0.06266  |
| C             |            0.1  |       5 |               0.100704 |                    0.123683 |                  0.082997 |                      97 |               782 |             0.980819 |                            15 |            0.782231 |                           15 |                      0.124041 |

Development refits (in-sample):

| feature_set   |   threshold |   observations |   flagged |   flag_rate |   participants_flagged |
|:--------------|------------:|---------------:|----------:|------------:|-----------------------:|
| A             |    0.57851  |            782 |        40 |    0.051151 |                     11 |
| B             |    0.551513 |            782 |        40 |    0.051151 |                     13 |
| C             |    0.558237 |            782 |        40 |    0.051151 |                     17 |

K-Means comparison, A k=4 refit:

|   cluster |   observations |   flagged |   flag_rate |   mean_score |   daily_steps |   sleep_score |   stress_score |
|----------:|---------------:|----------:|------------:|-------------:|--------------:|--------------:|---------------:|
|         0 |            177 |        16 |    0.090395 |     0.490802 |       9873.68 |       76.226  |        72.3616 |
|         1 |            252 |         0 |    0        |     0.452717 |       5731.86 |       80.8135 |        26.2302 |
|         2 |            169 |        14 |    0.08284  |     0.479649 |       9132.61 |       63.8402 |        27.1834 |
|         3 |            184 |        10 |    0.054348 |     0.470938 |      15486.2  |       77.1304 |        20.6739 |

Fold 1 A/5% cutoff 0.5721724512; training flags 32/623, validation flags 28/159. A/5% overall 63/782 out-of-fold flags; refit 40/782 (11 participants). Flagged vs unflagged means: steps 15432.075 vs 9390.380, sleep 65.975 vs 75.740, stress 57.350 vs 34.396, recorded minutes 861.775 vs 760.340. Descriptive only, no true labels. Seed rank stability is not accuracy or sample robustness. Cluster labels arbitrary; refit means matched local A profiles.

### Notebook and reports
Nine executable cells: imports; verified dataset/split/manifest; first fold score demo; candidate grid; sensitivity plots; provisional selection/refits; score distribution/quality; KMeans comparison; save reports. `reports/anomaly/`: `candidate_summary.csv`, `fold_metrics.csv`, `selection.json`, `refit_summary.csv`, `quality_summary.csv`, `cluster_comparison.csv`, `development_scores_A.csv`, `flagged_days_A.csv`, `fold_manifest.json`, `candidate_metrics.png`, `primary_score_distribution.png`, `cluster_flag_rates.png`, `anomaly_summary.md`. Keep reports and all participant data local, ignore directory in Git, clear notebook outputs.

### Next action
Run `python -m pytest tests/test_anomaly_detection.py -v`, full suite, then all cells locally. Send pytest confirmation, anomaly_summary.md, candidate_summary.csv, selection.json, refit_summary.csv, cluster_comparison.csv and optional plots; retain private participant-level CSV and manifest locally. Check exact fold membership, threshold/flag monotonicity, all nine candidates and interpretation. Update report/context with local results, close 3.3 and proceed 3.4. Academic report v0.6 includes provisional findings and Figures 16–18. References: Liu, Ting, Zhou (2008) DOI 10.1109/ICDM.2008.17; sklearn IsolationForest API.

## 18. Task 3.3 — Local verification and closure (v0.7, 2026-12-13)

**Authoritative checkpoint:** user confirmed all pytest cases passed. Task 3.3 locally completed. Uploaded `anomaly_summary.md`, `candidate_summary(2).csv`, `selection(2).json`, `refit_summary.csv`, `cluster_comparison.csv`, `candidate_metrics.png`, `primary_score_distribution.png`, `cluster_flag_rates.png`. All aggregate results reproduce Section 17 provisional results to the reported precision. Local Git commit not confirmed. No local individual fit logs, Task 3.3 manifest or pytest log supplied; exact fold reuse and pass status user-reported. Independent aggregate consistency checks passed (nine unique candidates, five folds, 782 validation rows each, count/rate equality, threshold monotonicity, identical seed rank correlation across thresholds, refit and cluster totals, configuration). Do not claim independent local retraining.

Local versions: Python 3.13.1, NumPy 2.5.5, pandas 3.1.1, sklearn 1.9.1, SciPy 1.18.1. Report confirms 45 forest fits, 135 threshold/seed evaluations, exact Task 3.2 folds, no held-out scoring. Keep existing split/manifest. No model persistence yet.

### Authoritative local candidate metrics

| Set | Contam. | Flags/782 | Pooled rate | Mean fold rate | Fold SD | Seed Spearman | Seed Jaccard | Defined Jaccard pairs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 0.02 | 31 | 0.039642 | 0.039359 | 0.036179 | 0.980808 | 0.668211 | 14 |
| A | 0.05 | 63 | 0.080563 | 0.079893 | 0.068923 | 0.980808 | 0.865326 | 15 |
| A | 0.10 | 106 | 0.135550 | 0.134669 | 0.079196 | 0.980808 | 0.788204 | 15 |
| B | 0.02 | 26 | 0.033248 | 0.032907 | 0.038499 | 0.978974 | 0.625490 | 15 |
| B | 0.05 | 62 | 0.079284 | 0.078579 | 0.074660 | 0.978974 | 0.758425 | 15 |
| B | 0.10 | 107 | 0.136829 | 0.135847 | 0.100277 | 0.978974 | 0.793277 | 15 |
| C | 0.02 | 21 | 0.026854 | 0.026764 | 0.012138 | 0.980819 | 0.742222 | 15 |
| C | 0.05 | 49 | 0.062660 | 0.062389 | 0.029697 | 0.980819 | 0.744688 | 15 |
| C | 0.10 | 97 | 0.124041 | 0.123683 | 0.082997 | 0.980819 | 0.782231 | 15 |

All 15 rank pairs defined per candidate. A/2% has one empty/empty undefined Jaccard; other candidates all 15. Pooled flag rate > contamination for all nine. A/5% highest mean Jaccard 0.865326 but not accuracy evidence; threshold predefined operational choice, not estimated true anomaly prevalence. A primary, B/C comparison. Score = negative sklearn score_samples; flag strictly score > -offset_.

### Development refit (in sample)

| Set | Threshold | Flagged | Flagged participants |
|---|---:|---:|---:|
| A | 0.578509812371 | 40/782 | 11 |
| B | 0.551512608393 | 40/782 | 13 |
| C | 0.558236910029 | 40/782 | 17 |

A refit 40/782 (5.12%) versus OOF 63/782 (8.06%); 11/25 participants flagged in refit. B/C same count does not imply same identities. Local `reports/anomaly/selection.json` primary_feature_set=A, contamination=0.05, random_state=42, n_estimators=200, max_samples=256, selection_basis="predefined operational starting point; no anomaly ground truth".

| Cluster | Days | Flags | Flag rate | Mean score |
|---|---:|---:|---:|---:|
| 0 | 177 | 16 | 0.090395 | 0.490802 |
| 1 | 252 | 0 | 0.000000 | 0.452717 |
| 2 | 169 | 14 | 0.082840 | 0.479649 |
| 3 | 184 | 10 | 0.054348 | 0.470938 |

Cluster profiles identical to local Task 3.2. Cluster 1 zero flags in refit only; no health interpretation. Quality means (unflagged vs flagged): steps 9390.380 vs 15432.075; sleep 75.740 vs 65.975; stress 34.396 vs 57.350; activity recorded minutes 760.340 vs 861.775; step record count 266.620 vs 362.575; step span hours 21.656 vs 22.027. About 101.44 additional recorded minutes in flagged subset; recording completeness may affect step totals. No causal/diagnostic interpretation. Figures 19–21 in report v0.7 are actual local plots.

### Next task 3.4 — Personal historical baseline

Implement `src/personal_baseline.py`, synthetic pytest tests and `notebooks/09_personal_baseline_experiments.ipynb` (proposed filename). Use only eligible dates strictly earlier than the target for the same participant, no future/current-day leakage. Initially Model A features; compute per-feature historical median and median absolute deviation, robust deviations with explicit zero-MAD policy (do not divide by zero or silently pretend deviation absent), direction and minimum history availability. Existing `MIN_PERSONAL_HISTORY_DAYS=14` is prior eligible observations, not necessarily consecutive calendar days. Window length, recency/gap policy and thresholds to be defined explicitly before experiments; compare 7/14/30 histories on development participants and report limitations. No held-out scoring during development. Later Task 4.3 will evaluate personal baseline chronologically. Preserve distinction between unusual relative to population and unusual relative to person. Do not equate unusual with unhealthy. Reuse existing processed schema and split, keep sensitive outputs local. Update both living files after implementation and again after verified local results. Task 3.5 persists selected population pipelines; final threshold accuracy evaluation remains Task 4.2, with development selection before held-out evaluation.


## 19. Task 3.4 — Personal historical baseline (v0.8)

**Latest checkpoint:** user confirmed all previous code committed to Git. Task 3.3 closed. Task 3.4 implemented and temporary experiments verified; local tests and notebook pending. Next Task 3.5 after review.

### Implementation
Copy `src/personal_baseline.py`, `tests/test_personal_baseline.py`, `notebooks/09_personal_baseline_experiments.ipynb` from `SomaMind_Task3_4_Implementation.zip`. No config changes or new dependencies. Existing `MIN_PERSONAL_HISTORY_DAYS=14`, `BASIC_FEATURES`, `KEY_COLUMNS`; existing processed CSV and saved split, exact clustering fold manifest and anomaly selection required. Do not regenerate saved split silently.

- `BaselineConfig(min_history=14,max_history=30,lookback_days=60,threshold=3.5)` frozen and validates parameters. `MAD_SCALE=1.4826`, `HISTORY_REQUIREMENTS=(7,14,30)`, `LOOKBACK_DAYS=(30,60,90)`. Primary features Model A. No fitted population parameters, no global scaling.
- `select_history(rows, participant_id, date, config=BaselineConfig(), features=tuple(BASIC_FEATURES))` selects same participant, dates in [date−lookback,date), sorted, tail max_history. Requires valid participant/date and features. No imputed days.
- `robust_deviation(value,history,threshold=3.5)` returns `(median,raw_mad,robust_z,nullable_flag,status,direction)`. z=(value−median)/(1.4826*MAD); flag iff abs(z)>threshold. Zero MAD match: score 0 by convention, False, `zero_mad_match`; changed: NaN and pd.NA, `zero_mad_change`; positive MAD: `scored`. Preserve direction and original-unit difference. No epsilon.
- `score_personal_day(current,history,config,features)` single-day scoring; `score_personal_history(rows,config,features)` sorted walk-forward scoring, long table one feature per participant/day. Columns: participant_id,date,feature,value,history_count,history_first_date,history_last_date,days_since_last,median,mad,difference,robust_z,direction,status,is_personal_deviation (nullable boolean). `insufficient_history` leaves statistics and flag unavailable. `days_since_last` nullable Int64.
- `summarize_personal_days(scores)` one row per participant/date: history_count,days_since_last,assessed_features,flagged_features,total_features,status,personal_flag (nullable Boolean). Any flag => True; all assessed and no flags => False; otherwise NA (`indeterminate` or `insufficient_history`).
- `compare_history_settings(rows,configs)` reports ready days/participants, fully assessed days, decided days, flagged days, flag_rate_decided, indeterminate_ready_days for each config. 7/14/30 prior minimum with 60-day window; 30/60/90-day window with minimum14; max30 held fixed. No selection using held-out.

### Preliminary development evidence
24 new unit tests passed; all 9 notebook cells executed. Uploaded CSV, exact Task 3.2 local fold memberships, reconstructed split and temporary validator stub. Temp Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, sklearn 1.8.0, scipy 1.17.0. Local results take precedence. No held-out scoring.

# Task 3.4 — Personal baseline development experiments
Versions: {'python': '3.13.5', 'numpy': '2.3.5', 'pandas': '2.2.3', 'scikit_learn': '1.8.0', 'scipy': '1.17.0'}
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

### Integration and next steps
Notebook `09_personal_baseline_experiments.ipynb` saves `reports/personal_baseline/`: history_sensitivity.csv, feature_summary.csv, population_comparison.csv, participant_summary.csv, personal_feature_scores.csv, personal_daily_scores.csv, combined_oof_scores.csv, selection.json (config, features, MAD scale, zero-MAD policy, hashes and versions), personal_baseline_summary.md, history_sensitivity.png, population_comparison.png, personal_timeline.png. Keep all local pending privacy/reuse review; timeline sensitive even without ID. Notebook compares personal results with Model A 5% Isolation Forest OOF flags using exact Task 3.2 folds and Task 3.3 selection; join by participant/date. No models persisted.
Run `python -m pytest tests/test_personal_baseline.py -v`, full suite, Run All. Share summary, aggregate sensitivity/feature/comparison CSVs, selection.json, aggregate plots and pytest confirmation. Do not share participant-level scores unless specifically needed. Commit after local validation. Update living docs again. Task 3.5 persists selected population pipelines (A k=4; A 5% provisional) and baseline config metadata; no personal fitted model. Task 4.3 evaluates chronological history and threshold sensitivity and controlled perturbations before held-out scoring. Avoid tuning on held-out data or claiming medical validity.


## 20. Task 3.4 local verification (v0.9) — authoritative checkpoint

User confirmed all pytest cases passed. All reported aggregates reproduce preliminary Section 19. No local rerun claimed. Prior code through Task 3.3 committed; Task 3.4 commit pending confirmation.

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


### Selection metadata (local)

```json
{
  "versions": {
    "python": "3.13.1",
    "numpy": "2.5.5",
    "pandas": "3.1.1",
    "scikit_learn": "1.9.1",
    "scipy": "1.18.1"
  },
  "dataset_sha256": "e6a9c17ace968ae77f71d7b8ef8ef874bac42b716937fcc7f155464ce98b1445",
  "split_sha256": "2d2d77e37f889135749d80e1638e02fa68dc23ea32beadb6bdc782c6b2d377f3",
  "fold_manifest_sha256": "4af285e8374ed63d325d66799c5dd90f11468973e14065da06502bc43db95bcb",
  "config": {
    "min_history": 14,
    "max_history": 30,
    "lookback_days": 60,
    "threshold": 3.5
  },
  "features": [
    "daily_steps",
    "sleep_score",
    "stress_score"
  ],
  "scale": 1.4826,
  "zero_mad_policy": "equal: score 0, not flagged; changed: undefined, flag unavailable",
  "selection_basis": "predefined operational starting point; development sensitivity only",
  "population_comparison": {
    "primary_feature_set": "A",
    "contamination": 0.05,
    "random_state": 42,
    "n_estimators": 200,
    "max_samples": 256,
    "selection_basis": "predefined operational starting point; no anomaly ground truth"
  }
}
```

Independent aggregate arithmetic checks passed; dataset and fold manifest hashes match earlier uploaded CSV and manifest; split hash agrees with manifest, original split file not independently hashed. At min7, 594 fully assessed versus 595 determinate (one positive flag despite unavailable feature). Primary 422/782 determinate, 37 flagged, 385 unflagged, 355 insufficient, 5 indeterminate. Population-only 20, personal-only 26, both 11, neither 365 among comparable days; 32 population flags among 360 personal-unavailable days. OOF population comparison is participant-disjoint, not time-disjoint. Timeline band median +/- 3.5*1.4826*MAD can extend below zero or beyond score ranges; clip visual display only to feasible domains, not scoring. Wide band reflects large historical variability, not uncertainty/confidence interval. Keep individual timeline private; two local aggregate plots appended to report.

### Resume at Task 3.5
Implement src/train.py and tests, use exact existing split and local selections (clustering A=4, anomaly A/0.05 provisional, personal config above). Refit population pipelines on development only, persist clustering_pipeline.joblib, anomaly_pipeline.joblib, model_metadata.json; personal baseline has no fitted model, persist config/feature order/zero-MAD policy. Record dataset/split/manifest fingerprints, package versions, settings, cluster profiles and score cutoff, artifact hashes; verify round-trip predictions on development examples, no held-out predictions. Only load trusted local joblib files. Task 4.1–4.3 perform evaluation with development selection before held-out assessment; if configuration changes, regenerate artifacts with documented provenance. Task 3.4 commit confirmation still open, not a blocker. Update both living files after next verified task.


## 21. Task 3.5 — Training and persistence (v0.10; local verification pending)

User confirmed all code through Task 3.4 is committed. Task 3.5 adds `src/train.py`, `src/inference.py`, `tests/test_model_persistence.py`, `notebooks/10_model_persistence_validation.ipynb`; archive `SomaMind_Task3_5_Implementation.zip`. No earlier code changes; `MODELS_DIR = PROJECT_ROOT / "models"` must exist in config (already established).

### Contracts and provenance
- `TrainingPlan(k, contamination, random_state, personal: BaselineConfig)`; approved checkpoint A k=4, contamination .05, seed42, baseline min14/max30/lookback60/threshold3.5. `load_training_plan(reports_dir,dataset_path,split_path,data,split)` returns plan and source hashes. Reads original local clustering `selection.json` (mapping A:4,B:2,C:2), `candidate_summary.csv` (21 configurations, verify selected k using existing `select_candidate`), `fold_manifest.json`, anomaly `selection.json`, personal_baseline `selection.json`. Checks exact fold membership, dataset/split/manifest digests from personal selection, feature order, MAD scale, zero-MAD policy, population comparison equality. Pin checkpoint; future changes require explicit evaluation decisions. Do not repair local mismatched fingerprints silently.
- `fit_population_models(development_df,split,plan)` returns FeatureData, fitted clustering pipeline and anomaly pipeline. Existing fit guards reject held-out rows. `descriptive_cluster_label(z)` uses centroid contrast with abs(z)>=.5, not ID; labels in feature order activity, sleep score, stress. `train_and_save(dataset_path=PROCESSED_DATA_FILE,split_path=PARTICIPANT_SPLIT_FILE,reports_dir=REPORTS_DIR,models_dir=MODELS_DIR)` validates, fits development only, records aggregate metadata, stages joblib files, loads and checks predictions on 782 development rows, then publishes files individually with metadata last; returns metadata. Stop concurrent readers; interrupted publication can be detected by digest mismatch and repaired by rerunning training. No multi-file transaction.
- Model files `models/clustering_pipeline.joblib`, `models/anomaly_pipeline.joblib`, `models/model_metadata.json`. Metadata schema 1: creation UTC, versions, feature_set A and ordered feature_columns, training partition/counts/dataset & split hashes/held_out_scored false, source_sha256, clustering parameters/profiles/original_centroids/label_rule, anomaly parameters/threshold/flags/provisional, personal_baseline config/features/scale/zero-MAD policy/provisional, artifacts filenames/hashes, round_trip counts/equality/max differences. No participant-level IDs in metadata.
- `ModelArtifacts(clustering,anomaly,metadata,baseline_config)`. `load_model_artifacts(models_dir=MODELS_DIR)` checks schema, feature order, exact Python/NumPy/pandas/sklearn/SciPy/joblib versions, baseline policy, hashes of both files before unpickling, estimator types and fitted state, training dimensions, params, centroids and threshold. Joblib/pickle may execute arbitrary code; only load trusted self-generated artifacts. Hashes are integrity checks, not authentication. Retrain in the target environment rather than loading incompatible serialized models.
- `analyze_observation(current_observation, personal_history, model_artifacts)` accepts current mapping/Series with participant_id string, date (calendar date), daily_steps, sleep_score, stress_score; historical eligible DataFrame with same fields and normalized timezone-naive datetime date, or None for cold start. `empty_history()` supplies typed empty DataFrame. Extra fields ignored; requires upstream eligibility/coverage/ambiguity verification, not performed by this minimal inference API. Delegates range, key and chronology validation to personal scorer. Result dict keys: participant_id, date (Timestamp), cluster, cluster_label, population_anomaly_score, population_decision_function, population_threshold, population_flag (bool), personal_status, personal_flag (True/False/None), history_count, personal_features (DataFrame). Not directly JSON serializable. No fits or writes in inference.

### Temporary integration results (not local verification)
{
  "training": {
    "partition": "development_only",
    "observations": 782,
    "participants": 25,
    "held_out_observations": 268,
    "held_out_participants": 7,
    "held_out_scored": false,
    "dataset_sha256": "e6a9c17ace968ae77f71d7b8ef8ef874bac42b716937fcc7f155464ce98b1445",
    "split_sha256": "2a1abd9040256e0f49b7b4735f401c39d658cc85700b5b617aa50210da1e03fa"
  },
  "versions": {
    "python": "3.13.5",
    "numpy": "2.3.5",
    "pandas": "2.2.3",
    "scikit_learn": "1.8.0",
    "scipy": "1.17.0",
    "joblib": "1.5.3"
  },
  "round_trip": {
    "development_rows": 782,
    "cluster_labels_equal": true,
    "anomaly_flags_equal": true,
    "max_score_difference": 0.0,
    "max_decision_difference": 0.0
  },
  "cluster_counts": [
    177,
    252,
    169,
    184
  ],
  "anomaly_threshold": 0.5785098123711094,
  "anomaly_flags": 40,
  "repeat_load_equal": true,
  "fictional_inference_passed": true,
  "held_out_scored": false
}

Fictional combined inference: current 3000 steps, sleep76, stress72 on 2026-01-20; 14 prior days from Jan1 with steps 8000+200*i, sleep75+i%5, stress25+i%7. Cluster0 higher stress, score .5154904368804843, threshold .5785098123711094, population_flag false. Cold start insufficient_history/None; warm start flagged/True, history_count14. Feature medians 9300,77,28; MAD 700,1,2; robust z −6.070417,−.674491,14.838797. No real participant measurements used for demo.

21 synthetic tests passed (fixture stubs full CSV validator); all six notebook code cells executed against actual uploaded CSV in temporary environment. Original local split bytes and full validator unavailable: reconstructed membership-identical split, updated hashes only in temporary test fixtures, minimal validator stub. Real local source files must remain unchanged. Runtime versions differ; user local results take precedence. No held-out scoring or accuracy claims.

### Local completion instructions
Copy archive files. From repository root run `python -m pytest tests/test_model_persistence.py -v`, full suite, `python -m src.train`, then Run All `10_model_persistence_validation.ipynb`. Notebook verifies provenance, metadata counts and reload equality, scores development only, fictional cold/warm example; writes `reports/training/training_summary.md`, `training_verification.json`, `inference_examples.json`. Share aggregate files and pytest confirmation; optionally metadata, never serialized models. Keep models/ and reports/training/ local; clear notebook outputs before Git commit. Update both living docs after local verification; then Task 4.1 clustering evaluation. Finalize decisions on development evidence for Tasks 4.1–4.3 before evaluating held-out data, including controlled injected anomalies, simple baseline comparisons, coverage sensitivity, chronological personal sensitivity.


## 22. Task 3.5 — Local verification and Milestone 3 closure (v0.11)

User confirmed all tests passed; exact count and Task 3.5 Git commit not yet confirmed. Local training and notebook verification complete. Actual local metadata and verification files agree. Retain all earlier implementation interfaces. Do not retrain unnecessarily.

### Authoritative local verification
```json
{
  "training": {
    "partition": "development_only",
    "observations": 782,
    "participants": 25,
    "held_out_observations": 268,
    "held_out_participants": 7,
    "held_out_scored": false,
    "dataset_sha256": "e6a9c17ace968ae77f71d7b8ef8ef874bac42b716937fcc7f155464ce98b1445",
    "split_sha256": "2d2d77e37f889135749d80e1638e02fa68dc23ea32beadb6bdc782c6b2d377f3"
  },
  "versions": {
    "python": "3.13.1",
    "numpy": "2.5.4",
    "pandas": "3.1.1",
    "scikit_learn": "1.9.1",
    "scipy": "1.18.1",
    "joblib": "1.6.0"
  },
  "round_trip": {
    "development_rows": 782,
    "cluster_labels_equal": true,
    "anomaly_flags_equal": true,
    "max_score_difference": 0.0,
    "max_decision_difference": 0.0
  },
  "cluster_counts": [
    177,
    252,
    169,
    184
  ],
  "anomaly_threshold": 0.5785098123711094,
  "anomaly_flags": 40,
  "repeat_load_equal": true,
  "fictional_inference_passed": true,
  "held_out_scored": false
}
```

### Local inference demonstration
```json
{
  "fictional": true,
  "cold_start": {
    "participant_id": "fictional_demo",
    "date": "2026-01-20 00:00:00",
    "cluster": 0,
    "cluster_label": "Higher stress days",
    "population_anomaly_score": 0.5154904368804843,
    "population_decision_function": 0.06301937549062508,
    "population_threshold": 0.5785098123711094,
    "population_flag": false,
    "personal_status": "insufficient_history",
    "personal_flag": null,
    "history_count": 0
  },
  "with_history": {
    "participant_id": "fictional_demo",
    "date": "2026-01-20 00:00:00",
    "cluster": 0,
    "cluster_label": "Higher stress days",
    "population_anomaly_score": 0.5154904368804843,
    "population_decision_function": 0.06301937549062508,
    "population_threshold": 0.5785098123711094,
    "population_flag": false,
    "personal_status": "flagged",
    "personal_flag": true,
    "history_count": 14
  }
}
```

Local example JSON verifies day-level flags and identical population outputs; feature-level robust scores are not exported by this JSON and remain temporary example evidence in Section 21.

### Provenance and artifact metadata
```json
{
  "schema_version": 1,
  "created_utc": "2026-12-13T20:22:50.559158+00:00",
  "versions": {
    "python": "3.13.1",
    "numpy": "2.5.4",
    "pandas": "3.1.1",
    "scikit_learn": "1.9.1",
    "scipy": "1.18.1",
    "joblib": "1.6.0"
  },
  "feature_set": "A",
  "feature_columns": [
    "daily_steps",
    "sleep_score",
    "stress_score"
  ],
  "training": {
    "partition": "development_only",
    "observations": 782,
    "participants": 25,
    "held_out_observations": 268,
    "held_out_participants": 7,
    "held_out_scored": false,
    "dataset_sha256": "e6a9c17ace968ae77f71d7b8ef8ef874bac42b716937fcc7f155464ce98b1445",
    "split_sha256": "2d2d77e37f889135749d80e1638e02fa68dc23ea32beadb6bdc782c6b2d377f3"
  },
  "source_sha256": {
    "clustering_selection": "26a61dd8d8ea1fb798556db606a3992fa6fc1653ca24942e9aa5f0e5a52dda05",
    "clustering_candidates": "d230af5767530659aee3472f685e76398de90d3f85282e6565747ed7de5650a6",
    "fold_manifest": "4af285e8374ed63d325d66799c5dd90f11468973e14065da06502bc43db95bcb",
    "anomaly_selection": "61e4a15a48ba768d0697bbe6d6fbf1668f89b48e8e7ab7a417c97e2f9259a75d",
    "personal_selection": "c05f3b01d65742c4a0ca40fd610fdd33f6c516ef53a52611bef1b3caf5e31a31"
  },
  "clustering": {
    "n_clusters": 4,
    "random_state": 42,
    "n_init": 20,
    "max_iter": 300,
    "algorithm": "lloyd",
    "label_rule": "absolute standardized centroid >= 0.5; descriptive only",
    "profiles": [
      {
        "cluster": 0,
        "observations": 177,
        "share": 0.22634271099744246,
        "participants": 21,
        "daily_steps": 9873.677966101695,
        "sleep_score": 76.22598870056497,
        "stress_score": 72.36158192090396,
        "anxiety_score": 62.11864406779661,
        "deep_sleep_minutes": 74.86440677966101,
        "active_ratio": 0.38342095926951364,
        "label": "Higher stress days"
      },
      {
        "cluster": 1,
        "observations": 252,
        "share": 0.32225063938618925,
        "participants": 23,
        "daily_steps": 5731.861111111111,
        "sleep_score": 80.81349206349206,
        "stress_score": 26.23015873015873,
        "anxiety_score": 26.404761904761905,
        "deep_sleep_minutes": 87.32539682539682,
        "active_ratio": 0.32347154984856946,
        "label": "Lower activity, higher sleep score days"
      },
      {
        "cluster": 2,
        "observations": 169,
        "share": 0.21611253196930946,
        "participants": 21,
        "daily_steps": 9132.60946745562,
        "sleep_score": 63.84023668639053,
        "stress_score": 27.183431952662723,
        "anxiety_score": 33.142011834319526,
        "deep_sleep_minutes": 60.49704142011834,
        "active_ratio": 0.35901116063085964,
        "label": "Lower sleep score days"
      },
      {
        "cluster": 3,
        "observations": 184,
        "share": 0.23529411764705882,
        "participants": 17,
        "daily_steps": 15486.217391304348,
        "sleep_score": 77.1304347826087,
        "stress_score": 20.67391304347826,
        "anxiety_score": 26.472826086956523,
        "deep_sleep_minutes": 70.79891304347827,
        "active_ratio": 0.47360229277168664,
        "label": "Higher activity, lower stress days"
      }
    ],
    "original_centroids": [
      [
        9873.677966101695,
        76.22598870056497,
        72.36158192090394
      ],
      [
        5731.861111111111,
        80.81349206349206,
        26.23015873015873
      ],
      [
        9132.60946745562,
        63.84023668639054,
        27.183431952662723
      ],
      [
        15486.217391304348,
        77.13043478260869,
        20.673913043478258
      ]
    ]
  },
  "anomaly": {
    "contamination": 0.05,
    "random_state": 42,
    "n_estimators": 200,
    "max_samples": 256,
    "threshold": 0.5785098123711094,
    "score_direction": "higher means more unusual; not probability",
    "development_flags": 40,
    "provisional": true
  },
  "personal_baseline": {
    "config": {
      "min_history": 14,
      "max_history": 30,
      "lookback_days": 60,
      "threshold": 3.5
    },
    "features": [
      "daily_steps",
      "sleep_score",
      "stress_score"
    ],
    "scale": 1.4826,
    "zero_mad_policy": "equal: score 0, not flagged; changed: undefined, flag unavailable",
    "provisional": true
  },
  "artifacts": {
    "clustering": {
      "filename": "clustering_pipeline.joblib",
      "sha256": "d3364870606254544fa6bcdb3b3a80f65b08e00fefe7e71bc6d5ee1e625acd36"
    },
    "anomaly": {
      "filename": "anomaly_pipeline.joblib",
      "sha256": "ffb53e1a447019c092cdcf750925fff374796269bf50dea4b942413bd594ac59"
    }
  },
  "round_trip": {
    "development_rows": 782,
    "cluster_labels_equal": true,
    "anomaly_flags_equal": true,
    "max_score_difference": 0.0,
    "max_decision_difference": 0.0
  }
}
```

Independent checks: SHA-256 matches actual uploaded daily_observations.csv and all five previous selection/candidate/manifest files. Split hash agrees with earlier manifest. Original participant_split.json and joblib bytes not independently hashed; local reload checks are reported, not independently rerun. Actual local training NumPy version 2.5.4 differs from earlier Task 3.4 report 2.5.5; cause not verified, exact runtime checks require matching saved metadata or explicit retraining. No changes to scoring code needed.

### Resume at Task 4.1
Evaluate K-Means with existing exact saved folds and configurations (A=4, B/C=2). Development-only: compare fold silhouette, inertia per row, occupancy, seed stability, cluster profile consistency across folds (align labels by centroid matching in common original-unit or common reference standardized space), participant representation and sensitivity to 480/600/720 recorded-minute filters. Use appropriate common evaluation sets where possible, report sample sizes and attrition. Do not equate silhouette or seed ARI with clinical validity. Avoid new model selection on held-out data; freeze selection and evaluation protocol on development evidence before final held-out evaluation. Prefer to complete all development-only decisions for 4.1–4.3 before opening the held-out results; if staging evaluation by component, avoid using any held-out findings for later model selection. Task 4.2 controlled injected anomalies vs simple statistical comparator, unmodified records not confirmed normal; Task 4.3 chronological personal history/threshold sensitivity, zero-MAD and availability. If changing pinned training plan, document and regenerate artifacts explicitly. Keep participant-level data local. Update both living documents after verification.
