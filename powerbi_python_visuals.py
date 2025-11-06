"""
Power BI Python Visualizations for Fraud Detection
==================================================
This script creates Python visualizations that can be embedded in Power BI
"""

# Script 1: Advanced Fraud Heatmap
powerbi_heatmap_script = '''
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
'''

# Script 2: Fraud Amount Distribution
powerbi_distribution_script = '''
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
'''

# Script 3: Time Series Fraud Analysis
powerbi_timeseries_script = '''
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
'''

# Script 4: Customer Segmentation Analysis
powerbi_segmentation_script = '''
# Power BI Python Visual: Customer Segmentation
# Paste this code in a Python visual in Power BI

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# dataset is the Power BI table passed to Python
df = dataset.copy()

# Customer-level aggregation
customer_features = df.groupby('customer').agg({
    'amount': ['count', 'sum', 'mean', 'std'],
    'fraud': ['sum', 'mean'],
    'transaction_date': ['min', 'max']
}).round(2)

customer_features.columns = ['txn_count', 'total_amount', 'avg_amount', 'amount_std', 
                           'fraud_count', 'fraud_rate', 'first_txn', 'last_txn']

# Fill NaN values
customer_features['amount_std'] = customer_features['amount_std'].fillna(0)

# Prepare features for clustering
features_for_clustering = customer_features[['txn_count', 'avg_amount', 'fraud_rate']].copy()

# Standardize features
scaler = StandardScaler()
features_scaled = scaler.fit_transform(features_for_clustering)

# K-means clustering
kmeans = KMeans(n_clusters=4, random_state=42)
customer_features['cluster'] = kmeans.fit_predict(features_scaled)

# Create scatter plot
plt.figure(figsize=(15, 10))

# Plot 1: Transaction Count vs Average Amount colored by cluster
plt.subplot(2, 2, 1)
scatter = plt.scatter(customer_features['txn_count'], 
                     customer_features['avg_amount'],
                     c=customer_features['cluster'], 
                     cmap='viridis', alpha=0.6)
plt.xlabel('Transaction Count')
plt.ylabel('Average Amount ($)')
plt.title('Customer Segmentation: Volume vs Amount')
plt.colorbar(scatter, label='Cluster')

# Plot 2: Fraud Rate vs Transaction Count
plt.subplot(2, 2, 2)
scatter2 = plt.scatter(customer_features['txn_count'], 
                      customer_features['fraud_rate'] * 100,
                      c=customer_features['cluster'], 
                      cmap='viridis', alpha=0.6)
plt.xlabel('Transaction Count')
plt.ylabel('Fraud Rate (%)')
plt.title('Customer Segmentation: Volume vs Fraud Rate')
plt.colorbar(scatter2, label='Cluster')

# Plot 3: Cluster characteristics
plt.subplot(2, 2, 3)
cluster_summary = customer_features.groupby('cluster').agg({
    'txn_count': 'mean',
    'avg_amount': 'mean', 
    'fraud_rate': 'mean'
}).round(2)

cluster_summary['fraud_rate'] *= 100  # Convert to percentage
x = range(len(cluster_summary))
width = 0.25

plt.bar([i - width for i in x], cluster_summary['txn_count'], width, label='Avg Transactions', alpha=0.7)
plt.bar(x, cluster_summary['avg_amount'], width, label='Avg Amount ($)', alpha=0.7)
plt.bar([i + width for i in x], cluster_summary['fraud_rate'], width, label='Fraud Rate (%)', alpha=0.7)

plt.xlabel('Cluster')
plt.ylabel('Value')
plt.title('Cluster Characteristics')
plt.legend()
plt.xticks(x, [f'Cluster {i}' for i in cluster_summary.index])

# Plot 4: Risk distribution by cluster
plt.subplot(2, 2, 4)
risk_dist = customer_features.groupby(['cluster', 'fraud_rate' > 0.1]).size().unstack(fill_value=0)
risk_dist.columns = ['Low Risk', 'High Risk']
risk_dist.plot(kind='bar', stacked=True, ax=plt.gca())
plt.xlabel('Cluster')
plt.ylabel('Number of Customers')
plt.title('Risk Distribution by Cluster')
plt.legend()
plt.xticks(rotation=0)

plt.tight_layout()
plt.show()
'''

# Script 5: Correlation Analysis
powerbi_correlation_script = '''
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
'''

print("Creating Power BI Python visualization scripts...")

# Save all scripts
scripts = {
    'powerbi_heatmap_visual.py': powerbi_heatmap_script,
    'powerbi_distribution_visual.py': powerbi_distribution_script,
    'powerbi_timeseries_visual.py': powerbi_timeseries_script,
    'powerbi_segmentation_visual.py': powerbi_segmentation_script,
    'powerbi_correlation_visual.py': powerbi_correlation_script
}

for filename, script in scripts.items():
    with open(filename, 'w') as f:
        f.write(script)
    print(f"✅ Saved: {filename}")

print("\\n📊 All Power BI Python visualization scripts created!")
print("Copy and paste these scripts into Python visuals in Power BI Desktop.")