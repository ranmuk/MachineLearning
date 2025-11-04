# Nifty 50 Long/Short Trading Strategy

A comprehensive algorithmic trading strategy for the Nifty 50 index using multiple technical indicators and pattern analysis.

## Overview

This project implements a quantitative trading strategy that generates BUY (LONG), SELL (SHORT), and HOLD signals for the Nifty 50 index based on historical price data. The strategy combines multiple technical indicators to identify optimal entry and exit points.

## Features

- **10 Years of Historical Data**: Analyzes Nifty 50 daily OHLCV data from 2015-2025
- **Multiple Technical Indicators**:
  - Moving Averages (SMA 20, 50, 200 & EMA 12, 26)
  - Relative Strength Index (RSI)
  - MACD (Moving Average Convergence Divergence)
  - Bollinger Bands
  - Average True Range (ATR)
  - Average Directional Index (ADX)
  - Rate of Change (ROC)
  - Volume Analysis

- **Signal Generation**: Combines multiple indicators with a threshold-based approach (60% condition agreement)
- **Backtesting Engine**: Tests strategy performance with realistic trade execution
- **Performance Metrics**: Sharpe Ratio, Maximum Drawdown, Total Returns
- **Visualization**: Comprehensive charts showing signals, indicators, and portfolio performance

## Strategy Logic

### Long (BUY) Signals

A LONG signal is generated when **at least 60%** of the following conditions are met:

1. **Golden Cross**: SMA 50 > SMA 200 AND SMA 20 > SMA 50
2. **RSI**: Between 30 and 70 (not oversold/overbought)
3. **MACD**: MACD > Signal Line AND Histogram > 0
4. **Bollinger Bands**: Price > Middle Band
5. **Trend**: Price > SMA 20
6. **Volume**: Above 20-day average
7. **Momentum**: Positive Rate of Change (ROC > 0)

### Short (SELL) Signals

A SHORT signal is generated when **at least 60%** of these conditions are met:

1. **Death Cross**: SMA 50 < SMA 200 AND SMA 20 < SMA 50
2. **RSI**: Overbought (>70) or Oversold (<30)
3. **MACD**: MACD < Signal Line AND Histogram < 0
4. **Bollinger Bands**: Price < Middle Band
5. **Trend**: Price < SMA 20
6. **Volume**: Reasonable volume confirmation
7. **Momentum**: Negative Rate of Change (ROC < 0)

### Neutral (HOLD) Signals

When neither LONG nor SHORT conditions meet the 60% threshold, the strategy remains neutral.

## Results Summary

**Backtest Performance (₹10,00,000 initial capital):**

- **Final Portfolio Value**: ₹29,08,453.74
- **Total Return**: 190.85%
- **Sharpe Ratio**: 0.36
- **Maximum Drawdown**: -29.70%
- **Total Trades**: 741
- **Time Period**: ~10 years (2015-2025)

**Signal Distribution:**
- LONG signals: 1,357 days (52%)
- SHORT signals: 548 days (21%)
- NEUTRAL signals: 702 days (27%)

**Comparison:**
- Buy & Hold Return: 1,040.56%
- Strategy Return: 190.85%

*Note: The buy-and-hold strategy outperformed this active trading strategy in this backtest, suggesting that for long-term Nifty 50 investment, a passive approach might be more effective. However, this active strategy provides risk management through position exits and short positions.*

## Files in This Repository

1. **download_nifty50_alternative.py** - Downloads/generates Nifty 50 historical data
2. **nifty50_trading_strategy.py** - Main strategy implementation and backtesting
3. **nifty50_10years_data.csv** - Raw historical OHLCV data
4. **nifty50_with_signals.csv** - Complete dataset with all indicators and signals
5. **nifty50_trades.csv** - All trades executed by the strategy
6. **strategy_summary.csv** - Summary statistics
7. **nifty50_strategy_analysis.png** - Visual analysis charts
8. **signal_distribution.png** - Trading signals distribution

## Installation & Usage

### Prerequisites

```bash
pip install pandas numpy matplotlib seaborn scikit-learn requests
```

### Running the Strategy

1. **Download Data**:
```bash
python3 download_nifty50_alternative.py
```

2. **Run Strategy & Backtest**:
```bash
python3 nifty50_trading_strategy.py
```

3. **View Results**:
   - Check generated CSV files for detailed data
   - View PNG files for visual analysis

## Code Structure

### Class: `Nifty50TradingStrategy`

**Methods:**
- `calculate_technical_indicators()` - Computes all technical indicators
- `generate_signals()` - Creates trading signals based on indicator thresholds
- `backtest_strategy()` - Simulates trading and calculates performance
- `plot_strategy()` - Generates visualization charts
- `save_results()` - Exports data and summary

## Strategy Improvements (Future Work)

1. **Parameter Optimization**: Use machine learning to optimize indicator parameters
2. **Risk Management**: Add stop-loss and take-profit levels
3. **Position Sizing**: Implement dynamic position sizing based on volatility
4. **Transaction Costs**: Include brokerage fees and slippage
5. **Walk-Forward Analysis**: Test on out-of-sample data
6. **Machine Learning**: Use ML models (Random Forest, LSTM) for signal generation
7. **Market Regime Detection**: Adapt strategy based on market conditions
8. **Options Strategies**: Incorporate options for hedging

## Limitations

- Historical performance doesn't guarantee future results
- Does not account for transaction costs, taxes, or slippage
- Assumes perfect order execution at closing prices
- Data may be synthetic/simulated if real data unavailable
- Short positions may have additional costs in real markets
- Does not consider dividends or corporate actions

## Disclaimer

This project is for **educational and research purposes only**. It is NOT financial advice. Trading in financial markets involves substantial risk of loss. Always consult with a qualified financial advisor before making investment decisions.

## Technical Details

**Data Source**: Yahoo Finance / NSE India (or simulated realistic data)
**Programming Language**: Python 3.x
**Key Libraries**: Pandas, NumPy, Matplotlib, Seaborn

## License

This project is open source and available for educational purposes.

## Contributing

Feel free to fork this repository and submit pull requests for improvements!

---

**Created**: November 2025
**Author**: Trading Strategy Research