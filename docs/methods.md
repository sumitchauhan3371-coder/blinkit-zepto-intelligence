# How BasketWatch works

## Classification

The model sees review text alone. It uses English word unigrams and bigrams after a small phrase-normalisation step, log-scaled term frequencies, smoothed inverse document frequencies and L2 normalisation. It learns at most 4,600 features appearing in at least eight earlier documents. Vocabulary and weights are fitted before 11 May 2026. A balanced multinomial logistic regression maps the text to 1–2, 3 or 4–5 stars.

| Actual ratings | Predicted 1–2 | Predicted 3 | Predicted 4–5 |
| --- | ---: | ---: | ---: |
| 1–2 | 3,829 | 108 | 132 |
| 3 | 63 | 20 | 35 |
| 4–5 | 73 | 44 | 819 |

Overall accuracy is the diagonal divided by 5,123. Macro F1 gives the three categories equal weight. Three-star recall is 16.9%. The lab outputs uncalibrated scores. A review with no known terms produces an insufficient-context message. Review lab phrases are written examples. Thirteen held-out texts matched at least one dictionary alias, some of which also occur in English. This offers no reliable Hindi or Hinglish performance estimate.

## Topic identification

The [nine topic definitions](../src/rules.json) match keywords or phrases. Each topic counts once per review. A refund request can mention a late delivery and a support contact. The dashboard counts these three tags separately under one low rating. For each topic the numerator is 1–2 star reviews matching the rule and the denominator is all 1–2 star reviews for that brand and period. Top topics use the unweighted average of the two brands' percentages. The gap is Blinkit minus Zepto in percentage points, ranked by absolute size.

The lab also runs nine L1-regularised linear support vector machines trained on historical rule matches. A margin of zero or higher suggests a topic. The model results tab reports held-out F1 against the same rule definitions for both brands combined. This is a test of rule imitation. An independent review of a stratified sample by fluent annotators would be needed to estimate real error. Matches may include negations or positive statements within a low-rated review.

Rival mentions require the other brand name. Preference cues require that name plus language such as switching or comparison anywhere in the text. Their direction and any subsequent customer action remain unknown.

## Alerts and forecasting

For each brand-topic pair, compare this week's low ratings with the preceding four pooled weeks. Use a one-sided Fisher exact test with a two-by-two table of mentions and non-mentions by period. Screen at p below .05, 20 or more current low ratings, five or more matching reviews and a rise of five percentage points or more. Benjamini–Hochberg correction covers all 126 tests. Adjacent ranges overlap and topics are correlated. Treat the eight unadjusted alerts as exploratory.

After four weeks of history, estimate next week's share using weighted sums of previous mentions and low ratings. The newest week has weight 1, the one before it 0.72 and so on. Every forecast uses only past observations. The mean absolute error averages all 126 brand-topic-week comparisons equally. A pooled four-week mean is marginally better and is the simpler operational choice. The remaining 18 rows in the signal file forecast 27 July through 2 August 2026, with actual results blank. This is a historical demonstration.

## SQL and BI

The reviews table stores a sequential row key, role, brand, week, stars, low-rating flag, observed and predicted classes (0, 1, 2), rival flag, preference cue and dictionary indicator. The mentions bridge stores each matching topic. See [SQL views](../sql/analysis.sql).

The BI extract has one row per brand, week and topic. Brand-week totals repeat nine times. The Power BI measures divide repeated counts by the number of visible topics. Tableau uses the fixed nine-topic layout. Topic shares use the low-rating denominator for the selected topic. A filter changes the displayed window, while flags retain the original four-week baseline.

## Checks

The repository checks compare SQL views, embedded BI sources, XML field bindings, report geometry, generated HTML, confusion matrices and forecasts. Full verification runs the JavaScript engine on 5,123 examples and reproduces the training pipeline’s held-out predictions, rule matches and topic F1 values. The desktop reports have been structurally checked. Visual rendering and expression execution in Power BI Desktop and Tableau still require a desktop check.
