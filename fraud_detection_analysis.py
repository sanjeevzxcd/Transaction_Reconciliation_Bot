#!/usr/bin/env python3
"""
Fraud Detection Analysis for Transaction Data
Analyzes two CSV files for potential fraud patterns and anomalies
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import classification_report, confusion_matrix
import warnings
warnings.filterwarnings('ignore')

class FraudDetector:
    def __init__(self, file1_path, file2_path):
        """Initialize fraud detector with two CSV files"""
        self.file1_path = file1_path
        self.file2_path = file2_path
        self.df1 = None
        self.df2 = None
        
        # Column mappings for adaptive analysis
        self.fraud_col_1 = None
        self.amount_col_1 = None
        self.customer_col_1 = None
        self.merchant_col_1 = None
        self.category_col_1 = None
        
        self.fraud_col_2 = None
        self.amount_col_2 = None
        self.customer_col_2 = None
        self.merchant_col_2 = None
        self.category_col_2 = None
    
    def detect_fraud_column(self, df):
        """Detect fraud indicator column"""
        fraud_columns = [col for col in df.columns if 'fraud' in col.lower()]
        return fraud_columns[0] if fraud_columns else None
    
    def detect_amount_column(self, df):
        """Detect amount/value column"""
        amount_columns = [col for col in df.columns if any(term in col.lower() for term in ['amount', 'value', 'sum', 'total', 'price', 'cost', 'weight'])]
        if amount_columns:
            return amount_columns[0]
        # Fallback to first numeric column
        numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
        return numeric_columns[0] if numeric_columns else None
    
    def detect_customer_column(self, df):
        """Detect customer/entity column"""
        customer_columns = [col for col in df.columns if any(term in col.lower() for term in ['customer', 'client', 'user', 'account', 'source', 'orig'])]
        return customer_columns[0] if customer_columns else None
    
    def detect_merchant_column(self, df):
        """Detect merchant/business column"""
        merchant_columns = [col for col in df.columns if any(term in col.lower() for term in ['merchant', 'vendor', 'shop', 'store', 'business', 'target', 'dest'])]
        return merchant_columns[0] if merchant_columns else None
    
    def detect_category_column(self, df):
        """Detect category/type column"""
        category_columns = [col for col in df.columns if any(term in col.lower() for term in ['category', 'type', 'class', 'group', 'trans'])]
        return category_columns[0] if category_columns else None
        
    def load_data(self):
        """Load and preprocess the CSV files with adaptive column detection"""
        print("Loading data from CSV files...")
        
        # Load the first file (detailed transactions)
        self.df1 = pd.read_csv(self.file1_path)
        print(f"File 1 shape: {self.df1.shape}")
        print(f"File 1 columns: {list(self.df1.columns)}")
        
        # Load the second file (network data)
        self.df2 = pd.read_csv(self.file2_path)
        print(f"File 2 shape: {self.df2.shape}")
        print(f"File 2 columns: {list(self.df2.columns)}")
        
        # AUTO-DETECT COLUMN STRUCTURE FOR BOTH FILES
        print("\n🔍 AUTO-DETECTING FILE STRUCTURES...")
        
        # Detect columns for df1
        self.fraud_col_1 = self.detect_fraud_column(self.df1)
        self.amount_col_1 = self.detect_amount_column(self.df1)
        self.customer_col_1 = self.detect_customer_column(self.df1)
        self.merchant_col_1 = self.detect_merchant_column(self.df1)
        self.category_col_1 = self.detect_category_column(self.df1)
        
        print(f"   📊 File 1 mappings:")
        print(f"      • Fraud indicator: {self.fraud_col_1 if self.fraud_col_1 else 'Not found - will use statistical analysis'}")
        print(f"      • Amount field: {self.amount_col_1 if self.amount_col_1 else 'Not found'}")
        print(f"      • Customer field: {self.customer_col_1 if self.customer_col_1 else 'Not found'}")
        print(f"      • Merchant field: {self.merchant_col_1 if self.merchant_col_1 else 'Not found'}")
        print(f"      • Category field: {self.category_col_1 if self.category_col_1 else 'Not found'}")
        
        # Detect columns for df2
        self.fraud_col_2 = self.detect_fraud_column(self.df2)
        self.amount_col_2 = self.detect_amount_column(self.df2)
        self.customer_col_2 = self.detect_customer_column(self.df2)
        self.merchant_col_2 = self.detect_merchant_column(self.df2)
        self.category_col_2 = self.detect_category_column(self.df2)
        
        print(f"   📊 File 2 mappings:")
        print(f"      • Fraud indicator: {self.fraud_col_2 if self.fraud_col_2 else 'Not found - will use statistical analysis'}")
        print(f"      • Amount field: {self.amount_col_2 if self.amount_col_2 else 'Not found'}")
        print(f"      • Customer field: {self.customer_col_2 if self.customer_col_2 else 'Not found'}")
        print(f"      • Merchant field: {self.merchant_col_2 if self.merchant_col_2 else 'Not found'}")
        print(f"      • Category field: {self.category_col_2 if self.category_col_2 else 'Not found'}")
        
        # Clean data by removing quotes from string values
        print("\nCleaning loaded data...")
        
        # Clean df1
        for col in self.df1.columns:
            if self.df1[col].dtype == 'object':  # String columns
                self.df1[col] = self.df1[col].astype(str).str.replace("'", "")
        
        # Convert detected numeric columns
        numeric_cols_to_convert_1 = [col for col in [self.amount_col_1, self.fraud_col_1] if col and col in self.df1.columns]
        # Add traditional numeric columns if they exist
        numeric_cols_to_convert_1.extend([col for col in ['step', 'age', 'amount', 'fraud'] if col in self.df1.columns])
        
        for col in set(numeric_cols_to_convert_1):  # Remove duplicates
            self.df1[col] = pd.to_numeric(self.df1[col], errors='coerce')
        
        # Clean df2
        for col in self.df2.columns:
            if self.df2[col].dtype == 'object':  # String columns
                self.df2[col] = self.df2[col].astype(str).str.replace("'", "")
        
        # Convert detected numeric columns
        numeric_cols_to_convert_2 = [col for col in [self.amount_col_2, self.fraud_col_2] if col and col in self.df2.columns]
        # Add traditional numeric columns if they exist
        numeric_cols_to_convert_2.extend([col for col in ['Weight', 'fraud'] if col in self.df2.columns])
        
        for col in set(numeric_cols_to_convert_2):  # Remove duplicates
            if col in self.df2.columns:
                self.df2[col] = pd.to_numeric(self.df2[col], errors='coerce')
        
        print("Data cleaning completed.")
        
        return self.df1, self.df2
    
    def basic_statistics(self):
        """Generate basic statistics about the datasets with adaptive column detection"""
        print("\n" + "="*60)
        print("BASIC STATISTICS")
        print("="*60)
        
        # Dataset 1 statistics
        print("\nDataset 1 Analysis:")
        print("-" * 40)
        
        if self.fraud_col_1:
            fraud_count_1 = self.df1[self.fraud_col_1].sum()
            total_count_1 = len(self.df1)
            fraud_rate_1 = (fraud_count_1 / total_count_1) * 100
            
            print(f"Total transactions: {total_count_1:,}")
            print(f"Fraudulent transactions: {fraud_count_1:,}")
            print(f"Fraud rate: {fraud_rate_1:.2f}%")
        else:
            print(f"Total transactions: {len(self.df1):,}")
            print("No fraud column detected - using statistical analysis")
        
        if self.amount_col_1:
            print(f"Average transaction amount: ${self.df1[self.amount_col_1].mean():.2f}")
            print(f"Median transaction amount: ${self.df1[self.amount_col_1].median():.2f}")
            
            # Statistical outlier detection if no fraud column
            if not self.fraud_col_1:
                Q3 = self.df1[self.amount_col_1].quantile(0.75)
                IQR = Q3 - self.df1[self.amount_col_1].quantile(0.25)
                outlier_threshold = Q3 + 1.5 * IQR
                outliers = self.df1[self.df1[self.amount_col_1] > outlier_threshold]
                print(f"Statistical outliers (>Q3+1.5*IQR): {len(outliers):,} ({(len(outliers)/len(self.df1)*100):.2f}%)")
        
        # Dataset 2 statistics
        print("\nDataset 2 Analysis:")
        print("-" * 40)
        
        if self.fraud_col_2:
            fraud_count_2 = self.df2[self.fraud_col_2].sum()
            total_count_2 = len(self.df2)
            fraud_rate_2 = (fraud_count_2 / total_count_2) * 100
            
            print(f"Total transactions: {total_count_2:,}")
            print(f"Fraudulent transactions: {fraud_count_2:,}")
            print(f"Fraud rate: {fraud_rate_2:.2f}%")
        else:
            print(f"Total transactions: {len(self.df2):,}")
            print("No fraud column detected - using statistical analysis")
        
        if self.amount_col_2:
            print(f"Average transaction value: {self.df2[self.amount_col_2].mean():.2f}")
            print(f"Median transaction value: {self.df2[self.amount_col_2].median():.2f}")
            
            # Statistical outlier detection if no fraud column
            if not self.fraud_col_2:
                Q3 = self.df2[self.amount_col_2].quantile(0.75)
                IQR = Q3 - self.df2[self.amount_col_2].quantile(0.25)
                outlier_threshold = Q3 + 1.5 * IQR
                outliers = self.df2[self.df2[self.amount_col_2] > outlier_threshold]
                print(f"Statistical outliers (>Q3+1.5*IQR): {len(outliers):,} ({(len(outliers)/len(self.df2)*100):.2f}%)")
        
    def analyze_fraud_patterns(self):
        """Analyze patterns in fraudulent transactions with adaptive columns"""
        print("\n" + "="*60)
        print("FRAUD PATTERN ANALYSIS")
        print("="*60)
        
        # Analyze fraud patterns in dataset 1
        if self.fraud_col_1:
            fraud_df1 = self.df1[self.df1[self.fraud_col_1] == 1]
            
            if len(fraud_df1) > 0:
                print("\nDataset 1 - Confirmed Fraud Analysis:")
                print("-" * 35)
                
                if self.category_col_1:
                    print(f"Fraud by Category:")
                    fraud_by_category = fraud_df1[self.category_col_1].value_counts()
                    for category, count in fraud_by_category.items():
                        print(f"  {category}: {count}")
                
                # Check for gender column
                gender_columns = [col for col in self.df1.columns if 'gender' in col.lower()]
                if gender_columns:
                    gender_col = gender_columns[0]
                    print(f"\nFraud by Gender:")
                    fraud_by_gender = fraud_df1[gender_col].value_counts()
                    for gender, count in fraud_by_gender.items():
                        print(f"  {gender}: {count}")
                
                if self.amount_col_1:
                    print(f"\nFraud Amount Statistics:")
                    print(f"  Average fraud amount: ${fraud_df1[self.amount_col_1].mean():.2f}")
                    print(f"  Max fraud amount: ${fraud_df1[self.amount_col_1].max():.2f}")
                    print(f"  Min fraud amount: ${fraud_df1[self.amount_col_1].min():.2f}")
            else:
                print("\nNo confirmed fraud cases found in Dataset 1")
        else:
            # Use statistical analysis
            print("\nDataset 1 - Statistical Outlier Analysis:")
            print("-" * 40)
            if self.amount_col_1:
                Q3 = self.df1[self.amount_col_1].quantile(0.75)
                IQR = Q3 - self.df1[self.amount_col_1].quantile(0.25)
                outlier_threshold = Q3 + 1.5 * IQR
                outliers_df1 = self.df1[self.df1[self.amount_col_1] > outlier_threshold]
                
                if len(outliers_df1) > 0:
                    if self.category_col_1:
                        print(f"Outliers by Category:")
                        outlier_by_category = outliers_df1[self.category_col_1].value_counts()
                        for category, count in outlier_by_category.items():
                            print(f"  {category}: {count}")
                    
                    print(f"\nOutlier Amount Statistics:")
                    print(f"  Average outlier amount: ${outliers_df1[self.amount_col_1].mean():.2f}")
                    print(f"  Max outlier amount: ${outliers_df1[self.amount_col_1].max():.2f}")
                else:
                    print("No statistical outliers detected in Dataset 1")
        
        # Analyze fraud patterns in dataset 2
        if self.fraud_col_2:
            fraud_df2 = self.df2[self.df2[self.fraud_col_2] == 1]
            
            if len(fraud_df2) > 0:
                print("\nDataset 2 - Confirmed Fraud Analysis:")
                print("-" * 35)
                
                if self.category_col_2:
                    print(f"Fraud by Transaction Type:")
                    fraud_by_type = fraud_df2[self.category_col_2].value_counts()
                    for trans_type, count in fraud_by_type.items():
                        print(f"  {trans_type}: {count}")
                
                if self.amount_col_2:
                    print(f"\nFraud Value Statistics:")
                    print(f"  Average fraud value: {fraud_df2[self.amount_col_2].mean():.2f}")
                    print(f"  Max fraud value: {fraud_df2[self.amount_col_2].max():.2f}")
                    print(f"  Min fraud value: {fraud_df2[self.amount_col_2].min():.2f}")
            else:
                print("\nNo confirmed fraud cases found in Dataset 2")
        else:
            # Use statistical analysis  
            print("\nDataset 2 - Statistical Outlier Analysis:")
            print("-" * 40)
            if self.amount_col_2:
                Q3 = self.df2[self.amount_col_2].quantile(0.75)
                IQR = Q3 - self.df2[self.amount_col_2].quantile(0.25)
                outlier_threshold = Q3 + 1.5 * IQR
                outliers_df2 = self.df2[self.df2[self.amount_col_2] > outlier_threshold]
                
                if len(outliers_df2) > 0:
                    if self.category_col_2:
                        print(f"Outliers by Type:")
                        outlier_by_type = outliers_df2[self.category_col_2].value_counts()
                        for trans_type, count in outlier_by_type.items():
                            print(f"  {trans_type}: {count}")
                    
                    print(f"\nOutlier Value Statistics:")
                    print(f"  Average outlier value: {outliers_df2[self.amount_col_2].mean():.2f}")
                    print(f"  Max outlier value: {outliers_df2[self.amount_col_2].max():.2f}")
                else:
                    print("No statistical outliers detected in Dataset 2")
    
    def detect_anomalies(self):
        """Use machine learning to detect potential anomalies/fraud"""
        print("\n" + "="*60)
        print("ANOMALY DETECTION ANALYSIS")
        print("="*60)
        
        # Analyze dataset 1
        print("\nDataset 1 - Anomaly Detection:")
        print("-" * 35)
        
        # Prepare features for anomaly detection
        df1_features = self.df1.copy()
        
        # Clean string data - remove quotes and convert to appropriate types
        print("Cleaning data for analysis...")
        
        # Clean string columns that should be numeric
        for col in ['age', 'amount']:
            if col in df1_features.columns:
                # Remove quotes and convert to numeric
                df1_features[col] = df1_features[col].astype(str).str.replace("'", "")
                df1_features[col] = pd.to_numeric(df1_features[col], errors='coerce')
        
        # Clean string columns that should remain text
        for col in ['gender', 'category', 'customer', 'merchant', 'zipcodeOri', 'zipMerchant']:
            if col in df1_features.columns:
                df1_features[col] = df1_features[col].astype(str).str.replace("'", "")
        
        # Remove any rows with NaN values created during conversion
        df1_features = df1_features.dropna(subset=['age', 'amount'])
        
        # Encode categorical variables
        le_gender = LabelEncoder()
        le_category = LabelEncoder()
        
        df1_features['gender_encoded'] = le_gender.fit_transform(df1_features['gender'])
        df1_features['category_encoded'] = le_category.fit_transform(df1_features['category'])
        
        # Select numerical features for anomaly detection
        features_for_anomaly = ['age', 'amount', 'gender_encoded', 'category_encoded']
        X1 = df1_features[features_for_anomaly]
        
        # Scale features
        scaler = StandardScaler()
        X1_scaled = scaler.fit_transform(X1)
        
        # Apply Isolation Forest
        iso_forest = IsolationForest(contamination=0.1, random_state=42)
        anomaly_labels = iso_forest.fit_predict(X1_scaled)
        
        # Add anomaly labels to dataframe
        df1_features['anomaly'] = anomaly_labels
        anomalies_df1 = df1_features[df1_features['anomaly'] == -1]
        
        print(f"Detected anomalies: {len(anomalies_df1)}")
        print(f"Anomaly rate: {(len(anomalies_df1) / len(df1_features)) * 100:.2f}%")
        
        # Check correlation between detected anomalies and actual fraud
        if self.df1['fraud'].sum() > 0:
            anomaly_fraud_overlap = len(anomalies_df1[anomalies_df1['fraud'] == 1])
            print(f"Anomalies that are actual fraud: {anomaly_fraud_overlap}")
            
        # Show some anomalous transactions
        if len(anomalies_df1) > 0:
            print("\nSample anomalous transactions:")
            print(anomalies_df1[['customer', 'amount', 'category', 'fraud']].head())
    
    def suspicious_patterns(self):
        """Identify suspicious transaction patterns"""
        print("\n" + "="*60)
        print("SUSPICIOUS PATTERN ANALYSIS")
        print("="*60)
        
        # Pattern 1: Unusually high amounts
        amount_threshold = self.df1['amount'].quantile(0.95)
        high_amount_transactions = self.df1[self.df1['amount'] > amount_threshold]
        print(f"\nHigh Amount Transactions (>{amount_threshold:.2f}):")
        print(f"Count: {len(high_amount_transactions)}")
        fraud_in_high_amount = high_amount_transactions['fraud'].sum()
        print(f"Fraudulent: {fraud_in_high_amount}")
        
        # Pattern 2: Repeated customers with multiple transactions
        customer_counts = self.df1['customer'].value_counts()
        frequent_customers = customer_counts[customer_counts > customer_counts.quantile(0.95)]
        print(f"\nFrequent Customers (top 5%):")
        print(f"Number of highly active customers: {len(frequent_customers)}")
        
        # Pattern 3: Same merchant, different zipcodes
        merchant_zip_combinations = self.df1.groupby('merchant')['zipMerchant'].nunique()
        suspicious_merchants = merchant_zip_combinations[merchant_zip_combinations > 1]
        print(f"\nMerchants operating in multiple zip codes:")
        print(f"Count: {len(suspicious_merchants)}")
        
        # Pattern 4: Round number amounts (potential test transactions)
        round_amounts = self.df1[self.df1['amount'] % 1 == 0]
        print(f"\nRound number transactions:")
        print(f"Count: {len(round_amounts)}")
        print(f"Percentage: {(len(round_amounts) / len(self.df1)) * 100:.2f}%")
    
    def cross_file_analysis(self):
        """Compare patterns between the two files"""
        print("\n" + "="*60)
        print("CROSS-FILE ANALYSIS")
        print("="*60)
        
        # Check if customers and merchants match between files
        customers_df1 = set(self.df1['customer'].unique())
        sources_df2 = set(self.df2['Source'].unique())
        
        merchants_df1 = set(self.df1['merchant'].unique())
        targets_df2 = set(self.df2['Target'].unique())
        
        print(f"Customers in file 1: {len(customers_df1)}")
        print(f"Sources in file 2: {len(sources_df2)}")
        print(f"Customer overlap: {len(customers_df1.intersection(sources_df2))}")
        
        print(f"\nMerchants in file 1: {len(merchants_df1)}")
        print(f"Targets in file 2: {len(targets_df2)}")
        print(f"Merchant overlap: {len(merchants_df1.intersection(targets_df2))}")
        
        # Check amount/weight correlation
        # Merge on customer-merchant pairs
        df1_merge = self.df1[['customer', 'merchant', 'amount', 'fraud']].copy()
        df2_merge = self.df2[['Source', 'Target', 'Weight', 'fraud']].copy()
        
        # Rename for merging
        df1_merge.columns = ['customer', 'merchant', 'amount', 'fraud_df1']
        df2_merge.columns = ['customer', 'merchant', 'weight', 'fraud_df2']
        
        merged = pd.merge(df1_merge, df2_merge, on=['customer', 'merchant'], how='inner')
        
        if len(merged) > 0:
            correlation = merged['amount'].corr(merged['weight'])
            print(f"\nAmount-Weight correlation: {correlation:.4f}")
            
            fraud_consistency = (merged['fraud_df1'] == merged['fraud_df2']).mean()
            print(f"Fraud label consistency: {fraud_consistency:.4f}")
        
    def generate_report(self):
        """Generate a comprehensive fraud detection report"""
        print("\n" + "="*60)
        print("FRAUD DETECTION SUMMARY REPORT")
        print("="*60)
        
        # Load data
        self.load_data()
        
        # Run all analyses
        self.basic_statistics()
        self.analyze_fraud_patterns()
        self.detect_anomalies()
        self.suspicious_patterns()
        self.cross_file_analysis()
        
        print("\n" + "="*60)
        print("RECOMMENDATIONS")
        print("="*60)
        
        fraud_rate_1 = (self.df1['fraud'].sum() / len(self.df1)) * 100
        fraud_rate_2 = (self.df2['fraud'].sum() / len(self.df2)) * 100
        
        print("\n1. Monitor high-value transactions more closely")
        print("2. Investigate customers with unusually high transaction frequency")
        print("3. Review merchants operating across multiple zip codes")
        print("4. Implement real-time anomaly detection for flagged patterns")
        
        if fraud_rate_1 > 1 or fraud_rate_2 > 1:
            print("5. HIGH PRIORITY: Fraud rate is above 1% - immediate review recommended")
        
        print("\nAnalysis complete!")

def get_manual_data_input():
    """Allow user to manually input data or choose from existing files"""
    print("=" * 60)
    print("FRAUD DETECTION SYSTEM - DATA INPUT OPTIONS")
    print("=" * 60)
    print("Choose your data input method:")
    print("1. Use existing CSV files (bs140513_032310.csv, bsNET140513_032310.csv)")
    print("2. Specify custom CSV file paths")
    print("3. Create sample data manually")
    print("4. Input individual transactions manually")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == "1":
        return "bs140513_032310.csv", "bsNET140513_032310.csv"
    
    elif choice == "2":
        print("\nEnter custom CSV file paths:")
        file1 = input("Enter path for first CSV file (detailed transactions): ").strip()
        file2 = input("Enter path for second CSV file (network data): ").strip()
        return file1, file2
    
    elif choice == "3":
        return create_sample_data()
    
    elif choice == "4":
        return create_manual_transactions()
    
    else:
        print("Invalid choice. Using default files.")
        return "bs140513_032310.csv", "bsNET140513_032310.csv"

def create_sample_data():
    """Create sample data for demonstration"""
    print("\n📊 Creating sample fraud detection data...")
    
    # Get sample size from user
    sample_size = input("Enter number of sample transactions (default 1000): ").strip()
    try:
        sample_size = int(sample_size) if sample_size else 1000
    except ValueError:
        sample_size = 1000
    
    print(f"Generating {sample_size} sample transactions...")
    
    # Generate sample data
    np.random.seed(42)
    
    categories = ['es_health', 'es_sportsandtoys', 'es_wellnessandbeauty', 'es_travel', 'es_tech']
    genders = ['M', 'F']
    
    data1 = {
        'step': np.random.randint(0, 100, sample_size),
        'customer': [f'C{i:07d}' for i in range(sample_size)],
        'age': np.random.randint(18, 80, sample_size),
        'gender': np.random.choice(genders, sample_size),
        'zipcodeOri': np.random.randint(10000, 99999, sample_size),
        'merchant': [f'M{i%50:07d}' for i in range(sample_size)],
        'zipMerchant': np.random.randint(10000, 99999, sample_size),
        'category': np.random.choice(categories, sample_size),
        'amount': np.random.exponential(50, sample_size).round(2),
        'fraud': np.random.choice([0, 1], sample_size, p=[0.99, 0.01])
    }
    
    data2 = {
        'Source': data1['customer'],
        'Target': data1['merchant'],
        'Weight': data1['amount'],
        'typeTrans': data1['category'],
        'fraud': data1['fraud']
    }
    
    df1 = pd.DataFrame(data1)
    df2 = pd.DataFrame(data2)
    
    # Save sample data
    sample_file1 = "sample_transactions.csv"
    sample_file2 = "sample_network.csv"
    
    df1.to_csv(sample_file1, index=False)
    df2.to_csv(sample_file2, index=False)
    
    print(f"✅ Sample data created: {sample_file1}, {sample_file2}")
    return sample_file1, sample_file2

def create_manual_transactions():
    """Allow user to manually input individual transactions"""
    print("\n📝 MANUAL TRANSACTION INPUT")
    print("=" * 40)
    
    transactions = []
    network_data = []
    
    print("Enter transaction details (press Enter with empty customer ID to finish):")
    
    while True:
        print(f"\n--- Transaction {len(transactions) + 1} ---")
        
        customer = input("Customer ID (e.g., C1234567): ").strip()
        if not customer:
            break
            
        try:
            age = int(input("Customer age: ").strip() or "30")
            gender = input("Gender (M/F): ").strip().upper() or "M"
            zipcode_ori = input("Origin zipcode: ").strip() or "12345"
            merchant = input("Merchant ID (e.g., M1234567): ").strip() or "M0000001"
            zip_merchant = input("Merchant zipcode: ").strip() or "54321"
            category = input("Category (e.g., es_health): ").strip() or "es_health"
            amount = float(input("Transaction amount: ").strip() or "50.0")
            fraud = int(input("Fraud (0=No, 1=Yes): ").strip() or "0")
            
            # Add to transactions
            transaction = {
                'step': len(transactions),
                'customer': customer,
                'age': age,
                'gender': gender,
                'zipcodeOri': zipcode_ori,
                'merchant': merchant,
                'zipMerchant': zip_merchant,
                'category': category,
                'amount': amount,
                'fraud': fraud
            }
            transactions.append(transaction)
            
            # Add to network data
            network = {
                'Source': customer,
                'Target': merchant,
                'Weight': amount,
                'typeTrans': category,
                'fraud': fraud
            }
            network_data.append(network)
            
            print(f"✅ Transaction {len(transactions)} added")
            
        except ValueError as e:
            print(f"❌ Invalid input: {e}. Please try again.")
            continue
    
    if not transactions:
        print("No transactions entered. Creating default sample data...")
        return create_sample_data()
    
    # Create DataFrames and save
    df1 = pd.DataFrame(transactions)
    df2 = pd.DataFrame(network_data)
    
    manual_file1 = "manual_transactions.csv"
    manual_file2 = "manual_network.csv"
    
    df1.to_csv(manual_file1, index=False)
    df2.to_csv(manual_file2, index=False)
    
    print(f"\n✅ Manual data saved: {manual_file1}, {manual_file2}")
    print(f"📊 Total transactions entered: {len(transactions)}")
    
    return manual_file1, manual_file2

def main():
    """Main function to run fraud detection analysis"""
    print("🔍 FRAUD DETECTION ANALYSIS SYSTEM")
    print("=" * 50)
    
    # Get data input method from user
    file1, file2 = get_manual_data_input()
    
    # Verify files exist
    import os
    if not os.path.exists(file1) or not os.path.exists(file2):
        print(f"\n❌ Error: Files not found - {file1} or {file2}")
        print("Please check file paths and try again.")
        return
    
    print(f"\n📁 Using data files:")
    print(f"   • File 1: {file1}")
    print(f"   • File 2: {file2}")
    
    detector = FraudDetector(file1, file2)
    detector.generate_report()

if __name__ == "__main__":
    main()