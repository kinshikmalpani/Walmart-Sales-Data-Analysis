import unittest
from datetime import date
from pathlib import Path
import pandas as pd
from streamlit.testing.v1 import AppTest
from sales_data import DATA_PATH, prepare_data, filter_data, kpis, temporal_sales

APP = str(Path(__file__).resolve().parents[1] / "streamlit_app.py")

class DataTests(unittest.TestCase):
    def setUp(self):
        self.raw = pd.read_csv(DATA_PATH).head(2)

    def test_dates_duplicates_and_totals(self):
        data, report = prepare_data(pd.concat([self.raw, self.raw.iloc[[0]]]))
        self.assertEqual(report["duplicate_rows"], 1)
        self.assertEqual(data.iloc[0]["Date"], pd.Timestamp("2019-01-05"))
        self.assertAlmostEqual(kpis(data)["Sales"], 629.1915)
        self.assertEqual(kpis(data)["Invoices"], 2)
        self.assertAlmostEqual(kpis(data)["Average invoice"], 314.59575)

    def test_invalid_records_and_schema(self):
        bad = self.raw.copy()
        bad.loc[0, "Date"] = "31-02-2019"
        bad.loc[1, "Total"] = float("inf")
        data, report = prepare_data(bad)
        self.assertTrue(data.empty)
        self.assertEqual(report["invalid_rows"], 2)
        with self.assertRaisesRegex(ValueError, "Missing required"):
            prepare_data(self.raw.drop(columns="Total"))

    def test_filters_and_calendar_gaps(self):
        data, _ = prepare_data(self.raw)
        selected = filter_data(data, date(2019, 1, 5), date(2019, 1, 7), {"Branch": ["A"]})
        self.assertEqual(len(selected), 1)
        daily = temporal_sales(selected, "D", date(2019, 1, 5), date(2019, 1, 7))
        self.assertEqual(daily["Sales"].tolist(), [548.9715, 0, 0])
        self.assertTrue(filter_data(data, date(2019, 1, 1), date(2019, 3, 31), {"Branch": []}).empty)

class AppTests(unittest.TestCase):
    def test_initial_render_and_filters(self):
        app = AppTest.from_file(APP, default_timeout=30).run()
        self.assertFalse(app.exception)
        data, _ = prepare_data(pd.read_csv(DATA_PATH))
        self.assertEqual(app.metric[0].value, f'{data["Total"].sum():,.2f}')
        app.multiselect(key="Branch").set_value(["A"]).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, f'{data.loc[data["Branch"].eq("A"), "Total"].sum():,.2f}')
        app.radio[0].set_value("Monthly").run()
        app.selectbox[1].set_value("Average rating").run()
        self.assertFalse(app.exception)
        app.multiselect(key="Branch").set_value([]).run()
        self.assertFalse(app.exception)
        self.assertIn("No sales match", app.info[0].value)

    def test_incomplete_date_range(self):
        app = AppTest.from_file(APP, default_timeout=30).run()
        app.date_input[0].set_value((date(2019, 1, 5),)).run()
        self.assertFalse(app.exception)
        self.assertIn("end date", app.info[0].value)

if __name__ == "__main__":
    unittest.main()
