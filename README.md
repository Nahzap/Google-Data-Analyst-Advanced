# Google Advanced Data Analytics

Portfolio del certificado profesional **Google Advanced Data Analytics** (Coursera).  
Notebooks, pruebas de hipótesis, ANOVA / ANCOVA / MANOVA / MANCOVA, regresión, XGBoost y proyectos Automatidata · TikTok · Waze · Salifort.

> Datasets gigantes de Tableau y artefactos `.pickle` de modelos **no** están en el repo. Los notebooks y CSVs de trabajo sí.

---

## Course 3 — Hypothesis testing & p-values

AQI EPA: tests de una y dos muestras, α = 0.05, y decisión rechazo / no rechazo.

| p-values vs α | LA vs resto CA | Michigan vs umbral | AQI nacional |
|---|---|---|---|
| ![p-values](snapshots/10_c3_pvalue_summary.png) | ![LA vs CA](snapshots/11_c3_pvalue_la_vs_ca.png) | ![Michigan](snapshots/12_c3_pvalue_michigan.png) | ![AQI](snapshots/13_c3_aqi_national.png) |

Stakeholder A/B (TikTok / NYC TLC / Waze):

| TikTok verified | NYC fare density | Waze recommendations |
|---|---|---|
| ![TikTok](snapshots/02_tiktok_hypothesis_test.png) | ![NYC](snapshots/03_nyc_taxi_fare_density.png) | ![Waze](snapshots/04_waze_recommendations.png) |

---

## Course 4 — ANOVA · ANCOVA · MANOVA · MANCOVA

### ANOVA (one-way + Tukey HSD)
Sales ~ TV budget: boxplots, gaps pairwise y diagnósticos de residuales.

| Sales by TV / Influencer | Tukey HSD (95% CI) | Residuals / Q-Q |
|---|---|---|
| ![ANOVA boxplots](snapshots/14_c4_anova_boxplots.png) | ![Tukey](snapshots/15_c4_anova_tukey.png) | ![Residuals](snapshots/16_c4_anova_residuals.png) |

### ANCOVA (controlando Radio)
Los gaps de TV se reducen al fijar Radio, pero siguen siendo reales.

| Raw vs adjusted gaps | Adjusted means |
|---|---|
| ![ANCOVA gaps](snapshots/17_c4_ancova_raw_vs_adj.png) | ![ANCOVA means](snapshots/18_c4_ancova_adjusted_means.png) |

### MANOVA / MANCOVA (vector de outcomes)
Perfil multivariante Sales · Radio · Social_Media por nivel de TV.

| MANOVA profile (z) | MANOVA boxplots | MANCOVA adjusted means |
|---|---|---|
| ![MANOVA](snapshots/19_c4_manova_profile.png) | ![MANOVA boxes](snapshots/20_c4_manova_boxplots.png) | ![MANCOVA](snapshots/21_c4_mancova_adjusted.png) |

### Regresión lineal / logística
Linealidad, residuales SLR y curva logística + ROC (satisfacción aérea).

| MLR linearity | SLR residuals | Logit curve | Confusion + ROC |
|---|---|---|---|
| ![MLR](snapshots/22_c4_mlr_linearity.png) | ![SLR](snapshots/23_c4_slr_residuals.png) | ![Logit](snapshots/24_c4_logit_curve.png) | ![ROC](snapshots/25_c4_logit_roc.png) |

---

## Course 5 — XGBoost · árboles · churn / tips

### XGBoost (guide + airline activity)
Tuning, confusion matrices, árboles del booster y flujo de decisión.

| Confusion matrices (thresholds) | F1 vs depth / η | Booster trees |
|---|---|---|
| ![XGB CM](snapshots/26_c5_xgb_confusion.png) | ![Tuning](snapshots/27_c5_xgb_tuning.png) | ![Trees](snapshots/28_c5_xgb_trees.png) |

| XGBoost decision flow | Decision boundary | Decision tree graphic |
|---|---|---|
| ![Flow](snapshots/29_c5_xgb_flow.png) | ![Boundary](snapshots/30_c5_xgb_boundary.png) | ![Tree](snapshots/31_c5_decision_tree.png) |

![Confusion matrix notebook](snapshots/32_c5_confusion_matrix.png)

### End-of-course ML storyboards
| Waze churn (RF vs XGB) | Automatidata tips |
|---|---|
| ![Waze XGB](snapshots/33_c5_waze_xgb_storyboard.png) | ![Automatidata](snapshots/34_c5_auto_storyboard.png) |

PACE / Construct / Execute:

| Automatidata | TikTok | Waze |
|---|---|---|
| ![Automatidata PACE](snapshots/06_automatidata_pace.png) | ![TikTok Construct](snapshots/08_tiktok_ml_construct.png) | ![Waze Execute](snapshots/07_waze_ml_execute.png) |

---

## Course 6 — Capstone Salifort Motors

Retención de empleados: EDA de turnover y ladder LogReg → DT → RF → **XGBoost**.

| EDA turnover | Stakeholder storyboard (XGB champion) |
|---|---|
| ![Salifort EDA](snapshots/36_c6_salifort_eda.png) | ![Salifort dashboard](snapshots/35_c6_salifort_dashboard.png) |

---

## Metodología PACE
![PACE framework](snapshots/01_pace_framework.jpg)

---

## Estructura del repositorio

| Carpeta | Contenido |
|---|---|
| `Course 1/` | Foundations — propuestas, datos base |
| `Course 2/` | Python + EDA (Tableau pesado excluido) |
| `Course 3/` | Insights, A/B y hypothesis tests / p-values |
| `Course 4/` | ANOVA · ANCOVA · MANOVA · MANCOVA · regresión |
| `Course 5/` | Naive Bayes, K-means, árboles, RF, **XGBoost** + labs |
| `Course 6/` | Capstone Salifort Motors |
| `snapshots/` | Galería de este README (+ figuras extra exportadas de notebooks) |

---

## Stack

Python · pandas · NumPy · matplotlib/seaborn · statsmodels · scikit-learn · XGBoost · Jupyter (`enhanced` + oficial) · framework **PACE**

## Qué quedó fuera

- CSVs/ZIPs gigantes de Tableau en `Course 2/`
- Modelos `.pickle` / `.sav` (se regeneran desde notebooks)
- `.venv/`
