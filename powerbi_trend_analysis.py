
# Power BI Python Script: Fraud Trend Analysis
# This script analyzes fraud trends over time
import pandas as pd
import numpy as np

# Assume 'dataset' is the Power BI table
df = dataset.copy()

# Ensure transaction_date is datetime
df['transaction_date'] = pd.to_datetime(df['transaction_date'])

# Daily fraud trends
daily_trends = df.groupby([df['transaction_date'].dt.date, 'fraud_flag']).agg({
    'amount': ['count', 'sum', 'mean']
}).round(2)

daily_trends.columns = ['transaction_count', 'total_amount', 'avg_amount']
daily_trends = daily_trends.reset_index()

# Calculate moving averages
fraud_daily = daily_trends[daily_trends['fraud_flag'] == 'Fraudulent'].copy()
fraud_daily['fraud_count_ma7'] = fraud_daily['transaction_count'].rolling(window=7).mean()
fraud_daily['fraud_amount_ma7'] = fraud_daily['total_amount'].rolling(window=7).mean()

# Trend indicators
fraud_daily['trend_direction'] = np.where(
    fraud_daily['fraud_count_ma7'] > fraud_daily['fraud_count_ma7'].shift(1),
    'Increasing', 'Decreasing'
)

# Return the result for Power BI
result = fraud_daily
