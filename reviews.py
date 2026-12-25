"""Local rating inference and comparisons with explicit low-rating denominators."""
from collections import Counter
from contextlib import closing
import json
import math
from pathlib import Path
import sqlite3

import pandas as pd

from src.prepare import RULES, TOPICS, compiled, normalize, tokenize

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
BRANDS = ["Blinkit", "Zepto"]
BANDS = ["1–2 stars", "3 stars", "4–5 stars"]


def load_model():
    model = json.loads((OUT / "model.json").read_text(encoding="utf8"))
    model["index"] = {word: str(i) for i, word in enumerate(model["words"])}
    return model


def classify(text, model):
    """Recreate sublinear TF-IDF, rating logits and the nine sparse topic scores."""
    original = " ".join(text.lower().split())
    normal = normalize(original)
    tags = [name for name, rx in zip(TOPICS, compiled) if rx.search(original) or rx.search(normal)]
    words = tokenize(original)
    tf = Counter(words + [f"{a} {b}" for a,b in zip(words, words[1:])])
    weights = {t: (1 + math.log(n))*model["words"][t][0] for t,n in tf.items() if t in model["words"]}
    norm = math.sqrt(sum(w*w for w in weights.values()))
    result = dict(tags=tags, guess=-1, probabilities=[], reasons=[], suggestions=[], terms=len(weights))
    if not norm:
        return result
    z = list(model["bias"])
    for token, weight in weights.items():
        for i, coef in enumerate(model["words"][token][1:]):
            z[i] += weight*coef/norm
    exp = [math.exp(value-max(z)) for value in z]
    winner = z.index(max(z))
    scores = {t: w * model["words"][t][winner+1] / norm for t,w in weights.items()}
    suggested = []
    for topic, estimator in zip(TOPICS, model["topics"]):
        margin = estimator["b"] + sum(
            w * estimator["w"].get(model["index"][t], 0) / norm for t,w in weights.items()
        )
        if margin >= 0:
            suggested.append(topic)
    return dict(tags=tags, guess=winner, probabilities=[n/sum(exp) for n in exp],
                reasons=[t for t in sorted(scores,key=scores.get,reverse=True) if scores[t]>0][:4],
                suggestions=suggested, terms=len(weights))


def window(weekly, n):
    weeks = sorted(weekly.Week.unique())
    if not isinstance(n, int) or not 1 <= n <= len(weeks):
        raise ValueError("Choose a valid weekly window")
    selected = weekly[weekly.Week.isin(weeks[-n:])].copy()
    sums = selected.groupby("Brand").sum(numeric_only=True).loc[BRANDS]
    shares = sums[TOPICS].div(sums.Low, axis=0).T
    shares["Gap (pp)"] = (shares.Blinkit - shares.Zepto)*100
    shares = shares.sort_values("Gap (pp)", key=abs, ascending=False).rename_axis("Topic")
    return selected, sums, shares


def co_mentions(topic, start):
    """Count each review once per topic pair, restricted to the shared date window."""
    if topic not in TOPICS:
        raise ValueError("Unknown topic")
    query = """
        SELECT b.topic as Topic, r.brand as Brand, COUNT(DISTINCT r.id) as N
        FROM reviews r JOIN mentions a USING(id) JOIN mentions b USING(id)
        WHERE r.role='Compare' AND r.low=1 AND r.week>=? AND a.topic=? AND b.topic<>a.topic
        GROUP BY b.topic, r.brand
    """
    with closing(sqlite3.connect((OUT/"basketwatch.sqlite").as_uri()+"?mode=ro", uri=True)) as conn:
        result = pd.read_sql_query(query, conn, params=(str(start), topic))
    counts = result.pivot(index="Topic", columns="Brand", values="N")
    return counts.reindex(index=[t for t in TOPICS if t!=topic], columns=BRANDS).fillna(0).astype(int)


def interval(hits, total):
    """Wilson 95% interval for a single proportion, conditional on the review sample."""
    if not 0 <= hits <= total or total <= 0:
        raise ValueError("Invalid numerator or denominator")
    p, z = hits/total, 1.95996398454
    centre = p + z*z/(2*total)
    radius = z*math.sqrt(p*(1-p)/total + z*z/(4*total*total))
    lower = 0. if hits == 0 else (centre-radius)/(1+z*z/total)
    upper = 1. if hits == total else (centre+radius)/(1+z*z/total)
    return lower, upper
