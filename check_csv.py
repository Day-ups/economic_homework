import os

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data', 'raw')

def check_file(filename):
    filepath = os.path.join(DATA_DIR, filename)
    print(f"--- Checking {filename} ---")
    if not os.path.exists(filepath):
        print("File not found")
        return
    
    with open(filepath, 'r', encoding='utf-8') as f:
        try:
            for _ in range(10):
                line = f.readline()
                if not line: break
                print(line.strip())
        except Exception as e:
            print(f"Error reading file: {e}")

check_file('nvda_stock.csv')
check_file('nasdaq100.csv')