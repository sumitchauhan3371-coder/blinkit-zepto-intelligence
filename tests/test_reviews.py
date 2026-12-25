import pandas as pd
from unittest import TestCase

from src.dataset import load
from src.prepare import TOPICS
from src.reviews import BRANDS, classify, co_mentions, interval, load_model, window


class Reviews(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model=load_model()
        cls.weekly=pd.DataFrame(load()["weeks"])

    def test_every_window(self):
        for n in range(1,12):
            selected, totals, gaps = window(self.weekly, n)
            self.assertEqual(len(selected),2*n)
            self.assertTrue((totals.Low+totals.Mixed+totals.High == totals.Reviews).all())
            self.assertTrue(gaps[BRANDS].apply(lambda x:x.between(0,1)).all().all())
        self.assertEqual(totals.Reviews.tolist(),[453,4670])
        self.assertEqual(totals.Low.tolist(),[331,3738])
        self.assertEqual(totals["Refunds & returns"].tolist(),[159,1080])
        self.assertAlmostEqual(gaps.at["Refunds & returns","Gap (pp)"],19.14379791768705)
        self.assertEqual(window(self.weekly,4)[1].Low.tolist(),[172,1287])
        for n in [0,12]:
            with self.assertRaises(ValueError):
                window(self.weekly,n)

    def test_co_mentions(self):
        for n in (1,4,11):
            selected,sums,_=window(self.weekly,n)
            for topic in TOPICS:
                pairs=co_mentions(topic,selected.Week.min())
                self.assertNotIn(topic,pairs.index)
                self.assertTrue((pairs <= sums[topic]).all().all())
        self.assertEqual(co_mentions("Refunds & returns","2026-05-11").loc["Support"].tolist(),[91,530])
        with self.assertRaises(ValueError):
            co_mentions("unknown","2026-05-11")

    def test_intervals(self):
        for hits in (0,1,6,10):
            lo,hi=interval(hits,10)
            self.assertLessEqual(lo, hits/10)
            self.assertGreaterEqual(hi,hits/10)
        with self.assertRaises(ValueError):
            interval(0,0)

    def test_language_and_empty_inputs(self):
        demo=classify("Delivery late aayi aur refund nahi mila. Bahut kharab service.", self.model)
        self.assertEqual(demo["guess"],0)
        self.assertEqual(demo["tags"],["Refunds & returns","Delivery time"])
        self.assertIn("Refunds & returns",demo["suggestions"])
        self.assertAlmostEqual(sum(demo["probabilities"]),1)
        self.assertEqual(classify("बहुत अच्छा, सामान जल्दी आया।",self.model)["guess"],2)
        self.assertEqual(classify("very bad service and no support",self.model)["guess"],0)
        self.assertIn("Order accuracy",classify("गलत सामान",self.model)["tags"])
        self.assertEqual(classify("payment payment payment",self.model)["tags"],["Payments"])
        for value in ("","1234 🚲"):
            self.assertEqual(classify(value,self.model)["guess"],-1)
