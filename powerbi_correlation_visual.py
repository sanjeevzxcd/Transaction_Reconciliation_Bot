
# Power BI Python Visual: Correlation Analysis
# Paste this code in a Python visual in Power BI

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

# dataset is the Power BI table passed to Python
df = dataset.copy()

# Select numeric columns for correlation
numeric_cols = ['age', 'amount', 'fraud', 'step']
correlation_matrix = df[numeric_cols].corr()

# Create correlation heatmap
plt.figure(figsize=(10, 8))
mask = np.triu(np.ones_like(correlation_matrix, dtype=bool))
sns.heatmap(correlation_matrix, 
           mask=mask,
           annot=True, 
           cmap='RdBu_r', 
           center=0,
           square=True,
           linewidths=0.5,
           cbar_kws={"shrink": .8})

plt.title('Correlation Matrix: Key Variables', fontsize=16, fontweight='bold')
plt.tight_layout()
plt.show()
