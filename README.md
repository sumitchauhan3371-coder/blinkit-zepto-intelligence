# BasketWatch · Blinkit vs Zepto

[Open the private dashboard](https://basketwatch-sc3371.rationalcress128.chatgpt.site) · [Desktop reports](bi/README.md) · [Data sources](data/README.md) · [Technical notes](docs/methods.md)

**What should each team investigate first?** BasketWatch compares complaint themes in two samples of Play Store reviews, flags unusual weeks and lets you try new feedback in a local text classifier.

### Open in a minute

1. Select **Code → Download ZIP**, then **Extract All**. Double-click `index.html` to open the entire dashboard offline in Chrome or Edge. No installation, server or key is needed.
2. Select **Complaints → Refunds & returns**. Check the counts and weekly pattern behind the gap. Use **Last 4 weeks** to see whether the difference persists.
3. In **Review lab**, try the English, Hindi or Hinglish examples, then enter your own text. It stays in the browser. **Model results** shows where the predictions fail.
4. For desktop tools, open `bi/PowerBI/BasketWatch.pbip` and click **Home → Refresh**, or open `bi/Tableau/BasketWatch.twbx`.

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
- **SQL.** Open [the SQLite database](outputs/basketwatch.sqlite) with a SQLite viewer and query `brand_summary`, `topic_share`, `weekly_changes` or `topic_gap`. The [view definitions](sql/analysis.sql) show the denominators and calculations. The [weekly CSV](outputs/weekly.csv) and [signals CSV](outputs/signals.csv) work in spreadsheet tools.
- **BI.** Both formats embed the same verified 198 aggregate rows. Power BI includes two pages and 15 DAX measures. Tableau includes two dashboards and 14 worksheets.

### Verify or rebuild

Run from the extracted project folder. Only developers who want to rerun the analysis need Python. The snapshot checks use Python 3.11 or 3.12 and the standard library. JavaScript tests use Node.js 20 or later.

```powershell
py verify.py
node tests/engine.test.js
```

To refit on the pinned downloads and compare browser predictions against Python for every evaluation record, use Python 3.11 or 3.12 on Windows. The first rebuild downloads the original snapshots and verifies both checksums. Save manual edits to the BI reports separately before rebuilding.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
.\.venv\Scripts\python.exe verify.py --full
```

On macOS or Linux, use `python3 -m venv .venv` and replace the Windows interpreter path with `.venv/bin/python`. Run `python build.py --render-only` in that environment to rebuild HTML and both reports from the packaged model and aggregates without downloading data.

This independent portfolio study is unaffiliated with either company.
