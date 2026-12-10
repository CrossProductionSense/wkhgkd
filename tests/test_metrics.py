# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
import unittest
import pandas as pd
from quant.metrics import cagr,max_drawdown,sharpe,sortino,summarize

class MetricsTests(unittest.TestCase):
    def test_drawdown_is_zero_for_rising_equity(self):
        self.assertEqual(max_drawdown(pd.Series([1.,1.1,1.2])),0.)
    def test_summary_reports_total_return(self):
        self.assertAlmostEqual(summarize(pd.Series([1.,1.25]))["total_return"],.25)
    def test_flat_returns_have_zero_sharpe(self):
        self.assertEqual(sharpe(pd.Series([0.,0.,0.])),0.)

if __name__=="__main__": unittest.main()
