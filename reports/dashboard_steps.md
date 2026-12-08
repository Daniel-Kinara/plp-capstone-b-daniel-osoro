# Looker Studio dashboard: build steps (about 25 minutes)

Source file: `reports/dashboard_data.csv` (aggregated; cells under 30 transactions removed).

1. Go to lookerstudio.google.com and click **Create > Report**. Add data: **File Upload** and upload `dashboard_data.csv`. (Or upload to Google Sheets first and connect the sheet.)
2. In the data source, set field types: `month` = **Date (YYYYMMDD)**; `txns`, `failed_txns`, `gmv_kes`, `active_users` = **Number (Sum)**.
3. Add calculated field **failure_rate** = `SUM(failed_txns) / SUM(txns)` (format Percent, 1 decimal).
4. Layout (one page): title bar with the insight "Agent referral users stay more, failures cluster in Turkana"; four **scorecards**: GMV = `SUM(gmv_kes)`, Transactions = `SUM(txns)`, Failure rate, Active user-months = `SUM(active_users)` (label it "user-months": active users cannot be added across months into distinct users).
5. Charts: (a) **Time series** `month` vs GMV, breakdown dimension `acquisition_channel`; (b) **Bar chart** failure rate by `county`, sorted high to low, colour Turkana `#8E0000` and the rest grey; (c) **Bar chart** failure rate by `device_type`; (d) **Table** with heatmap: county by channel, metric GMV.
6. Controls: **drop-down** for `acquisition_channel`, `county`, `device_type`, and a **date range control**. Set the date range default to **Custom: 1 Jan 2026 to 30 Nov 2026** (the default "Auto" shows only the last 28 days).
7. Add a text box: "Synthetic data. Signups stop on 31 Aug 2026, so the later GMV fall is ageing, not decline. Cells under 30 transactions removed."
8. Click **Share > Manage access > Anyone with the link can view**, copy the link and paste it into the README ("Live dashboard").
9. Take a screenshot with no filters applied and save it as `reports/dashboard.png`.

Numbers will change when a filter or cross-filter is active; that is expected. The unfiltered scorecards should show GMV about KES 62.7M here, because this file excludes small-cell rows (the notebook total is KES 68.5M).
