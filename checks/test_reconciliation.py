"""Verify order reconciliation and delivery status changes."""
import unittest
from run import read, compare, impact

A = dict(OrderID="X", Region="Rabat", ProductID="A1", PromisedDate="2025-01-10",
         DeliveryDate="2025-01-10", OrderedQty="10", DeliveredQty="10")
B = dict(A, OrderID="Y", Region="Fes", DeliveredQty="8")


class OrderComparisonTests(unittest.TestCase):
    def test_order_does_not_matter(self):
        self.assertEqual(compare([A, B], [B, A]), [])

    def test_two_fields(self):
        new = dict(B, Region="Rabat", DeliveredQty="9")
        self.assertCountEqual(compare([B], [new]), [
            ("Y", "Region", "Fes", "Rabat"), ("Y", "DeliveredQty", "8", "9")])

    def test_swapped_values(self):
        result = compare([A, B], [dict(B, DeliveredQty="10"), dict(A, DeliveredQty="8")])
        self.assertCountEqual(result, [("X", "DeliveredQty", "10", "8"),
                                       ("Y", "DeliveredQty", "8", "10")])

    def test_invalid_ids(self):
        for s,t in [([A,A],[A]), ([A],[A,A]), ([A],[B]), ([A,B],[A]), ([A],[A,B]),
                    ([dict(A,OrderID=" ")],[dict(A,OrderID=" ")])]:
            with self.subTest(source=s, target=t), self.assertRaises(ValueError):
                compare(s,t)

    def test_files(self):
        s, t = read("source.csv"), read("received.csv")
        result = compare(s, t)
        self.assertEqual(len(result), 24)
        self.assertEqual(len(set(result)), 24)
        for key, field, old, new in result:
            self.assertNotEqual(old,new)
            self.assertIn(field, A)
            self.assertEqual(old,next(r[field] for r in read("source.csv") if r["OrderID"] == key))
            self.assertEqual(new,next(r[field] for r in read("received.csv") if r["OrderID"] == key))


class DeliveryStatusTests(unittest.TestCase):
    def test_status_changes(self):
        self.assertCountEqual(impact([A,B], [dict(B,DeliveredQty="10"),
                              dict(A,DeliveryDate="2025-01-11")]), [("X",1,0),("Y",0,1)])

    def test_early_and_partial(self):
        self.assertEqual(impact([A,B], [dict(A,DeliveryDate="2025-01-09"),
                                       dict(B,DeliveredQty="9")]), [])

    def test_files(self):
        rows = impact(read("source.csv"),read("received.csv"))
        self.assertEqual(len(rows), 6)
        self.assertEqual(len(set(key for key,_,_ in rows)), 6)
        for key, before, after in rows:
            for name, flag in [("source.csv",before), ("received.csv",after)]:
                r = next(row for row in read(name) if row["OrderID"]==key)
                expected = r["DeliveryDate"] <= r["PromisedDate"] and r["OrderedQty"]==r["DeliveredQty"]
                self.assertEqual(flag, int(expected))
