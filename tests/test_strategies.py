# free signals: https://194-242-56-10.sslip.io/m/gh
import unittest
from helpers import price_frame
from quant.strategies import STRATEGIES

class StrategyContractTests(unittest.TestCase):
    def test_every_strategy_returns_aligned_bounded_signal(self):
        data=price_frame()
        for name,strategy in STRATEGIES.items():
            with self.subTest(strategy=name):
                signal=strategy(data)
                self.assertTrue(signal.index.equals(data.index))
                self.assertTrue(signal.fillna(0).between(0,1).all())

if __name__=="__main__": unittest.main()
