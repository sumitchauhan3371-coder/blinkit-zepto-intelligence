from unittest import TestCase
from streamlit.testing.v1 import AppTest


class Dashboard(TestCase):
    def test_controls(self):
        app=AppTest.from_file("app.py",default_timeout=25).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value,"5,123")
        app.slider(key="weeks").set_value(4).run()
        self.assertEqual(app.metric[0].value,"1,892")
        app.radio(key="page").set_value("Complaint explorer").run()
        self.assertFalse(app.exception)
        app.slider(key="weeks").set_value(11).run()
        self.assertEqual(app.metric[0].value,"48.0%")
        app.selectbox(key="topic").set_value("Delivery time").run()
        self.assertEqual(app.metric[1].value,"24.6%")
        app.radio(key="page").set_value("Weekly alerts").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[1].value,"0")
        app.checkbox[0].uncheck().run()
        self.assertEqual(app.metric[1].value,"8")
        app.radio(key="page").set_value("Review lab").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value,"1–2 stars")
        app.selectbox[0].set_value("Hindi").run()
        self.assertEqual(app.metric[0].value,"4–5 stars")
        app.radio(key="page").set_value("Model results").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value,"5,123")
