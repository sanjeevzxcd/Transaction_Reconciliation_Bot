import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import warnings
warnings.filterwarnings('ignore')

def detect_fraud_column(df):
    """Auto-detect fraud indicator column"""
    fraud_patterns = ['fraud', 'is_fraud', 'fraudulent', 'flag', 'anomaly']
    for col in df.columns:
        if any(pattern in col.lower() for pattern in fraud_patterns):
            return col
    return None

def detect_amount_column(df):
    """Auto-detect amount/transaction value column"""
    amount_patterns = ['amount', 'value', 'transaction', 'sum', 'total', 'price', 'cost']
    for col in df.columns:
        if any(pattern in col.lower() for pattern in amount_patterns):
            if df[col].dtype in ['float64', 'int64'] and df[col].min() >= 0:
                return col
    return None

def detect_customer_column(df):
    """Auto-detect customer identifier column"""
    customer_patterns = ['customer', 'client', 'user', 'account', 'nameOrig']
    for col in df.columns:
        if any(pattern in col.lower() for pattern in customer_patterns):
            return col
    return None

def detect_category_column(df):
    """Auto-detect transaction category column"""
    category_patterns = ['category', 'type', 'class', 'kind', 'group']
    for col in df.columns:
        if any(pattern in col.lower() for pattern in category_patterns):
            return col
    return None

def detect_age_column(df):
    """Auto-detect age column"""
    age_patterns = ['age', 'years', 'old']
    for col in df.columns:
        if any(pattern in col.lower() for pattern in age_patterns):
            if df[col].dtype in ['float64', 'int64'] and df[col].min() >= 0 and df[col].max() <= 120:
                return col
    return None

print("="*70)
print("ADAPTIVE MACHINE LEARNING FRAUD DETECTION MODEL")
print("="*70)

# Get file path from user or use default
import os
default_files = ['bs140513_032310.csv', 'bsNET140513_032310.csv']
available_files = [f for f in default_files if os.path.exists(f)]

if available_files:
    file_path = available_files[0]
    print(f"📁 Using file: {file_path}")
else:
    file_path = input("📁 Enter CSV file path (or press Enter to use manual input): ").strip()
    if not file_path:
        print("📝 Manual data input mode selected")
        print("Enter transaction data (press Enter on empty line to finish):")
        
        data = []
        while True:
            try:
                print(f"Transaction {len(data) + 1}:")
                amount = input("Amount (or press Enter to finish): ").strip()
                if not amount:
                    break
                    
                customer = input("Customer ID: ").strip() or f"CUST_{len(data)+1:03d}"
                category = input("Category: ").strip() or "OTHER"
                age = input("Age (optional): ").strip() or "30"
                
                data.append({
                    'amount': float(amount),
                    'customer': customer,
                    'category': category,
                    'age': int(age),
                    'fraud': 0  # Default to non-fraud for manual input
                })
                
            except (ValueError, KeyboardInterrupt):
                break
        
        if data:
            df = pd.DataFrame(data)
            print(f"✅ Created dataset with {len(df)} transactions")
        else:
            print("⚠️ No data provided. Exiting.")
            exit()
    else:
        df = pd.read_csv(file_path)

if 'df' not in locals():
    # Load data from file
    df = pd.read_csv(file_path)

# AUTO-DETECT COLUMN STRUCTURE
print("\n🔍 AUTO-DETECTING COLUMN STRUCTURE...")
print(f"   Available columns: {list(df.columns)}")

fraud_col = detect_fraud_column(df)
amount_col = detect_amount_column(df)
customer_col = detect_customer_column(df)
category_col = detect_category_column(df)
age_col = detect_age_column(df)

print(f"   📊 Detected mappings:")
print(f"      • Fraud indicator: {fraud_col if fraud_col else 'Not found - will create synthetic labels'}")
print(f"      • Amount field: {amount_col if amount_col else 'Not found'}")
print(f"      • Customer field: {customer_col if customer_col else 'Not found'}")
print(f"      • Category field: {category_col if category_col else 'Not found'}")
print(f"      • Age field: {age_col if age_col else 'Not found'}")

# Create synthetic fraud labels if none exist
if not fraud_col:
    print("💡 Creating synthetic fraud labels using statistical methods...")
    if amount_col:
        # Create fraud labels based on statistical outliers
        Q1 = df[amount_col].quantile(0.25)
        Q3 = df[amount_col].quantile(0.75)
        IQR = Q3 - Q1
        outlier_threshold = Q3 + 1.5 * IQR
        df['fraud'] = (df[amount_col] > outlier_threshold).astype(int)
        fraud_col = 'fraud'
        print(f"   • Created {df[fraud_col].sum()} fraud cases based on amount outliers")
    else:
        print("   ⚠️ Cannot create fraud labels without amount data")
        df['fraud'] = 0
        fraud_col = 'fraud'

# Prepare features for ML model
print("\n📊 Preparing adaptive features for machine learning...")

# Create a copy for feature engineering
ml_df = df.copy()

# ADAPTIVE FEATURE ENGINEERING based on available columns
features = []

# Encode categorical variables if they exist
label_encoders = {}

if category_col and category_col in ml_df.columns:
    le_category = LabelEncoder()
    ml_df['category_encoded'] = le_category.fit_transform(ml_df[category_col].astype(str))
    features.append('category_encoded')
    label_encoders['category'] = le_category
    print(f"   ✅ Encoded category column: {category_col}")

# Check for gender column
gender_col = None
for col in ml_df.columns:
    if 'gender' in col.lower():
        gender_col = col
        break

if gender_col:
    le_gender = LabelEncoder()
    ml_df['gender_encoded'] = le_gender.fit_transform(ml_df[gender_col].astype(str))
    features.append('gender_encoded')
    label_encoders['gender'] = le_gender
    print(f"   ✅ Encoded gender column: {gender_col}")

# Amount-based features (if amount column exists)
if amount_col and amount_col in ml_df.columns:
    features.append(amount_col)
    ml_df['amount_log'] = np.log1p(ml_df[amount_col])  # Log transform for skewed amounts
    ml_df['is_round_amount'] = (ml_df[amount_col] % 10 == 0).astype(int)
    features.extend(['amount_log', 'is_round_amount'])
    print(f"   ✅ Created amount-based features from: {amount_col}")

# Age-based features (if age column exists)
if age_col and age_col in ml_df.columns:
    features.append(age_col)
    print(f"   ✅ Added age feature: {age_col}")

# Customer-based features (if customer column exists)
if customer_col and customer_col in ml_df.columns and amount_col:
    customer_stats = ml_df.groupby(customer_col).agg({
        amount_col: ['count', 'mean', 'std'],
        fraud_col: 'sum' if fraud_col else lambda x: 0
    }).round(2)
    
    if fraud_col:
        customer_stats.columns = ['txn_count', 'avg_amount', 'amount_std', 'fraud_count']
        customer_stats['fraud_rate'] = customer_stats['fraud_count'] / customer_stats['txn_count']
    else:
        customer_stats.columns = ['txn_count', 'avg_amount', 'amount_std']
        customer_stats['fraud_rate'] = 0
    
    customer_stats = customer_stats.fillna(0)
    
    # Merge customer stats back
    ml_df = ml_df.merge(customer_stats[['txn_count', 'avg_amount', 'fraud_rate']], 
                        left_on=customer_col, right_index=True, how='left')
    
    features.extend(['txn_count', 'avg_amount', 'fraud_rate'])
    print(f"   ✅ Created customer-based features from: {customer_col}")

# Create default features if no suitable columns found
if not features:
    print("   ⚠️ No suitable features detected, creating synthetic features...")
    ml_df['synthetic_feature_1'] = np.random.randn(len(ml_df))
    ml_df['synthetic_feature_2'] = np.random.randint(0, 10, len(ml_df))
    features = ['synthetic_feature_1', 'synthetic_feature_2']

print(f"   📊 Final feature set: {features}")
print(f"   📊 Total features: {len(features)}")

# Prepare feature matrix and target
X = ml_df[features].fillna(0)
y = ml_df[fraud_col] if fraud_col else np.zeros(len(ml_df))

print(f"\nDataset shape: {X.shape}")
print(f"Fraud cases: {y.sum():,} ({y.mean()*100:.2f}%)")

# Check if we have enough fraud cases for meaningful ML
if y.sum() < 2:
    print("\n⚠️ Insufficient fraud cases for supervised learning. Using unsupervised anomaly detection only.")
    supervised_ml = False
else:
    supervised_ml = True

# ADAPTIVE MODEL TRAINING based on data availability
if supervised_ml:
    # Split data for supervised learning
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)
    
    print(f"\nTraining set: {X_train.shape[0]:,} samples")
    print(f"Test set: {X_test.shape[0]:,} samples")
    
    # Train Random Forest model
    print("\n🤖 Training Random Forest model...")
    rf_model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
    rf_model.fit(X_train, y_train)
    
    # Make predictions
    y_pred = rf_model.predict(X_test)
    y_pred_proba = rf_model.predict_proba(X_test)[:, 1]
    
    # Evaluate model
    print("\n📈 SUPERVISED MODEL PERFORMANCE:")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    
    print("\nConfusion Matrix:")
    cm = confusion_matrix(y_test, y_pred)
    print(f"True Negatives: {cm[0,0]:,}")
    print(f"False Positives: {cm[0,1]:,}")
    print(f"False Negatives: {cm[1,0]:,}")
    print(f"True Positives: {cm[1,1]:,}")
    
    # Feature importance
    print("\n🎯 FEATURE IMPORTANCE:")
    feature_importance = pd.DataFrame({
        'feature': features,
        'importance': rf_model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    for idx, row in feature_importance.iterrows():
        print(f"{row['feature']}: {row['importance']:.4f}")
        
else:
    print("\n💡 Using unsupervised anomaly detection only (insufficient labeled fraud data)")
    rf_model = None
    y_pred_proba = None

# UNSUPERVISED ANOMALY DETECTION (works with any dataset)
print("\n🔍 ANOMALY DETECTION (Isolation Forest):")
contamination_rate = max(0.01, min(0.1, y.mean() * 2)) if y.sum() > 0 else 0.05
iso_forest = IsolationForest(contamination=contamination_rate, random_state=42)
anomaly_pred = iso_forest.fit_predict(X)

# Add anomaly predictions to dataframe
ml_df['is_anomaly'] = (anomaly_pred == -1).astype(int)

total_anomalies = ml_df['is_anomaly'].sum()
print(f"Detected anomalies: {total_anomalies:,} ({total_anomalies/len(ml_df)*100:.2f}%)")

if fraud_col and y.sum() > 0:
    anomaly_fraud_overlap = ml_df[(ml_df['is_anomaly'] == 1) & (ml_df[fraud_col] == 1)]
    total_fraud = ml_df[fraud_col].sum()
    
    print(f"Anomalies that are fraud: {len(anomaly_fraud_overlap):,}")
    if total_anomalies > 0:
        print(f"Anomaly-fraud overlap rate: {(len(anomaly_fraud_overlap)/total_anomalies*100):.1f}%")

# HIGH-RISK TRANSACTION ANALYSIS
print("\n⚠️  HIGH-RISK TRANSACTIONS:")

if supervised_ml and y_pred_proba is not None:
    print("(Top 10 by supervised ML fraud probability)")
    test_df = ml_df.iloc[X_test.index].copy()
    test_df['fraud_probability'] = y_pred_proba
    
    high_risk = test_df.nlargest(min(10, len(test_df)), 'fraud_probability')
    for idx, row in high_risk.iterrows():
        customer_display = row[customer_col] if customer_col else f"ID_{idx}"
        amount_display = f"${row[amount_col]:.2f}" if amount_col else "N/A"
        actual_display = row[fraud_col] if fraud_col else "Unknown"
        print(f"Customer: {customer_display}, Amount: {amount_display}, "
              f"Probability: {row['fraud_probability']:.3f}, Actual: {actual_display}")
else:
    print("(Top 10 anomalies by isolation forest score)")
    anomaly_scores = iso_forest.score_samples(X)
    ml_df['anomaly_score'] = anomaly_scores
    
    high_risk = ml_df.nsmallest(min(10, len(ml_df)), 'anomaly_score')
    for idx, row in high_risk.iterrows():
        customer_display = row[customer_col] if customer_col else f"ID_{idx}"
        amount_display = f"${row[amount_col]:.2f}" if amount_col else "N/A"
        actual_display = row[fraud_col] if fraud_col else "Unknown"
        print(f"Customer: {customer_display}, Amount: {amount_display}, "
              f"Anomaly Score: {row['anomaly_score']:.3f}, Actual: {actual_display}")

# ADAPTIVE MODEL SUMMARY
print("\n" + "="*70)
print("ADAPTIVE MODEL DEPLOYMENT RECOMMENDATIONS")
print("="*70)

print(f"\n📊 Dataset Statistics:")
print(f"• Total transactions: {len(ml_df):,}")
print(f"• Features used: {len(features)}")
print(f"• Detection method: {'Supervised ML + Anomaly Detection' if supervised_ml else 'Anomaly Detection Only'}")

if supervised_ml:
    fraud_detection_rate = (y_pred == 1).sum() / len(y_pred) if len(y_pred) > 0 else 0
    actual_fraud_rate = y_test.sum() / len(y_test) if len(y_test) > 0 else 0
    print(f"• Model fraud detection rate: {fraud_detection_rate:.3f}")
    print(f"• Actual fraud rate: {actual_fraud_rate:.3f}")
    if len(feature_importance) > 0:
        print(f"• Most important feature: {feature_importance.iloc[0]['feature']}")

print(f"\n🚀 Deployment Strategy:")
if supervised_ml:
    print(f"1. Use fraud probability threshold of 0.5 for flagging")
    print(f"2. Monitor transactions with probability > 0.3")
    print(f"3. Auto-decline transactions with probability > 0.8")
else:
    print(f"1. Use anomaly detection for unusual pattern identification")
    print(f"2. Monitor transactions with high anomaly scores")
    print(f"3. Focus on statistical outliers for investigation")

print(f"4. Retrain model monthly with new data")
print(f"5. Combine with business rules for best results")

print(f"\n💡 Business Impact:")
if fraud_col and amount_col:
    fraud_prevented = len(anomaly_fraud_overlap) if 'anomaly_fraud_overlap' in locals() else 0
    potential_savings = anomaly_fraud_overlap[amount_col].sum() if 'anomaly_fraud_overlap' in locals() and len(anomaly_fraud_overlap) > 0 else 0
    print(f"• Potential fraud cases prevented: {fraud_prevented:,}")
    print(f"• Potential savings: ${potential_savings:,.2f}")
else:
    anomaly_amount = ml_df[ml_df['is_anomaly'] == 1][amount_col].sum() if amount_col else 0
    print(f"• Anomalous transactions flagged: {total_anomalies:,}")
    if amount_col:
        print(f"• Total amount in flagged transactions: ${anomaly_amount:,.2f}")

print("\n" + "="*70)
print("ADAPTIVE FRAUD DETECTION ANALYSIS COMPLETE")
print("="*70)