import yfinance as yf
import pandas_datareader.data as web
import pandas as pd
import os
import time
from datetime import datetime

# Global configuration
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'raw')
start_date = '2020-01-01'
end_date = datetime.today().strftime('%Y-%m-%d')

# If needed, override pandas_datareader
if not hasattr(yf, 'pdr_override'):
    pass
else:
    yf.pdr_override() # Sometimes helps with certain connections

# Ensure directories exist
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

def download_ticker(ticker, filename, max_retries=5):
    print(f"\nProcessing {filename} ({ticker})...")
    filepath = os.path.join(DATA_DIR, f'{filename}.csv')

    for i in range(max_retries):
        try:
            print(f"  Attempt {i+1} of {max_retries}...")
            # Using progress=False to reduce output noise
            data = yf.download(ticker, start=start_date, end=end_date, progress=False, timeout=30)
            
            if data is None or data.empty:
                print(f"  WARNING: Downloaded data is empty. Retrying...")
                time.sleep(2)
                continue
            
            # Check if index has more than a few rows
            if len(data) > 100:
                data.to_csv(filepath)
                print(f"  SUCCESS: Saved to {filepath}")
                return True
            else:
                print(f"  WARNING: Data seems too short ({len(data)} rows). Retrying...")
                
        except Exception as e:
            print(f"  ERROR: {str(e)}")
            time.sleep(3) # Wait before retry

    print(f"  FAILURE: Could not download {ticker} after {max_retries} attempts.")
    return False

def fetch_stock_data():
    print("=== Fetching Stock Data ===")
    download_ticker('NVDA', 'nvda_stock')
    # Use ^NDX instead of NQ=F (futures) or QQQ (ETF) as proxy if needed, but ^NDX is standard
    download_ticker('^NDX', 'nasdaq100')

def fetch_macro_data():
    print("\n=== Fetching Macro Data ===")
    gdp_path = os.path.join(DATA_DIR, 'us_gdp.csv')
    
    # Check if GDP file is already good (non-empty)
    if os.path.exists(gdp_path) and os.path.getsize(gdp_path) > 100:
        print(f"  Skipping GDP (already exists at {gdp_path})")
        return

    try:
        gdp = web.DataReader('GDP', 'fred', start_date, end_date)
        gdp.to_csv(gdp_path)
        print(f"  SUCCESS: Saved GDP data to {gdp_path}")
    except Exception as e:
        print(f"  ERROR fetching GDP: {e}")

if __name__ == "__main__":
    print(f"Data directory: {DATA_DIR}")
    fetch_stock_data()
    fetch_macro_data()
