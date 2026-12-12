import unittest
from streamlit.testing.v1 import AppTest

class AppFlow(unittest.TestCase):
    def test_historical_first_view(self):
        app=AppTest.from_file("streamlit_app.py").run()
        self.assertFalse(app.exception)
        self.assertEqual(app.selectbox[0].value,"2025-12")
        self.assertEqual(app.selectbox[1].value,"Retail")
        self.assertTrue(app.success)
        self.assertGreaterEqual(len(app.table),2)
        self.assertTrue(app.dataframe)

    def test_manual_flip_and_missing(self):
        app=AppTest.from_file("streamlit_app.py").run()
        app.radio[0].set_value("My quotes").run()
        self.assertFalse(app.exception)
        app.number_input(key="qty_Potatoes").set_value(2.0).run()
        self.assertIn("Market A costs KSh 86.00 less",app.success[0].value)
        app.number_input(key="trip1").set_value(100).run()
        self.assertIn("Market B costs KSh 34.00 less",app.success[0].value)
        app.number_input(key="priceMaize1").set_value(0.0).run()
        self.assertIn("No ranking",app.warning[0].value)
        self.assertFalse(app.exception)
if __name__=="__main__":unittest.main()
