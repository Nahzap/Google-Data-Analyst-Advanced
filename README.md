# Google Advanced Data Analytics

Portfolio del certificado profesional **Google Advanced Data Analytics** (Coursera).  
Notebooks, análisis, pruebas de hipótesis, modelos de machine learning y entregables PACE para los proyectos Automatidata (NYC TLC), TikTok y Waze, más el capstone de Salifort Motors.

> Datasets gigantes de Tableau / EDA masiva y artefactos `.pickle` de modelos entrenados **no** están en el repo (pesan demasiado). Los notebooks y CSVs de trabajo sí.

---

## Snapshots principales

### Metodología PACE
![PACE framework](snapshots/01_pace_framework.jpg)

### TikTok — hypothesis test (verified vs not verified)
![TikTok hypothesis test](snapshots/02_tiktok_hypothesis_test.png)

### NYC TLC — distribución de tarifas (card vs cash)
![NYC taxi fare density](snapshots/03_nyc_taxi_fare_density.png)

### Waze — recomendaciones a leadership
![Waze recommendations](snapshots/04_waze_recommendations.png)

### Waze — densidad de drives por device
![Waze drives density](snapshots/05_waze_drives_density.png)

### End-of-course ML (Course 5) — PACE / Construct / Execute
| Automatidata | TikTok | Waze |
|---|---|---|
| ![Automatidata PACE](snapshots/06_automatidata_pace.png) | ![TikTok Construct](snapshots/08_tiktok_ml_construct.png) | ![Waze Execute](snapshots/07_waze_ml_execute.png) |

### Decision tree (Course 5)
![Decision tree](snapshots/09_decision_tree.png)

---

## Estructura del repositorio

| Carpeta | Contenido |
|---|---|
| `Course 1/` | Foundations — propuestas, datos base (Automatidata / TikTok / Waze) |
| `Course 2/` | Python + EDA (Tableau pesado excluido) |
| `Course 3/` | Insights, visualizaciones y A/B / hypothesis tests + snapshots stakeholder |
| `Course 4/` | Statistics & regression (regresión lineal/logística, proyectos de curso) |
| `Course 5/` | Machine learning — Naive Bayes, K-means, árboles, Random Forest, XGBoost + labs de fin de curso |
| `Course 6/` | Capstone Salifort Motors — retención de empleados |
| `snapshots/` | Imágenes clave para este README |

---

## Proyectos destacados

### Automatidata · NYC TLC
- EDA de viajes, A/B test de tarifas, regresión y **Random Forest / XGBoost** para predecir propinas generosas (≥ 20%).
- Lab principal: `Course 5/module 5/automatidata/`

### TikTok
- Claims vs opinions, hypothesis testing de views, y modelos ML para clasificación de claims.
- Lab principal: `Course 5/module 5/tik tok/`

### Waze
- Churn de usuarios, hypothesis test por device, y modelos **RF + XGBoost** de retención.
- Lab principal: `Course 5/module 5/waze/`

### Capstone · Salifort Motors
- Predicción de turnover con árboles, Random Forest y XGBoost sobre survey HR.
- Lab: `Course 6/module 1/`

---

## Stack

- Python, pandas, NumPy, matplotlib/seaborn  
- scikit-learn, XGBoost  
- Jupyter notebooks (versión oficial + `enhanced`)  
- Framework **PACE** (Plan · Analyze · Construct · Execute)

---

## Qué quedó fuera (a propósito)

- CSVs/ZIPs de Tableau y datasets EDA de cientos de MB en `Course 2/`
- Modelos serializados (`.pickle`, `.sav`) — se regeneran ejecutando los notebooks
- Entorno local `.venv/`

Si necesitas los datasets excluidos para reproducir algo concreto, están documentados en los notebooks correspondientes.
