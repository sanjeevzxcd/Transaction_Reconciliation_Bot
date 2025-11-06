
# Power BI Python Script: Anomaly Detection
# This script identifies anomalous transactions
import pandas as pd
import numpy as np
from scipy import stats

# Assume 'dataset' is the Power BI table
df = dataset.copy()

# Calculate z-scores for amount anomalies
df['amount_zscore'] = np.abs(stats.zscore(df['amount']))
df['is_amount_anomaly'] = df['amount_zscore'] > 3

# Time-based anomalies (if transaction_date exists)
if 'transaction_date' in df.columns:
    df['transaction_date'] = pd.to_datetime(df['transaction_date'])
    df['hour'] = df['transaction_date'].dt.hour
    df['is_unusual_time'] = (df['hour'] < 6) | (df['hour'] > 22)

# Velocity anomalies per customer
customer_velocity = df.groupby('customer').size()
velocity_threshold = customer_velocity.quantile(0.95)
high_velocity_customers = customer_velocity[customer_velocity > velocity_threshold].index

df['is_high_velocity'] = df['customer'].isin(high_velocity_customers)

# Combined anomaly score
df['anomaly_score'] = (
    df['is_amount_anomaly'].astype(int) * 40 +
    df.get('is_unusual_time', 0).astype(int) * 30 +
    df['is_high_velocity'].astype(int) * 30
)

df['anomaly_level'] = pd.cut(df['anomaly_score'],
                           bins=[0, 20, 40, 60, 100],
                           labels=['Normal', 'Low', 'Medium', 'High'])

# Return the result for Power BI
result = df[['customer', 'amount', 'anomaly_score', 'anomaly_level', 
            'is_amount_anomaly', 'is_high_velocity']]
