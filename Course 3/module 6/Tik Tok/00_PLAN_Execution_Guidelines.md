# TikTok Course 3 — Execution Guidelines

**Path:** `D:\Coursera\Course 3\module 6\Tik Tok`

## Research question
Is there a statistically significant difference in average `video_view_count` between **verified** and **not verified** accounts?

## Hypotheses (locked)
- **H0:** no difference in mean views (verified vs not verified)
- **HA:** there is a difference
- **alpha = 0.05** | **test:** two-sample t-test (`ttest_ind`, `equal_var=False`)

## Result snapshot
- After dropna: n_not_verified=17,884, n_verified=1,200
- Mean views not verified ≈ **265,664** | verified ≈ **91,439**
- Gap (not verified − verified) ≈ **174,225**
- p ≈ **2.61e-120** → **REJECT H0**

## Artifacts
- `PACE_Strategy_Document_TikTok_Course3_COMPLETE.docx`
- `Executive_Summary_Layout2_TikTok_COMPLETE.pptx` (Layout 2 only)
- `Activity_Course 4 TikTok project lab.ipynb`
- Stakeholder PNGs in `images/stakeholder_*.png`
