"""
Automated Power BI Dataset Generator
===================================
Creates Power BI ready datasets from any CSV structure
Works with the adaptive fraud detection system
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
import json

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
    
    return None

def detect_date_column(df):
    """Auto-detect date column"""
    date_patterns = ['date', 'time', 'timestamp', 'created', 'transaction_date']
    
    for col in df.columns:
        col_lower = col.lower().strip()
        for pattern in date_patterns:
            if pattern in col_lower:
                print(f"   ✅ Date column detected: '{col}'")
                return col
    
    # Look for datetime columns
    for col in df.columns:
        if 'datetime' in str(df[col].dtype):
            print(f"   ✅ DateTime column detected: '{col}' (assumed)")
            return col
    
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

def create_synthetic_dates(df, start_date='2024-01-01'):
    """Create synthetic dates for datasets without date columns"""
    print("   📅 Creating synthetic date column...")
    
    start = pd.to_datetime(start_date)
    date_range = pd.date_range(start=start, periods=len(df), freq='H')
    
    # Add some randomness to make it more realistic
    random_hours = np.random.randint(-12, 13, size=len(df))
    synthetic_dates = date_range + pd.to_timedelta(random_hours, unit='h')
    
    return synthetic_dates

class PowerBIDatasetGenerator:
    def __init__(self, csv_file):
        self.csv_file = csv_file
        self.df = None
        self.fraud_col = None
        self.amount_col = None
        self.customer_col = None
        self.merchant_col = None
        self.category_col = None
        self.date_col = None
        self.output_prefix = f"powerbi_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
    def load_and_analyze(self):
        """Load CSV and detect column structure"""
        print(f"📁 Loading: {self.csv_file}")
        self.df = pd.read_csv(self.csv_file)
        
        print(f"🔍 Auto-detecting column structure...")
        
        # Detect all columns
        self.fraud_col = detect_fraud_column(self.df)
        self.amount_col = detect_amount_column(self.df)
        self.customer_col = detect_customer_column(self.df)
        self.merchant_col = detect_merchant_column(self.df)
        self.category_col = detect_category_column(self.df)
        self.date_col = detect_date_column(self.df)
        
        print(f"\n📊 Column Mapping Results:")
        print(f"   • Fraud indicator: {self.fraud_col or 'Statistical detection'}")
        print(f"   • Amount field: {self.amount_col or 'None found'}")
        print(f"   • Customer field: {self.customer_col or 'None found'}")
        print(f"   • Merchant field: {self.merchant_col or 'None found'}")
        print(f"   • Category field: {self.category_col or 'None found'}")
        print(f"   • Date field: {self.date_col or 'Will create synthetic'}")
        
        # Create missing columns
        if self.fraud_col is None:
            self.df['fraud'] = create_statistical_fraud_indicators(self.df, self.amount_col)
            self.fraud_col = 'fraud'
        
        if self.date_col is None:
            self.df['transaction_date'] = create_synthetic_dates(self.df)
            self.date_col = 'transaction_date'
        
        # Ensure date column is datetime
        if self.date_col:
            self.df[self.date_col] = pd.to_datetime(self.df[self.date_col], errors='coerce')
        
        return True
    
    def generate_main_transactions(self):
        """Generate main transactions dataset for Power BI"""
        print("📊 Creating main transactions dataset...")
        
        # Select relevant columns
        main_cols = [col for col in [
            self.fraud_col, self.amount_col, self.customer_col, 
            self.merchant_col, self.category_col, self.date_col
        ] if col is not None]
        
        # Add any additional useful columns
        for col in self.df.columns:
            if col not in main_cols and len(main_cols) < 15:  # Limit columns
                main_cols.append(col)
        
        main_df = self.df[main_cols].copy()
        
        # Standardize column names for Power BI
        if self.fraud_col:
            main_df.rename(columns={self.fraud_col: 'fraud'}, inplace=True)
        if self.amount_col:
            main_df.rename(columns={self.amount_col: 'amount'}, inplace=True)
        if self.customer_col:
            main_df.rename(columns={self.customer_col: 'customer'}, inplace=True)
        if self.merchant_col:
            main_df.rename(columns={self.merchant_col: 'merchant'}, inplace=True)
        if self.category_col:
            main_df.rename(columns={self.category_col: 'category'}, inplace=True)
        if self.date_col:
            main_df.rename(columns={self.date_col: 'transaction_date'}, inplace=True)
        
        output_file = f"{self.output_prefix}_main_transactions.csv"
        main_df.to_csv(output_file, index=False)
        print(f"   ✅ Saved: {output_file}")
        
        return output_file
    
    def generate_customer_risk_analysis(self):
        """Generate customer risk analysis dataset"""
        if not self.customer_col:
            print("   ⚠️  Skipping customer analysis - no customer column detected")
            return None
        
        print("👥 Creating customer risk analysis...")
        
        customer_stats = []
        for customer in self.df[self.customer_col].unique():
            customer_data = self.df[self.df[self.customer_col] == customer]
            
            fraud_count = customer_data[self.fraud_col].sum()
            total_transactions = len(customer_data)
            fraud_rate = fraud_count / total_transactions if total_transactions > 0 else 0
            
            customer_info = {
                'customer': customer,
                'total_transactions': total_transactions,
                'fraud_count': fraud_count,
                'fraud_rate': fraud_rate,
                'risk_level': 'HIGH' if fraud_rate > 0.3 else 'MEDIUM' if fraud_rate > 0.1 else 'LOW'
            }
            
            if self.amount_col:
                customer_fraud_data = customer_data[customer_data[self.fraud_col] == 1]
                customer_info['total_fraud_amount'] = customer_fraud_data[self.amount_col].sum()
                customer_info['avg_transaction_amount'] = customer_data[self.amount_col].mean()
            
            customer_stats.append(customer_info)
        
        customer_df = pd.DataFrame(customer_stats)
        output_file = f"{self.output_prefix}_customer_risk.csv"
        customer_df.to_csv(output_file, index=False)
        print(f"   ✅ Saved: {output_file}")
        
        return output_file
    
    def generate_merchant_analysis(self):
        """Generate merchant analysis dataset"""
        if not self.merchant_col:
            print("   ⚠️  Skipping merchant analysis - no merchant column detected")
            return None
        
        print("🏪 Creating merchant analysis...")
        
        merchant_stats = []
        for merchant in self.df[self.merchant_col].unique():
            merchant_data = self.df[self.df[self.merchant_col] == merchant]
            
            fraud_count = merchant_data[self.fraud_col].sum()
            total_transactions = len(merchant_data)
            fraud_rate = fraud_count / total_transactions if total_transactions > 0 else 0
            
            merchant_info = {
                'merchant': merchant,
                'total_transactions': total_transactions,
                'fraud_count': fraud_count,
                'fraud_rate': fraud_rate
            }
            
            if self.amount_col:
                merchant_fraud_data = merchant_data[merchant_data[self.fraud_col] == 1]
                merchant_info['total_fraud_amount'] = merchant_fraud_data[self.amount_col].sum()
                merchant_info['avg_fraud_amount'] = merchant_fraud_data[self.amount_col].mean() if len(merchant_fraud_data) > 0 else 0
            
            merchant_stats.append(merchant_info)
        
        merchant_df = pd.DataFrame(merchant_stats)
        output_file = f"{self.output_prefix}_merchant_analysis.csv"
        merchant_df.to_csv(output_file, index=False)
        print(f"   ✅ Saved: {output_file}")
        
        return output_file
    
    def generate_category_analysis(self):
        """Generate category analysis dataset"""
        if not self.category_col:
            print("   ⚠️  Skipping category analysis - no category column detected")
            return None
        
        print("📊 Creating category analysis...")
        
        category_stats = []
        for category in self.df[self.category_col].unique():
            category_data = self.df[self.df[self.category_col] == category]
            
            fraud_count = category_data[self.fraud_col].sum()
            total_transactions = len(category_data)
            fraud_rate = fraud_count / total_transactions if total_transactions > 0 else 0
            
            category_info = {
                'category': category,
                'total_transactions': total_transactions,
                'fraud_count': fraud_count,
                'fraud_rate': fraud_rate
            }
            
            if self.amount_col:
                category_fraud_data = category_data[category_data[self.fraud_col] == 1]
                category_info['total_fraud_amount'] = category_fraud_data[self.amount_col].sum()
            
            category_stats.append(category_info)
        
        category_df = pd.DataFrame(category_stats)
        output_file = f"{self.output_prefix}_category_analysis.csv"
        category_df.to_csv(output_file, index=False)
        print(f"   ✅ Saved: {output_file}")
        
        return output_file
    
    def generate_daily_summary(self):
        """Generate daily fraud summary for time series analysis"""
        print("📅 Creating daily fraud summary...")
        
        # Group by date
        if self.date_col:
            daily_data = self.df.copy()
            daily_data['date'] = daily_data[self.date_col].dt.date
        else:
            # Create synthetic daily data
            daily_data = self.df.copy()
            daily_data['date'] = pd.date_range(start='2024-01-01', periods=len(self.df), freq='H').date
        
        if self.amount_col:
            daily_summary = daily_data.groupby('date').agg({
                self.fraud_col: ['sum', 'count'],
                self.amount_col: ['sum', 'mean']
            }).reset_index()
            
            # Flatten column names
            daily_summary.columns = ['date', 'fraud_count', 'total_transactions', 'total_amount', 'avg_amount']
            
            # Calculate fraud amount
            fraud_daily_data = daily_data[daily_data[self.fraud_col] == 1]
            if len(fraud_daily_data) > 0:
                fraud_amounts = fraud_daily_data.groupby('date')[self.amount_col].sum()
                daily_summary['fraud_amount'] = daily_summary['date'].map(fraud_amounts).fillna(0)
            else:
                daily_summary['fraud_amount'] = 0
        else:
            daily_summary = daily_data.groupby('date').agg({
                self.fraud_col: ['sum', 'count']
            }).reset_index()
            
            # Flatten column names
            daily_summary.columns = ['date', 'fraud_count', 'total_transactions']
        
        daily_summary['fraud_rate'] = daily_summary['fraud_count'] / daily_summary['total_transactions']
        
        output_file = f"{self.output_prefix}_daily_fraud_summary.csv"
        daily_summary.to_csv(output_file, index=False)
        print(f"   ✅ Saved: {output_file}")
        
        return output_file
    
    def generate_executive_kpis(self):
        """Generate executive KPI summary"""
        print("📈 Creating executive KPIs...")
        
        total_transactions = len(self.df)
        fraud_transactions = self.df[self.fraud_col].sum()
        fraud_rate = (fraud_transactions / total_transactions) * 100
        
        kpis = {
            'metric': ['Total Transactions', 'Fraud Transactions', 'Fraud Rate %', 'Detection Method'],
            'value': [total_transactions, fraud_transactions, fraud_rate, 'Adaptive Detection'],
            'status': ['Normal', 'Monitor', 'Critical' if fraud_rate > 5 else 'Normal', 'Active']
        }
        
        if self.amount_col:
            total_amount = self.df[self.amount_col].sum()
            fraud_amount = self.df[self.df[self.fraud_col] == 1][self.amount_col].sum()
            
            kpis['metric'].extend(['Total Amount', 'Fraud Amount', 'Financial Impact %'])
            kpis['value'].extend([total_amount, fraud_amount, (fraud_amount/total_amount)*100 if total_amount > 0 else 0])
            kpis['status'].extend(['Normal', 'Monitor', 'Critical' if fraud_amount > total_amount * 0.05 else 'Normal'])
        
        kpi_df = pd.DataFrame(kpis)
        output_file = f"{self.output_prefix}_executive_kpis.csv"
        kpi_df.to_csv(output_file, index=False)
        print(f"   ✅ Saved: {output_file}")
        
        return output_file
    
    def generate_all_datasets(self):
        """Generate all Power BI datasets"""
        print("🚀 GENERATING POWER BI DATASETS")
        print("=" * 50)
        
        if not self.load_and_analyze():
            print("❌ Failed to load and analyze data")
            return []
        
        generated_files = []
        
        # Generate all datasets
        files = [
            self.generate_main_transactions(),
            self.generate_customer_risk_analysis(),
            self.generate_merchant_analysis(),
            self.generate_category_analysis(),
            self.generate_daily_summary(),
            self.generate_executive_kpis()
        ]
        
        generated_files = [f for f in files if f is not None]
        
        print(f"\n✅ GENERATION COMPLETE!")
        print(f"Generated {len(generated_files)} datasets:")
        for file in generated_files:
            print(f"   • {file}")
        
        # Create summary file
        summary = {
            'generation_time': datetime.now().isoformat(),
            'source_file': self.csv_file,
            'generated_files': generated_files,
            'column_mapping': {
                'fraud': self.fraud_col,
                'amount': self.amount_col,
                'customer': self.customer_col,
                'merchant': self.merchant_col,
                'category': self.category_col,
                'date': self.date_col
            },
            'total_transactions': len(self.df),
            'fraud_rate': (self.df[self.fraud_col].sum() / len(self.df)) * 100
        }
        
        summary_file = f"{self.output_prefix}_generation_summary.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"\n📋 Summary saved: {summary_file}")
        
        return generated_files

def main():
    """Main function to generate Power BI datasets"""
    print("🎯 ADAPTIVE POWER BI DATASET GENERATOR")
    print("=" * 50)
    print("✨ Works with ANY CSV structure - automatically detects columns!")
    
    # Ask for CSV file
    csv_file = input("\n📁 Enter CSV file path (or press Enter for default): ").strip()
    if not csv_file:
        csv_file = 'bs140513_032310.csv'
    
    if not os.path.exists(csv_file):
        print(f"❌ File not found: {csv_file}")
        return
    
    print(f"\n🚀 Processing: {csv_file}")
    
    # Generate datasets
    generator = PowerBIDatasetGenerator(csv_file)
    generated_files = generator.generate_all_datasets()
    
    if generated_files:
        print(f"\n🎉 SUCCESS! Generated {len(generated_files)} Power BI datasets")
        print(f"\n📋 Next Steps:")
        print(f"   1. Open Power BI Desktop")
        print(f"   2. Import the generated CSV files")
        print(f"   3. Follow the Power BI setup guide: POWER_BI_COMPLETE_SETUP_GUIDE.md")
        print(f"   4. Use DAX measures from: powerbi_dax_measures.txt")
    else:
        print(f"\n❌ No datasets generated. Check the error messages above.")

if __name__ == "__main__":
    main()