"""
Python and Power BI Integration for Fraud Detection
===================================================
This script prepares fraud detection data for Power BI visualization
and creates Python scripts that can be used within Power BI
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json

class PowerBIFraudIntegration:
    def __init__(self):
        """Initialize the Power BI integration class"""
        self.df = None
        self.fraud_df = None
        self.summary_data = {}
        
    def load_and_prepare_data(self):
        """Load and prepare fraud data for Power BI"""
        print("📊 Loading fraud detection data for Power BI...")
        
        # Load the main dataset
        self.df = pd.read_csv('bs140513_032310.csv')
        
        # Clean the data by removing quotes
        for col in ['customer', 'age', 'gender', 'zipcodeOri', 'merchant', 'zipMerchant', 'category']:
            if col in self.df.columns:
                self.df[col] = self.df[col].str.strip("'")
        
        # Convert data types
        self.df['age'] = pd.to_numeric(self.df['age'], errors='coerce')
        self.df['step'] = pd.to_numeric(self.df['step'], errors='coerce')
        
        # Create additional columns for Power BI
        self.df['fraud_flag'] = self.df['fraud'].map({0: 'Legitimate', 1: 'Fraudulent'})
        self.df['amount_range'] = pd.cut(self.df['amount'], 
                                       bins=[0, 50, 100, 200, 500, float('inf')],
                                       labels=['$0-50', '$50-100', '$100-200', '$200-500', '$500+'])
        
        # Create date column (simulated based on step)
        base_date = datetime(2014, 5, 13)
        self.df['transaction_date'] = base_date + pd.to_timedelta(self.df['step'], unit='D')
        self.df['transaction_month'] = self.df['transaction_date'].dt.strftime('%Y-%m')
        self.df['transaction_day'] = self.df['transaction_date'].dt.day_name()
        
        # Customer risk scoring
        customer_stats = self.df.groupby('customer').agg({
            'fraud': ['count', 'sum', 'mean'],
            'amount': ['sum', 'mean', 'count']
        }).round(4)
        
        customer_stats.columns = ['total_transactions', 'fraud_count', 'fraud_rate', 
                                'total_amount', 'avg_amount', 'transaction_count']
        customer_stats['risk_level'] = pd.cut(customer_stats['fraud_rate'],
                                            bins=[0, 0.1, 0.3, 0.7, 1.0],
                                            labels=['Low', 'Medium', 'High', 'Critical'])
        
        # Merge risk levels back to main dataset
        self.df = self.df.merge(customer_stats[['risk_level', 'fraud_rate']], 
                               left_on='customer', right_index=True, how='left')
        
        # Merchant analysis
        merchant_stats = self.df.groupby('merchant').agg({
            'fraud': ['count', 'sum', 'mean'],
            'amount': ['sum', 'mean']
        }).round(4)
        
        merchant_stats.columns = ['merchant_total_txns', 'merchant_fraud_count', 
                                'merchant_fraud_rate', 'merchant_total_amount', 'merchant_avg_amount']
        
        self.df = self.df.merge(merchant_stats, left_on='merchant', right_index=True, how='left')
        
        # Fraud subset
        self.fraud_df = self.df[self.df['fraud'] == 1].copy()
        
        print(f"✅ Data prepared: {len(self.df):,} transactions, {len(self.fraud_df):,} fraud cases")
        return self.df
    
    def create_powerbi_summary_table(self):
        """Create summary table for Power BI dashboard"""
        print("📈 Creating Power BI summary metrics...")
        
        summary_metrics = {
            'Metric': [
                'Total Transactions',
                'Fraudulent Transactions',
                'Fraud Rate (%)',
                'Total Fraud Amount ($)',
                'Average Fraud Amount ($)',
                'Legitimate Transaction Average ($)',
                'High-Risk Customers',
                'Critical Risk Merchants',
                'Most Risky Category',
                'Report Date'
            ],
            'Value': [
                f"{len(self.df):,}",
                f"{len(self.fraud_df):,}",
                f"{(len(self.fraud_df) / len(self.df) * 100):.2f}",
                f"{self.fraud_df['amount'].sum():,.2f}",
                f"{self.fraud_df['amount'].mean():.2f}",
                f"{self.df[self.df['fraud'] == 0]['amount'].mean():.2f}",
                f"{len(self.df[self.df['risk_level'] == 'Critical']['customer'].unique()):,}",
                f"{len(self.df[self.df['merchant_fraud_rate'] > 0.5]['merchant'].unique()):,}",
                f"{self.fraud_df['category'].value_counts().index[0]}",
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ]
        }
        
        summary_df = pd.DataFrame(summary_metrics)
        summary_df.to_csv('powerbi_summary_metrics.csv', index=False)
        print("✅ Summary metrics saved to: powerbi_summary_metrics.csv")
        return summary_df
    
    def create_powerbi_datasets(self):
        """Create multiple datasets for Power BI"""
        print("📊 Creating Power BI datasets...")
        
        # 1. Main transaction dataset
        powerbi_main = self.df[[
            'step', 'customer', 'age', 'gender', 'merchant', 'category',
            'amount', 'fraud', 'fraud_flag', 'amount_range', 'transaction_date',
            'transaction_month', 'transaction_day', 'risk_level', 'fraud_rate',
            'merchant_fraud_rate'
        ]].copy()
        
        powerbi_main.to_csv('powerbi_transactions.csv', index=False)
        print("✅ Main dataset saved to: powerbi_transactions.csv")
        
        # 2. Customer risk analysis
        customer_risk = self.df.groupby(['customer', 'risk_level']).agg({
            'fraud': ['count', 'sum'],
            'amount': ['sum', 'mean'],
            'transaction_date': ['min', 'max']
        }).round(2)
        
        customer_risk.columns = ['total_transactions', 'fraud_count', 'total_amount', 
                               'avg_amount', 'first_transaction', 'last_transaction']
        customer_risk = customer_risk.reset_index()
        customer_risk['fraud_rate'] = (customer_risk['fraud_count'] / customer_risk['total_transactions'] * 100).round(2)
        
        customer_risk.to_csv('powerbi_customer_risk.csv', index=False)
        print("✅ Customer risk dataset saved to: powerbi_customer_risk.csv")
        
        # 3. Category analysis
        category_analysis = self.df.groupby('category').agg({
            'fraud': ['count', 'sum'],
            'amount': ['sum', 'mean'],
            'customer': 'nunique'
        }).round(2)
        
        category_analysis.columns = ['total_transactions', 'fraud_count', 'total_amount', 
                                   'avg_amount', 'unique_customers']
        category_analysis = category_analysis.reset_index()
        category_analysis['fraud_rate'] = (category_analysis['fraud_count'] / 
                                         category_analysis['total_transactions'] * 100).round(2)
        
        category_analysis.to_csv('powerbi_category_analysis.csv', index=False)
        print("✅ Category analysis saved to: powerbi_category_analysis.csv")
        
        # 4. Time series data
        time_series = self.df.groupby(['transaction_date', 'fraud_flag']).agg({
            'amount': ['count', 'sum', 'mean']
        }).round(2)
        
        time_series.columns = ['transaction_count', 'total_amount', 'avg_amount']
        time_series = time_series.reset_index()
        
        time_series.to_csv('powerbi_time_series.csv', index=False)
        print("✅ Time series data saved to: powerbi_time_series.csv")
        
        # 5. Geographic analysis (if needed)
        geo_analysis = self.df.groupby(['zipcodeOri', 'zipMerchant']).agg({
            'fraud': ['count', 'sum'],
            'amount': ['sum', 'mean']
        }).round(2)
        
        geo_analysis.columns = ['total_transactions', 'fraud_count', 'total_amount', 'avg_amount']
        geo_analysis = geo_analysis.reset_index()
        geo_analysis['fraud_rate'] = (geo_analysis['fraud_count'] / 
                                    geo_analysis['total_transactions'] * 100).round(2)
        
        geo_analysis.to_csv('powerbi_geographic_analysis.csv', index=False)
        print("✅ Geographic analysis saved to: powerbi_geographic_analysis.csv")
        
        return {
            'main': powerbi_main,
            'customer_risk': customer_risk,
            'category_analysis': category_analysis,
            'time_series': time_series,
            'geographic': geo_analysis
        }
    
    def create_powerbi_python_scripts(self):
        """Create Python scripts that can be used inside Power BI"""
        print("🐍 Creating Power BI Python scripts...")
        
        # Script 1: Fraud Risk Scoring
        fraud_scoring_script = '''
# Power BI Python Script: Fraud Risk Scoring
# This script calculates dynamic fraud risk scores
import pandas as pd
import numpy as np

# Assume 'dataset' is the Power BI table
df = dataset.copy()

# Calculate customer risk score
customer_stats = df.groupby('customer').agg({
    'fraud': ['count', 'sum', 'mean'],
    'amount': ['sum', 'mean', 'std']
}).round(4)

customer_stats.columns = ['total_txns', 'fraud_count', 'fraud_rate', 
                         'total_amount', 'avg_amount', 'amount_std']

# Risk scoring algorithm
def calculate_risk_score(row):
    fraud_rate_score = min(row['fraud_rate'] * 100, 100)  # 0-100
    amount_score = min(row['avg_amount'] / 1000 * 50, 50)  # 0-50
    volume_score = min(row['total_txns'] / 100 * 30, 30)   # 0-30
    return fraud_rate_score + amount_score + volume_score

customer_stats['risk_score'] = customer_stats.apply(calculate_risk_score, axis=1)
customer_stats['risk_category'] = pd.cut(customer_stats['risk_score'],
                                        bins=[0, 25, 50, 75, 100, float('inf')],
                                        labels=['Very Low', 'Low', 'Medium', 'High', 'Critical'])

# Return the result for Power BI
result = customer_stats.reset_index()
'''
        
        # Script 2: Anomaly Detection
        anomaly_detection_script = '''
# Power BI Python Script: Anomaly Detection
# This script identifies anomalous transactions
import pandas as pd
import numpy as np
from scipy import stats

# Assume 'dataset' is the Power BI table
df = dataset.copy()

# Calculate z-scores for amount anomalies
df['amount_zscore'] = np.abs(stats.zscore(df['amount']))
df['is_amount_anomaly'] = df['amount_zscore'] > 3

# Time-based anomalies (if transaction_date exists)
if 'transaction_date' in df.columns:
    df['transaction_date'] = pd.to_datetime(df['transaction_date'])
    df['hour'] = df['transaction_date'].dt.hour
    df['is_unusual_time'] = (df['hour'] < 6) | (df['hour'] > 22)

# Velocity anomalies per customer
customer_velocity = df.groupby('customer').size()
velocity_threshold = customer_velocity.quantile(0.95)
high_velocity_customers = customer_velocity[customer_velocity > velocity_threshold].index

df['is_high_velocity'] = df['customer'].isin(high_velocity_customers)

# Combined anomaly score
df['anomaly_score'] = (
    df['is_amount_anomaly'].astype(int) * 40 +
    df.get('is_unusual_time', 0).astype(int) * 30 +
    df['is_high_velocity'].astype(int) * 30
)

df['anomaly_level'] = pd.cut(df['anomaly_score'],
                           bins=[0, 20, 40, 60, 100],
                           labels=['Normal', 'Low', 'Medium', 'High'])

# Return the result for Power BI
result = df[['customer', 'amount', 'anomaly_score', 'anomaly_level', 
            'is_amount_anomaly', 'is_high_velocity']]
'''
        
        # Script 3: Trend Analysis
        trend_analysis_script = '''
# Power BI Python Script: Fraud Trend Analysis
# This script analyzes fraud trends over time
import pandas as pd
import numpy as np

# Assume 'dataset' is the Power BI table
df = dataset.copy()

# Ensure transaction_date is datetime
df['transaction_date'] = pd.to_datetime(df['transaction_date'])

# Daily fraud trends
daily_trends = df.groupby([df['transaction_date'].dt.date, 'fraud_flag']).agg({
    'amount': ['count', 'sum', 'mean']
}).round(2)

daily_trends.columns = ['transaction_count', 'total_amount', 'avg_amount']
daily_trends = daily_trends.reset_index()

# Calculate moving averages
fraud_daily = daily_trends[daily_trends['fraud_flag'] == 'Fraudulent'].copy()
fraud_daily['fraud_count_ma7'] = fraud_daily['transaction_count'].rolling(window=7).mean()
fraud_daily['fraud_amount_ma7'] = fraud_daily['total_amount'].rolling(window=7).mean()

# Trend indicators
fraud_daily['trend_direction'] = np.where(
    fraud_daily['fraud_count_ma7'] > fraud_daily['fraud_count_ma7'].shift(1),
    'Increasing', 'Decreasing'
)

# Return the result for Power BI
result = fraud_daily
'''
        
        # Save scripts to files
        scripts = {
            'fraud_scoring.py': fraud_scoring_script,
            'anomaly_detection.py': anomaly_detection_script,
            'trend_analysis.py': trend_analysis_script
        }
        
        for filename, script in scripts.items():
            with open(f'powerbi_{filename}', 'w') as f:
                f.write(script)
            print(f"✅ Power BI script saved: powerbi_{filename}")
        
        return scripts
    
    def create_powerbi_measures_dax(self):
        """Create DAX measures for Power BI"""
        print("📊 Creating DAX measures for Power BI...")
        
        dax_measures = {
            'Total Transactions': 'COUNTROWS(Transactions)',
            
            'Fraud Count': 'CALCULATE(COUNTROWS(Transactions), Transactions[fraud] = 1)',
            
            'Fraud Rate %': '''
DIVIDE(
    CALCULATE(COUNTROWS(Transactions), Transactions[fraud] = 1),
    COUNTROWS(Transactions),
    0
) * 100
''',
            
            'Total Fraud Amount': 'CALCULATE(SUM(Transactions[amount]), Transactions[fraud] = 1)',
            
            'Average Fraud Amount': 'CALCULATE(AVERAGE(Transactions[amount]), Transactions[fraud] = 1)',
            
            'High Risk Customers': '''
CALCULATE(
    DISTINCTCOUNT(Transactions[customer]),
    Transactions[risk_level] = "Critical"
)
''',
            
            'Fraud Rate vs Previous Period': '''
VAR CurrentPeriodFraudRate = [Fraud Rate %]
VAR PreviousPeriodFraudRate = 
    CALCULATE(
        [Fraud Rate %],
        DATEADD(Transactions[transaction_date], -1, MONTH)
    )
RETURN
    CurrentPeriodFraudRate - PreviousPeriodFraudRate
''',
            
            'Risk Score': '''
VAR FraudRate = DIVIDE(
    CALCULATE(COUNTROWS(Transactions), Transactions[fraud] = 1),
    COUNTROWS(Transactions), 0
)
VAR AvgAmount = AVERAGE(Transactions[amount])
VAR TransactionVolume = COUNTROWS(Transactions)
RETURN
    (FraudRate * 100) + 
    (AvgAmount / 1000 * 50) + 
    (TransactionVolume / 100 * 30)
''',
            
            'Category Risk Level': '''
SWITCH(
    TRUE(),
    [Fraud Rate %] >= 70, "Critical",
    [Fraud Rate %] >= 50, "High", 
    [Fraud Rate %] >= 30, "Medium",
    [Fraud Rate %] >= 10, "Low",
    "Very Low"
)
'''
        }
        
        # Save DAX measures to file
        with open('powerbi_dax_measures.txt', 'w') as f:
            f.write("Power BI DAX Measures for Fraud Detection\\n")
            f.write("="*50 + "\\n\\n")
            
            for measure_name, dax_formula in dax_measures.items():
                f.write(f"Measure: {measure_name}\\n")
                f.write("-" * len(f"Measure: {measure_name}") + "\\n")
                f.write(dax_formula + "\\n\\n")
        
        print("✅ DAX measures saved to: powerbi_dax_measures.txt")
        return dax_measures
    
    def create_powerbi_integration_guide(self):
        """Create integration guide for Power BI"""
        print("📖 Creating Power BI integration guide...")
        
        guide = '''
Power BI Integration Guide for Fraud Detection
==============================================

STEP 1: IMPORT DATA INTO POWER BI
---------------------------------
1. Open Power BI Desktop
2. Get Data → Text/CSV
3. Import these CSV files:
   • powerbi_transactions.csv (Main dataset)
   • powerbi_summary_metrics.csv (KPI metrics)
   • powerbi_customer_risk.csv (Customer analysis)
   • powerbi_category_analysis.csv (Category breakdown)
   • powerbi_time_series.csv (Trend analysis)

STEP 2: CREATE RELATIONSHIPS
----------------------------
1. Go to Model view
2. Create relationships between tables:
   • Transactions[customer] → CustomerRisk[customer]
   • Transactions[category] → CategoryAnalysis[category]
   • Transactions[transaction_date] → TimeSeries[transaction_date]

STEP 3: ADD DAX MEASURES
------------------------
1. In Report view, click "New measure"
2. Copy and paste DAX formulas from powerbi_dax_measures.txt
3. Key measures to add:
   • Fraud Rate %
   • Total Fraud Amount
   • Risk Score
   • High Risk Customers

STEP 4: CREATE VISUALIZATIONS
-----------------------------
1. Executive Dashboard:
   • Card visuals for KPIs (Fraud Rate, Total Loss, etc.)
   • Donut chart for Fraud vs Legitimate transactions
   • Bar chart for Top Risk Categories
   • Line chart for Fraud Trends over Time

2. Customer Analysis Page:
   • Table with Customer Risk Levels
   • Scatter plot: Transaction Count vs Fraud Rate
   • Heatmap of Customer Risk by Category

3. Geographic Analysis:
   • Map visual showing Fraud by Zip Code
   • Bar chart of Fraud Rate by Region

4. Trend Analysis:
   • Line charts showing fraud trends
   • Moving averages and trend indicators

STEP 5: PYTHON INTEGRATION (Optional)
------------------------------------
1. Enable Python scripting in Power BI:
   File → Options → Python scripting
2. Use Python visuals for advanced analytics:
   • Insert → Python visual
   • Copy code from powerbi_fraud_scoring.py
   • Run anomaly detection scripts

STEP 6: FILTERS AND SLICERS
---------------------------
Add slicers for:
• Date Range
• Risk Level
• Category
• Customer Segment
• Amount Range

STEP 7: AUTOMATED REFRESH
------------------------
1. Set up data source credentials
2. Configure refresh schedule in Power BI Service
3. Set up email alerts for high fraud rates

SAMPLE DASHBOARD LAYOUT
======================
Row 1: KPI Cards
[Total Transactions] [Fraud Count] [Fraud Rate %] [Total Losses]

Row 2: Main Charts  
[Fraud Trend Line Chart] [Category Risk Bar Chart]

Row 3: Detailed Analysis
[Customer Risk Table] [Geographic Heatmap]

Row 4: Filters
[Date Slicer] [Category Filter] [Risk Level Filter]

ADVANCED FEATURES
================
• Real-time streaming for live fraud detection
• Custom Python visuals for ML predictions
• Automated email alerts when fraud exceeds thresholds
• Integration with Azure ML for advanced analytics

TROUBLESHOOTING
==============
• Ensure all CSV files are in UTF-8 encoding
• Check date formats are consistent
• Verify numeric fields don't contain text
• Use "Detect Data Type" feature for automatic formatting

For more help: https://docs.microsoft.com/en-us/power-bi/
        '''
        
        with open('powerbi_integration_guide.txt', 'w', encoding='utf-8') as f:
            f.write(guide)
        
        print("✅ Integration guide saved to: powerbi_integration_guide.txt")
        return guide
    
    def generate_all_powerbi_assets(self):
        """Generate all Power BI integration assets"""
        print("\\n" + "="*60)
        print("POWER BI FRAUD DETECTION INTEGRATION")
        print("="*60)
        
        # Load and prepare data
        self.load_and_prepare_data()
        
        # Create all assets
        self.create_powerbi_summary_table()
        datasets = self.create_powerbi_datasets()
        scripts = self.create_powerbi_python_scripts()
        dax_measures = self.create_powerbi_measures_dax()
        guide = self.create_powerbi_integration_guide()
        
        print("\\n" + "="*60)
        print("✅ POWER BI INTEGRATION COMPLETE!")
        print("="*60)
        print("\\nFiles created:")
        print("📊 Data Files:")
        print("   • powerbi_transactions.csv")
        print("   • powerbi_summary_metrics.csv") 
        print("   • powerbi_customer_risk.csv")
        print("   • powerbi_category_analysis.csv")
        print("   • powerbi_time_series.csv")
        print("   • powerbi_geographic_analysis.csv")
        print("\\n🐍 Python Scripts:")
        print("   • powerbi_fraud_scoring.py")
        print("   • powerbi_anomaly_detection.py")
        print("   • powerbi_trend_analysis.py")
        print("\\n📐 DAX Measures:")
        print("   • powerbi_dax_measures.txt")
        print("\\n📖 Documentation:")
        print("   • powerbi_integration_guide.txt")
        print("\\n🚀 Next Steps:")
        print("   1. Open Power BI Desktop")
        print("   2. Import the CSV files")
        print("   3. Follow the integration guide")
        print("   4. Create your fraud detection dashboard!")
        
        return {
            'datasets': datasets,
            'scripts': scripts,
            'dax_measures': dax_measures,
            'guide': guide
        }

def main():
    """Main function to run Power BI integration"""
    integrator = PowerBIFraudIntegration()
    assets = integrator.generate_all_powerbi_assets()
    
    print("\\n🎯 Power BI integration assets ready!")
    print("Import the CSV files into Power BI to create your fraud detection dashboard.")

if __name__ == "__main__":
    main()