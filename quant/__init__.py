"""
Quant Learning —— 量化自学实验场

整体流水线：
  1. data.py        用 Tushare 拉行情
  2. strategies/*   根据价格算出每日目标仓位 signal（0=空仓, 1=满仓）
  3. backtest.py    把 signal 变成净值曲线
  4. metrics.py     算收益、回撤、夏普等指标
  5. plot.py        画对比图
  6. __main__.py    命令行入口：python -m quant run ...
"""

__version__ = "0.1.0"
