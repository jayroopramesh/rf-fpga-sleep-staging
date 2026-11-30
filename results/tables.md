# Re-run results (subject-level 5-fold CV, 1121 participants, 2,094,416 epochs)

Participants per fold: [224, 222, 227, 224, 224]; epochs per fold: [419062, 418484, 419091, 418661, 419118]. Seed 42; top-24 features ranked inside each training fold; 1000 participant-bootstrap resamples.

RF-HW rows use the hardware hard majority vote (ties -> lowest class index, as in MajorityVote.v).

## Table A. Summary metrics (mean ± SD across folds; 95% participant-bootstrap CI)

| Task | Model | Accuracy (%) | Balanced acc. (%) | Macro-F1 | κ |
|---|---|---|---|---|---|
| 2class | RF (full, tuned) | 88.6 ± 0.5 [88.2, 89.0] | 83.0 ± 2.5 [82.4, 83.5] | 0.809 ± 0.007 [0.803, 0.815] | 0.619 ± 0.014 [0.607, 0.631] |
| 2class | RF-HW (10 trees, depth 9) | 88.4 ± 0.6 [88.0, 88.8] | 77.4 ± 1.2 [76.8, 78.0] | 0.785 ± 0.010 [0.779, 0.791] | 0.570 ± 0.020 [0.559, 0.583] |
| 2class | RF-HW, class-weighted | 83.0 ± 0.7 [82.4, 83.6] | 83.6 ± 0.6 [83.1, 84.1] | 0.758 ± 0.007 [0.751, 0.765] | 0.526 ± 0.013 [0.512, 0.539] |
| 3class | RF (full, tuned) | 75.5 ± 1.8 [74.9, 76.0] | 72.6 ± 1.9 [72.0, 73.2] | 0.684 ± 0.007 [0.677, 0.690] | 0.528 ± 0.011 [0.518, 0.537] |
| 3class | RF-HW (10 trees, depth 9) | 75.8 ± 0.7 [75.4, 76.2] | 53.7 ± 1.3 [53.3, 54.1] | 0.517 ± 0.022 [0.513, 0.523] | 0.392 ± 0.020 [0.382, 0.402] |
| 3class | RF-HW, class-weighted | 64.8 ± 0.7 [64.0, 65.6] | 69.8 ± 0.4 [69.2, 70.4] | 0.601 ± 0.004 [0.593, 0.608] | 0.415 ± 0.006 [0.404, 0.425] |
| 5class | RF (full, tuned) | 63.8 ± 0.3 [63.1, 64.4] | 59.4 ± 0.3 [58.8, 60.0] | 0.554 ± 0.003 [0.548, 0.560] | 0.478 ± 0.004 [0.469, 0.486] |
| 5class | RF-HW (10 trees, depth 9) | 65.0 ± 0.5 [64.5, 65.5] | 43.3 ± 0.5 [42.8, 43.8] | 0.436 ± 0.005 [0.430, 0.443] | 0.398 ± 0.009 [0.390, 0.407] |
| 5class | RF-HW, class-weighted | 53.2 ± 1.0 [52.4, 53.9] | 55.6 ± 0.3 [55.0, 56.2] | 0.474 ± 0.006 [0.468, 0.481] | 0.373 ± 0.008 [0.364, 0.382] |

## Table B-2class. Per-class metrics, full RF (mean ± SD, %)

| Class | Precision | Recall | F1 | AUC (one-vs-rest) |
|---|---|---|---|---|
| Wake | 64.3 ± 3.5 | 74.5 ± 6.9 | 68.7 ± 1.6 | 92.0 ± 0.4 |
| Sleep | 94.7 ± 1.2 | 91.5 ± 1.9 | 93.0 ± 0.4 | 92.0 ± 0.4 |

## Table B-3class. Per-class metrics, full RF (mean ± SD, %)

| Class | Precision | Recall | F1 | AUC (one-vs-rest) |
|---|---|---|---|---|
| Wake | 63.7 ± 2.1 | 75.7 ± 4.6 | 69.1 ± 1.2 | 92.1 ± 0.5 |
| NREM | 89.5 ± 2.1 | 77.5 ± 4.8 | 83.0 ± 1.7 | 86.6 ± 0.3 |
| REM | 45.8 ± 5.9 | 64.7 ± 6.0 | 53.1 ± 1.4 | 85.2 ± 0.6 |

## Table B-5class. Per-class metrics, full RF (mean ± SD, %)

| Class | Precision | Recall | F1 | AUC (one-vs-rest) |
|---|---|---|---|---|
| Wake | 63.3 ± 2.2 | 75.2 ± 1.7 | 68.7 ± 1.4 | 91.9 ± 0.4 |
| N1 | 24.9 ± 0.5 | 29.1 ± 1.4 | 26.8 ± 0.7 | 75.4 ± 0.5 |
| N2 | 83.7 ± 0.4 | 68.0 ± 0.6 | 75.0 ± 0.4 | 85.2 ± 0.3 |
| N3+N4 | 45.4 ± 0.8 | 68.9 ± 2.1 | 54.7 ± 0.6 | 91.6 ± 0.5 |
| REM | 48.6 ± 1.8 | 56.0 ± 1.7 | 52.0 ± 1.0 | 85.1 ± 0.5 |

## Table C. Effect of pruning on per-class F1, five-class (mean ± SD, %)

| Class | Full RF | RF-HW | Δ | RF-HW class-weighted | Δ vs RF-HW |
|---|---|---|---|---|---|
| Wake | 68.7 ± 1.4 | 64.9 ± 1.1 | -3.8 | 64.3 ± 1.4 | -0.6 |
| N1 | 26.8 ± 0.7 | 1.8 ± 1.6 | -25.0 | 25.2 ± 0.4 | +23.4 |
| N2 | 75.0 ± 0.4 | 77.2 ± 0.4 | +2.2 | 62.1 ± 1.3 | -15.1 |
| N3+N4 | 54.7 ± 0.6 | 40.7 ± 1.9 | -14.0 | 44.7 ± 0.8 | +3.9 |
| REM | 52.0 ± 1.0 | 33.4 ± 1.7 | -18.6 | 40.8 ± 1.0 | +7.4 |
| Macro-F1 | 0.554 | 0.436 | -0.118 | 0.474 | +0.038 |

### Leaf-class distribution (real leaves only, summed over trees, fold 0)

| Model | Wake | N1 | N2 | N3+N4 | REM |
|---|---|---|---|---|---|
| RF (full, tuned) | 851,398 (20.9%) | 682,768 (16.7%) | 1,557,945 (38.2%) | 381,450 (9.4%) | 605,015 (14.8%) |
| RF-HW (10 trees, depth 9) | 1,582 (32.3%) | 224 (4.6%) | 2,410 (49.2%) | 382 (7.8%) | 304 (6.2%) |
| RF-HW, class-weighted | 1,687 (34.0%) | 780 (15.7%) | 772 (15.6%) | 1,249 (25.2%) | 475 (9.6%) |

## Table D. Classifier comparison, five-class (same folds and features)

| Model | Accuracy (%) | Balanced acc. (%) | Macro-F1 | κ | Train s/fold |
|---|---|---|---|---|---|
| Logistic regression | 65.1 ± 0.6 | 43.2 ± 0.3 | 0.444 ± 0.003 | 0.392 ± 0.009 | 4 |
| Linear SVM | 61.2 ± 0.3 | 33.4 ± 0.3 | 0.321 ± 0.003 | 0.276 ± 0.005 | 6 |
| k-NN (k=25) | 67.7 ± 0.3 | 50.4 ± 0.4 | 0.519 ± 0.003 | 0.469 ± 0.005 | 31 |
| Decision tree | 66.4 ± 0.3 | 50.1 ± 0.4 | 0.513 ± 0.001 | 0.456 ± 0.004 | 41 |
| RF (full, tuned) | 63.8 ± 0.3 | 59.4 ± 0.3 | 0.554 ± 0.003 | 0.478 ± 0.004 | 97 |
| XGBoost | 70.0 ± 0.3 | 53.2 ± 0.4 | 0.543 ± 0.002 | 0.508 ± 0.003 | 25 |
| LightGBM | 70.0 ± 0.3 | 53.2 ± 0.4 | 0.543 ± 0.002 | 0.508 ± 0.003 | 33 |
| RF-HW (10 trees, depth 9) | 65.0 ± 0.5 | 43.3 ± 0.5 | 0.436 ± 0.005 | 0.398 ± 0.009 | 5 |

Training caps: {'svm_lin': 300000, 'knn': 200000, 'lr': 500000} epochs (stratified subsample of the training fold).

## Table E. Effect of the evaluation protocol, five-class full RF

| Protocol | Accuracy (%) | Macro-F1 | κ |
|---|---|---|---|
| Original protocol: epoch-level CV, AHI-ranked features | 65.0 ± 0.1 | 0.563 ± 0.002 | 0.490 ± 0.002 |
| Subject-level CV, AHI-ranked features (original list) | 64.5 ± 0.4 | 0.557 ± 0.003 | 0.483 ± 0.005 |
| Subject-level CV, fold-internal stage-ranked features (revised) | 63.8 ± 0.3 | 0.554 ± 0.003 | 0.478 ± 0.004 |

## Hyperparameters selected per fold (full RF, inner grouped split)

- 2class: [{'max_depth': 20, 'class_weight': 'balanced_subsample'}, {'max_depth': 20, 'class_weight': 'balanced_subsample'}, {'max_depth': 20, 'class_weight': 'balanced_subsample'}, {'max_depth': 20, 'class_weight': 'balanced_subsample'}, {'max_depth': 20, 'class_weight': None}]
- 3class: [{'max_depth': 20, 'class_weight': 'balanced_subsample'}, {'max_depth': 20, 'class_weight': 'balanced_subsample'}, {'max_depth': 20, 'class_weight': 'balanced_subsample'}, {'max_depth': 20, 'class_weight': 'balanced_subsample'}, {'max_depth': 30, 'class_weight': 'balanced_subsample'}]
- 5class: [{'max_depth': 20, 'class_weight': 'balanced_subsample'}, {'max_depth': 20, 'class_weight': 'balanced_subsample'}, {'max_depth': 20, 'class_weight': 'balanced_subsample'}, {'max_depth': 20, 'class_weight': 'balanced_subsample'}, {'max_depth': 20, 'class_weight': 'balanced_subsample'}]

## Feature selection stability (features selected in all 5 folds)

- 2class: 19/24 in all folds: higuchi, hjorthmobility, permen, dfa, hjorthcomplexity, alpha_rms, alpha_n25, spectral_welch, alpha_n75, alpha_std, katz, beta_n75, beta_n25, beta_std, theta_std, theta_rms, theta_n5, delta_std, theta_n75
- 3class: 20/24 in all folds: higuchi, hjorthmobility, permen, alpha_std, alpha_rms, alpha_n5, alpha_n25, theta_std, theta_rms, spectral_welch, dfa, alpha_n75, hjorthcomplexity, theta_n5, beta_rms, beta_n25, beta_n75, beta_std, katz, theta_n75
- 5class: 21/24 in all folds: hjorthmobility, higuchi, theta_rms, alpha_rms, theta_std, petrosian, alpha_std, dfa, spectral_welch, alpha_n25, theta_n5, alpha_n75, theta_n75, theta_n25, hjorthcomplexity, beta_rms, beta_n75, beta_std, beta_n25, delta_rms, katz

## Mean impurity importance, five-class full RF (top 12)

- higuchi: 0.127
- hjorthmobility: 0.114
- sampen: 0.087
- approxen: 0.085
- permen: 0.080
- spectral_welch: 0.080
- dfa: 0.075
- petrosian: 0.074
- hjorthcomplexity: 0.058
- katz: 0.039
- theta_n5: 0.037
- theta_std: 0.030
