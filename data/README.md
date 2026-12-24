# Data provenance

BasketWatch uses snapshots of published reviews. The exports are attributed to their source repositories. The reviewers' identities, individual claims and collection processes were not independently verified.

| Input | Source and pinned version | Filter |
| --- | --- | --- |
| reviews.csv | [mdaniq45, E-Commerce Reviews](https://github.com/mdaniq45/E-Commerce-BlinkIt-vs-Zepto-vs-JioMart-Reviews-Analysia/blob/6254c450c478d7ff92664a46b0b0cbfb1b07d585/reviews.csv) | 3,120 of 4,620 records after selecting Blinkit and Zepto |
| reviews_export.json | [ShaheenBsyed, Zepto Reviews Engine](https://github.com/ShaheenBsyed/Zepto-Reviews-Engine/blob/9cbe047d5f056cfc676f8f8a2ae8163cc5be9cde/frontend/public/outputs/reviews_export.json) | 10,000 of 10,024 rows after selecting the two brands and Play Store source only |

The 2024 snapshot supplements training. Only the second export contributes to the 11-week comparison. Each week in that period has at least 20 reviews per brand. App Store, Quora, other apps and third-party topic labels were excluded.

The pipeline lowercases, collapses whitespace, sorts by date and keeps the earliest instance of each exact normalised text across both brands. It checks required fields and the rating range. Deduplication cannot identify every spam campaign and may remove similar short statements from different people.

**Reproducibility.** [prepare.py](../src/prepare.py) contains the original URLs and SHA-256 checksums. If you need to stage the source files manually, preserve the bytes and filenames in `data/raw/`. Raw inputs are gitignored. The downloadable report kit uses only model coefficients, common vocabulary and aggregates. The private repository also has a review-level database using sequential local row keys and week buckets.

**Coverage.** A review is the unit of analysis. Separate samples have unequal sizes, review lengths and unknown selection probabilities. Compare rates rather than counts. A week denotes its starting Monday. Sparse early history is kept out of the comparative charts. A rating cannot tell whether a delivery failed or a customer permanently left.
