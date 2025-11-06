"""
Demo Version - Automated Fraud Detection System
===============================================
This version runs the complete fraud analysis WITHOUT sending emails
Perfect for testing and demonstration purposes
"""

from automated_fraud_detection_system import AutomatedFraudDetectionSystem
import os
import pandas as pd
import numpy as np

def get_demo_data_input():
    """Interactive function to get data input options for demo"""
    print("\n" + "="*60)
    print("🔧 DEMO DATA INPUT OPTIONS")
    print("="*60)
    print("Please select how you want to provide transaction data:")
    print("1. Use default files (bs140513_032310.csv, bsNET140513_032310.csv)")
    print("2. Specify custom file paths")
    print("3. Generate sample transaction data")
    print("4. Create manual transaction entries")
    print("5. Exit")
    
    while True:
        try:
            choice = input("\nEnter your choice (1-5): ").strip()
            
            if choice == '1':
                # Use default files
                file1_path = 'bs140513_032310.csv'
                file2_path = 'bsNET140513_032310.csv'
                
                # Check if files exist
                if os.path.exists(file1_path) and os.path.exists(file2_path):
                    print(f"✅ Using default files:")
                    print(f"   • {file1_path}")
                    print(f"   • {file2_path}")
                    return file1_path, file2_path
                else:
                    print("❌ Default files not found in current directory")
                    print("💡 Please select option 2, 3, or 4")
                    continue
                    
            elif choice == '2':
                # Custom file paths
                print("\n📁 Enter custom file paths:")
                file1_path = input("Enter path for first CSV file: ").strip()
                file2_path = input("Enter path for second CSV file: ").strip()
                
                # Validate files exist
                if os.path.exists(file1_path) and os.path.exists(file2_path):
                    print(f"✅ Files validated:")
                    print(f"   • {file1_path}")
                    print(f"   • {file2_path}")
                    return file1_path, file2_path
                else:
                    print("❌ One or both files not found. Please check the paths.")
                    continue
                    
            elif choice == '3':
                # Generate sample data
                return create_demo_sample_data()
                
            elif choice == '4':
                # Manual transaction entries
                return create_demo_manual_transactions()
                
            elif choice == '5':
                print("👋 Exiting...")
                return None, None
                
            else:
                print("❌ Invalid choice. Please enter 1, 2, 3, 4, or 5.")
                
        except KeyboardInterrupt:
            print("\n\n👋 Process interrupted by user. Exiting...")
            return None, None
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            continue

def create_demo_sample_data():
    """Create sample transaction data for demo purposes"""
    print("\n📊 DEMO SAMPLE DATA GENERATOR")
    print("-" * 40)
    
    try:
        # Get sample size from user
        while True:
            try:
                size = input("Enter number of sample transactions (default: 5000): ").strip()
                if not size:
                    size = 5000
                else:
                    size = int(size)
                
                if size <= 0:
                    print("❌ Please enter a positive number")
                    continue
                break
            except ValueError:
                print("❌ Please enter a valid number")
                continue
        
        print(f"🔄 Generating {size:,} sample transactions for demo...")
        
        # Generate synthetic transaction data
        np.random.seed(42)
        
        # Create diverse transaction categories
        categories = ['grocery', 'gas_transport', 'shopping_net', 'shopping_pos', 'entertainment', 
                     'food_dining', 'personal_care', 'health_fitness', 'travel', 'misc_net']
        
        # Generate customer IDs
        num_customers = min(size // 10, 1000)
        customers = [f"C{str(i).zfill(8)}" for i in range(1, num_customers + 1)]
        
        # Generate merchant IDs
        num_merchants = min(size // 20, 500)
        merchants = [f"M{str(i).zfill(6)}" for i in range(1, num_merchants + 1)]
        
        # Generate data
        data = {
            'step': np.random.randint(1, 744, size),
            'customer': np.random.choice(customers, size),
            'age': np.random.choice(['0', '1', '2', '3', '4', '5', '6'], size),
            'gender': np.random.choice(['M', 'F'], size),
            'merchant': np.random.choice(merchants, size),
            'category': np.random.choice(categories, size),
            'amount': np.random.lognormal(3, 1.5, size).round(2),
            'fraud': np.random.choice([0, 1], size, p=[0.98, 0.02]),
            'zipcodeOri': np.random.randint(10000, 99999, size),
            'zipMerchant': np.random.randint(10000, 99999, size)
        }
        
        # Adjust amounts for fraud cases
        fraud_mask = data['fraud'] == 1
        data['amount'][fraud_mask] *= np.random.uniform(1.5, 5.0, fraud_mask.sum())
        
        # Create DataFrames
        half_size = size // 2
        df1 = pd.DataFrame({key: val[:half_size] for key, val in data.items()})
        df2 = pd.DataFrame({key: val[half_size:] for key, val in data.items()})
        
        # Save to CSV files
        file1_path = f'demo_sample_1_{size//2}.csv'
        file2_path = f'demo_sample_2_{size//2}.csv'
        
        df1.to_csv(file1_path, index=False)
        df2.to_csv(file2_path, index=False)
        
        print(f"✅ Demo sample data generated!")
        print(f"   • File 1: {file1_path} ({len(df1):,} transactions)")
        print(f"   • File 2: {file2_path} ({len(df2):,} transactions)")
        print(f"   • Total fraud cases: {data['fraud'].sum():,}")
        
        return file1_path, file2_path
        
    except Exception as e:
        print(f"❌ Error generating demo data: {str(e)}")
        return None, None

def create_demo_manual_transactions():
    """Create transaction data through manual entry for demo"""
    print("\n✏️  DEMO MANUAL TRANSACTION ENTRY")
    print("-" * 40)
    print("Enter a few transactions for demo purposes")
    
    transactions = []
    
    try:
        while True:
            print(f"\n--- Demo Transaction #{len(transactions) + 1} ---")
            
            # Get basic transaction details
            customer = input("Customer ID (default: DEMO001): ").strip() or "DEMO001"
            merchant = input("Merchant ID (default: STORE001): ").strip() or "STORE001"
            category = input("Category (default: grocery): ").strip() or "grocery"
            
            while True:
                try:
                    amount_str = input("Amount (default: 50.00): ").strip()
                    amount = float(amount_str) if amount_str else 50.00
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
            
            # Create transaction record
            transaction = {
                'step': len(transactions) + 1,
                'customer': customer,
                'age': '2',
                'gender': 'M',
                'merchant': merchant,
                'category': category,
                'amount': amount,
                'fraud': fraud,
                'zipcodeOri': '12345',
                'zipMerchant': '54321'
            }
            
            transactions.append(transaction)
            print(f"✅ Demo transaction {len(transactions)} added!")
            
            # Ask for more transactions
            if len(transactions) >= 10:
                print("💡 Recommendation: 10+ transactions is good for demo")
            
            more = input("\nAdd another transaction? (y/n): ").strip().lower()
            if more not in ['y', 'yes']:
                break
        
        if len(transactions) == 0:
            print("❌ No transactions entered")
            return None, None
        
        # Create DataFrames
        df = pd.DataFrame(transactions)
        
        # Split into two files
        half = len(df) // 2 if len(df) > 1 else 1
        df1 = df.iloc[:half]
        df2 = df.iloc[half:]
        
        # Ensure both DataFrames have at least one row
        if len(df2) == 0:
            df2 = df1.copy()
            df2['step'] = df2['step'] + 1
        
        # Save to CSV files
        file1_path = f'demo_manual_1_{len(df1)}.csv'
        file2_path = f'demo_manual_2_{len(df2)}.csv'
        
        df1.to_csv(file1_path, index=False)
        df2.to_csv(file2_path, index=False)
        
        print(f"\n✅ Demo manual transactions saved!")
        print(f"   • File 1: {file1_path} ({len(df1)} transactions)")
        print(f"   • File 2: {file2_path} ({len(df2)} transactions)")
        print(f"   • Total fraud cases: {df['fraud'].sum()}")
        
        return file1_path, file2_path
                    
    except KeyboardInterrupt:
        print("\n\n👋 Demo manual entry interrupted")
        return None, None
    except Exception as e:
        print(f"❌ Error in demo manual entry: {str(e)}")
        return None, None

def main():
    """Demo version that skips email sending"""
    
    print("🎬 DEMO: Automated Fraud Detection System")
    print("=" * 60)
    print("📋 This demo will:")
    print("   • Analyze fraud patterns in transaction data")
    print("   • Generate Power BI-ready CSV datasets")
    print("   • Create fraud visualization charts")
    print("   • Skip email sending (demo mode)")
    print()
    
    # Get data input from user
    file1_path, file2_path = get_demo_data_input()
    
    if file1_path is None or file2_path is None:
        print("❌ No data files provided. Exiting demo...")
        return
    
    # Initialize with dummy email config (won't be used)
    email_config = {
        'smtp_server': 'smtp.gmail.com',
        'smtp_port': 587,
        'email': 'demo@example.com',
        'password': 'demo_password',
        'recipient': 'sah706178@gmail.com'
    }
    
    # Initialize the fraud detection system
    fraud_system = AutomatedFraudDetectionSystem(email_config)
    
    print(f"📁 Demo analyzing files:")
    print(f"   • {file1_path}")
    print(f"   • {file2_path}")
    print()
    
    # Run analysis WITHOUT email sending
    success = fraud_system.run_complete_analysis(
        file1_path, 
        file2_path, 
        send_email=False  # Demo mode - no email
    )
    
    if success:
        print("\\n" + "=" * 60)
        print("🎉 DEMO COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print("✅ What was generated:")
        print("   • Fraud detection analysis completed")
        print("   • 7 Power BI CSV datasets created")
        print("   • Fraud visualization charts generated")
        print("   • HTML report generated (but not emailed)")
        print()
        print("📊 Generated Power BI Files:")
        for file in fraud_system.powerbi_files:
            if os.path.exists(file):
                print(f"   ✅ {file}")
        print()
        print("📈 Key Findings:")
        results = fraud_system.fraud_results
        print(f"   • Total Transactions: {results['total_transactions']:,}")
        print(f"   • Fraud Cases: {results['fraud_transactions']:,}")
        print(f"   • Fraud Rate: {results['fraud_rate']:.2f}%")
        print(f"   • Fraud Losses: ${results['fraud_amount']:,.2f}")
        print()
        print("🚀 Next Steps:")
        print("   1. Import CSV files into Power BI Desktop")
        print("   2. Create fraud monitoring dashboards")
        print("   3. Set up email configuration for live alerts")
        print("   4. Run 'python run_fraud_detection.py' for full automation")
        print("=" * 60)
        
        # Display the file list for easy copying
        print("\\n📋 POWER BI IMPORT CHECKLIST:")
        print("-" * 40)
        for i, file in enumerate(fraud_system.powerbi_files, 1):
            print(f"{i}. {file}")
        print("-" * 40)
        print("💡 Import these files into Power BI using Get Data -> Text/CSV")
        
    else:
        print("\\n❌ Demo encountered errors")
        print("💡 Please check the error messages above")

if __name__ == "__main__":
    main()