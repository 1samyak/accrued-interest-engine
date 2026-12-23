import unittest
from accrued_interest_engine import run


class TestTool(unittest.TestCase):
    def base(self, **extra):
        d=dict(previous_coupon='2026-01-01',next_coupon='2026-07-01',settlement='2026-04-01',face='1000',annual_coupon_rate='0.06'); d.update(extra); return d
    def test_actual_360(self):
        r=run(self.base(day_count='ACT/360'))
        self.assertEqual(r['accrued_interest'],'15.00')
    def test_actual_365(self):
        self.assertEqual(run(self.base())['accrued_interest'],'14.79')
    def test_30e(self):
        r=run(self.base(previous_coupon='2026-01-31',settlement='2026-03-31',day_count='30E/360'))
        self.assertEqual(r['numerator_days'],60)
    def test_regular_full_period(self):
        r=run(self.base(settlement='2026-07-01',day_count='ACT/ACT-REGULAR'))
        self.assertEqual(r['accrued_interest'],'30.00')
    def test_zero_days(self):
        self.assertEqual(run(self.base(settlement='2026-01-01'))['accrued_interest'],'0.00')
    def test_outside(self):
        with self.assertRaises(ValueError): run(self.base(settlement='2027-01-01'))
    def test_unsupported(self):
        with self.assertRaises(ValueError): run(self.base(day_count='Actual'))


if __name__ == "__main__":
    unittest.main()
