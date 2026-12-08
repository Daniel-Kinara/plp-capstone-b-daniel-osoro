# PesaPap: retention and reliability analysis (Track B, Fintech and Mobile Money)

Capstone for the **Power Learn Project (PLP) Data Analytics with Python** programme.

## Business problem

PesaPap (a fictional Kenyan mobile-money app) grows through four acquisition channels, but only **39% of users are still active at day 90** (target 45%) and **9.2% of transactions fail** (target 7%).
The Head of Growth must decide **which channels to grow** and **whether to fund a reliability fix, and where first**.

## Key findings

| Finding                                                                                                                                                                 | Evidence                                                                        |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| **Channel decides who stays.** Day-90 retention is 52% for Agent referral users vs 20% for Social ads users; referral users spend 3.9x more                             | Chi-square p < 0.001, Cramér's V 0.26; Kruskal-Wallis on 90-day spend p < 0.001 |
| **The first two weeks matter.** 35% of users hit a failed transaction in their first 14 days and are retained 6.2 points less (34.6% vs 40.8%, 95% interval 3.7 to 8.8) | Chi-square p < 0.001; holds in 3 of 4 channels; association, not proven cause   |
| **Failures cluster.** Turkana fails 18.8% of transactions vs 8.1% elsewhere; feature phones 14.6% vs 6.9% on smartphones                                                | Turkana is worse on both device types                                           |
| **Prize:** about **KES 1.6M to 3.1M GMV a year** (2% to 4% of annual GMV) from a channel shift plus fixing early and Turkana failures                                   | Base and cautious scenarios in `notebooks/03_analysis.ipynb`                    |

Full write-up: [`reports/executive_summary.md`](reports/executive_summary.md) · One-page [`reports/visual_report.pdf`](reports/visual_report.pdf) · [`reports/slides.pdf`](reports/slides.pdf) · [`reports/stakeholder_summary.xlsx`](reports/stakeholder_summary.xlsx)

## Live dashboard

**Looker Studio:** `https://datastudio.google.com/reporting/64f8327c-c744-4d5d-8204-728efd24af51` (build steps in [`reports/dashboard_steps.md`] screenshot in `reports/dashboard.png`)

## Tools

Python 3.11+ (pandas, NumPy, SciPy, matplotlib, seaborn), SQLite (window functions, CTEs), Jupyter, openpyxl, Looker Studio, Git and GitHub.

## Repository structure

```
plp-capstone-b-daniel-osoro/
├── README.md                    this file
├── requirements.txt             all libraries
├── data/
│   ├── README.md                source, licence, date, generator, Ethics and Privacy Statement
│   └── generate_data.py         synthetic data generator (seed 2026); raw files are recreated, not committed
├── src/
│   ├── cleaning.py              reusable cleaning functions -> (clean data, quarantine, cleaning log)
│   └── pipeline.py              builds data/pesapap.db (SQLite with primary and foreign keys)
├── notebooks/
│   ├── 01_cleaning.ipynb        six-dimension audit, cleaning log, load to SQLite
│   ├── 02_eda.ipynb             univariate, bivariate, segmentation (RFM) and charts
│   └── 03_analysis.ipynb        SQL via pd.read_sql, KPI scorecard, cohort retention, 4 statistical tests, impact sizing
├── sql/queries.sql              7 commented analysis queries (JOIN, GROUP BY + HAVING, window functions, CTEs)
├── figures/                     charts saved by the notebooks and reports
└── reports/
    ├── project_brief.md         stakeholder, question, decision, analytical questions, success criteria
    ├── executive_summary.md     Big Idea, findings, recommendations, impact, limitations
    ├── visual_report.pdf        one-page visual report
    ├── slides.pdf               10 slides for Demo Day
    ├── stakeholder_summary.xlsx filterable Excel summary
    ├── dashboard_steps.md       Looker Studio build steps; dashboard_data.csv is its source
    └── key_numbers.json         every headline number, produced by notebook 03
```

## How to run (about 5 minutes)

```bash
git clone https://github.com/Daniel-Kinara/plp-capstone-b-daniel-osoro.git
cd plp-capstone-b-daniel-osoro
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter lab                                              # open notebooks/ and run 01, 02, 03 in order (Run All)
```

Notebook 01 generates the raw data from the seed, cleans it and builds `data/pesapap.db`. Notebooks 02 and 03 rebuild the database automatically if it is missing, so each can also be run alone. Results are identical on every run.

To use a private salt for the pseudonymised IDs: `export PESAPAP_SALT="your-secret"` before running.

## Limitations

Synthetic data; early-failure link is an association (a randomised pilot would prove cause); no acquisition cost data; signups end on 31 Aug 2026 so the late-2026 GMV fall is ageing, not decline.

## Author

**Daniel Kinara Osoro (Dann)** · BSc Software Engineering, Multimedia University of Kenya · PLP Data Analytics
GitHub: `https://github.com/Daniel-Kinara` · LinkedIn: `https://www.linkedin.com/in/daniel-kinara-ab5568307/` · Email: `danielosoro05@gmail.com`
