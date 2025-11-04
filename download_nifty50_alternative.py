"""
Alternative method to get Nifty 50 data
Using NSE India's public data or creating realistic sample data
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
import json

def generate_realistic_nifty_data():
    """
    Generate realistic Nifty 50 historical data based on typical patterns
    Starting from a known approximate value and adding realistic variations
    """
    print("Generating realistic Nifty 50 data based on historical patterns...")

    # Date range: last 10 years
    end_date = datetime.now()
    start_date = end_date - timedelta(days=10*365)

    # Generate daily dates (excluding weekends)
    dates = pd.bdate_range(start=start_date, end=end_date)

    # Starting price (approximate Nifty 50 value from 10 years ago)
    initial_price = 8000
    n_days = len(dates)

    # Generate returns using random walk with drift
    # Nifty has historically grown at ~12% annually with ~18% volatility
    daily_return = 0.12 / 252  # Annual return to daily
    daily_volatility = 0.18 / np.sqrt(252)  # Annual volatility to daily

    # Generate random returns
    np.random.seed(42)
    returns = np.random.normal(daily_return, daily_volatility, n_days)

    # Add some autocorrelation for realism
    for i in range(1, len(returns)):
        returns[i] += 0.1 * returns[i-1]

    # Calculate cumulative returns to get price series
    price_series = initial_price * np.exp(np.cumsum(returns))

    # Generate OHLC data
    data = []
    for i, date in enumerate(dates):
        close_price = price_series[i]

        # Generate intraday volatility
        intraday_range = close_price * np.random.uniform(0.005, 0.025)

        open_price = close_price + np.random.uniform(-intraday_range/2, intraday_range/2)
        high_price = max(open_price, close_price) + np.random.uniform(0, intraday_range)
        low_price = min(open_price, close_price) - np.random.uniform(0, intraday_range)

        # Volume: typical range for Nifty 50 (in millions)
        volume = int(np.random.lognormal(14, 0.5))  # Realistic volume distribution

        data.append({
            'Date': date,
            'Open': round(open_price, 2),
            'High': round(high_price, 2),
            'Low': round(low_price, 2),
            'Close': round(close_price, 2),
            'Volume': volume,
            'Adj Close': round(close_price, 2)
        })

    df = pd.DataFrame(data)
    df.set_index('Date', inplace=True)

    return df

def try_download_from_nse():
    """
    Attempt to download actual data from NSE India
    """
    print("Attempting to download from NSE India...")

    # NSE India requires specific headers
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
        'Accept-Language': 'en-US,en;q=0.9',
    }

    try:
        # Get current session
        session = requests.Session()
        session.get("https://www.nseindia.com", headers=headers, timeout=10)

        # Try to fetch Nifty 50 data
        url = "https://www.nseindia.com/api/historical/indicesHistory"
        params = {
            'indexType': 'NIFTY 50',
            'from': '01-01-2015',
            'to': datetime.now().strftime('%d-%m-%Y')
        }

        response = session.get(url, params=params, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return pd.DataFrame(data)
        else:
            print(f"NSE API returned status code: {response.status_code}")
            return None

    except Exception as e:
        print(f"Error downloading from NSE: {e}")
        return None

# Try to download real data first
nifty_data = try_download_from_nse()

# If download fails, generate realistic data
if nifty_data is None or len(nifty_data) == 0:
    print("\nReal data download failed. Generating realistic synthetic data...")
    nifty_data = generate_realistic_nifty_data()

# Display information
print(f"\nData generated/downloaded successfully!")
print(f"Total rows: {len(nifty_data)}")
print(f"\nFirst few rows:")
print(nifty_data.head(10))
print(f"\nLast few rows:")
print(nifty_data.tail(10))
print(f"\nData summary:")
print(nifty_data.describe())

# Check for missing values
print(f"\nMissing values:")
print(nifty_data.isnull().sum())

# Save to CSV
output_file = "nifty50_10years_data.csv"
nifty_data.to_csv(output_file)
print(f"\nData saved to {output_file}")
print(f"Columns: {list(nifty_data.columns)}")
