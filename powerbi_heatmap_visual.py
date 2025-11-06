
 Power BI Python Visual: Fraud Risk Heatmap
 Paste this code in a Python visual in Power BI

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np

 dataset is the Power BI table passed to Python
df = dataset.copy()

 Create risk matrix
risk_matrix = df.groupby(['category', 'risk_level']).size().unstack(fill_value=0)

Create heatmap
plt.figure(figsize=(12, 8))
sns.heatmap(risk_matrix, 
           annot=True, 
           fmt='d', 
           cmap='Reds',
           cbar_kws={'label': 'Number of Customers'})

plt.title('Customer Risk Distribution by Category', fontsize=16, fontweight='bold')
plt.xlabel('Risk Level', fontsize=12)
plt.ylabel('Transaction Category', fontsize=12)
plt.xticks(rotation=45)
plt.yticks(rotation=0)
plt.tight_layout()
plt.show()
