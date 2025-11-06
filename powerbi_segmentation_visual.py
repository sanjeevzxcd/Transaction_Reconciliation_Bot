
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
