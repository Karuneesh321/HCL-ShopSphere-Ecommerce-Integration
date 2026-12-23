
import unittest
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"


class TestDataCleaning(unittest.TestCase):

    def load_dataset(self, filename):
        file_path = PROCESSED_DIR / filename
        self.assertTrue(file_path.exists(), f"{filename} does not exist")
        return pd.read_csv(file_path)

    def test_customers_dataset(self):
        df = self.load_dataset("customers.csv")
        self.assertEqual(len(df), 1000)
        self.assertFalse(df["customer_id"].isna().any())
        self.assertFalse(df["customer_id"].duplicated().any())

    def test_products_dataset(self):
        df = self.load_dataset("products.csv")
        self.assertEqual(len(df), 200)
        self.assertFalse(df["product_id"].isna().any())
        self.assertFalse(df["product_id"].duplicated().any())
        self.assertTrue((df["unit_price"] >= 0).all())
        self.assertTrue((df["stock_quantity"] >= 0).all())

    def test_website_orders_dataset(self):
        df = self.load_dataset("website_orders.csv")
        self.assertEqual(len(df), 4986)
        self.assertFalse(df["website_order_id"].isna().any())
        self.assertFalse(df["website_order_id"].duplicated().any())
        self.assertTrue((df["quantity"] > 0).all())
        self.assertTrue((df["unit_price"] >= 0).all())

    def test_mobile_orders_dataset(self):
        df = self.load_dataset("mobile_orders.csv")
        self.assertEqual(len(df), 3971)
        self.assertFalse(df["mobile_order_id"].isna().any())
        self.assertFalse(df["mobile_order_id"].duplicated().any())
        self.assertTrue((df["item_quantity"] > 0).all())
        self.assertTrue((df["selling_price"] >= 0).all())

    def test_payments_dataset(self):
        df = self.load_dataset("payments.csv")
        self.assertEqual(len(df), 8482)
        self.assertFalse(df["payment_id"].isna().any())
        self.assertFalse(df["payment_id"].duplicated().any())
        self.assertFalse(df["order_reference"].duplicated().any())
        self.assertTrue((df["payment_amount"] > 0).all())
        self.assertTrue(
            set(df["payment_status"].unique()).issubset(
                {"SUCCESS", "PENDING", "FAILED", "REFUNDED"}
            )
        )

    def test_deliveries_dataset(self):
        df = self.load_dataset("deliveries.csv")
        self.assertEqual(len(df), 7652)
        self.assertFalse(df["delivery_id"].isna().any())
        self.assertFalse(df["delivery_id"].duplicated().any())
        self.assertFalse(df["order_reference"].duplicated().any())
        self.assertFalse(df["dispatch_date"].isna().any())

        completed = df["delivery_status"].isin(["DELIVERED", "RETURNED"])
        self.assertFalse(df.loc[completed, "delivery_date"].isna().any())

        self.assertTrue(
            set(df["delivery_status"].unique()).issubset(
                {"DELIVERED", "IN_TRANSIT", "DISPATCHED", "PENDING", "RETURNED"}
            )
        )


if __name__ == "__main__":
    unittest.main()
