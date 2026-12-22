# NovaBrew Café — Phase 2, Stage 1

**Exploratory Data Analysis & Business Performance Assessment**

This repository contains the Stage 1 report and a reproducible analysis script for the NovaBrew educational project.

## What's included
- `reports/`: human-readable EDA report in DOCX and PDF formats.
- `src/eda_analysis.py`: Python script to profile the released workbook and calculate descriptive summaries.
- `requirements.txt`: Python dependencies.
- `data/`: place the authorised DATA-001 workbook here locally. The workbook is not included in this repository package.
- `outputs/`: generated summary tables and charts will be saved here when the script runs.

## Before running
1. Obtain the official DATA-001 workbook from your InternzBee project resources.
2. Check the dataset licence and project rules before sharing it. Do not publish the workbook unless InternzBee explicitly permits public redistribution.
3. Place the workbook at `data/NovaBrew_DATA-001.xlsx` (or update `INPUT_FILE` in the script).
4. Install dependencies and run the script.

```bash
python -m pip install -r requirements.txt
python src/eda_analysis.py
```

## Analysis rules
- Use `Sales_Transactions` as the transaction-level fact table.
- Use `Order_Status = Completed` for realised sales.
- Do not add `Customer_Monthly` sales to transaction-level sales; it is an aggregate table and doing so would double count.
- Join dimensions using identifier fields, not names.
- Gross margin is not net operating profit.
- Treat campaign attribution as descriptive, not causal.

## Report note
The figures in the included report are carried forward from the existing Stage 1 analysis document. The source workbook was not available during packaging, so the calculations have not been independently rerun in this session. Run the script against the authorised workbook and reconcile the outputs before final submission.
