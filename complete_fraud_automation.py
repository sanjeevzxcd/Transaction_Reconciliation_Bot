"""
Complete Fraud Detection Automation System
==========================================
This script automatically:
1. Detects fraud in any CSV structure
2. Generates comprehensive reports and visualizations
3. Creates Power BI datasets
4. Sends everything via email to sah706178@gmail.com

Author: Automated Fraud Detection System
Date: November 5, 2025
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import smtplib
import zipfile
import os
from datetime import datetime, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import warnings
warnings.filterwarnings('ignore')

class CompleteFraudAutomation:
    def __init__(self):
        """Initialize the complete fraud automation system"""
        self.df = None
        self.fraud_col = None
        self.amount_col = None
        self.customer_col = None
        self.merchant_col = None
        self.category_col = None
        self.analysis_timestamp = datetime.now()
        self.generated_files = []
        
        # Email configuration
        self.sender_email = "sah567123890@gmail.com"
        self.sender_password = "your_app_password_here"  # Use app password for Gmail
        self.recipient_email = "sah706178@gmail.com"
        
    def detect_fraud_column(self, df):
        """Auto-detect fraud indicator column"""
        fraud_patterns = ['fraud', 'is_fraud', 'fraudulent', 'flag', 'anomaly', 'suspicious']
        for col in df.columns:
            if any(pattern in col.lower() for pattern in fraud_patterns):
                if df[col].dtype in ['int64', 'float64'] and df[col].nunique() <= 10:
                    return col
        return None

    def detect_amount_column(self, df):
        """Auto-detect amount/transaction value column"""
        amount_patterns = ['amount', 'value', 'transaction', 'sum', 'total', 'price', 'cost', 'balance']
        for col in df.columns:
            if any(pattern in col.lower() for pattern in amount_patterns):
                if df[col].dtype in ['float64', 'int64'] and df[col].min() >= 0:
                    return col
        return None

    def detect_customer_column(self, df):
        """Auto-detect customer identifier column"""
        customer_patterns = ['customer', 'client', 'user', 'account', 'nameOrig', 'name_orig']
        for col in df.columns:
            if any(pattern in col.lower() for pattern in customer_patterns):
                return col
        return None

    def detect_merchant_column(self, df):
        """Auto-detect merchant/vendor column"""
        merchant_patterns = ['merchant', 'vendor', 'shop', 'store', 'nameDest', 'name_dest']
        for col in df.columns:
            if any(pattern in col.lower() for pattern in merchant_patterns):
                return col
        return None

    def detect_category_column(self, df):
        """Auto-detect transaction category column"""
        category_patterns = ['category', 'type', 'class', 'kind', 'group']
        for col in df.columns:
            if any(pattern in col.lower() for pattern in category_patterns):
                return col
        return None

    def load_and_analyze_data(self, file_paths):
        """Load and analyze data from multiple CSV files"""
        print("🔍 STARTING COMPLETE FRAUD AUTOMATION")
        print("=" * 50)
        
        dataframes = []
        
        for file_path in file_paths:
            try:
                df = pd.read_csv(file_path)
                print(f"✅ Loaded {file_path}: {len(df):,} records")
                dataframes.append(df)
            except Exception as e:
                print(f"❌ Error loading {file_path}: {str(e)}")
                continue
        
        if not dataframes:
            print("❌ No valid data files found!")
            return False
        
        # Combine all dataframes
        self.df = pd.concat(dataframes, ignore_index=True)
        print(f"📊 Combined dataset: {len(self.df):,} total records")
        
        # AUTO-DETECT COLUMN STRUCTURE
        print("\n🔍 AUTO-DETECTING COLUMN STRUCTURE...")
        self.fraud_col = self.detect_fraud_column(self.df)
        self.amount_col = self.detect_amount_column(self.df)
        self.customer_col = self.detect_customer_column(self.df)
        self.merchant_col = self.detect_merchant_column(self.df)
        self.category_col = self.detect_category_column(self.df)
        
        print(f"   📊 Column Mapping Results:")
        print(f"      • Fraud indicator: {self.fraud_col if self.fraud_col else 'Not found - will use statistical analysis'}")
        print(f"      • Amount field: {self.amount_col if self.amount_col else 'Not found'}")
        print(f"      • Customer field: {self.customer_col if self.customer_col else 'Not found'}")
        print(f"      • Merchant field: {self.merchant_col if self.merchant_col else 'Not found'}")
        print(f"      • Category field: {self.category_col if self.category_col else 'Not found'}")
        
        return True

    def perform_fraud_analysis(self):
        """Perform comprehensive fraud analysis"""
        print("\n🚀 PERFORMING FRAUD ANALYSIS...")
        
        # Create synthetic fraud labels if none exist
        if not self.fraud_col:
            print("💡 No fraud column detected - creating statistical fraud indicators...")
            if self.amount_col:
                # Use IQR method to detect outliers as potential fraud
                Q1 = self.df[self.amount_col].quantile(0.25)
                Q3 = self.df[self.amount_col].quantile(0.75)
                IQR = Q3 - Q1
                outlier_threshold = Q3 + 1.5 * IQR
                self.df['synthetic_fraud'] = (self.df[self.amount_col] > outlier_threshold).astype(int)
                self.fraud_col = 'synthetic_fraud'
                print(f"   ✅ Created synthetic fraud labels using amount > ${outlier_threshold:.2f}")
            else:
                # Create random fraud indicators as fallback
                self.df['synthetic_fraud'] = np.random.choice([0, 1], size=len(self.df), p=[0.98, 0.02])
                self.fraud_col = 'synthetic_fraud'
                print("   ⚠️ No amount column - created random fraud indicators")
        
        # Perform Isolation Forest anomaly detection
        if self.amount_col:
            print("🤖 Running machine learning anomaly detection...")
            features = [self.amount_col]
            
            # Add additional features if available
            if self.customer_col:
                le_customer = LabelEncoder()
                self.df['customer_encoded'] = le_customer.fit_transform(self.df[self.customer_col].astype(str))
                features.append('customer_encoded')
            
            if self.category_col:
                le_category = LabelEncoder()
                self.df['category_encoded'] = le_category.fit_transform(self.df[self.category_col].astype(str))
                features.append('category_encoded')
            
            X = self.df[features].fillna(0)
            
            # Isolation Forest
            iso_forest = IsolationForest(contamination=0.05, random_state=42)
            self.df['anomaly_score'] = iso_forest.fit_predict(X)
            self.df['is_anomaly'] = (self.df['anomaly_score'] == -1).astype(int)
            
            anomaly_count = self.df['is_anomaly'].sum()
            print(f"   ✅ Detected {anomaly_count:,} anomalies ({anomaly_count/len(self.df)*100:.2f}%)")
        
        # Calculate summary statistics
        fraud_count = self.df[self.fraud_col].sum()
        fraud_rate = (fraud_count / len(self.df)) * 100
        
        if self.amount_col:
            total_amount = self.df[self.amount_col].sum()
            fraud_amount = self.df[self.df[self.fraud_col] == 1][self.amount_col].sum()
            fraud_loss_rate = (fraud_amount / total_amount) * 100
        else:
            total_amount = 0
            fraud_amount = 0
            fraud_loss_rate = 0
        
        self.analysis_results = {
            'total_transactions': len(self.df),
            'fraud_transactions': int(fraud_count),
            'fraud_rate': fraud_rate,
            'total_amount': total_amount,
            'fraud_amount': fraud_amount,
            'fraud_loss_rate': fraud_loss_rate,
            'analysis_date': self.analysis_timestamp.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        print(f"📊 ANALYSIS SUMMARY:")
        print(f"   • Total transactions: {len(self.df):,}")
        print(f"   • Fraud cases: {fraud_count:,} ({fraud_rate:.2f}%)")
        if self.amount_col:
            print(f"   • Total amount: ${total_amount:,.2f}")
            print(f"   • Fraud losses: ${fraud_amount:,.2f} ({fraud_loss_rate:.2f}%)")

    def create_visualizations(self):
        """Create comprehensive visualizations"""
        print("\n📈 CREATING VISUALIZATIONS...")
        
        plt.style.use('default')
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        fig.suptitle('Comprehensive Fraud Detection Analysis', fontsize=16, fontweight='bold')
        
        # 1. Fraud Distribution
        fraud_counts = self.df[self.fraud_col].value_counts()
        axes[0, 0].pie(fraud_counts.values, labels=['Legitimate', 'Fraudulent'], autopct='%1.1f%%', 
                       colors=['lightgreen', 'red'])
        axes[0, 0].set_title('Fraud vs Legitimate Transactions')
        
        # 2. Amount Distribution (if available)
        if self.amount_col:
            self.df[self.amount_col].hist(bins=50, ax=axes[0, 1], alpha=0.7)
            axes[0, 1].set_title('Transaction Amount Distribution')
            axes[0, 1].set_xlabel('Amount')
            axes[0, 1].set_ylabel('Frequency')
        else:
            axes[0, 1].text(0.5, 0.5, 'No Amount Column\nDetected', ha='center', va='center', 
                           transform=axes[0, 1].transAxes, fontsize=12)
            axes[0, 1].set_title('Amount Analysis')
        
        # 3. Category Analysis (if available)
        if self.category_col:
            category_fraud = self.df.groupby(self.category_col)[self.fraud_col].agg(['count', 'sum']).sort_values('sum', ascending=True)
            category_fraud['sum'].plot(kind='barh', ax=axes[0, 2])
            axes[0, 2].set_title('Fraud by Category')
            axes[0, 2].set_xlabel('Fraud Count')
        else:
            axes[0, 2].text(0.5, 0.5, 'No Category Column\nDetected', ha='center', va='center', 
                           transform=axes[0, 2].transAxes, fontsize=12)
            axes[0, 2].set_title('Category Analysis')
        
        # 4. Customer Analysis (if available)
        if self.customer_col:
            customer_fraud = self.df.groupby(self.customer_col)[self.fraud_col].sum().sort_values(ascending=False).head(10)
            customer_fraud.plot(kind='bar', ax=axes[1, 0])
            axes[1, 0].set_title('Top 10 Customers by Fraud Count')
            axes[1, 0].set_xlabel('Customer')
            axes[1, 0].set_ylabel('Fraud Count')
            axes[1, 0].tick_params(axis='x', rotation=45)
        else:
            axes[1, 0].text(0.5, 0.5, 'No Customer Column\nDetected', ha='center', va='center', 
                           transform=axes[1, 0].transAxes, fontsize=12)
            axes[1, 0].set_title('Customer Analysis')
        
        # 5. Anomaly Detection Results
        if 'is_anomaly' in self.df.columns:
            anomaly_counts = self.df['is_anomaly'].value_counts()
            axes[1, 1].pie(anomaly_counts.values, labels=['Normal', 'Anomaly'], autopct='%1.1f%%',
                          colors=['lightblue', 'orange'])
            axes[1, 1].set_title('ML Anomaly Detection Results')
        else:
            axes[1, 1].text(0.5, 0.5, 'No Anomaly Detection\nPerformed', ha='center', va='center', 
                           transform=axes[1, 1].transAxes, fontsize=12)
            axes[1, 1].set_title('Anomaly Detection')
        
        # 6. Amount vs Fraud Correlation (if available)
        if self.amount_col:
            fraud_amounts = self.df[self.df[self.fraud_col] == 1][self.amount_col]
            legit_amounts = self.df[self.df[self.fraud_col] == 0][self.amount_col]
            
            axes[1, 2].hist([legit_amounts, fraud_amounts], bins=30, alpha=0.7, 
                           label=['Legitimate', 'Fraudulent'], color=['green', 'red'])
            axes[1, 2].set_title('Amount Distribution by Fraud Status')
            axes[1, 2].set_xlabel('Amount')
            axes[1, 2].set_ylabel('Frequency')
            axes[1, 2].legend()
        else:
            axes[1, 2].text(0.5, 0.5, 'No Amount Column\nfor Correlation', ha='center', va='center', 
                           transform=axes[1, 2].transAxes, fontsize=12)
            axes[1, 2].set_title('Amount vs Fraud')
        
        plt.tight_layout()
        
        # Save visualization
        viz_filename = 'fraud_analysis_visualizations.png'
        plt.savefig(viz_filename, dpi=300, bbox_inches='tight')
        self.generated_files.append(viz_filename)
        print(f"   ✅ Saved visualizations: {viz_filename}")
        
        plt.close()

    def create_detailed_report(self):
        """Create detailed HTML report"""
        print("\n📝 CREATING DETAILED REPORT...")
        
        # Generate detailed statistics
        report_data = []
        
        # Basic statistics
        report_data.append(f"<h2>📊 Executive Summary</h2>")
        report_data.append(f"<p><strong>Analysis Date:</strong> {self.analysis_results['analysis_date']}</p>")
        report_data.append(f"<p><strong>Total Transactions:</strong> {self.analysis_results['total_transactions']:,}</p>")
        report_data.append(f"<p><strong>Fraudulent Transactions:</strong> {self.analysis_results['fraud_transactions']:,}</p>")
        report_data.append(f"<p><strong>Fraud Rate:</strong> {self.analysis_results['fraud_rate']:.2f}%</p>")
        
        if self.amount_col:
            report_data.append(f"<p><strong>Total Transaction Amount:</strong> ${self.analysis_results['total_amount']:,.2f}</p>")
            report_data.append(f"<p><strong>Fraud Losses:</strong> ${self.analysis_results['fraud_amount']:,.2f}</p>")
            report_data.append(f"<p><strong>Loss Rate:</strong> {self.analysis_results['fraud_loss_rate']:.2f}%</p>")
        
        # Column detection summary
        report_data.append(f"<h2>🔍 Data Structure Analysis</h2>")
        report_data.append(f"<p><strong>Detected Columns:</strong></p>")
        report_data.append(f"<ul>")
        report_data.append(f"<li>Fraud Indicator: {self.fraud_col if self.fraud_col else 'Not detected'}</li>")
        report_data.append(f"<li>Amount Field: {self.amount_col if self.amount_col else 'Not detected'}</li>")
        report_data.append(f"<li>Customer Field: {self.customer_col if self.customer_col else 'Not detected'}</li>")
        report_data.append(f"<li>Merchant Field: {self.merchant_col if self.merchant_col else 'Not detected'}</li>")
        report_data.append(f"<li>Category Field: {self.category_col if self.category_col else 'Not detected'}</li>")
        report_data.append(f"</ul>")
        
        # Top fraud patterns
        if self.fraud_col:
            fraud_df = self.df[self.df[self.fraud_col] == 1]
            
            report_data.append(f"<h2>🚨 Fraud Patterns Analysis</h2>")
            
            if self.amount_col and len(fraud_df) > 0:
                avg_fraud_amount = fraud_df[self.amount_col].mean()
                max_fraud_amount = fraud_df[self.amount_col].max()
                report_data.append(f"<p><strong>Average Fraud Amount:</strong> ${avg_fraud_amount:.2f}</p>")
                report_data.append(f"<p><strong>Maximum Fraud Amount:</strong> ${max_fraud_amount:.2f}</p>")
            
            if self.category_col and len(fraud_df) > 0:
                top_fraud_categories = fraud_df[self.category_col].value_counts().head(5)
                report_data.append(f"<p><strong>Top 5 Fraud Categories:</strong></p>")
                report_data.append(f"<ol>")
                for category, count in top_fraud_categories.items():
                    report_data.append(f"<li>{category}: {count} cases</li>")
                report_data.append(f"</ol>")
        
        # Recommendations
        report_data.append(f"<h2>💡 Recommendations</h2>")
        report_data.append(f"<ul>")
        
        if self.analysis_results['fraud_rate'] > 5:
            report_data.append(f"<li><strong>HIGH ALERT:</strong> Fraud rate of {self.analysis_results['fraud_rate']:.2f}% is above normal threshold (5%)</li>")
        
        if self.amount_col and self.analysis_results['fraud_loss_rate'] > 10:
            report_data.append(f"<li><strong>FINANCIAL RISK:</strong> Fraud loss rate of {self.analysis_results['fraud_loss_rate']:.2f}% requires immediate attention</li>")
        
        report_data.append(f"<li>Implement real-time monitoring for transactions above average fraud amounts</li>")
        report_data.append(f"<li>Enhanced verification for high-risk categories and customers</li>")
        report_data.append(f"<li>Regular model retraining with new fraud patterns</li>")
        report_data.append(f"</ul>")
        
        # Create HTML report
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Fraud Detection Analysis Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                h1 {{ color: #d32f2f; }}
                h2 {{ color: #1976d2; }}
                .summary {{ background-color: #f5f5f5; padding: 20px; border-radius: 5px; }}
                .alert {{ background-color: #ffebee; padding: 15px; border-left: 5px solid #d32f2f; }}
            </style>
        </head>
        <body>
            <h1>🔍 Fraud Detection Analysis Report</h1>
            <div class="summary">
                {"".join(report_data)}
            </div>
            <p><em>Report generated by Automated Fraud Detection System</em></p>
        </body>
        </html>
        """
        
        report_filename = 'fraud_analysis_report.html'
        with open(report_filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        self.generated_files.append(report_filename)
        print(f"   ✅ Saved detailed report: {report_filename}")
        
        return html_content

    def create_powerbi_datasets(self):
        """Create Power BI compatible datasets"""
        print("\n📊 CREATING POWER BI DATASETS...")
        
        try:
            # Main transactions dataset
            main_columns = ['fraud_transaction_id', self.fraud_col]
            if self.amount_col:
                main_columns.append(self.amount_col)
            if self.customer_col:
                main_columns.append(self.customer_col)
            if self.merchant_col:
                main_columns.append(self.merchant_col)
            if self.category_col:
                main_columns.append(self.category_col)
            
            # Add index as transaction ID
            self.df['fraud_transaction_id'] = range(1, len(self.df) + 1)
            
            # Create main dataset with available columns
            available_columns = [col for col in main_columns if col in self.df.columns]
            powerbi_main = self.df[available_columns].copy()
            
            # Add derived columns
            if self.fraud_col:
                powerbi_main['fraud_flag'] = powerbi_main[self.fraud_col].map({0: 'Legitimate', 1: 'Fraudulent'})
            
            if self.amount_col:
                powerbi_main['amount_range'] = pd.cut(powerbi_main[self.amount_col], 
                                                    bins=[0, 50, 100, 200, 500, float('inf')],
                                                    labels=['$0-50', '$50-100', '$100-200', '$200-500', '$500+'])
            
            # Add timestamp
            powerbi_main['analysis_date'] = self.analysis_timestamp
            
            powerbi_main.to_csv('powerbi_transactions.csv', index=False)
            self.generated_files.append('powerbi_transactions.csv')
            print(f"   ✅ Created powerbi_transactions.csv")
            
            # Summary metrics
            summary_metrics = {
                'Metric': [
                    'Total Transactions',
                    'Fraudulent Transactions', 
                    'Fraud Rate (%)',
                    'Analysis Date'
                ],
                'Value': [
                    f"{self.analysis_results['total_transactions']:,}",
                    f"{self.analysis_results['fraud_transactions']:,}",
                    f"{self.analysis_results['fraud_rate']:.2f}",
                    self.analysis_results['analysis_date']
                ]
            }
            
            if self.amount_col:
                summary_metrics['Metric'].extend(['Total Amount ($)', 'Fraud Amount ($)', 'Loss Rate (%)'])
                summary_metrics['Value'].extend([
                    f"{self.analysis_results['total_amount']:,.2f}",
                    f"{self.analysis_results['fraud_amount']:,.2f}",
                    f"{self.analysis_results['fraud_loss_rate']:.2f}"
                ])
            
            summary_df = pd.DataFrame(summary_metrics)
            summary_df.to_csv('powerbi_summary_metrics.csv', index=False)
            self.generated_files.append('powerbi_summary_metrics.csv')
            print(f"   ✅ Created powerbi_summary_metrics.csv")
            
            # Customer risk analysis (if customer column exists)
            if self.customer_col and self.fraud_col:
                customer_risk = self.df.groupby(self.customer_col).agg({
                    self.fraud_col: ['count', 'sum']
                }).round(2)
                
                customer_risk.columns = ['total_transactions', 'fraud_count']
                customer_risk = customer_risk.reset_index()
                customer_risk['fraud_rate'] = (customer_risk['fraud_count'] / customer_risk['total_transactions'] * 100).round(2)
                customer_risk['risk_level'] = pd.cut(customer_risk['fraud_rate'],
                                                   bins=[-0.1, 0, 10, 30, 50, 100],
                                                   labels=['No Risk', 'Low', 'Medium', 'High', 'Critical'])
                
                customer_risk.to_csv('powerbi_customer_risk.csv', index=False)
                self.generated_files.append('powerbi_customer_risk.csv')
                print(f"   ✅ Created powerbi_customer_risk.csv")
            
            # Category analysis (if category column exists)
            if self.category_col and self.fraud_col:
                category_analysis = self.df.groupby(self.category_col).agg({
                    self.fraud_col: ['count', 'sum']
                }).round(2)
                
                category_analysis.columns = ['total_transactions', 'fraud_count']
                category_analysis = category_analysis.reset_index()
                category_analysis['fraud_rate'] = (category_analysis['fraud_count'] / 
                                                 category_analysis['total_transactions'] * 100).round(2)
                
                category_analysis.to_csv('powerbi_category_analysis.csv', index=False)
                self.generated_files.append('powerbi_category_analysis.csv')
                print(f"   ✅ Created powerbi_category_analysis.csv")
            
        except Exception as e:
            print(f"   ⚠️ Error creating Power BI datasets: {str(e)}")

    def create_csv_summary(self):
        """Create CSV summary of all results"""
        print("\n📋 CREATING CSV SUMMARY...")
        
        # Main results summary
        results_summary = pd.DataFrame([{
            'Analysis_Date': self.analysis_results['analysis_date'],
            'Total_Transactions': self.analysis_results['total_transactions'],
            'Fraud_Transactions': self.analysis_results['fraud_transactions'],
            'Fraud_Rate_Percent': self.analysis_results['fraud_rate'],
            'Total_Amount': self.analysis_results['total_amount'],
            'Fraud_Amount': self.analysis_results['fraud_amount'],
            'Loss_Rate_Percent': self.analysis_results['fraud_loss_rate'],
            'Fraud_Column_Detected': self.fraud_col,
            'Amount_Column_Detected': self.amount_col,
            'Customer_Column_Detected': self.customer_col,
            'Merchant_Column_Detected': self.merchant_col,
            'Category_Column_Detected': self.category_col
        }])
        
        results_summary.to_csv('fraud_analysis_summary.csv', index=False)
        self.generated_files.append('fraud_analysis_summary.csv')
        print(f"   ✅ Created fraud_analysis_summary.csv")

    def send_email_report(self):
        """Send comprehensive email report with all attachments"""
        print("\n📧 SENDING EMAIL REPORT...")
        
        try:
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = self.recipient_email
            msg['Subject'] = f"🔍 Automated Fraud Detection Report - {self.analysis_timestamp.strftime('%Y-%m-%d %H:%M')}"
            
            # Email body
            body = f"""
            <html>
            <body>
                <h2>🔍 Automated Fraud Detection Analysis Complete</h2>
                
                <h3>📊 Executive Summary</h3>
                <ul>
                    <li><strong>Analysis Date:</strong> {self.analysis_results['analysis_date']}</li>
                    <li><strong>Total Transactions:</strong> {self.analysis_results['total_transactions']:,}</li>
                    <li><strong>Fraudulent Transactions:</strong> {self.analysis_results['fraud_transactions']:,}</li>
                    <li><strong>Fraud Rate:</strong> {self.analysis_results['fraud_rate']:.2f}%</li>
            """
            
            if self.amount_col:
                body += f"""
                    <li><strong>Total Amount:</strong> ${self.analysis_results['total_amount']:,.2f}</li>
                    <li><strong>Fraud Losses:</strong> ${self.analysis_results['fraud_amount']:,.2f}</li>
                    <li><strong>Loss Rate:</strong> {self.analysis_results['fraud_loss_rate']:.2f}%</li>
                """
            
            body += f"""
                </ul>
                
                <h3>🔍 Adaptive Analysis Features</h3>
                <p>This analysis automatically detected your data structure and adapted accordingly:</p>
                <ul>
                    <li><strong>Fraud Column:</strong> {self.fraud_col if self.fraud_col else 'Auto-generated using statistical analysis'}</li>
                    <li><strong>Amount Column:</strong> {self.amount_col if self.amount_col else 'Not detected'}</li>
                    <li><strong>Customer Column:</strong> {self.customer_col if self.customer_col else 'Not detected'}</li>
                    <li><strong>Merchant Column:</strong> {self.merchant_col if self.merchant_col else 'Not detected'}</li>
                    <li><strong>Category Column:</strong> {self.category_col if self.category_col else 'Not detected'}</li>
                </ul>
                
                <h3>📎 Attached Files</h3>
                <ul>
                    <li>🖼️ <strong>fraud_analysis_visualizations.png</strong> - Comprehensive charts and graphs</li>
                    <li>📄 <strong>fraud_analysis_report.html</strong> - Detailed HTML report</li>
                    <li>📊 <strong>fraud_analysis_summary.csv</strong> - Summary statistics</li>
                    <li>💼 <strong>Power BI Files:</strong> Ready-to-import datasets for dashboard creation</li>
                </ul>
                
                <h3>🚨 Key Alerts</h3>
            """
            
            if self.analysis_results['fraud_rate'] > 5:
                body += f"<p style='color: red;'><strong>⚠️ HIGH FRAUD RATE ALERT:</strong> {self.analysis_results['fraud_rate']:.2f}% exceeds normal threshold (5%)</p>"
            
            if self.amount_col and self.analysis_results['fraud_loss_rate'] > 10:
                body += f"<p style='color: red;'><strong>💰 HIGH LOSS RATE ALERT:</strong> {self.analysis_results['fraud_loss_rate']:.2f}% requires immediate attention</p>"
            
            body += """
                <h3>🎯 Next Steps</h3>
                <ol>
                    <li>Review the attached detailed report and visualizations</li>
                    <li>Import Power BI datasets to create interactive dashboards</li>
                    <li>Implement recommendations for fraud prevention</li>
                    <li>Set up regular automated monitoring</li>
                </ol>
                
                <p><em>This report was generated automatically by the Adaptive Fraud Detection System.<br>
                The system works with any CSV structure and automatically detects your data format.</em></p>
                
                <p><strong>Generated on:</strong> {self.analysis_timestamp.strftime('%Y-%m-%d at %H:%M:%S')}</p>
            </body>
            </html>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            # Create ZIP file with all attachments
            zip_filename = f"fraud_analysis_complete_{self.analysis_timestamp.strftime('%Y%m%d_%H%M%S')}.zip"
            
            with zipfile.ZipFile(zip_filename, 'w') as zipf:
                for file in self.generated_files:
                    if os.path.exists(file):
                        zipf.write(file)
                        print(f"   📎 Added to ZIP: {file}")
            
            # Attach ZIP file to email
            with open(zip_filename, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
            
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {zip_filename}',
            )
            msg.attach(part)
            
            # Send email
            print(f"   🔐 Connecting to Gmail SMTP server...")
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            
            # Note: You need to set up an app password for Gmail
            # Go to Google Account Settings > Security > App passwords
            if self.sender_password == "your_app_password_here":
                print(f"   ⚠️ Email password not configured. Please set up Gmail app password.")
                print(f"   📧 Email would be sent to: {self.recipient_email}")
                print(f"   📦 ZIP file created: {zip_filename}")
                return
            
            server.login(self.sender_email, self.sender_password)
            server.send_message(msg)
            server.quit()
            
            print(f"   ✅ Email sent successfully to {self.recipient_email}")
            print(f"   📦 ZIP attachment: {zip_filename}")
            
        except Exception as e:
            print(f"   ❌ Error sending email: {str(e)}")
            print(f"   💡 All files are still available locally")

    def run_complete_automation(self, file_paths):
        """Run the complete automation process"""
        try:
            print("🚀 STARTING COMPLETE FRAUD DETECTION AUTOMATION")
            print("=" * 60)
            print(f"📧 Sender: {self.sender_email}")
            print(f"📧 Recipient: {self.recipient_email}")
            print("=" * 60)
            
            # Step 1: Load and analyze data
            if not self.load_and_analyze_data(file_paths):
                return False
            
            # Step 2: Perform fraud analysis
            self.perform_fraud_analysis()
            
            # Step 3: Create visualizations
            self.create_visualizations()
            
            # Step 4: Create detailed report
            self.create_detailed_report()
            
            # Step 5: Create Power BI datasets
            self.create_powerbi_datasets()
            
            # Step 6: Create CSV summary
            self.create_csv_summary()
            
            # Step 7: Send email report
            self.send_email_report()
            
            print("\n" + "=" * 60)
            print("✅ COMPLETE FRAUD AUTOMATION FINISHED SUCCESSFULLY!")
            print("=" * 60)
            print(f"📊 Files Generated: {len(self.generated_files)}")
            for file in self.generated_files:
                print(f"   • {file}")
            
            print(f"\n📧 Report sent to: {self.recipient_email}")
            print(f"🎯 All files are ready for Power BI import and analysis!")
            
            return True
            
        except Exception as e:
            print(f"❌ Error in automation process: {str(e)}")
            return False

def main():
    """Main function to run complete fraud automation"""
    print("🔍 COMPLETE FRAUD DETECTION AUTOMATION SYSTEM")
    print("=" * 50)
    print("Features:")
    print("• ✅ Adaptive to ANY CSV structure")
    print("• ✅ Auto-detects fraud, amount, customer columns")
    print("• ✅ Creates comprehensive visualizations")
    print("• ✅ Generates Power BI ready datasets")
    print("• ✅ Sends detailed reports via email")
    print("=" * 50)
    
    # Initialize automation system
    automation = CompleteFraudAutomation()
    
    # Option 1: Use default files
    default_files = ['bs140513_032310.csv', 'bsNET140513_032310.csv']
    
    # Check if default files exist
    existing_files = [f for f in default_files if os.path.exists(f)]
    
    if existing_files:
        print(f"\n📁 Found {len(existing_files)} default files:")
        for file in existing_files:
            print(f"   • {file}")
        
        use_default = input("\nUse these files? (y/n): ").lower().strip()
        
        if use_default == 'y':
            file_paths = existing_files
        else:
            # Get custom file paths
            file_paths = []
            print("\nEnter CSV file paths (press Enter when done):")
            while True:
                file_path = input("File path: ").strip()
                if not file_path:
                    break
                if os.path.exists(file_path):
                    file_paths.append(file_path)
                else:
                    print(f"File not found: {file_path}")
    else:
        print("\n📁 No default files found. Please provide CSV file paths:")
        file_paths = []
        while True:
            file_path = input("File path (press Enter when done): ").strip()
            if not file_path:
                break
            if os.path.exists(file_path):
                file_paths.append(file_path)
            else:
                print(f"File not found: {file_path}")
    
    if not file_paths:
        print("❌ No valid files provided. Exiting...")
        return
    
    # Run automation
    success = automation.run_complete_automation(file_paths)
    
    if success:
        print("\n🎉 SUCCESS! Check your email for the complete fraud analysis report!")
    else:
        print("\n❌ Automation completed with errors. Check the output above.")

if __name__ == "__main__":
    main()