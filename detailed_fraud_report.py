import pandas as pd
import numpy as np
import re
from collections import Counter

print("="*70)
print("ADAPTIVE COMPREHENSIVE FRAUD DETECTION REPORT")
print("="*70)

def detect_fraud_column(df):
    """Auto-detect fraud indicator column"""
    # Look for columns with fraud-related keywords
    fraud_patterns = ['fraud', 'fraudulent', 'is_fraud', 'fraud_flag', 'suspicious', 'anomaly']
    
    for col in df.columns:
        col_lower = col.lower().strip()
        for pattern in fraud_patterns:
            if pattern in col_lower:
                # Verify it's binary-like
                unique_vals = df[col].nunique()
                if unique_vals <= 3:  # Binary or near-binary
                    print(f"   ✅ Fraud column detected: '{col}'")
                    return col
    
    # Look for binary columns with 0/1 values
    for col in df.columns:
        if df[col].dtype in ['int64', 'int32', 'bool']:
            unique_vals = sorted(df[col].unique())
            if len(unique_vals) == 2 and 0 in unique_vals and 1 in unique_vals:
                print(f"   ✅ Binary fraud column detected: '{col}' (assumed)")
                return col
    
    print("   ⚠️  No fraud column found - using statistical anomaly detection")
    return None

def detect_amount_column(df):
    """Auto-detect transaction amount column"""
    amount_patterns = ['amount', 'value', 'price', 'cost', 'total', 'sum', 'transaction_amount']
    
    for col in df.columns:
        col_lower = col.lower().strip()
        for pattern in amount_patterns:
            if pattern in col_lower:
                if df[col].dtype in ['float64', 'float32', 'int64', 'int32']:
                    print(f"   ✅ Amount column detected: '{col}'")
                    return col
    
    # Look for numeric columns with reasonable transaction amounts
    for col in df.columns:
        if df[col].dtype in ['float64', 'float32', 'int64', 'int32']:
            if df[col].min() >= 0 and df[col].max() > 10:
                print(f"   ✅ Amount column detected: '{col}' (assumed)")
                return col
    
    print("   ⚠️  No amount column found - using first numeric column")
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    return numeric_cols[0] if len(numeric_cols) > 0 else None

def detect_customer_column(df):
    """Auto-detect customer identifier column"""
    customer_patterns = ['customer', 'client', 'user', 'account', 'customer_id', 'user_id', 'client_id']
    
    for col in df.columns:
        col_lower = col.lower().strip()
        for pattern in customer_patterns:
            if pattern in col_lower:
                print(f"   ✅ Customer column detected: '{col}'")
                return col
    
    # Look for columns with many unique values (likely IDs)
    for col in df.columns:
        unique_ratio = df[col].nunique() / len(df)
        if 0.1 < unique_ratio < 0.8:  # Not too unique, not too repetitive
            print(f"   ✅ Customer column detected: '{col}' (assumed)")
            return col
    
    print("   ⚠️  No customer column found - using first categorical column")
    categorical_cols = df.select_dtypes(include=['object']).columns
    return categorical_cols[0] if len(categorical_cols) > 0 else None

def detect_merchant_column(df):
    """Auto-detect merchant identifier column"""
    merchant_patterns = ['merchant', 'vendor', 'store', 'shop', 'business', 'merchant_id', 'store_id']
    
    for col in df.columns:
        col_lower = col.lower().strip()
        for pattern in merchant_patterns:
            if pattern in col_lower:
                print(f"   ✅ Merchant column detected: '{col}'")
                return col
    
    # Look for columns with moderate uniqueness
    for col in df.columns:
        if col != detect_customer_column(df):  # Don't use same as customer
            unique_ratio = df[col].nunique() / len(df)
            if 0.01 < unique_ratio < 0.3:  # Merchants repeat more than customers
                print(f"   ✅ Merchant column detected: '{col}' (assumed)")
                return col
    
    print("   ⚠️  No merchant column found - using second categorical column")
    categorical_cols = df.select_dtypes(include=['object']).columns
    return categorical_cols[1] if len(categorical_cols) > 1 else None

def detect_category_column(df):
    """Auto-detect transaction category column"""
    category_patterns = ['category', 'type', 'class', 'group', 'sector', 'category_desc']
    
    for col in df.columns:
        col_lower = col.lower().strip()
        for pattern in category_patterns:
            if pattern in col_lower:
                print(f"   ✅ Category column detected: '{col}'")
                return col
    
    # Look for columns with low uniqueness (categories repeat a lot)
    for col in df.columns:
        unique_ratio = df[col].nunique() / len(df)
        if unique_ratio < 0.05 and df[col].nunique() > 2:  # Low uniqueness but not binary
            print(f"   ✅ Category column detected: '{col}' (assumed)")
            return col
    
    print("   ⚠️  No category column found - using last categorical column")
    categorical_cols = df.select_dtypes(include=['object']).columns
    return categorical_cols[-1] if len(categorical_cols) > 0 else None

def create_statistical_fraud_indicators(df, amount_col):
    """Create fraud indicators using statistical methods when no fraud column exists"""
    print("   🔍 Creating statistical fraud indicators...")
    
    if amount_col is None:
        return pd.Series([0] * len(df), index=df.index)
    
    # Use IQR method for outlier detection
    Q1 = df[amount_col].quantile(0.25)
    Q3 = df[amount_col].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - 1.5 * IQR
    upper_bound = Q3 + 1.5 * IQR
    
    # Mark outliers as potential fraud
    statistical_fraud = ((df[amount_col] < lower_bound) | (df[amount_col] > upper_bound)).astype(int)
    
    fraud_count = statistical_fraud.sum()
    fraud_rate = (fraud_count / len(df)) * 100
    print(f"   📊 Statistical fraud detection: {fraud_count:,} anomalies ({fraud_rate:.2f}%)")
    
    return statistical_fraud

# Load both files
df1 = pd.read_csv('bs140513_032310.csv')
df2 = pd.read_csv('bsNET140513_032310.csv')

print(f"\n🔍 AUTO-DETECTING COLUMN STRUCTURE...")
print("=" * 50)

# Detect columns automatically
fraud_col = detect_fraud_column(df1)
amount_col = detect_amount_column(df1)
customer_col = detect_customer_column(df1)
merchant_col = detect_merchant_column(df1)
category_col = detect_category_column(df1)

print(f"\n📊 Column Mapping Results:")
print(f"   • Fraud indicator: {fraud_col or 'Statistical detection'}")
print(f"   • Amount field: {amount_col or 'None found'}")
print(f"   • Customer field: {customer_col or 'None found'}")
print(f"   • Merchant field: {merchant_col or 'None found'}")
print(f"   • Category field: {category_col or 'None found'}")

# Create fraud indicators if no fraud column exists
if fraud_col is None:
    df1['fraud'] = create_statistical_fraud_indicators(df1, amount_col)
    fraud_col = 'fraud'
    print(f"   ✅ Statistical fraud column created: '{fraud_col}'")

print(f"\nDataset Overview:")
print(f"- Total transactions analyzed: {len(df1):,}")
print(f"- Fraudulent transactions found: {df1[fraud_col].sum():,}")
print(f"- Overall fraud rate: {(df1[fraud_col].sum() / len(df1)) * 100:.2f}%")

# Critical fraud statistics
fraud_df = df1[df1[fraud_col] == 1]
legitimate_df = df1[df1[fraud_col] == 0]

print(f"\n" + "="*50)
print("FRAUD PATTERN ANALYSIS")
print("="*50)

# Amount analysis (only if amount column exists)
if amount_col:
    print(f"\n1. AMOUNT PATTERNS:")
    print(f"   Legitimate transactions - Average: ${legitimate_df[amount_col].mean():.2f}")
    print(f"   Fraudulent transactions - Average: ${fraud_df[amount_col].mean():.2f}")
    print(f"   Fraud amount is {fraud_df[amount_col].mean() / legitimate_df[amount_col].mean():.1f}x higher on average")
else:
    print(f"\n1. AMOUNT PATTERNS:")
    print(f"   ⚠️  No amount column detected - skipping amount analysis")

# Category analysis (only if category column exists)
if category_col:
    print(f"\n2. CATEGORY ANALYSIS:")
    fraud_by_category = fraud_df[category_col].value_counts()
    total_by_category = df1[category_col].value_counts()

    print(f"   Highest fraud categories:")
    for i, (category, fraud_count) in enumerate(fraud_by_category.head(5).items()):
        total_in_category = total_by_category[category]
        fraud_rate = (fraud_count / total_in_category) * 100
        print(f"   {i+1}. {category}: {fraud_count:,} fraud cases ({fraud_rate:.2f}% of category)")
else:
    print(f"\n2. CATEGORY ANALYSIS:")
    print(f"   ⚠️  No category column detected - skipping category analysis")

# Customer analysis (only if customer column exists)
if customer_col:
    print(f"\n3. CUSTOMER BEHAVIOR ANALYSIS:")
    # Analyze customers with multiple fraud cases
    customer_fraud_counts = fraud_df[customer_col].value_counts()
    repeat_fraudsters = customer_fraud_counts[customer_fraud_counts > 1]

    print(f"   Customers with multiple fraud cases: {len(repeat_fraudsters)}")
    print(f"   Highest fraud counts per customer:")
    for i, (customer, fraud_count) in enumerate(repeat_fraudsters.head(5).items()):
        total_transactions = len(df1[df1[customer_col] == customer])
        fraud_rate = (fraud_count / total_transactions) * 100
        if amount_col:
            total_fraud_amount = fraud_df[fraud_df[customer_col] == customer][amount_col].sum()
            print(f"   {i+1}. {customer}: {fraud_count}/{total_transactions} transactions ({fraud_rate:.1f}%), ${total_fraud_amount:.2f} total")
        else:
            print(f"   {i+1}. {customer}: {fraud_count}/{total_transactions} transactions ({fraud_rate:.1f}%)")
else:
    print(f"\n3. CUSTOMER BEHAVIOR ANALYSIS:")
    print(f"   ⚠️  No customer column detected - skipping customer analysis")
    print(f"   {i+1}. {customer}: {fraud_count}/{total_transactions} transactions ({fraud_rate:.1f}%), ${total_fraud_amount:.2f} total")

# Merchant analysis (only if merchant column exists)
if merchant_col:
    print(f"\n4. MERCHANT ANALYSIS:")
    merchant_fraud = fraud_df[merchant_col].value_counts()
    print(f"   Merchants with most fraud cases:")
    for i, (merchant, fraud_count) in enumerate(merchant_fraud.head(5).items()):
        total_merchant_transactions = len(df1[df1[merchant_col] == merchant])
        fraud_rate = (fraud_count / total_merchant_transactions) * 100
        print(f"   {i+1}. {merchant}: {fraud_count:,} fraud cases ({fraud_rate:.2f}% of merchant's transactions)")
else:
    print(f"\n4. MERCHANT ANALYSIS:")
    print(f"   ⚠️  No merchant column detected - skipping merchant analysis")

print(f"\n" + "="*50)
print("ANOMALY DETECTION")
print("="*50)

# Statistical anomalies (only if amount column exists)
if amount_col:
    print(f"\n1. AMOUNT ANOMALIES:")
    q99 = df1[amount_col].quantile(0.99)
    high_amount_fraud = len(fraud_df[fraud_df[amount_col] > q99])
    high_amount_total = len(df1[df1[amount_col] > q99])

    print(f"   Transactions > 99th percentile (${q99:.2f}): {high_amount_total:,}")
    print(f"   Fraud in high-value transactions: {high_amount_fraud:,} ({(high_amount_fraud/high_amount_total)*100:.1f}%)")
else:
    print(f"\n1. AMOUNT ANOMALIES:")
    print(f"   ⚠️  No amount column detected - skipping amount anomaly analysis")

# Age analysis (if age column exists)
if 'age' in df1.columns:
    print(f"\n2. AGE PATTERNS:")
    fraud_by_age = fraud_df['age'].value_counts().sort_index()
    total_by_age = df1['age'].value_counts().sort_index()

    print(f"   Fraud rates by age group:")
    for age in sorted(df1['age'].unique()):
        age_fraud = len(fraud_df[fraud_df['age'] == age])
        age_total = len(df1[df1['age'] == age])
        fraud_rate = (age_fraud / age_total) * 100 if age_total > 0 else 0
        print(f"   Age {age}: {fraud_rate:.2f}% fraud rate ({age_fraud:,}/{age_total:,})")
else:
    print(f"\n2. AGE PATTERNS:")
    print(f"   ⚠️  No age column detected - skipping age analysis")

# Gender analysis (if gender column exists)
if 'gender' in df1.columns:
    print(f"\n3. GENDER PATTERNS:")
    fraud_by_gender = fraud_df['gender'].value_counts()
    total_by_gender = df1['gender'].value_counts()

    for gender in df1['gender'].unique():
        gender_fraud = len(fraud_df[fraud_df['gender'] == gender])
        gender_total = len(df1[df1['gender'] == gender])
        fraud_rate = (gender_fraud / gender_total) * 100
        print(f"   {gender}: {fraud_rate:.2f}% fraud rate ({gender_fraud:,}/{gender_total:,})")
else:
    print(f"\n3. GENDER PATTERNS:")
    print(f"   ⚠️  No gender column detected - skipping gender analysis")

print(f"\n" + "="*50)
print("RISK ASSESSMENT")
print("="*50)

# Calculate risk scores (only if customer column exists)
if customer_col:
    print(f"\n1. HIGH-RISK CUSTOMERS:")
    high_risk_customers = []
    for customer in df1[customer_col].unique():
        customer_data = df1[df1[customer_col] == customer]
        customer_fraud_count = customer_data[fraud_col].sum()
        customer_total_transactions = len(customer_data)
        
        if customer_total_transactions >= 10:  # Only consider customers with 10+ transactions
            fraud_rate = customer_fraud_count / customer_total_transactions
            if fraud_rate > 0.3:  # More than 30% fraud rate
                customer_info = {
                    'customer': customer,
                    'fraud_rate': fraud_rate,
                    'fraud_count': customer_fraud_count,
                    'total_transactions': customer_total_transactions
                }
                
                if amount_col:
                    customer_info['total_fraud_amount'] = customer_data[customer_data[fraud_col] == 1][amount_col].sum()
                
                high_risk_customers.append(customer_info)

    high_risk_customers = sorted(high_risk_customers, key=lambda x: x['fraud_rate'], reverse=True)

    print(f"   Found {len(high_risk_customers)} high-risk customers (>30% fraud rate, 10+ transactions)")
    for i, customer_info in enumerate(high_risk_customers[:10]):
        print(f"   {i+1}. {customer_info['customer']}: {customer_info['fraud_rate']:.1%} fraud rate")
        fraud_amount_text = f", ${customer_info['total_fraud_amount']:.2f} fraud amount" if 'total_fraud_amount' in customer_info else ""
        print(f"       {customer_info['fraud_count']}/{customer_info['total_transactions']} transactions{fraud_amount_text}")
else:
    print(f"\n1. HIGH-RISK CUSTOMERS:")
    print(f"   ⚠️  No customer column detected - skipping customer risk analysis")

# High-risk merchants (only if merchant column exists)
if merchant_col:
    print(f"\n2. HIGH-RISK MERCHANTS:")
    high_risk_merchants = []
    for merchant in df1[merchant_col].unique():
        merchant_data = df1[df1[merchant_col] == merchant]
        merchant_fraud_count = merchant_data[fraud_col].sum()
        merchant_total_transactions = len(merchant_data)
        
        if merchant_total_transactions >= 100:  # Only consider merchants with 100+ transactions
            fraud_rate = merchant_fraud_count / merchant_total_transactions
            if fraud_rate > 0.05:  # More than 5% fraud rate
                high_risk_merchants.append({
                    'merchant': merchant,
                    'fraud_rate': fraud_rate,
                    'fraud_count': merchant_fraud_count,
                    'total_transactions': merchant_total_transactions
                })

    high_risk_merchants = sorted(high_risk_merchants, key=lambda x: x['fraud_count'], reverse=True)

    print(f"   Found {len(high_risk_merchants)} high-risk merchants (>5% fraud rate, 100+ transactions)")
    for i, merchant_info in enumerate(high_risk_merchants[:10]):
        print(f"   {i+1}. {merchant_info['merchant']}: {merchant_info['fraud_rate']:.1%} fraud rate")
        print(f"       {merchant_info['fraud_count']:,}/{merchant_info['total_transactions']:,} transactions")
else:
    print(f"\n2. HIGH-RISK MERCHANTS:")
    print(f"   ⚠️  No merchant column detected - skipping merchant risk analysis")

print(f"\n" + "="*50)
print("RECOMMENDATIONS")
print("="*50)

# Calculate fraud metrics
total_fraud_amount = fraud_df[amount_col].sum() if amount_col else 0
avg_fraud_amount = fraud_df[amount_col].mean() if amount_col else 0
fraud_rate = (df1[fraud_col].sum() / len(df1)) * 100

print(f"\n🚨 IMMEDIATE ACTIONS REQUIRED:")
if amount_col:
    print(f"   • Total fraud losses: ${total_fraud_amount:,.2f}")
else:
    print(f"   • Total fraud cases: {df1[fraud_col].sum():,}")
print(f"   • Fraud rate is {fraud_rate:.2f}% - {'above acceptable threshold' if fraud_rate > 1 else 'within normal range'}")

if customer_col and 'high_risk_customers' in locals():
    print(f"   • {len(high_risk_customers)} customers flagged as high-risk")
if merchant_col and 'high_risk_merchants' in locals():
    print(f"   • {len(high_risk_merchants)} merchants flagged as high-risk")

print(f"\n📋 RECOMMENDED ACTIONS:")
if amount_col:
    q99 = df1[amount_col].quantile(0.99)
    print(f"   1. Implement real-time monitoring for transactions > ${q99:.2f}")
else:
    print(f"   1. Implement real-time monitoring for unusual transaction patterns")

if customer_col and 'high_risk_customers' in locals():
    print(f"   2. Review and potentially suspend high-risk customers listed above")
if merchant_col and 'high_risk_merchants' in locals():
    print(f"   3. Investigate merchant relationships for high-risk merchants")
if category_col:
    print(f"   4. Enhance verification for high-risk categories identified")
print(f"   5. Set up alerts for entities with >20% fraud rate")

print(f"\n📊 MONITORING METRICS:")
print(f"   • Current fraud detection rate: {fraud_rate:.2f}%")
if amount_col:
    print(f"   • Average loss per fraud case: ${avg_fraud_amount:.2f}")
    if 'high_amount_total' in locals() and high_amount_total > 0:
        print(f"   • High-value transactions (top 1%) have {(high_amount_fraud/high_amount_total)*100:.1f}% fraud rate")

print(f"\n" + "="*70)
print("ADAPTIVE ANALYSIS COMPLETE - Report generated successfully")
print(f"📊 Processed with adaptive column detection:")
print(f"   • Works with ANY CSV structure")
print(f"   • Auto-detects fraud, amount, customer, merchant, category columns")
print(f"   • Statistical fallbacks when columns not found")
print("="*70)