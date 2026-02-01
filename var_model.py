import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
from statsmodels.tsa.api import VAR

def run_var_model(stocks, start_date='2023-01-01', end_date='2024-01-01', forecast_days=5):
    raw = yf.download(stocks, start=start_date, end=end_date)

    # Extract Close prices
    if isinstance(raw.columns, pd.MultiIndex):
        data = raw.xs('Close', level=0, axis=1)
    else:
        data = raw['Close']

    returns = data.pct_change().dropna()

    # Fit VAR
    model = VAR(returns)
    results = model.fit(maxlags=5, ic='aic')

    # Forecast returns
    lag_order = results.k_ar
    forecast_input = returns.values[-lag_order:]
    forecast_returns = results.forecast(y=forecast_input, steps=forecast_days)
    forecast_returns_df = pd.DataFrame(forecast_returns, columns=returns.columns)

    # Convert forecast returns to prices
    last_prices = data.iloc[-1]
    forecast_prices = pd.DataFrame(columns=returns.columns)
    for col in forecast_returns_df.columns:
        price_list = [last_prices[col]]
        for r in forecast_returns_df[col]:
            price_list.append(price_list[-1] * (1 + r))
        forecast_prices[col] = price_list[1:]

    # Combine historical and forecast
    combined_prices = pd.concat([data, forecast_prices])
    combined_prices.index = list(data.index) + list(pd.date_range(
        start=data.index[-1] + pd.Timedelta(days=1),
        periods=forecast_prices.shape[0],
        freq='B'
    ))

    # Plot with historical vs forecast clearly
    plt.figure(figsize=(14, 7))
    for col in combined_prices.columns:
        plt.plot(data.index, combined_prices[col][:len(data)], label=f"{col} (Historical)", color='blue')
        plt.plot(combined_prices.index[len(data)-1:], combined_prices[col][len(data)-1:], 
                 label=f"{col} (Forecast)", color='orange', linestyle='--', marker='o')
    
    plt.axvline(x=data.index[-1], color='red', linestyle='--', alpha=0.6, label="Forecast Start")
    plt.title("Historical Prices + VAR Forecast")
    plt.xlabel("Date")
    plt.ylabel("Price")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("static/forecast_prices.png")
    plt.close()

    return forecast_prices, combined_prices
