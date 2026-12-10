# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
import unittest
import pandas as pd
from quant.backtest import run_backtest

class BacktestTests(unittest.TestCase):
    def test_signal_is_delayed_one_session(self):
        idx=pd.date_range("2025-01-01",periods=4); px=pd.Series([100,110,121,133.1],index=idx); sig=pd.Series([1,0,0,0],index=idx)
        result=run_backtest(px,sig,commission=0,slippage=0)
        self.assertEqual(result.positions.tolist(),[0,1,0,0])
    def test_target_positions_are_bounded(self):
        idx=pd.date_range("2025-01-01",periods=3); result=run_backtest(pd.Series([1,1,1],idx),pd.Series([-1,2,2],idx))
        self.assertTrue(result.positions.between(0,1).all())

if __name__=="__main__": unittest.main()
