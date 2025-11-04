"""
Nifty 50 Long/Short Trading Strategy
Based on multiple technical indicators and pattern analysis
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

# Set style for better visualizations
sns.set_style('darkgrid')
plt.rcParams['figure.figsize'] = (15, 10)

class Nifty50TradingStrategy:
    def __init__(self, data_file='nifty50_10years_data.csv'):
        """Initialize the trading strategy with historical data"""
        self.df = pd.read_csv(data_file, index_col='Date', parse_dates=True)
        self.signals = None

    def calculate_technical_indicators(self):
        """Calculate various technical indicators"""
        print("Calculating technical indicators...")

        # 1. Moving Averages
        self.df['SMA_20'] = self.df['Close'].rolling(window=20).mean()
        self.df['SMA_50'] = self.df['Close'].rolling(window=50).mean()
        self.df['SMA_200'] = self.df['Close'].rolling(window=200).mean()
        self.df['EMA_12'] = self.df['Close'].ewm(span=12, adjust=False).mean()
        self.df['EMA_26'] = self.df['Close'].ewm(span=26, adjust=False).mean()

        # 2. RSI (Relative Strength Index)
        delta = self.df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        self.df['RSI'] = 100 - (100 / (1 + rs))

        # 3. MACD (Moving Average Convergence Divergence)
        self.df['MACD'] = self.df['EMA_12'] - self.df['EMA_26']
        self.df['MACD_Signal'] = self.df['MACD'].ewm(span=9, adjust=False).mean()
        self.df['MACD_Histogram'] = self.df['MACD'] - self.df['MACD_Signal']

        # 4. Bollinger Bands
        self.df['BB_Middle'] = self.df['Close'].rolling(window=20).mean()
        bb_std = self.df['Close'].rolling(window=20).std()
        self.df['BB_Upper'] = self.df['BB_Middle'] + (bb_std * 2)
        self.df['BB_Lower'] = self.df['BB_Middle'] - (bb_std * 2)
        self.df['BB_Width'] = (self.df['BB_Upper'] - self.df['BB_Lower']) / self.df['BB_Middle']

        # 5. Volume Analysis
        self.df['Volume_SMA_20'] = self.df['Volume'].rolling(window=20).mean()
        self.df['Volume_Ratio'] = self.df['Volume'] / self.df['Volume_SMA_20']

        # 6. Price Rate of Change
        self.df['ROC'] = ((self.df['Close'] - self.df['Close'].shift(10)) /
                          self.df['Close'].shift(10)) * 100

        # 7. Average True Range (ATR) for volatility
        high_low = self.df['High'] - self.df['Low']
        high_close = np.abs(self.df['High'] - self.df['Close'].shift())
        low_close = np.abs(self.df['Low'] - self.df['Close'].shift())
        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = np.max(ranges, axis=1)
        self.df['ATR'] = true_range.rolling(14).mean()

        # 8. Trend Strength
        self.df['ADX'] = self.calculate_adx()

        print(f"Technical indicators calculated. Shape: {self.df.shape}")

    def calculate_adx(self, period=14):
        """Calculate Average Directional Index (ADX) for trend strength"""
        high = self.df['High']
        low = self.df['Low']
        close = self.df['Close']

        plus_dm = high.diff()
        minus_dm = -low.diff()
        plus_dm[plus_dm < 0] = 0
        minus_dm[minus_dm < 0] = 0

        tr = self.df['ATR'] * period if 'ATR' in self.df.columns else 1

        plus_di = 100 * (plus_dm.ewm(alpha=1/period).mean() / tr)
        minus_di = 100 * (minus_dm.ewm(alpha=1/period).mean() / tr)

        dx = (np.abs(plus_di - minus_di) / (plus_di + minus_di)) * 100
        adx = dx.ewm(alpha=1/period).mean()

        return adx

    def generate_signals(self):
        """
        Generate trading signals based on multiple indicators
        Signal: 1 = LONG, -1 = SHORT, 0 = HOLD/NEUTRAL
        """
        print("Generating trading signals...")

        self.df['Signal'] = 0
        self.df['Signal_Strength'] = 0.0

        # Create conditions for LONG signals
        long_conditions = []
        short_conditions = []

        # Condition 1: Moving Average Crossovers (Golden Cross)
        long_conditions.append((self.df['SMA_50'] > self.df['SMA_200']) &
                              (self.df['SMA_20'] > self.df['SMA_50']))
        short_conditions.append((self.df['SMA_50'] < self.df['SMA_200']) &
                               (self.df['SMA_20'] < self.df['SMA_50']))

        # Condition 2: RSI conditions
        long_conditions.append((self.df['RSI'] > 30) & (self.df['RSI'] < 70))  # Not overbought
        short_conditions.append((self.df['RSI'] > 70) | (self.df['RSI'] < 30))  # Overbought or oversold

        # Condition 3: MACD
        long_conditions.append((self.df['MACD'] > self.df['MACD_Signal']) &
                              (self.df['MACD_Histogram'] > 0))
        short_conditions.append((self.df['MACD'] < self.df['MACD_Signal']) &
                               (self.df['MACD_Histogram'] < 0))

        # Condition 4: Bollinger Bands
        long_conditions.append(self.df['Close'] > self.df['BB_Middle'])
        short_conditions.append(self.df['Close'] < self.df['BB_Middle'])

        # Condition 5: Price above/below key moving averages
        long_conditions.append(self.df['Close'] > self.df['SMA_20'])
        short_conditions.append(self.df['Close'] < self.df['SMA_20'])

        # Condition 6: Volume confirmation
        long_conditions.append(self.df['Volume_Ratio'] > 1.0)
        short_conditions.append(self.df['Volume_Ratio'] > 0.8)

        # Condition 7: Positive/Negative momentum
        long_conditions.append(self.df['ROC'] > 0)
        short_conditions.append(self.df['ROC'] < 0)

        # Calculate signal strength (percentage of conditions met)
        long_score = sum(long_conditions) / len(long_conditions)
        short_score = sum(short_conditions) / len(short_conditions)

        # Generate signals based on threshold
        threshold = 0.6  # At least 60% of conditions must be met

        self.df.loc[long_score >= threshold, 'Signal'] = 1  # LONG
        self.df.loc[short_score >= threshold, 'Signal'] = -1  # SHORT
        self.df.loc[(long_score < threshold) & (short_score < threshold), 'Signal'] = 0  # HOLD

        self.df['Signal_Strength'] = np.where(self.df['Signal'] == 1, long_score,
                                             np.where(self.df['Signal'] == -1, short_score, 0))

        # Add signal changes (entry/exit points)
        self.df['Position'] = self.df['Signal'].diff()

        print(f"Signals generated:")
        print(f"  LONG signals: {(self.df['Signal'] == 1).sum()}")
        print(f"  SHORT signals: {(self.df['Signal'] == -1).sum()}")
        print(f"  NEUTRAL signals: {(self.df['Signal'] == 0).sum()}")

    def backtest_strategy(self, initial_capital=1000000):
        """
        Backtest the trading strategy
        """
        print(f"\nBacktesting strategy with initial capital: ₹{initial_capital:,.2f}")

        # Initialize portfolio
        self.df['Portfolio_Value'] = initial_capital
        self.df['Returns'] = self.df['Close'].pct_change()
        self.df['Strategy_Returns'] = 0.0

        capital = initial_capital
        position = 0  # 0 = no position, 1 = long, -1 = short
        entry_price = 0
        shares = 0

        portfolio_values = []
        trades = []

        for i in range(1, len(self.df)):
            current_signal = self.df['Signal'].iloc[i]
            current_price = self.df['Close'].iloc[i]
            previous_signal = self.df['Signal'].iloc[i-1]

            # Entry logic
            if current_signal == 1 and position == 0:  # Enter LONG
                shares = capital / current_price
                entry_price = current_price
                position = 1
                trades.append({
                    'Date': self.df.index[i],
                    'Type': 'BUY',
                    'Price': current_price,
                    'Shares': shares,
                    'Capital': capital
                })

            elif current_signal == -1 and position == 0:  # Enter SHORT
                shares = capital / current_price
                entry_price = current_price
                position = -1
                trades.append({
                    'Date': self.df.index[i],
                    'Type': 'SELL SHORT',
                    'Price': current_price,
                    'Shares': shares,
                    'Capital': capital
                })

            # Exit logic
            elif current_signal != position and position != 0:
                if position == 1:  # Exit LONG
                    capital = shares * current_price
                    pnl = capital - (shares * entry_price)
                    trades.append({
                        'Date': self.df.index[i],
                        'Type': 'SELL',
                        'Price': current_price,
                        'Shares': shares,
                        'Capital': capital,
                        'PnL': pnl
                    })
                elif position == -1:  # Exit SHORT
                    pnl = (entry_price - current_price) * shares
                    capital = capital + pnl
                    trades.append({
                        'Date': self.df.index[i],
                        'Type': 'COVER SHORT',
                        'Price': current_price,
                        'Shares': shares,
                        'Capital': capital,
                        'PnL': pnl
                    })

                position = 0
                shares = 0
                entry_price = 0

            # Calculate current portfolio value
            if position == 1:
                portfolio_value = shares * current_price
            elif position == -1:
                portfolio_value = capital + (entry_price - current_price) * shares
            else:
                portfolio_value = capital

            portfolio_values.append(portfolio_value)
            self.df.loc[self.df.index[i], 'Portfolio_Value'] = portfolio_value

        # Performance metrics
        final_value = portfolio_values[-1] if portfolio_values else initial_capital
        total_return = ((final_value - initial_capital) / initial_capital) * 100

        # Calculate additional metrics
        self.df['Strategy_Returns'] = self.df['Portfolio_Value'].pct_change()
        sharpe_ratio = self.calculate_sharpe_ratio(self.df['Strategy_Returns'])
        max_drawdown = self.calculate_max_drawdown(self.df['Portfolio_Value'])

        # Print results
        print(f"\n{'='*60}")
        print(f"BACKTEST RESULTS")
        print(f"{'='*60}")
        print(f"Initial Capital: ₹{initial_capital:,.2f}")
        print(f"Final Value: ₹{final_value:,.2f}")
        print(f"Total Return: {total_return:.2f}%")
        print(f"Total Trades: {len(trades)}")
        print(f"Sharpe Ratio: {sharpe_ratio:.2f}")
        print(f"Max Drawdown: {max_drawdown:.2f}%")

        # Buy and hold comparison
        buy_hold_return = ((self.df['Close'].iloc[-1] - self.df['Close'].iloc[0]) /
                          self.df['Close'].iloc[0]) * 100
        print(f"\nBuy & Hold Return: {buy_hold_return:.2f}%")
        print(f"Strategy Outperformance: {total_return - buy_hold_return:.2f}%")

        # Save trades to CSV
        trades_df = pd.DataFrame(trades)
        trades_df.to_csv('nifty50_trades.csv', index=False)
        print(f"\nTrades saved to 'nifty50_trades.csv'")

        return trades_df

    def calculate_sharpe_ratio(self, returns, risk_free_rate=0.06):
        """Calculate Sharpe Ratio (annualized)"""
        excess_returns = returns - risk_free_rate/252
        return np.sqrt(252) * excess_returns.mean() / excess_returns.std()

    def calculate_max_drawdown(self, portfolio_values):
        """Calculate maximum drawdown"""
        cumulative = portfolio_values
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max * 100
        return drawdown.min()

    def plot_strategy(self):
        """Visualize the trading strategy"""
        print("\nGenerating visualizations...")

        fig, axes = plt.subplots(4, 1, figsize=(15, 12))

        # Plot 1: Price and Moving Averages
        ax1 = axes[0]
        ax1.plot(self.df.index, self.df['Close'], label='Close Price', linewidth=1)
        ax1.plot(self.df.index, self.df['SMA_20'], label='SMA 20', alpha=0.7)
        ax1.plot(self.df.index, self.df['SMA_50'], label='SMA 50', alpha=0.7)
        ax1.plot(self.df.index, self.df['SMA_200'], label='SMA 200', alpha=0.7)

        # Mark buy and sell signals
        buy_signals = self.df[self.df['Position'] == 1]
        sell_signals = self.df[self.df['Position'] == -1]

        ax1.scatter(buy_signals.index, buy_signals['Close'],
                   color='green', marker='^', s=100, label='Buy Signal', zorder=5)
        ax1.scatter(sell_signals.index, sell_signals['Close'],
                   color='red', marker='v', s=100, label='Sell Signal', zorder=5)

        ax1.set_title('Nifty 50 Price and Trading Signals', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Price (₹)')
        ax1.legend(loc='best')
        ax1.grid(True)

        # Plot 2: RSI
        ax2 = axes[1]
        ax2.plot(self.df.index, self.df['RSI'], label='RSI', color='purple')
        ax2.axhline(y=70, color='r', linestyle='--', alpha=0.5, label='Overbought (70)')
        ax2.axhline(y=30, color='g', linestyle='--', alpha=0.5, label='Oversold (30)')
        ax2.fill_between(self.df.index, 30, 70, alpha=0.1)
        ax2.set_title('Relative Strength Index (RSI)', fontsize=12, fontweight='bold')
        ax2.set_ylabel('RSI')
        ax2.legend(loc='best')
        ax2.grid(True)
        ax2.set_ylim([0, 100])

        # Plot 3: MACD
        ax3 = axes[2]
        ax3.plot(self.df.index, self.df['MACD'], label='MACD', color='blue')
        ax3.plot(self.df.index, self.df['MACD_Signal'], label='Signal Line', color='red')
        ax3.bar(self.df.index, self.df['MACD_Histogram'], label='Histogram',
               alpha=0.3, color='gray')
        ax3.set_title('MACD Indicator', fontsize=12, fontweight='bold')
        ax3.set_ylabel('MACD')
        ax3.legend(loc='best')
        ax3.grid(True)

        # Plot 4: Portfolio Value
        ax4 = axes[3]
        ax4.plot(self.df.index, self.df['Portfolio_Value'],
                label='Strategy Portfolio Value', color='green', linewidth=2)

        # Buy and hold comparison
        initial_capital = self.df['Portfolio_Value'].iloc[0]
        buy_hold = initial_capital * (self.df['Close'] / self.df['Close'].iloc[0])
        ax4.plot(self.df.index, buy_hold, label='Buy & Hold',
                color='blue', alpha=0.7, linewidth=2)

        ax4.set_title('Portfolio Value Over Time', fontsize=12, fontweight='bold')
        ax4.set_xlabel('Date')
        ax4.set_ylabel('Portfolio Value (₹)')
        ax4.legend(loc='best')
        ax4.grid(True)

        plt.tight_layout()
        plt.savefig('nifty50_strategy_analysis.png', dpi=300, bbox_inches='tight')
        print("Visualization saved as 'nifty50_strategy_analysis.png'")

        # Additional plot: Signal distribution
        fig2, ax = plt.subplots(figsize=(10, 6))
        signal_counts = self.df['Signal'].value_counts()
        colors = ['red', 'gray', 'green']
        labels = ['SHORT', 'NEUTRAL', 'LONG']
        ax.bar(range(len(signal_counts)), signal_counts.values, color=colors)
        ax.set_xticks(range(len(signal_counts)))
        ax.set_xticklabels(labels)
        ax.set_title('Distribution of Trading Signals', fontsize=14, fontweight='bold')
        ax.set_ylabel('Count')
        plt.savefig('signal_distribution.png', dpi=300, bbox_inches='tight')
        print("Signal distribution saved as 'signal_distribution.png'")

    def save_results(self):
        """Save the complete dataset with signals"""
        output_file = 'nifty50_with_signals.csv'
        self.df.to_csv(output_file)
        print(f"\nComplete data with signals saved to '{output_file}'")

        # Save summary statistics
        summary = {
            'Total Days': len(self.df),
            'Long Signals': (self.df['Signal'] == 1).sum(),
            'Short Signals': (self.df['Signal'] == -1).sum(),
            'Neutral Signals': (self.df['Signal'] == 0).sum(),
            'Average Signal Strength': self.df['Signal_Strength'].mean(),
            'Data Start Date': str(self.df.index[0]),
            'Data End Date': str(self.df.index[-1])
        }

        summary_df = pd.DataFrame([summary])
        summary_df.to_csv('strategy_summary.csv', index=False)
        print(f"Strategy summary saved to 'strategy_summary.csv'")


def main():
    """Main execution function"""
    print("="*60)
    print("NIFTY 50 LONG/SHORT TRADING STRATEGY")
    print("="*60)

    # Initialize strategy
    strategy = Nifty50TradingStrategy('nifty50_10years_data.csv')

    # Calculate technical indicators
    strategy.calculate_technical_indicators()

    # Generate trading signals
    strategy.generate_signals()

    # Backtest the strategy
    trades = strategy.backtest_strategy(initial_capital=1000000)

    # Plot results
    strategy.plot_strategy()

    # Save results
    strategy.save_results()

    print("\n" + "="*60)
    print("STRATEGY ANALYSIS COMPLETE!")
    print("="*60)
    print("\nGenerated files:")
    print("  1. nifty50_with_signals.csv - Complete data with all indicators and signals")
    print("  2. nifty50_trades.csv - All trades executed by the strategy")
    print("  3. strategy_summary.csv - Summary statistics")
    print("  4. nifty50_strategy_analysis.png - Visual analysis of the strategy")
    print("  5. signal_distribution.png - Distribution of trading signals")


if __name__ == "__main__":
    main()
