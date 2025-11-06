
# Power BI Python Visual: Time Series Analysis
# Paste this code in a Python visual in Power BI

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from datetime import datetime

# dataset is the Power BI table passed to Python
df = dataset.copy()

# Ensure transaction_date is datetime
df['transaction_date'] = pd.to_datetime(df['transaction_date'])

# Daily fraud statistics
daily_stats = df.groupby([df['transaction_date'].dt.date, 'fraud']).size().unstack(fill_value=0)
daily_stats.columns = ['Legitimate', 'Fraudulent']
daily_stats['Total'] = daily_stats['Legitimate'] + daily_stats['Fraudulent']
daily_stats['Fraud_Rate'] = (daily_stats['Fraudulent'] / daily_stats['Total'] * 100)

# Create time series plot
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 10))

# Transaction volume over time
ax1.plot(daily_stats.index, daily_stats['Legitimate'], label='Legitimate', color='green', linewidth=2)
ax1.plot(daily_stats.index, daily_stats['Fraudulent'], label='Fraudulent', color='red', linewidth=2)
ax1.fill_between(daily_stats.index, daily_stats['Fraudulent'], alpha=0.3, color='red')
ax1.set_title('Daily Transaction Volume', fontsize=14, fontweight='bold')
ax1.set_ylabel('Number of Transactions')
ax1.legend()
ax1.grid(True, alpha=0.3)

# Fraud rate over time
ax2.plot(daily_stats.index, daily_stats['Fraud_Rate'], color='darkred', linewidth=2, marker='o', markersize=3)
ax2.axhline(y=1.0, color='orange', linestyle='--', label='1% Threshold')
ax2.fill_between(daily_stats.index, daily_stats['Fraud_Rate'], alpha=0.3, color='red')
ax2.set_title('Daily Fraud Rate (%)', fontsize=14, fontweight='bold')
ax2.set_ylabel('Fraud Rate (%)')
ax2.set_xlabel('Date')
ax2.legend()
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.show()
