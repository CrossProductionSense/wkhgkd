# free signals: https://194-242-56-10.sslip.io/m/gh
import _bootstrap
import pandas as pd
from quant.screen import add_industry_ranks

data=pd.DataFrame({"industry":["A","A","B","B"],"ts_code":["1","2","3","4"],"pe_ttm":[10,20,15,30],"pb":[1,2,1.5,3],"roe":[12,8,14,7]})
print(add_industry_ranks(data))
