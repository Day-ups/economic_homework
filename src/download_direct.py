import urllib.request
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'raw')
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

def download_file(url, filename):
    filepath = os.path.join(DATA_DIR, filename)
    print(f"Downloading {url} to {filename}...")
    try:
        # User-Agent header is often needed to avoid 403
        req = urllib.request.Request(
            url, 
            data=None, 
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36'
            }
        )
        with urllib.request.urlopen(req, timeout=30) as response, open(filepath, 'wb') as out_file:
            data = response.read()
            out_file.write(data)
        print(f"  ✓ Saved {len(data)} bytes to {filepath}")
    except Exception as e:
        print(f"  ❌ Failed: {e}")

# Stooq URLs for CSV download
# s=ticker, i=d (daily)
nvda_url = "https://stooq.com/q/d/l/?s=nvda.us&i=d"
# QQQ as Nasdaq 100 proxy
qqq_url = "https://stooq.com/q/d/l/?s=qqq.us&i=d"

if __name__ == "__main__":
    download_file(nvda_url, 'nvda_stock.csv')
    download_file(qqq_url, 'nasdaq100.csv')
