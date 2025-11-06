import pandas as pd
import numpy as np
import os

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

def get_quick_check_data():
    """Get data input for quick fraud check"""
    print("🔍 QUICK FRAUD CHECK - DATA INPUT")
    print("=" * 40)
    print("Please select data source:")
    print("1. Use default files (bs140513_032310.csv, bsNET140513_032310.csv)")
    print("2. Specify custom file paths")
    print("3. Generate quick sample data")
    print("4. Exit")
    
    while True:
        try:
            choice = input("\nEnter your choice (1-4): ").strip()
            
            if choice == '1':
                file1_path = 'bs140513_032310.csv'
                file2_path = 'bsNET140513_032310.csv'
                
                if os.path.exists(file1_path) and os.path.exists(file2_path):
                    print(f"✅ Using default files")
                    return file1_path, file2_path
                else:
                    print("❌ Default files not found")
                    continue
                    
            elif choice == '2':
                file1_path = input("Enter path for first CSV file: ").strip()
                file2_path = input("Enter path for second CSV file: ").strip()
                
                if os.path.exists(file1_path) and os.path.exists(file2_path):
                    return file1_path, file2_path
                else:
                    print("❌ Files not found")
                    continue
                    
            elif choice == '3':
                return generate_quick_sample()
                
            elif choice == '4':
                return None, None
                
            else:
                print("❌ Invalid choice")
                
        except KeyboardInterrupt:
            return None, None

def generate_quick_sample():
    """Generate quick sample data for testing"""
    print("🔄 Generating quick sample data...")
    
    try:
        np.random.seed(42)
        
        # File 1 - Transaction-style data
        size1 = 1000
        categories = ['grocery', 'shopping', 'gas', 'dining', 'entertainment']
        customers = [f"C{i:05d}" for i in range(1, 201)]
        
        df1_data = {
            'step': np.random.randint(1, 100, size1),
            'customer': np.random.choice(customers, size1),
            'age': np.random.choice(['1', '2', '3', '4', '5'], size1),
            'gender': np.random.choice(['M', 'F'], size1),
            'merchant': [f"M{i:04d}" for i in np.random.randint(1, 101, size1)],
            'category': np.random.choice(categories, size1),
            'amount': np.random.lognormal(3, 1, size1).round(2),
            'fraud': np.random.choice([0, 1], size1, p=[0.98, 0.02]),
            'zipcodeOri': np.random.randint(10000, 99999, size1),
            'zipMerchant': np.random.randint(10000, 99999, size1)
        }
        
        # Adjust fraud amounts
        fraud_mask = df1_data['fraud'] == 1
        df1_data['amount'][fraud_mask] *= np.random.uniform(2, 10, fraud_mask.sum())
        
        df1 = pd.DataFrame(df1_data)
        
        # File 2 - Network-style data
        size2 = 800
        trans_types = ['TRANSFER', 'CASH_OUT', 'DEBIT', 'PAYMENT', 'CASH_IN']
        
        df2_data = {
            'step': np.random.randint(1, 100, size2),
            'typeTrans': np.random.choice(trans_types, size2),
            'amount': np.random.lognormal(4, 1.2, size2).round(2),
            'nameOrig': [f"C{i:07d}" for i in np.random.randint(1, 1001, size2)],
            'oldbalanceOrg': np.random.lognormal(6, 2, size2).round(2),
            'newbalanceOrig': np.random.lognormal(6, 2, size2).round(2),
            'nameDest': [f"M{i:07d}" for i in np.random.randint(1, 501, size2)],
            'oldbalanceDest': np.random.lognormal(6, 2, size2).round(2),
            'newbalanceDest': np.random.lognormal(6, 2, size2).round(2),
            'fraud': np.random.choice([0, 1], size2, p=[0.99, 0.01]),
            'Weight': np.random.uniform(0.1, 10, size2).round(2)
        }
        
        df2 = pd.DataFrame(df2_data)
        
        # Save files
        file1_path = 'quick_sample_1.csv'
        file2_path = 'quick_sample_2.csv'
        
        df1.to_csv(file1_path, index=False)
        df2.to_csv(file2_path, index=False)
        
        print(f"✅ Quick sample data generated:")
        print(f"   • {file1_path} ({len(df1)} transactions)")
        print(f"   • {file2_path} ({len(df2)} transactions)")
        
        return file1_path, file2_path
        
    except Exception as e:
        print(f"❌ Error generating sample: {str(e)}")
        return None, None

def analyze_fraud_data(file1_path, file2_path):
    """ADAPTIVE analyze fraud data from the provided files"""
    
    print("🔍 ADAPTIVE FRAUD ANALYSIS - Loading and analyzing files...")

    # Load the first file
    print(f"\n📁 Loading {file1_path}...")
    try:
        df1 = pd.read_csv(file1_path)
        print(f"Shape: {df1.shape}")
        print(f"Columns: {list(df1.columns)}")

        # AUTO-DETECT COLUMNS for File 1
        print("\n🔍 AUTO-DETECTING COLUMN STRUCTURE (File 1)...")
        fraud_col1 = detect_fraud_column(df1)
        amount_col1 = detect_amount_column(df1)
        customer_col1 = detect_customer_column(df1)
        category_col1 = detect_category_column(df1)
        
        print(f"   • Fraud indicator: {fraud_col1 if fraud_col1 else 'Not found'}")
        print(f"   • Amount field: {amount_col1 if amount_col1 else 'Not found'}")
        print(f"   • Customer field: {customer_col1 if customer_col1 else 'Not found'}")
        print(f"   • Category field: {category_col1 if category_col1 else 'Not found'}")

        # ADAPTIVE fraud statistics for file 1
        if fraud_col1:
            fraud_count_1 = df1[fraud_col1].sum()
            total_count_1 = len(df1)
            fraud_rate_1 = (fraud_count_1 / total_count_1) * 100

            print(f"\n📊 FRAUD ANALYSIS - File 1:")
            print(f"Total transactions: {total_count_1:,}")
            print(f"Fraudulent transactions: {fraud_count_1:,}")
            print(f"Fraud rate: {fraud_rate_1:.4f}%")

            if fraud_count_1 > 0 and amount_col1:
                fraud_df1 = df1[df1[fraud_col1] == 1]
                print(f"Average fraud amount: ${fraud_df1[amount_col1].mean():.2f}")
                print(f"Max fraud amount: ${fraud_df1[amount_col1].max():.2f}")
                if category_col1:
                    print(f"Categories with fraud:")
                    print(fraud_df1[category_col1].value_counts())
        else:
            # Perform statistical analysis if no fraud column
            print(f"\n📊 STATISTICAL ANALYSIS - File 1 (No fraud column detected):")
            print(f"Total transactions: {len(df1):,}")
            
            if amount_col1:
                # Detect potential fraud using statistical methods
                Q1 = df1[amount_col1].quantile(0.25)
                Q3 = df1[amount_col1].quantile(0.75)
                IQR = Q3 - Q1
                outlier_threshold = Q3 + 1.5 * IQR
                potential_fraud = df1[df1[amount_col1] > outlier_threshold]
                
                print(f"High-value transactions (potential fraud): {len(potential_fraud):,}")
                print(f"Statistical anomaly rate: {len(potential_fraud)/len(df1)*100:.4f}%")
                if len(potential_fraud) > 0:
                    print(f"Average high-value amount: ${potential_fraud[amount_col1].mean():.2f}")
                    print(f"Max amount: ${potential_fraud[amount_col1].max():.2f}")
            else:
                print("💡 No amount column detected - using general statistics")
                print(f"Available columns for analysis: {list(df1.columns)}")

    except Exception as e:
        print(f"❌ Error loading file 1: {str(e)}")
        return

    # Load the second file
    print("\n" + "="*50)
    print(f"📁 Loading {file2_path}...")
    try:
        df2 = pd.read_csv(file2_path)
        print(f"Shape: {df2.shape}")
        print(f"Columns: {list(df2.columns)}")

        # AUTO-DETECT COLUMNS for File 2
        print("\n🔍 AUTO-DETECTING COLUMN STRUCTURE (File 2)...")
        fraud_col2 = detect_fraud_column(df2)
        amount_col2 = detect_amount_column(df2)
        customer_col2 = detect_customer_column(df2)
        category_col2 = detect_category_column(df2)
        
        print(f"   • Fraud indicator: {fraud_col2 if fraud_col2 else 'Not found'}")
        print(f"   • Amount field: {amount_col2 if amount_col2 else 'Not found'}")
        print(f"   • Customer field: {customer_col2 if customer_col2 else 'Not found'}")
        print(f"   • Category field: {category_col2 if category_col2 else 'Not found'}")

        # ADAPTIVE fraud statistics for file 2
        if fraud_col2:
            fraud_count_2 = df2[fraud_col2].sum()
            total_count_2 = len(df2)
            fraud_rate_2 = (fraud_count_2 / total_count_2) * 100

            print(f"\n📊 FRAUD ANALYSIS - File 2:")
            print(f"Total transactions: {total_count_2:,}")
            print(f"Fraudulent transactions: {fraud_count_2:,}")
            print(f"Fraud rate: {fraud_rate_2:.4f}%")

            if fraud_count_2 > 0:
                fraud_df2 = df2[df2[fraud_col2] == 1]
                if amount_col2:
                    print(f"Average fraud amount: ${fraud_df2[amount_col2].mean():.2f}")
                    print(f"Max fraud amount: ${fraud_df2[amount_col2].max():.2f}")
                
                # Check for other specific columns
                weight_col = None
                for col in df2.columns:
                    if 'weight' in col.lower():
                        weight_col = col
                        break
                
                if weight_col:
                    print(f"Average fraud weight: {fraud_df2[weight_col].mean():.2f}")
                    print(f"Max fraud weight: {fraud_df2[weight_col].max():.2f}")
                
                # Check for transaction type column
                type_col = None
                for col in df2.columns:
                    if any(pattern in col.lower() for pattern in ['type', 'trans', 'transaction']):
                        type_col = col
                        break
                
                if type_col:
                    print(f"Transaction types with fraud:")
                    print(fraud_df2[type_col].value_counts())
        else:
            # Statistical analysis for file 2
            print(f"\n📊 STATISTICAL ANALYSIS - File 2 (No fraud column detected):")
            print(f"Total transactions: {len(df2):,}")
            
            if amount_col2:
                Q1 = df2[amount_col2].quantile(0.25)
                Q3 = df2[amount_col2].quantile(0.75)
                IQR = Q3 - Q1
                outlier_threshold = Q3 + 1.5 * IQR
                potential_fraud = df2[df2[amount_col2] > outlier_threshold]
                
                print(f"High-value transactions (potential fraud): {len(potential_fraud):,}")
                print(f"Statistical anomaly rate: {len(potential_fraud)/len(df2)*100:.4f}%")
            else:
                print("💡 No amount column detected - using general statistics")
                print(f"Available columns for analysis: {list(df2.columns)}")

    except Exception as e:
        print(f"❌ Error loading file 2: {str(e)}")
        return

    # ADDITIONAL ADAPTIVE ANALYSIS if possible
    try:
        print("\n" + "="*50)
        print("🔍 ADDITIONAL SUSPICIOUS PATTERNS:")

        # Analyze File 1 patterns
        if amount_col1:
            # High value transactions (top 1%)
            high_amount_threshold = df1[amount_col1].quantile(0.99)
            high_amount_txns = df1[df1[amount_col1] > high_amount_threshold]
            print(f"\n📊 File 1 - High-value transactions (top 1%, >${high_amount_threshold:.2f}):")
            print(f"Count: {len(high_amount_txns)}")
            if fraud_col1:
                print(f"Fraud in high-value: {high_amount_txns[fraud_col1].sum()}")

            # Round amounts (potential test transactions)
            round_amounts = df1[df1[amount_col1] % 10 == 0]
            print(f"\n💰 Round amount transactions (multiples of $10):")
            print(f"Count: {len(round_amounts)} ({(len(round_amounts)/len(df1)*100):.2f}%)")
            if fraud_col1:
                print(f"Fraud in round amounts: {round_amounts[fraud_col1].sum()}")

        # Most frequent customers analysis
        if customer_col1:
            customer_counts = df1[customer_col1].value_counts()
            top_customers = customer_counts.head(10)
            print(f"\n👥 Top 10 most active customers (File 1):")
            for customer, count in top_customers.items():
                if fraud_col1:
                    customer_fraud = df1[df1[customer_col1] == customer][fraud_col1].sum()
                    print(f"  {customer}: {count} transactions, {customer_fraud} fraud")
                else:
                    print(f"  {customer}: {count} transactions")

        # Analyze File 2 patterns if available
        if 'df2' in locals() and amount_col2:
            high_amount_threshold2 = df2[amount_col2].quantile(0.99)
            high_amount_txns2 = df2[df2[amount_col2] > high_amount_threshold2]
            print(f"\n📊 File 2 - High-value transactions (top 1%, >${high_amount_threshold2:.2f}):")
            print(f"Count: {len(high_amount_txns2)}")
            if fraud_col2:
                print(f"Fraud in high-value: {high_amount_txns2[fraud_col2].sum()}")

            # Round amounts in file 2
            round_amounts2 = df2[df2[amount_col2] % 10 == 0]
            print(f"\n💰 Round amount transactions (File 2):")
            print(f"Count: {len(round_amounts2)} ({(len(round_amounts2)/len(df2)*100):.2f}%)")
            if fraud_col2:
                print(f"Fraud in round amounts: {round_amounts2[fraud_col2].sum()}")

        # Combined analysis if both files have compatible columns
        if amount_col1 and amount_col2:
            print(f"\n🔗 COMBINED ANALYSIS:")
            total_transactions = len(df1) + len(df2)
            print(f"Total transactions across both files: {total_transactions:,}")
            
            combined_amount = pd.concat([df1[amount_col1], df2[amount_col2]], ignore_index=True)
            print(f"Combined amount statistics:")
            print(f"  • Total value: ${combined_amount.sum():,.2f}")
            print(f"  • Average: ${combined_amount.mean():.2f}")
            print(f"  • Median: ${combined_amount.median():.2f}")
            print(f"  • Max: ${combined_amount.max():.2f}")

    except Exception as e:
        print(f"⚠️ Additional analysis error: {str(e)}")

    print("\n" + "="*50)
    print("✅ ADAPTIVE FRAUD ANALYSIS COMPLETE")
    print("💡 Analysis automatically adapted to your data structure")

def main():
    """Main function for quick fraud check"""
    print("🔍 QUICK FRAUD CHECK TOOL")
    print("=" * 40)
    
    # Get data files
    file1_path, file2_path = get_quick_check_data()
    
    if file1_path is None or file2_path is None:
        print("👋 Exiting quick fraud check...")
        return
    
    # Analyze the data
    analyze_fraud_data(file1_path, file2_path)
    
    print("\n💡 For comprehensive analysis, run:")
    print("   • python fraud_detection_analysis.py")
    print("   • python automated_fraud_detection_system.py")

if __name__ == "__main__":
    main()