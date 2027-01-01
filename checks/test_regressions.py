import unittest
from run import impact
from work.compare import compare

BASE = dict(
    OrderID="D0100",
    Region="Rabat",
    ProductID="A1",
    PromisedDate="2025-05-10",
    DeliveryDate="2025-05-10",
    OrderedQty="5",
    DeliveredQty="5",
)


class ReconciliationRegressionTests(unittest.TestCase):
    def test_region_change_does_not_affect_otif(self):
        updated = dict(BASE, Region="Casablanca")
        self.assertEqual(
            compare([BASE], [updated]),
            [("D0100", "Region", "Rabat", "Casablanca")],
        )
        self.assertEqual(impact([BASE], [updated]), [])

    def test_blank_order_id_in_received_raises(self):
        bad = dict(BASE, OrderID="   ")
        with self.assertRaises(ValueError):
            compare([BASE], [bad])

    def test_padded_order_id_raises(self):
        padded = dict(BASE, OrderID=" D0100 ")
        with self.assertRaises(ValueError):
            compare([padded], [BASE])

    def test_missing_field_raises_instead_of_empty_string(self):
        incomplete = {k: v for k, v in BASE.items() if k != "DeliveredQty"}
        with self.assertRaises(ValueError):
            compare([BASE], [incomplete])

    def test_padded_order_id_in_sql_raises(self):
        source = [dict(BASE, OrderID="D0060", OrderedQty="42", DeliveredQty="42")]
        received = [dict(BASE, OrderID=" D0060 ", OrderedQty="42", DeliveredQty="41")]
        with self.assertRaises(ValueError):
            impact(source, received)

    def test_missing_column_in_sql_raises(self):
        incomplete = {k: v for k, v in BASE.items() if k != "DeliveredQty"}
        with self.assertRaises(ValueError):
            impact([BASE], [incomplete])


if __name__ == "__main__":
    unittest.main()
