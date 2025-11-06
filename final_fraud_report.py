import pandas as pd
import numpy as np
import os

def get_final_report_data_input():
    """Interactive function to get data input options for final fraud report"""
    print("=" * 60)
    print("🔧 FINAL FRAUD REPORT - DATA INPUT OPTIONS")
    print("=" * 60)
    print("Please select how you want to provide transaction data:")
    print("1. Use default file (bs140513_032310.csv)")
    print("2. Specify custom file path")
    print("3. Generate comprehensive sample data")
    print("4. Create manual transaction entries")
    print("5. Exit")
    
    while True:
        try:
            choice = input("\nEnter your choice (1-5): ").strip()
            
            if choice == '1':
                # Use default file
                file_path = 'bs140513_032310.csv'
                
                # Check if file exists
                if os.path.exists(file_path):
                    print(f"✅ Using default file: {file_path}")
                    return file_path
                else:
                    print("❌ Default file not found in current directory")
                    print("💡 Please select option 2, 3, or 4")
                    continue
                    
            elif choice == '2':
                # Custom file path
                print("\n📁 Enter custom file path:")
                file_path = input("Enter path for CSV file: ").strip()
                
                # Validate file exists
                if os.path.exists(file_path):
                    print(f"✅ File validated: {file_path}")
                    return file_path
                else:
                    print("❌ File not found. Please check the path.")
                    continue
                    
            elif choice == '3':
                # Generate sample data
                return create_final_report_sample_data()
                
            elif choice == '4':
                # Manual transaction entries
                return create_final_report_manual_transactions()
                
            elif choice == '5':
                print("👋 Exiting...")
                return None
                
            else:
                print("❌ Invalid choice. Please enter 1, 2, 3, 4, or 5.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Process interrupted by user. Exiting...")
            return None
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            continue

def create_final_report_sample_data():
    """Create comprehensive sample transaction data for final fraud report"""
    print("\n📊 COMPREHENSIVE SAMPLE DATA GENERATOR")
    print("-" * 50)
    
    try:
        # Get sample size from user
        while True:
            try:
                size = input("Enter number of sample transactions (default: 20000): ").strip()
                if not size:
                    size = 20000
                else:
                    size = int(size)
                
                if size <= 0:
                    print("❌ Please enter a positive number")
                    continue
                break
            except ValueError:
                print("❌ Please enter a valid number")
                continue
        
        print(f"🔄 Generating {size:,} comprehensive sample transactions...")
        
        # Generate synthetic transaction data with realistic patterns
        np.random.seed(42)
        
        # Create comprehensive transaction categories
        categories = [
            'grocery', 'gas_transport', 'shopping_net', 'shopping_pos', 
            'entertainment', 'food_dining', 'personal_care', 'health_fitness', 
            'travel', 'misc_net', 'misc_pos', 'home', 'es_sportsandtoys',
            'es_hotelservices', 'es_barsandrestaurants', 'es_fashion',
            'es_transportation', 'es_wellnessandbeauty'
        ]
        
        # Generate realistic customer base
        num_customers = min(size // 5, 10000)
        customers = [f"C{str(i).zfill(10)}" for i in range(1, num_customers + 1)]
        
        # Generate merchant base
        num_merchants = min(size // 15, 3000)
        merchants = [f"M{str(i).zfill(8)}" for i in range(1, num_merchants + 1)]
        
        # Generate age groups and genders
        age_groups = ['0', '1', '2', '3', '4', '5', '6']
        genders = ['M', 'F', 'E', 'T']  # More diverse gender options
        
        # Generate data with realistic distributions
        data = {
            'step': np.random.randint(1, 744, size),  # 31 days * 24 hours
            'customer': np.random.choice(customers, size),
            'age': np.random.choice(age_groups, size, p=[0.05, 0.15, 0.25, 0.25, 0.15, 0.10, 0.05]),
            'gender': np.random.choice(genders, size, p=[0.45, 0.45, 0.05, 0.05]),
            'merchant': np.random.choice(merchants, size),
            'category': np.random.choice(categories, size),
            'amount': np.random.lognormal(3.5, 1.8, size).round(2),  # Realistic amount distribution
            'fraud': np.random.choice([0, 1], size, p=[0.988, 0.012]),  # 1.2% fraud rate
            'zipcodeOri': np.random.randint(10000, 99999, size).astype(str),
            'zipMerchant': np.random.randint(10000, 99999, size).astype(str)
        }
        
        # Create more sophisticated fraud patterns
        fraud_indices = np.where(data['fraud'] == 1)[0]
        
        # High-value fraud transactions
        high_value_fraud = fraud_indices[:len(fraud_indices)//3]
        data['amount'][high_value_fraud] *= np.random.uniform(3, 15, len(high_value_fraud))
        
        # Category-specific fraud patterns
        risky_categories = ['es_sportsandtoys', 'travel', 'entertainment']
        for category in risky_categories:
            cat_mask = np.array(data['category']) == category
            cat_indices = np.where(cat_mask)[0]
            if len(cat_indices) > 0:
                # Increase fraud rate for risky categories
                additional_fraud = np.random.choice(cat_indices, 
                                                  min(len(cat_indices)//10, 50), 
                                                  replace=False)
                for idx in additional_fraud:
                    data['fraud'][idx] = 1
                    data['amount'][idx] *= np.random.uniform(2, 8)
        
        # Round amount patterns (suspicious)
        round_amount_indices = np.random.choice(range(size), size//20, replace=False)
        for idx in round_amount_indices:
            data['amount'][idx] = float(np.random.choice([10, 20, 50, 100, 200, 500, 1000]))
            if np.random.random() < 0.3:  # 30% of round amounts are fraud
                data['fraud'][idx] = 1
        
        # Create DataFrame
        df = pd.DataFrame(data)
        
        # Add quotes around string fields to match original data format
        string_fields = ['customer', 'age', 'gender', 'merchant', 'category', 'zipcodeOri', 'zipMerchant']
        for field in string_fields:
            df[field] = "'" + df[field].astype(str) + "'"
        
        # Save to CSV file
        file_path = f'final_report_sample_{size}.csv'
        df.to_csv(file_path, index=False)
        
        print(f"✅ Comprehensive sample data generated successfully!")
        print(f"   • File: {file_path}")
        print(f"   • Total transactions: {len(df):,}")
        print(f"   • Fraud cases: {df['fraud'].sum():,} ({(df['fraud'].sum()/len(df)*100):.1f}%)")
        print(f"   • Unique customers: {df['customer'].nunique():,}")
        print(f"   • Unique merchants: {df['merchant'].nunique():,}")
        print(f"   • Categories: {df['category'].nunique()}")
        print(f"   • Amount range: ${df['amount'].min():.2f} - ${df['amount'].max():.2f}")
        
        return file_path
        
    except Exception as e:
        print(f"❌ Error generating sample data: {str(e)}")
        return None

def create_final_report_manual_transactions():
    """Create transaction data through manual entry for final fraud report"""
    print("\n✏️  MANUAL TRANSACTION ENTRY FOR FINAL REPORT")
    print("-" * 50)
    print("Enter detailed transaction information manually")
    print("(Press Enter for defaults, recommended minimum: 50 transactions)")
    
    transactions = []
    
    try:
        while True:
            print(f"\n--- Transaction #{len(transactions) + 1} ---")
            
            # Get detailed transaction information
            customer = input("Customer ID (default: C0000000001): ").strip() or "C0000000001"
            
            # Age group selection
            print("Age groups: 0(U18), 1(18-25), 2(26-35), 3(36-45), 4(46-55), 5(56-65), 6(65+)")
            age = input("Age group (default: 2): ").strip() or "2"
            if age not in ['0', '1', '2', '3', '4', '5', '6']:
                age = '2'
            
            gender = input("Gender (M/F/E/T, default: M): ").strip().upper() or "M"
            if gender not in ['M', 'F', 'E', 'T']:
                gender = 'M'
            
            merchant = input("Merchant ID (default: M00000001): ").strip() or "M00000001"
            
            # Category selection with suggestions
            print("Suggested categories: grocery, gas_transport, shopping_net, entertainment, travel, es_sportsandtoys")
            category = input("Category (default: grocery): ").strip() or "grocery"
            
            while True:
                try:
                    amount_str = input("Amount (default: 100.00): ").strip()
                    amount = float(amount_str) if amount_str else 100.00
                    if amount < 0:
                        print("❌ Amount cannot be negative")
                        continue
                    break
                except ValueError:
                    print("❌ Please enter a valid amount")
                    continue
            
            while True:
                fraud_str = input("Is fraud? (y/n, default: n): ").strip().lower()
                if fraud_str in ['y', 'yes', '1']:
                    fraud = 1
                    break
                elif fraud_str in ['n', 'no', '0', '']:
                    fraud = 0
                    break
                else:
                    print("❌ Please enter y/n")
                    continue
            
            zip_ori = input("Origin ZIP (default: 12345): ").strip() or "12345"
            zip_merchant = input("Merchant ZIP (default: 54321): ").strip() or "54321"
            
            # Create transaction record with quoted strings to match format
            transaction = {
                'step': len(transactions) + 1,
                'customer': f"'{customer}'",
                'age': f"'{age}'",
                'gender': f"'{gender}'",
                'merchant': f"'{merchant}'",
                'category': f"'{category}'",
                'amount': amount,
                'fraud': fraud,
                'zipcodeOri': f"'{zip_ori}'",
                'zipMerchant': f"'{zip_merchant}'"
            }
            
            transactions.append(transaction)
            print(f"✅ Transaction {len(transactions)} added successfully!")
            
            # Progress indicator
            if len(transactions) == 10:
                print("💡 Good! 10 transactions entered. Consider adding more for comprehensive analysis.")
            elif len(transactions) == 25:
                print("💡 Excellent! 25 transactions. This will provide good analysis depth.")
            elif len(transactions) == 50:
                print("💡 Outstanding! 50+ transactions will give very comprehensive results.")
            
            # Ask for more transactions
            while True:
                more = input("\nAdd another transaction? (y/n): ").strip().lower()
                if more in ['y', 'yes']:
                    break
                elif more in ['n', 'no']:
                    # Save transactions and exit
                    if len(transactions) == 0:
                        print("❌ No transactions entered")
                        return None
                    
                    # Create DataFrame
                    df = pd.DataFrame(transactions)
                    
                    # Save to CSV file
                    file_path = f'final_report_manual_{len(df)}.csv'
                    df.to_csv(file_path, index=False)
                    
                    print(f"\n✅ Manual transactions saved successfully!")
                    print(f"   • File: {file_path}")
                    print(f"   • Total transactions: {len(df)}")
                    print(f"   • Fraud cases: {df['fraud'].sum()}")
                    print(f"   • Unique customers: {df['customer'].nunique()}")
                    print(f"   • Unique merchants: {df['merchant'].nunique()}")
                    print(f"   • Categories: {df['category'].nunique()}")
                    
                    return file_path
                else:
                    print("❌ Please enter y or n")
                    continue
                    
    except KeyboardInterrupt:
        print("\n\n👋 Manual entry interrupted by user")
        return None
    except Exception as e:
        print(f"❌ Error in manual entry: {str(e)}")
        return None

def analyze_fraud_data(file_path):
    """Analyze fraud data from the provided file"""
    
    print("="*70)
    print("FINAL FRAUD DETECTION REPORT")
    print("="*70)

    # Load and clean data
    try:
        df = pd.read_csv(file_path)
        print(f"📁 Data loaded from: {file_path}")
        print(f"📊 Dataset shape: {df.shape}")
    except Exception as e:
        print(f"❌ Error loading data: {str(e)}")
        return

    # Clean the data by removing quotes (if present)
    string_columns = ['customer', 'age', 'gender', 'zipcodeOri', 'merchant', 'zipMerchant', 'category']
    for col in string_columns:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip("'\"")

    # Convert age to numeric if possible
    if 'age' in df.columns:
        df['age'] = pd.to_numeric(df['age'], errors='coerce')

    # Auto-detect file structure and adapt analysis
    print(f"🔍 AUTO-DETECTING FILE STRUCTURE...")
    print(f"   Available columns: {list(df.columns)}")
    
    # Detect potential fraud indicators
    fraud_columns = [col for col in df.columns if 'fraud' in col.lower()]
    amount_columns = [col for col in df.columns if any(term in col.lower() for term in ['amount', 'value', 'sum', 'total', 'price', 'cost'])]
    customer_columns = [col for col in df.columns if any(term in col.lower() for term in ['customer', 'client', 'user', 'account', 'id'])]
    merchant_columns = [col for col in df.columns if any(term in col.lower() for term in ['merchant', 'vendor', 'shop', 'store', 'business'])]
    category_columns = [col for col in df.columns if any(term in col.lower() for term in ['category', 'type', 'class', 'group'])]
    
    # Auto-map columns
    fraud_col = fraud_columns[0] if fraud_columns else None
    amount_col = amount_columns[0] if amount_columns else None
    customer_col = customer_columns[0] if customer_columns else None
    merchant_col = merchant_columns[0] if merchant_columns else None
    category_col = category_columns[0] if category_columns else None
    
    print(f"   📊 Detected mappings:")
    print(f"      • Fraud indicator: {fraud_col if fraud_col else 'Not found - will use statistical analysis'}")
    print(f"      • Amount field: {amount_col if amount_col else 'Not found - will use available numeric columns'}")
    print(f"      • Customer field: {customer_col if customer_col else 'Not found'}")
    print(f"      • Merchant field: {merchant_col if merchant_col else 'Not found'}")
    print(f"      • Category field: {category_col if category_col else 'Not found'}")
    
    # If no specific columns found, use any available numeric columns for analysis
    numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
    if not amount_col and numeric_columns:
        amount_col = numeric_columns[0]
        print(f"      • Using '{amount_col}' as primary numeric field for analysis")

    print(f" FRAUD DETECTION RESULTS")
    print(f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

    # Adaptive statistics based on available columns
    total_transactions = len(df)
    
    # Fraud analysis - adaptive approach
    if fraud_col:
        # Direct fraud analysis
        fraud_transactions = df[fraud_col].sum()
        fraud_rate = (fraud_transactions / total_transactions) * 100 if total_transactions > 0 else 0
        
        if amount_col:
            total_fraud_amount = df[df[fraud_col] == 1][amount_col].sum() if fraud_transactions > 0 else 0
        else:
            total_fraud_amount = 0
            
        print(f"\n📊 DIRECT FRAUD ANALYSIS (using '{fraud_col}' column):")
        print(f"   • Total Transactions: {total_transactions:,}")
        print(f"   • Fraudulent Transactions: {fraud_transactions:,}")
        print(f"   • Fraud Rate: {fraud_rate:.2f}%")
        
        if amount_col:
            print(f"   • Total Fraud Losses: ${total_fraud_amount:,.2f}")
            if fraud_transactions > 0:
                avg_fraud_amount = df[df[fraud_col] == 1][amount_col].mean()
                print(f"   • Average Fraud Amount: ${avg_fraud_amount:.2f}")
    else:
        # Statistical anomaly detection approach
        print(f"\n📊 STATISTICAL ANOMALY ANALYSIS (no fraud column detected):")
        print(f"   • Total Transactions: {total_transactions:,}")
        
        if amount_col and len(df) > 0:
            # Use statistical methods to identify potential fraud
            Q1 = df[amount_col].quantile(0.25)
            Q3 = df[amount_col].quantile(0.75)
            IQR = Q3 - Q1
            outlier_threshold = Q3 + 1.5 * IQR
            
            outliers = df[df[amount_col] > outlier_threshold]
            outlier_rate = (len(outliers) / total_transactions) * 100
            
            print(f"   • High-Value Outliers (>Q3+1.5*IQR): {len(outliers):,}")
            print(f"   • Outlier Rate: {outlier_rate:.2f}%")
            print(f"   • Outlier Threshold: ${outlier_threshold:.2f}")
            
            if len(outliers) > 0:
                total_outlier_amount = outliers[amount_col].sum()
                print(f"   • Total Outlier Amount: ${total_outlier_amount:,.2f}")
                avg_outlier_amount = outliers[amount_col].mean()
                print(f"   • Average Outlier Amount: ${avg_outlier_amount:.2f}")
        
        elif numeric_columns:
            print(f"   • Available numeric columns for analysis: {numeric_columns}")
            for col in numeric_columns[:3]:  # Analyze first 3 numeric columns
                if len(df[col].dropna()) > 0:
                    outliers = df[df[col] > df[col].quantile(0.95)]
                    print(f"   • '{col}' outliers (>95th percentile): {len(outliers):,}")
        else:
            print(f"   • No numeric columns found for statistical analysis")
            print(f"   • Will perform categorical analysis only")

    # Critical findings - adaptive analysis
    suspicious_data = None
    
    if fraud_col and df[fraud_col].sum() > 0:
        # Use actual fraud data
        suspicious_data = df[df[fraud_col] == 1]
        analysis_type = "CONFIRMED FRAUD"
        analysis_col = fraud_col
    elif amount_col and len(df) > 0:
        # Use statistical outliers as suspicious transactions
        Q3 = df[amount_col].quantile(0.75)
        IQR = df[amount_col].quantile(0.75) - df[amount_col].quantile(0.25)
        outlier_threshold = Q3 + 1.5 * IQR
        suspicious_data = df[df[amount_col] > outlier_threshold]
        analysis_type = "STATISTICAL OUTLIERS"
        analysis_col = amount_col
    
    if suspicious_data is not None and len(suspicious_data) > 0:
        print(f"\n🚨 CRITICAL FINDINGS ({analysis_type}):")

        # High-risk categories (if category column exists)
        if category_col and category_col in df.columns:
            print(f"\n   Top Risk Categories (based on {analysis_type.lower()}):")
            category_analysis = []
            for category in df[category_col].unique():
                cat_data = df[df[category_col] == category]
                if fraud_col:
                    cat_suspicious = cat_data[fraud_col].sum()
                else:
                    cat_suspicious = len(cat_data[cat_data[amount_col] > outlier_threshold]) if amount_col else 0
                cat_total = len(cat_data)
                cat_rate = (cat_suspicious / cat_total) * 100 if cat_total > 0 else 0
                category_analysis.append((category, cat_suspicious, cat_rate, cat_total))

            category_analysis.sort(key=lambda x: x[1], reverse=True)  # Sort by suspicious count
            
            for i, (category, suspicious_count, suspicious_rate, total) in enumerate(category_analysis[:5]):
                print(f"   {i+1}. {category}: {suspicious_count:,} suspicious ({suspicious_rate:.1f}% of {total:,} transactions)")

        # High-risk customers/entities (if customer column exists)
        if customer_col and customer_col in df.columns:
            print(f"\n   Top High-Risk Entities (based on {analysis_type.lower()}):")
            if fraud_col:
                customer_suspicious = suspicious_data[customer_col].value_counts().head(5)
            else:
                customer_suspicious = suspicious_data[customer_col].value_counts().head(5)
                
            for i, (customer, suspicious_count) in enumerate(customer_suspicious.items()):
                customer_data = df[df[customer_col] == customer]
                total_txns = len(customer_data)
                if amount_col and len(suspicious_data) > 0:
                    suspicious_amount = suspicious_data[suspicious_data[customer_col] == customer][amount_col].sum()
                    suspicious_rate = (suspicious_count / total_txns) * 100
                    print(f"   {i+1}. {customer}: {suspicious_count}/{total_txns} txns ({suspicious_rate:.1f}%), ${suspicious_amount:,.2f}")
                else:
                    suspicious_rate = (suspicious_count / total_txns) * 100
                    print(f"   {i+1}. {customer}: {suspicious_count}/{total_txns} txns ({suspicious_rate:.1f}%)")

        # High-risk merchants (if merchant column exists)
        if merchant_col and merchant_col in df.columns:
            print(f"\n   Top High-Risk Merchants (based on {analysis_type.lower()}):")
            if fraud_col:
                merchant_suspicious = suspicious_data[merchant_col].value_counts().head(5)
            else:
                merchant_suspicious = suspicious_data[merchant_col].value_counts().head(5)
                
            for i, (merchant, suspicious_count) in enumerate(merchant_suspicious.items()):
                merchant_data = df[df[merchant_col] == merchant]
                total_txns = len(merchant_data)
                suspicious_rate = (suspicious_count / total_txns) * 100
                print(f"   {i+1}. {merchant}: {suspicious_count:,}/{total_txns:,} txns ({suspicious_rate:.1f}%)")
    else:
        print(f"\n📊 DATA EXPLORATION ANALYSIS:")
        print(f"   • No suspicious patterns detected using available columns")
        print(f"   • Performing general data profiling instead")

    # Amount analysis - adaptive to available columns
    if amount_col and len(df) > 0:
        q95 = df[amount_col].quantile(0.95)
        q99 = df[amount_col].quantile(0.99)
        high_amount_95 = df[df[amount_col] > q95]
        high_amount_99 = df[df[amount_col] > q99]

        print(f"\n💰 AMOUNT-BASED ANALYSIS (using '{amount_col}'):")
        print(f"   95th Percentile Amount: ${q95:.2f}")
        print(f"   99th Percentile Amount: ${q99:.2f}")
        
        if fraud_col and len(high_amount_95) > 0:
            fraud_rate_95 = (high_amount_95[fraud_col].sum()/len(high_amount_95)*100)
            print(f"   Fraud Rate in Top 5% Amounts: {fraud_rate_95:.1f}%")
        elif len(high_amount_95) > 0:
            print(f"   Top 5% Amount Transactions: {len(high_amount_95):,}")
            
        if fraud_col and len(high_amount_99) > 0:
            fraud_rate_99 = (high_amount_99[fraud_col].sum()/len(high_amount_99)*100)
            print(f"   Fraud Rate in Top 1% Amounts: {fraud_rate_99:.1f}%")
        elif len(high_amount_99) > 0:
            print(f"   Top 1% Amount Transactions: {len(high_amount_99):,}")
            
    elif numeric_columns:
        print(f"\n💰 NUMERIC ANALYSIS (using available numeric columns):")
        for col in numeric_columns[:2]:  # Analyze first 2 numeric columns
            if len(df[col].dropna()) > 10:
                q95 = df[col].quantile(0.95)
                q99 = df[col].quantile(0.99)
                print(f"   '{col}' - 95th percentile: {q95:.2f}, 99th percentile: {q99:.2f}")
    else:
        print(f"\n💰 AMOUNT-BASED ANALYSIS:")
        print(f"   No numeric columns available for amount analysis")

    # Demographic analysis - adaptive to available columns
    print(f"\n👥 DEMOGRAPHIC ANALYSIS:")
    
    # Find potential demographic columns
    gender_columns = [col for col in df.columns if any(term in col.lower() for term in ['gender', 'sex'])]
    age_columns = [col for col in df.columns if any(term in col.lower() for term in ['age', 'birth', 'year'])]
    
    gender_col_found = gender_columns[0] if gender_columns else None
    age_col_found = age_columns[0] if age_columns else None
    
    analysis_performed = False
    
    if gender_col_found:
        print(f"   Analysis by Gender (using '{gender_col_found}'):")
        for gender in df[gender_col_found].unique():
            gender_data = df[df[gender_col_found] == gender]
            if len(gender_data) > 0:
                if fraud_col:
                    gender_fraud_rate = (gender_data[fraud_col].sum() / len(gender_data)) * 100
                    print(f"      {gender}: {gender_fraud_rate:.2f}% suspicious rate ({gender_data[fraud_col].sum()}/{len(gender_data)})")
                else:
                    print(f"      {gender}: {len(gender_data):,} transactions")
        analysis_performed = True

    if age_col_found:
        print(f"\n   Analysis by Age (using '{age_col_found}'):")
        # Convert to numeric if needed
        df[age_col_found] = pd.to_numeric(df[age_col_found], errors='coerce')
        
        if fraud_col:
            age_analysis = df.groupby(age_col_found).agg({
                fraud_col: ['count', 'sum']
            }).round(2)
            age_analysis.columns = ['total_txns', 'suspicious_txns']
            age_analysis['suspicious_rate'] = (age_analysis['suspicious_txns'] / age_analysis['total_txns']) * 100

            for age, row in age_analysis.iterrows():
                if row['total_txns'] > 10 and not pd.isna(age):  # Only show ages with reasonable data
                    print(f"      Age {age}: {row['suspicious_rate']:.2f}% ({row['suspicious_txns']:.0f}/{row['total_txns']:.0f})")
        else:
            age_counts = df[age_col_found].value_counts().sort_index()
            for age, count in age_counts.head(10).items():
                if not pd.isna(age):
                    print(f"      Age {age}: {count:,} transactions")
        analysis_performed = True
    
    # Additional categorical analysis
    categorical_columns = df.select_dtypes(include=['object', 'category']).columns.tolist()
    string_columns = [col for col in categorical_columns if col not in [gender_col_found, age_col_found, category_col, customer_col, merchant_col]]
    
    if string_columns and not analysis_performed:
        print(f"   Available categorical fields for analysis:")
        for col in string_columns[:3]:  # Show first 3 categorical columns
            unique_count = df[col].nunique()
            print(f"      '{col}': {unique_count} unique values")
            if unique_count <= 10:  # Show distribution for small number of categories
                top_values = df[col].value_counts().head(5)
                for value, count in top_values.items():
                    print(f"         {value}: {count:,} transactions")
        analysis_performed = True
    
    if not analysis_performed:
        print(f"   No demographic columns detected for analysis")

    # Suspicious patterns - adaptive analysis
    print(f"\n🔍 SUSPICIOUS PATTERNS DETECTED:")

    patterns_found = False

    if amount_col:
        # Round amounts analysis
        round_amounts = df[df[amount_col] % 10 == 0]
        if len(round_amounts) > 0:
            if fraud_col:
                round_fraud_rate = (round_amounts[fraud_col].sum() / len(round_amounts)) * 100
                print(f"   • Round Amount Transactions: {len(round_amounts):,} ({round_fraud_rate:.2f}% suspicious rate)")
            else:
                print(f"   • Round Amount Transactions: {len(round_amounts):,} ({(len(round_amounts)/len(df)*100):.1f}% of total)")
            patterns_found = True
        
        # High-value transactions
        if len(df) > 100:
            high_value_threshold = df[amount_col].quantile(0.99)
            high_value_txns = df[df[amount_col] > high_value_threshold]
            if len(high_value_txns) > 0:
                print(f"   • High-Value Transactions (>99th percentile): {len(high_value_txns):,}")
                patterns_found = True

    if customer_col:
        # High frequency customers
        customer_counts = df[customer_col].value_counts()
        if len(customer_counts) > 0:
            high_freq_threshold = customer_counts.quantile(0.99) if len(customer_counts) > 100 else customer_counts.max()
            high_freq_customers = customer_counts[customer_counts > high_freq_threshold]
            print(f"   • High-Frequency Entities (top 1%): {len(high_freq_customers):,}")
            patterns_found = True

        # Frequency analysis with time (if step column exists)
        step_columns = [col for col in df.columns if any(term in col.lower() for term in ['step', 'time', 'date', 'hour', 'day'])]
        if step_columns:
            step_col = step_columns[0]
            df['entity_step_count'] = df.groupby([customer_col, step_col])[customer_col].transform('count')
            multi_step_transactions = df[df['entity_step_count'] > 5]
            if len(multi_step_transactions) > 0:
                unique_multi_customers = multi_step_transactions[customer_col].nunique()
                print(f"   • Entities with >5 transactions per {step_col}: {unique_multi_customers:,}")
                patterns_found = True

    # Duplicate detection
    if len(df) > 1:
        # Check for potential duplicate transactions
        potential_duplicate_cols = [col for col in df.columns if col not in ['id', 'index', 'row']]
        if len(potential_duplicate_cols) > 2:
            duplicates = df.duplicated(subset=potential_duplicate_cols[:5])  # Check first 5 columns
            if duplicates.sum() > 0:
                print(f"   • Potential Duplicate Transactions: {duplicates.sum():,}")
                patterns_found = True

    # Categorical pattern analysis
    if category_col:
        category_counts = df[category_col].value_counts()
        if len(category_counts) > 1:
            # Find categories with unusual concentration
            total_avg = len(df) / len(category_counts)
            unusual_categories = category_counts[category_counts > total_avg * 3]
            if len(unusual_categories) > 0:
                print(f"   • Categories with High Concentration: {len(unusual_categories)} categories")
                patterns_found = True

    if not patterns_found:
        print(f"   • No obvious suspicious patterns detected with current data structure")
        print(f"   • Recommend additional data fields for enhanced pattern detection")

    print(f"\n🎯 IMMEDIATE ACTION ITEMS:")
    print(f"   1. 🚫 BLOCK: Customers with >70% fraud rate")
    print(f"   2. 🔍 INVESTIGATE: Merchants with >50% fraud rate") 
    if 'amount' in df.columns and len(df) > 0:
        q99_amount = df['amount'].quantile(0.99)
        print(f"   3. 🚨 ALERT: Transactions >${q99_amount:.0f} (99th percentile)")
    print(f"   4. 📊 MONITOR: High-risk categories closely")
    print(f"   5. 🔄 REVIEW: Customer transaction patterns daily")

    print(f"\n🎯 IMMEDIATE ACTION ITEMS:")
    print(f"   1. � INVESTIGATE: High-risk entities and transactions")
    print(f"   2. 🔍 MONITOR: Unusual patterns and outliers") 
    if amount_col and len(df) > 0:
        q99_amount = df[amount_col].quantile(0.99)
        print(f"   3. 🚨 ALERT: Transactions >${q99_amount:.0f} (99th percentile)")
    else:
        print(f"   3. 🚨 ALERT: High-value or unusual transactions")
    if category_col:
        print(f"   4. 📊 MONITOR: High-risk categories closely")
    else:
        print(f"   4. 📊 MONITOR: Transaction patterns and trends")
    print(f"   5. 🔄 REVIEW: Entity transaction patterns regularly")

    print(f"\n�💡 RISK MITIGATION STRATEGIES:")
    print(f"   • Implement real-time monitoring for all transactions")
    if customer_col:
        print(f"   • Set velocity limits: max transactions per entity per time period")
    if amount_col and len(df) > 0:
        threshold = df[amount_col].quantile(0.90)
        print(f"   • Require additional verification for amounts >${threshold:.0f}")
    else:
        print(f"   • Require additional verification for high-value transactions")
    if category_col:
        print(f"   • Enhanced monitoring for high-risk categories")
    if customer_col:
        print(f"   • Regular review of high-activity entities")
    else:
        print(f"   • Regular review of transaction patterns")

    print(f"\n📈 BUSINESS IMPACT:")
    
    # Determine impact level based on available data
    if fraud_col and df[fraud_col].sum() > 0:
        fraud_rate = (df[fraud_col].sum() / len(df)) * 100
        if fraud_rate > 1.0:
            impact_level = "🔴 CRITICAL"
        elif fraud_rate > 0.5:
            impact_level = "🟡 HIGH"
        else:
            impact_level = "🟢 MODERATE"
        print(f"   Risk Level: {impact_level} (based on {fraud_rate:.2f}% confirmed fraud rate)")
        
        if amount_col:
            total_fraud_amount = df[df[fraud_col] == 1][amount_col].sum()
            print(f"   Monthly Loss Estimate: ${(total_fraud_amount/30)*30:,.2f}")
            print(f"   Potential Annual Impact: ${total_fraud_amount*12:,.2f}")
    elif amount_col:
        outlier_rate = len(df[df[amount_col] > df[amount_col].quantile(0.95)]) / len(df) * 100
        if outlier_rate > 10:
            impact_level = "🟡 HIGH"
        elif outlier_rate > 5:
            impact_level = "🟠 MEDIUM"
        else:
            impact_level = "🟢 LOW"
        print(f"   Risk Level: {impact_level} (based on {outlier_rate:.1f}% statistical outliers)")
        
        total_amount = df[amount_col].sum()
        outlier_amount = df[df[amount_col] > df[amount_col].quantile(0.95)][amount_col].sum()
        print(f"   Total Transaction Volume: ${total_amount:,.2f}")
        print(f"   High-Risk Transaction Volume: ${outlier_amount:,.2f}")
    else:
        print(f"   Risk Level: 🔵 UNKNOWN (insufficient data for risk assessment)")

    print(f"\n" + "="*70)
    print(f"✅ ADAPTIVE FRAUD ANALYSIS COMPLETE")
    print(f"   File analyzed: {file_path}")
    print(f"   Analysis date: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"   Analysis type: {'Direct fraud detection' if fraud_col else 'Statistical pattern analysis'}")
    print(f"   Columns used: {[col for col in [fraud_col, amount_col, customer_col, merchant_col, category_col] if col]}")
    print(f"   Recommendation: {'Implement enhanced monitoring immediately' if fraud_col else 'Consider adding fraud labels for deeper analysis'}")
    print("="*70)

def main():
    """Main function for final fraud report with manual input options"""
    
    print("📊 FINAL FRAUD DETECTION REPORT GENERATOR")
    print("=" * 50)
    
    # Get data file from user
    file_path = get_final_report_data_input()
    
    if file_path is None:
        print("❌ No data file provided. Exiting...")
        return
    
    # Analyze the fraud data
    analyze_fraud_data(file_path)
    
    print("\n💡 For additional analysis options:")
    print("   • python fraud_detection_analysis.py - Detailed ML analysis")
    print("   • python automated_fraud_detection_system.py - Full automation with email")
    print("   • python demo_fraud_detection.py - Demo mode")

if __name__ == "__main__":
    main()