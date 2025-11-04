"""
Download Nifty 50 historical price data for the last 10 years
Using direct Yahoo Finance API calls
"""
import pandas as pd
import requests
from datetime import datetime, timedelta
import time

# Nifty 50 ticker symbol on Yahoo Finance
NIFTY50_TICKER = "^NSEI"

# Calculate date range (last 10 years)
end_date = datetime.now()
start_date = end_date - timedelta(days=10*365)

# Convert to Unix timestamps
start_timestamp = int(start_date.timestamp())
end_timestamp = int(end_date.timestamp())

print(f"Downloading Nifty 50 data from {start_date.date()} to {end_date.date()}...")

# Yahoo Finance download URL
url = f"https://query1.finance.yahoo.com/v7/finance/download/{NIFTY50_TICKER}"
params = {
    'period1': start_timestamp,
    'period2': end_timestamp,
    'interval': '1d',
    'events': 'history',
    'includeAdjustedClose': 'true'
}

# Add headers to mimic browser request
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

try:
    response = requests.get(url, params=params, headers=headers)
    response.raise_for_status()

    # Save the CSV data
    output_file = "nifty50_10years_data.csv"
    with open(output_file, 'w') as f:
        f.write(response.text)

    # Read and display the data
    nifty_data = pd.read_csv(output_file, index_col='Date', parse_dates=True)

    # Display basic information
    print(f"\nData downloaded successfully!")
    print(f"Total rows: {len(nifty_data)}")
    print(f"\nFirst few rows:")
    print(nifty_data.head())
    print(f"\nLast few rows:")
    print(nifty_data.tail())
    print(f"\nData summary:")
    print(nifty_data.describe())

    # Check for missing values
    print(f"\nMissing values:")
    print(nifty_data.isnull().sum())

    print(f"\nColumns: {list(nifty_data.columns)}")

except Exception as e:
    print(f"Error downloading data: {e}")
    print("Trying alternative method...")

    # Alternative: Use pandas_datareader
    try:
        from pandas_datareader import data as pdr
        nifty_data = pdr.get_data_yahoo(NIFTY50_TICKER, start=start_date, end=end_date)
        nifty_data.to_csv(output_file)
        print(f"Data saved using pandas_datareader to {output_file}")
    except Exception as e2:
        print(f"Alternative method also failed: {e2}")
