import pandas_datareader.data as web
import pandas as pd
import os
from datetime import datetime

# 配置目录
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'raw')
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

start_date = '2020-01-01'
end_date = datetime.today().strftime('%Y-%m-%d')

def fetch_from_stooq():
    print("正在尝试从 Stooq (备用数据源) 下载数据...")
    
    try:
        # 1. 下载英伟达数据 (NVDA.US)
        print("下载 NVDA.US ...")
        nvda = web.DataReader('NVDA.US', 'stooq', start_date, end_date)
        # Stooq 数据按日期倒序排列，我们需要升序
        nvda = nvda.sort_index()
        # 保存
        nvda_path = os.path.join(DATA_DIR, 'nvda_stock.csv')
        nvda.to_csv(nvda_path)
        print(f"  ✓ 成功保存: {nvda_path}")

        # 2. 下载纳斯达克100 ETF (QQQ.US) 作为大盘替代
        # 注意：^NDX 在 Stooq 上可能不稳定，QQQ 相关性 >99%，完全可以作为作业的大盘指数
        print("下载 QQQ.US (纳斯达克100 ETF)...")
        qqq = web.DataReader('QQQ.US', 'stooq', start_date, end_date)
        qqq = qqq.sort_index()
        # 为了兼容之前的代码，我们将文件名存为 nasdaq100.csv
        qqq_path = os.path.join(DATA_DIR, 'nasdaq100.csv')
        qqq.to_csv(qqq_path)
        print(f"  ✓ 成功保存: {qqq_path}")
        
    except Exception as e:
        print(f"❌ Stooq 下载失败: {e}")
        print("建议直接手动下载 CSV 文件放入 data/raw 目录。")

if __name__ == "__main__":
    fetch_from_stooq()
