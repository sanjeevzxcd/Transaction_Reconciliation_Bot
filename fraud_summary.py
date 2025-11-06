import pandas as pd
import numpy as np

def detect_fraud_column(df):
    """Auto-detect fraud indicator column"""
    fraud_patterns = ['fraud', 'fraudulent', 'is_fraud', 'fraud_flag', 'suspicious', 'anomaly']
    
    for col in df.columns:
        col_lower = col.lower().strip()
        for pattern in fraud_patterns:
            if pattern in col_lower:
                unique_vals = df[col].nunique()
                if unique_vals <= 3:  # Binary or near-binary
                    print(f"   ✅ Fraud column detected: '{col}'")
                    return col
    
    # Look for binary columns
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
    
    # Look for numeric columns with reasonable amounts
    for col in df.columns:
        if df[col].dtype in ['float64', 'float32', 'int64', 'int32']:
            if df[col].min() >= 0 and df[col].max() > 10:
                print(f"   ✅ Amount column detected: '{col}' (assumed)")
                return col
    
    print("   ⚠️  No amount column found")
    return None

def detect_customer_column(df):
    """Auto-detect customer identifier column"""
    customer_patterns = ['customer', 'client', 'user', 'account', 'customer_id', 'user_id']
    
    for col in df.columns:
        col_lower = col.lower().strip()
        for pattern in customer_patterns:
            if pattern in col_lower:
                print(f"   ✅ Customer column detected: '{col}'")
                return col
    
    # Look for ID-like columns
    for col in df.columns:
        unique_ratio = df[col].nunique() / len(df)
        if 0.1 < unique_ratio < 0.8:
            print(f"   ✅ Customer column detected: '{col}' (assumed)")
            return col
    
    print("   ⚠️  No customer column found")
    return None

def detect_merchant_column(df):
    """Auto-detect merchant identifier column"""
    merchant_patterns = ['merchant', 'vendor', 'store', 'shop', 'business', 'merchant_id']
    
    for col in df.columns:
        col_lower = col.lower().strip()
        for pattern in merchant_patterns:
            if pattern in col_lower:
                print(f"   ✅ Merchant column detected: '{col}'")
                return col
    
    # Look for columns with moderate uniqueness
    customer_col = detect_customer_column(df)
    for col in df.columns:
        if col != customer_col:  # Don't use same as customer
            unique_ratio = df[col].nunique() / len(df)
            if 0.01 < unique_ratio < 0.3:
                print(f"   ✅ Merchant column detected: '{col}' (assumed)")
                return col
    
    print("   ⚠️  No merchant column found")
    return None

def detect_category_column(df):
    """Auto-detect transaction category column"""
    category_patterns = ['category', 'type', 'class', 'group', 'sector']
    
    for col in df.columns:
        col_lower = col.lower().strip()
        for pattern in category_patterns:
            if pattern in col_lower:
                print(f"   ✅ Category column detected: '{col}'")
                return col
    
    # Look for low uniqueness columns
    for col in df.columns:
        unique_ratio = df[col].nunique() / len(df)
        if unique_ratio < 0.05 and df[col].nunique() > 2:
            print(f"   ✅ Category column detected: '{col}' (assumed)")
            return col
    
    print("   ⚠️  No category column found")
    return None

def create_statistical_fraud_indicators(df, amount_col):
    """Create fraud indicators using statistical methods"""
    print("   🔍 Creating statistical fraud indicators...")
    
    if amount_col is None:
        return pd.Series([0] * len(df), index=df.index)
    
    # Use IQR method for outlier detection
    Q1 = df[amount_col].quantile(0.25)
    Q3 = df[amount_col].quantile(0.75)
    IQR = Q3 - Q1
    upper_bound = Q3 + 1.5 * IQR
    
    # Mark high-value outliers as potential fraud
    statistical_fraud = (df[amount_col] > upper_bound).astype(int)
    
    fraud_count = statistical_fraud.sum()
    fraud_rate = (fraud_count / len(df)) * 100
    print(f"   📊 Statistical fraud detection: {fraud_count:,} anomalies ({fraud_rate:.2f}%)")
    
    return statistical_fraud

# Load data
df1 = pd.read_csv('bs140513_032310.csv')
df2 = pd.read_csv('bsNET140513_032310.csv')

print("="*70)
print("ADAPTIVE FRAUD DETECTION SUMMARY")
print("="*70)
print("✨ Works with ANY CSV structure - automatically detects columns!")

print(f"\n🔍 AUTO-DETECTING COLUMN STRUCTURE...")
print("=" * 45)

# Auto-detect columns for first dataset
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
    df2['fraud'] = create_statistical_fraud_indicators(df2, amount_col)
    fraud_col = 'fraud'
    print(f"   ✅ Statistical fraud column created: '{fraud_col}'")

fraud_df = df1[df1[fraud_col] == 1]

# Calculate fraud amount if amount column exists
total_fraud_amount = 0
avg_fraud_amount = 0
if amount_col:
    total_fraud_amount = fraud_df[amount_col].sum()
    avg_fraud_amount = fraud_df[amount_col].mean()

print(f"\n🚨 KEY FINDINGS:")
print(f"• Total transactions: {len(df1):,}")
print(f"• Fraudulent transactions: {len(fraud_df):,}")
print(f"• Fraud rate: {(len(fraud_df)/len(df1)*100):.2f}%")

if amount_col:
    print(f"• Total fraud losses: ${total_fraud_amount:,.2f}")
    print(f"• Average fraud amount: ${avg_fraud_amount:.2f}")
else:
    print(f"• Financial analysis: Not available (no amount column)")

# Category analysis (if category column exists)
if category_col:
    print(f"\n📊 TOP FRAUD CATEGORIES:")
    fraud_by_category = fraud_df[category_col].value_counts().head(5)
    for i, (category, count) in enumerate(fraud_by_category.items()):
        total_in_category = len(df1[df1[category_col] == category])
        rate = (count / total_in_category) * 100
        print(f"{i+1}. {category}: {count:,} cases ({rate:.1f}% of category)")
else:
    print(f"\n📊 CATEGORY ANALYSIS:")
    print(f"   ⚠️  No category column detected - skipping category analysis")

# Customer analysis (if customer column exists)
if customer_col:
    print(f"\n⚠️  HIGH-RISK CUSTOMERS (Top 5):")
    customer_fraud = fraud_df[customer_col].value_counts().head(5)
    for customer, fraud_count in customer_fraud.items():
        total_txns = len(df1[df1[customer_col] == customer])
        if amount_col:
            fraud_amount = fraud_df[fraud_df[customer_col] == customer][amount_col].sum()
            print(f"• {customer}: {fraud_count}/{total_txns} transactions, ${fraud_amount:.2f}")
        else:
            print(f"• {customer}: {fraud_count}/{total_txns} transactions")
else:
    print(f"\n⚠️  CUSTOMER ANALYSIS:")
    print(f"   ⚠️  No customer column detected - skipping customer analysis")

# Merchant analysis (if merchant column exists)
if merchant_col:
    print(f"\n🏪 HIGH-RISK MERCHANTS (Top 5):")
    merchant_fraud = fraud_df[merchant_col].value_counts().head(5)
    for merchant, fraud_count in merchant_fraud.items():
        total_txns = len(df1[df1[merchant_col] == merchant])
        rate = (fraud_count / total_txns) * 100
        print(f"• {merchant}: {fraud_count:,} fraud cases ({rate:.1f}% rate)")
else:
    print(f"\n🏪 MERCHANT ANALYSIS:")
    print(f"   ⚠️  No merchant column detected - skipping merchant analysis")

# High-value transaction analysis (if amount column exists)
if amount_col:
    q99 = df1[amount_col].quantile(0.99)
    high_value = df1[df1[amount_col] > q99]
    high_value_fraud = high_value[fraud_col].sum()

    print(f"\n💰 HIGH-VALUE TRANSACTIONS:")
    print(f"• Threshold (99th percentile): ${q99:.2f}")
    print(f"• High-value transactions: {len(high_value):,}")
    print(f"• Fraud in high-value: {high_value_fraud:,} ({(high_value_fraud/len(high_value)*100):.1f}%)")
else:
    print(f"\n💰 HIGH-VALUE ANALYSIS:")
    print(f"   ⚠️  No amount column detected - skipping high-value analysis")

print(f"\n🎯 IMMEDIATE ACTIONS REQUIRED:")

# Adaptive recommendations based on available columns
action_count = 1

if customer_col:
    print(f"{action_count}. Investigate customers with >50% fraud rate")
    action_count += 1

if merchant_col:
    print(f"{action_count}. Review merchants with high fraud rates")
    action_count += 1

if category_col:
    # Get top fraud category if available
    top_fraud_categories = fraud_df[category_col].value_counts().head(3)
    if len(top_fraud_categories) > 0:
        top_category = top_fraud_categories.index[0]
        print(f"{action_count}. Enhanced monitoring for {top_category} category")
        action_count += 1

if amount_col:
    q95 = df1[amount_col].quantile(0.95)
    print(f"{action_count}. Flag transactions >${q95:.0f} for manual review")
    action_count += 1

print(f"{action_count}. Implement velocity checks for repeat offenders")

print(f"\n📈 DATA CONSISTENCY CHECK:")
# Check if both files have consistent fraud data
file1_fraud = df1[fraud_col].sum()
file2_fraud = df2[fraud_col].sum()

print(f"File 1 fraud cases: {file1_fraud:,}")
print(f"File 2 fraud cases: {file2_fraud:,}")
print(f"Data consistency: {'✓ PASS' if file1_fraud == file2_fraud else '✗ FAIL'}")

print(f"\n✨ ADAPTIVE ANALYSIS SUMMARY:")
print(f"   • Column detection: {fraud_col or 'Statistical'} (fraud), {amount_col or 'None'} (amount)")
print(f"   • Customer tracking: {'✓ Available' if customer_col else '✗ Not detected'}")
print(f"   • Merchant analysis: {'✓ Available' if merchant_col else '✗ Not detected'}")
print(f"   • Category insights: {'✓ Available' if category_col else '✗ Not detected'}")
print(f"   • Financial impact: {'✓ Calculated' if amount_col else '✗ Not available'}")

print("="*70)
print("ADAPTIVE SUMMARY COMPLETE - Works with ANY CSV structure!")
print("="*70)