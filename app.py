"""BasketWatch • Review comparison and text scoring with Streamlit."""
import json
import pandas as pd
import streamlit as st

import ui
from reviews import BANDS, BRANDS, OUT, RULES, TOPICS, classify, co_mentions, interval, load_model, window

COLORS = ["#107661", "#6547B7"]
PAGES = ["Brand comparison", "Complaint explorer", "Weekly alerts", "Review lab", "Model results"]
page = ui.start("BasketWatch", "Blinkit and Zepto", PAGES,
                "11 May to 26 July 2026\n\nTwo Google Play review samples. Topic counts can overlap.", "🛒")
data = json.loads((OUT/"dashboard.json").read_text(encoding="utf8"))
weekly = pd.DataFrame(data["weeks"])
if page in PAGES[:2]:
    n = st.sidebar.slider("Weeks to include", 1, 11, 11, key="weeks")
    selected, sums, gaps = window(weekly, n)
    start = pd.Timestamp(selected.Week.min()).strftime("%d %B").lstrip("0")
    dates = f"{start} to 26 July 2026 · {n} weeks" if n>1 else "Week of 20 July 2026"


def compare():
    ui.title("Brand comparison", dates)
    ui.cards(("Sample size", f"{sums.Reviews.sum():,}"), ("Low ratings", f"{sums.Low.sum():,}"),
             ("Blinkit average", f"{sums.at['Blinkit','Stars']/sums.at['Blinkit','Reviews']:.2f} / 5"),
             ("Zepto average", f"{sums.at['Zepto','Stars']/sums.at['Zepto','Reviews']:.2f} / 5"))
    name = gaps.index[0]
    gap = gaps.iloc[0]["Gap (pp)"]
    higher = BRANDS[0] if gap>0 else BRANDS[1]
    st.info(f"The largest gap is in **{name.lower()}**. Its share of low ratings is {abs(gap):.1f} percentage points higher for {higher}.")
    left, right = st.columns([1.5, 1])
    with left, st.container(border=True):
        metric = st.selectbox("Weekly trend", ["Low rating share","Average stars","Review volume","Rival mention share"])
        series = {"Low rating share": selected.Low/selected.Reviews, "Average stars": selected.Stars/selected.Reviews,
                  "Review volume": selected.Reviews, "Rival mention share": selected.Rival/selected.Reviews}[metric]
        chart = selected.assign(Value=series).pivot(index="Week", columns="Brand", values="Value").reset_index()
        ui.lines(chart, "Week", BRANDS, COLORS, pct=metric.endswith("share"), dates=True)
    with right, st.container(border=True):
        st.subheader("Rating mix")
        for brand in BRANDS:
            row = sums.loc[brand]
            st.write(f"**{brand}** · {row.Reviews:,} reviews")
            st.progress(float(row.Low/row.Reviews), text=f"{row.Low/row.Reviews:.1%} rated 1 or 2 stars")
            st.caption(f"{row.Mixed:,} mixed · {row.High:,} positive · {row.Rival:,} mention the other brand")
    st.caption("The samples differ in size and how they were collected. Mentions cannot establish lost customers or service quality across either platform.")
    ui.export(selected, "brand_weeks", "Download weekly results")


def topics():
    ui.title("Complaint explorer", dates+" · Shares use one- and two-star reviews only.")
    topic = st.selectbox("Complaint", TOPICS, index=1, key="topic")
    left, right = st.columns(2)
    for col, brand in zip((left,right), BRANDS):
        count, size = int(sums.at[brand,topic]), int(sums.at[brand,"Low"])
        lo, hi = interval(count,size)
        with col, st.container(border=True):
            st.metric(brand, f"{count/size:.1%}")
            st.caption(f"{count:,} of {size:,} low ratings · 95% Wilson interval {lo:.1%} to {hi:.1%}")
    st.caption("The intervals describe sampling uncertainty under independent observations. They cannot correct selection bias.")
    plot = selected.assign(Share=selected[topic]/selected.Low).pivot(index="Week",columns="Brand",values="Share").reset_index()
    ui.lines(plot,"Week",BRANDS,COLORS,pct=True,dates=True,height=210)
    st.write("**Suggested experiment**")
    st.write(RULES["topics"][TOPICS.index(topic)][2])
    a,b=st.columns(2)
    with a:
        st.subheader("Topic gaps")
        st.caption("Share in % of low ratings. Gap in percentage points, Blinkit minus Zepto.")
        result = gaps.copy()
        result[BRANDS] = result[BRANDS]*100
        st.dataframe(result.round(2),width="stretch")
        ui.export(result.reset_index(),"topic_gaps")
    with b:
        st.subheader("Mentioned together")
        st.caption(f"Number of low ratings mentioning {topic.lower()} and each other issue.")
        together=co_mentions(topic, selected.Week.min())
        st.dataframe(together.sort_values("Blinkit",ascending=False),width="stretch")
        ui.export(together.reset_index(),"co_mentions","Download co-mentions")


def alerts():
    ui.title("Weekly alerts", "Compare a week against the previous four pooled weeks. The last row for each topic is a historical forecast.")
    a,b,c = st.columns(3)
    brand=a.selectbox("Brand",["Both"]+BRANDS)
    rise=b.slider("Minimum rise (pp)",0,40,5)
    adjusted=c.checkbox("Use adjusted p-values",value=True)
    rows=pd.DataFrame(data["signals"])
    if brand!="Both":
        rows=rows[rows.brand==brand]
    known = rows.dropna(subset=["actual"]).copy()
    known["Rise (pp)"]=100*(known.actual-known.reference)
    mask=(known.total>=20)&(known.hits>=5)&(known["Rise (pp)"]>=rise)&(known["q" if adjusted else "p"]<.05)
    matches=known[mask].sort_values("Rise (pp)",ascending=False)
    ui.cards(("Weekly checks",len(known)), ("Alerts",len(matches)),
             ("4-week mean error",f"{100*(known.actual-known.reference).abs().mean():.2f} pp"))
    st.caption("The adjusted test accounts for all 126 comparisons. Unadjusted alerts are exploratory.")
    if len(matches):
        st.dataframe(matches[["brand","topic","week","hits","total","Rise (pp)","p","q"]].round(4),hide_index=True,width="stretch")
    else:
        st.info("No alerts met these criteria. Turn off adjustment to inspect preliminary signals.")
    st.subheader("Forecast for the week of 27 July 2026")
    future=rows[rows.actual.isna()][["brand","topic","reference","estimate","previous"]].copy()
    future.columns=["Brand","Topic","4-week mean","Recency weighted","Prior week"]
    st.dataframe(future.round(3),hide_index=True,width="stretch")
    st.caption("Forecasts are fractions of low ratings. Outcomes for this week are unavailable.")
    download=known.assign(alert=mask)
    ui.export(download, "alert_checks", "Download all checks")


@st.cache_resource
def model():
    return load_model()


def lab():
    ui.title("Review lab", "Scores come from the bundled text model. Use fictional examples and omit personal details.")
    samples={"Hinglish":"Delivery late aayi aur refund nahi mila. Bahut kharab service.",
             "Hindi":"बहुत अच्छा, सामान जल्दी आया।", "English":"The payment failed twice and my order never arrived.",
             "Write your own":""}
    choice=st.selectbox("Example",list(samples))
    text=st.text_area("Review text",samples[choice],max_chars=3000,key=f"text_{choice}")
    result=classify(text,model())
    if result["guess"]<0:
        st.info("No familiar terms. Add more detail for a rating estimate.")
    else:
        ui.cards(("Estimated rating",BANDS[result["guess"]]),("Recognised terms",result["terms"]))
        ui.bars(pd.DataFrame({"Rating":BANDS,"Score":result["probabilities"]}),"Rating","Score",COLORS[1],True)
        st.write("**Supporting terms**")
        st.text(", ".join(result["reasons"]) or "No positive terms for this class")
    left, right=st.columns(2)
    for col,name,field in [(left,"Keyword matches","tags"),(right,"Suggested topics","suggestions")]:
        col.write(f"**{name}**")
        col.write(" · ".join(result[field]) or "None")
    st.caption("Scores are uncalibrated. Topic models approximate keyword rules. Only a small dictionary covers Hindi and Hinglish.")


def results():
    ui.title("Model results","7,771 earlier reviews for training · 5,123 later reviews for evaluation")
    group=st.selectbox("Evaluation sample",["Overall"]+BRANDS)
    report=data["evaluation"][group]
    ui.cards(("Reviews",f"{report['n']:,}"), ("Accuracy",f"{report['accuracy']:.1%}"),
             ("Macro F1",f"{report['macro']:.3f}"), ("Majority baseline F1",f"{report['naiveMacro']:.3f}"))
    st.subheader("Observed versus predicted ratings")
    table=pd.DataFrame(report["matrix"],columns=["Predicted "+x for x in BANDS],index=BANDS)
    st.dataframe(table,width="stretch")
    st.write(f"Of {table.iloc[1].sum()} three-star reviews, **{table.iloc[1,1]}** were classified correctly. "
             "Check this class separately before using the scores for triage.")
    st.subheader("Agreement with topic rules")
    st.caption("F1 against automated labels across both brands. Human-labelled accuracy has not been measured.")
    agreement=pd.Series(model()["agreement"],name="F1").rename_axis("Topic").reset_index()
    ui.bars(agreement,"Topic","F1",COLORS[0],True)


[compare,topics,alerts,lab,results][PAGES.index(page)]()
