-- SQLite. All denominators use reviews in the shared 11-week comparison.
CREATE VIEW brand_summary AS
SELECT brand, count(*) reviews, sum(low) low_stars, avg(low) low_share,
       avg(rating) mean_rating, sum(rival) rival_mentions, sum("switch") preference_mentions,
       avg(pred = label) model_accuracy
FROM reviews WHERE role='Compare' GROUP BY brand;

CREATE VIEW topic_share AS
WITH sizes AS (
  SELECT week, brand, sum(low) AS complaints FROM reviews WHERE role='Compare' GROUP BY week,brand
)
SELECT s.week,s.brand,t.topic,s.complaints,count(m.id) hits, 1.0*count(m.id)/s.complaints share
FROM sizes s CROSS JOIN topics t
LEFT JOIN (SELECT r.week,r.brand,r.id,mt.topic FROM reviews r JOIN mentions mt USING(id)
           WHERE r.role='Compare' AND r.low=1) m
ON m.week=s.week AND m.brand=s.brand AND m.topic=t.topic
GROUP BY s.week,s.brand,t.topic;

CREATE VIEW topic_gap AS
WITH a AS (
  SELECT topic,brand,1.0*sum(hits)/sum(complaints) frac FROM topic_share GROUP BY topic,brand
)
SELECT b.topic,b.frac AS blinkit,z.frac AS zepto,100*(b.frac-z.frac) AS blinkit_minus_zepto_pp
FROM a b JOIN a z ON b.topic=z.topic WHERE b.brand='Blinkit' AND z.brand='Zepto'
ORDER BY abs(b.frac-z.frac) DESC;

CREATE VIEW weekly_changes AS
SELECT *,share-lag(share) OVER(PARTITION BY brand,topic ORDER BY week) AS change
FROM topic_share;

