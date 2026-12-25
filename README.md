# BasketWatch · Blinkit vs Zepto

**Python · Streamlit · SQLite**   |   [Run locally](#run-the-dashboard)   |   [Test results](https://github.com/sumitchauhan3371-coder/blinkit-zepto-intelligence/actions/workflows/test.yml)

[Desktop reports](bi/README.md) · [Data sources](data/README.md) · [Technical notes](docs/methods.md)

**What should each team investigate first?** BasketWatch compares complaint themes in two samples of Play Store reviews, flags unusual weeks and lets you try new feedback in a local text classifier.

![Low-rated review topics with the largest share gaps between Blinkit and Zepto](docs/complaints.svg)

## Explore the sample

- **Brand comparison** switches between one and eleven weeks of results. The last four weeks include 1,892 reviews.
- **Complaint explorer** shows topic gaps, Wilson intervals and the issues mentioned in the same review. Of 159 low-rated Blinkit reviews mentioning refunds or returns, 91 also mentioned support.
- **Weekly alerts** separates preliminary changes from signals that survive adjustment across all 126 comparisons. Adjust the minimum rise to see how many are left.
- **Review lab** accepts English and a limited set of Hindi and Hinglish phrases. The Streamlit server processes the text in memory. Use fictional examples without personal details.
- **Model results** breaks errors down by brand and rating. The three-star class has the weakest recall.

## Run the dashboard

Use Python 3.12. Download the ZIP from **Code**, extract it and open a terminal in the directory containing `app.py`. On Windows, run these commands in PowerShell.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py
```

For macOS or Linux, use `python3.12 -m venv .venv` and replace `.venv\Scripts\python` with `.venv/bin/python`. Once installed, the app reads the bundled snapshot locally. No account, API key or data download is needed to explore it. Stop the server with Ctrl+C.

## Export the data

Run `python -m src.dataset` from the project folder to export four tables covering brand summaries, topic gaps, weekly trends and flagged signals. The command works offline and replaces matching CSV files in `exports/`. On Windows, use `.venv\Scripts\python -m src.dataset`.

## Verify the results

Run in the same environment. On Windows, substitute `.venv\Scripts\python` for `python` below.

```bash
python verify.py
python -m unittest discover -s tests -v
```

### Browser test

GitHub Actions checks the chart at desktop and phone widths and verifies the downloaded CSV row count. To repeat the check with Chrome installed, run `python -m pip install playwright==1.56.0` and then `python tests/browser_check.py` with port 8501 free.

## Open the desktop reports

Use [Power BI](bi/PowerBI/BasketWatch.pbip) or [Tableau](bi/Tableau/BasketWatch.twbx) after extracting the project. See the [desktop instructions](bi/README.md).

### Findings from 11 May through 26 July 2026

| Measure | Blinkit | Zepto |
| --- | ---: | ---: |
| Reviews in the shared window | 453 | 4,670 |
| Rated 1–2 stars | 331 (73.1%) | 3,738 (80.0%) |
| Average stars | 2.03 | 1.76 |
| Refunds or returns in low ratings | 159 (48.0%) | 1,080 (28.9%) |
| Support in low ratings | 150 (45.3%) | 1,614 (43.2%) |
| Delivery time in low ratings | 63 (19.0%) | 921 (24.6%) |
| Mentions of the other brand | 4 | 202 |
| Also using preference or comparison language | 0 | 51 |

**Blinkit.** Refund and return mentions had the biggest difference between samples, 19.1 percentage points. Show customers the credit stage and expected date. Test whether fewer people contact support again within 48 hours.

**Zepto.** Support appeared in 43.2% of low ratings. Delivery timing came up 5.6 points more often than in the Blinkit sample. Test an updated arrival estimate and a direct path to an agent on overdue orders. Track repeat contacts and resolution time against a control group.

These are proposed experiments. Both sources are public snapshots with selection effects, uneven volumes and different text lengths. The sample cannot establish platform-wide service quality, switching, lost revenue or a causal impact. Topic tags overlap.

### Evidence behind the app

- **Data.** 13,120 eligible records across two [pinned snapshots](data/README.md). Removing 223 duplicate texts left 12,897. There are 7,771 earlier training reviews, 5,123 later evaluation reviews and three excluded after the cutoff. No raw review text, names or IDs are included in the release.
- **Python and NLP.** A TF–IDF logistic regression model maps text to three rating bands. On the later reviews, accuracy was 91.1% versus a 79.4% majority baseline. Macro F1 was 0.648 versus 0.295. The model recognised only 20 of 118 three-star reviews. Ratings serve as imperfect sentiment labels.
- **Topics.** Nine linear support vector classifiers learn from keyword matches. The lab displays model suggestions alongside the explicit rule matches used for reproducible reporting. Their agreement is measured separately. No human-labelled topic accuracy is claimed.
- **Forecasts.** Seven rolling holdout weeks across two brands and nine topics yield 126 checks. The four-week average missed by 5.40 percentage points, the recency-weighted forecast by 5.41 and repeating the last week by 6.83. Eight possible spikes passed the initial screen. None survived adjustment for multiple testing.
- **SQL.** Open [the SQLite database](data/basketwatch.sqlite) with a SQLite viewer and query `brand_summary`, `topic_share`, `weekly_changes` or `topic_gap`. The [view definitions](sql/analysis.sql) show the denominators and calculations. Weekly totals and alert checks can also be exported as CSV files.
- **BI.** Both formats embed the same verified 198 aggregate rows. Power BI includes two pages and 15 DAX measures. Tableau includes two dashboards and 14 worksheets.

## Rebuild from the original snapshots

The following commands download the two pinned review exports, check their hashes and refit the models. Use a private working directory. The raw reviews are excluded from Git. Regenerating the reports will replace manual edits.

```bash
python -m pip install -r requirements-train.txt
python -m src.build
python -m docs.report
python verify.py --full
```

Full verification compares the Python scorer against all 5,123 evaluation predictions and checks rule matches and topic F1. Use `python -m src.build --render-only` to regenerate just the BI reports or `--analysis-only` to skip them.

This independent portfolio study is unaffiliated with either company.
