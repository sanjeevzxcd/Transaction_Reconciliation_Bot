
# Power BI Python Visual: Fraud Amount Distribution
# Paste this code in a Python visual in Power BI

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

# dataset is the Power BI table passed to Python
df = dataset.copy()

# Separate fraud and legitimate transactions
fraud_amounts = df[df['fraud'] == 1]['amount']
legit_amounts = df[df['fraud'] == 0]['amount']

# Create distribution plot
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

# Histogram comparison
ax1.hist(legit_amounts, bins=50, alpha=0.7, label='Legitimate', color='green', density=True)
ax1.hist(fraud_amounts, bins=50, alpha=0.7, label='Fraudulent', color='red', density=True)
ax1.set_xlabel('Transaction Amount ($)')
ax1.set_ylabel('Density')
ax1.set_title('Transaction Amount Distribution')
ax1.legend()
ax1.set_xlim(0, 1000)  # Focus on main range

# Box plot comparison
data_for_box = [legit_amounts, fraud_amounts]
ax2.boxplot(data_for_box, labels=['Legitimate', 'Fraudulent'])
ax2.set_ylabel('Transaction Amount ($)')
ax2.set_title('Amount Distribution by Transaction Type')
ax2.set_ylim(0, 1000)  # Focus on main range

plt.tight_layout()
plt.show()
