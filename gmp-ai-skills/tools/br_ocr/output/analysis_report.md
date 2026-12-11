# Handwritten batch record digitisation - demo analysis

Synthetic data only (20 generated pages). Values come from OCR when the agent was confident and found nothing, otherwise from a (simulated) human reviewer. Source per value is kept in `verified_data.csv`.

## 1. OCR agent performance (vs. ground truth)
- Numeric fields read exactly by OCR: 105/120
- Routing confusion matrix (positive = needs a human): {'TP': 18, 'FN': 0, 'FP': 55, 'TN': 127}
- Sensitivity 1.0 / specificity 0.698
- v1 (single read) let one misread value (48.9 read as 43.9, confidence above threshold) pass as AUTO_OK. v2 adds a second independent read and widens the yield cross-check; on this set no field that needed a human was missed. OCR confidence alone was not a safe gate.

## 2. Record findings (GDP / data integrity)
- low OCR confidence: 47
- two independent reads disagree: 22
- yield check failed: 18
- cannot read a single number: 5
- outside 18.0-25.0 °C: 3
- possible correction: 1
- missing entry: 1
- outside 95.0-101.0 %: 1
- outside 28.0-32.0 min: 1
- Recorded yield inconsistent with output/input: page_15.png
- Missing second-person check signature: page_08.png

## 3. Process data (verified values)
- Recalculated yield I-MR: CL 97.95 %, UCL 100.30, LCL 95.60; signals: [('WE3', 7), ('N3', 12)]
- Mixing time 28-32 min: Ppk 0.37 (95% CI 0.19-0.56); warnings: ['process shows special-cause signals; capability indices are not conclusive', 'n=20 < 30; report the confidence interval, not the point estimate alone', 'normality rejected (p<0.05); consider transformation or non-parametric indices']
- Mixing start temperature 18-25 °C: Ppk 1.04 (95% CI 0.68-1.40); warnings: ['n=20 < 30; report the confidence interval, not the point estimate alone']

![yield](yield_imr.png)

Statistical output supports a decision; disposition is made by QA under site SOPs.