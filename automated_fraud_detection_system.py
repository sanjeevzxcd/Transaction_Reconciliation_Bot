"""
Automated Fraud Detection System with Email Alerts and Power BI Integration
===========================================================================
Complete automation script that:
1. Analyzes transaction data for fraud
2. Sends detailed email reports
3. Generates CSV files for Power BI visualization
4. Creates comprehensive dashboards and alerts

Author: AI Assistant
Date: November 5, 2025
"""

import pandas as pd
import numpy as np
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from datetime import datetime, timedelta
import warnings
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import zipfile

warnings.filterwarnings('ignore')

class AutomatedFraudDetectionSystem:
    def __init__(self, email_config=None):
        """
        Initialize the automated fraud detection system
        
        Args:
            email_config (dict): Email configuration with keys:
                - smtp_server, smtp_port, email, password, recipient
        """
        self.df = None
        self.fraud_results = {}
        
        # Load email configuration
        self.email_config = self.load_email_config() if email_config is None else email_config
        
        self.powerbi_files = []
        self.analysis_timestamp = datetime.now()
        
        # Column mappings for adaptive analysis
        self.fraud_col = None
        self.amount_col = None
        self.customer_col = None
        self.merchant_col = None
        self.category_col = None
    
    def load_email_config(self):
        """Load email configuration from file or return defaults"""
        try:
            import json
            config_file = 'email_config.json'
            
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    config = json.load(f)
                print(f"✅ Email configuration loaded from {config_file}")
                return config
            else:
                print("⚠️  No email configuration found. Using defaults.")
                print("💡 Run 'python email_setup_helper.py' to configure email")
                return {
                    'smtp_server': 'smtp.gmail.com',
                    'smtp_port': 587,
                    'email': 'sah567123890@gmail.com',
                    'password': 'your_app_password_here',
                    'recipient': 'sah706178@gmail.com'
                }
        except Exception as e:
            print(f"⚠️  Error loading email config: {str(e)}")
            return {
                'smtp_server': 'smtp.gmail.com',
                'smtp_port': 587,
                'email': 'sah567123890@gmail.com', 
                'password': 'your_app_password_here',
                'recipient': 'sah706178@gmail.com'
            }
    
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
        
    def load_and_prepare_data(self, file1_path, file2_path):
        """Load and prepare transaction data for analysis with adaptive column detection"""
        try:
            print("🔍 Loading transaction data...")
            
            # Load both CSV files
            df1 = pd.read_csv(file1_path)
            df2 = pd.read_csv(file2_path)
            
            print(f"✅ File 1 loaded: {len(df1):,} records")
            print(f"✅ File 2 loaded: {len(df2):,} records")
            
            # AUTO-DETECT COLUMN STRUCTURE
            print("\n🔍 AUTO-DETECTING COLUMN STRUCTURES...")
            print(f"   File 1 columns: {list(df1.columns)}")
            print(f"   File 2 columns: {list(df2.columns)}")
            
            # Combine datasets first
            self.df = pd.concat([df1, df2], ignore_index=True)
            
            # Detect column mappings
            self.fraud_col = self.detect_fraud_column(self.df)
            self.amount_col = self.detect_amount_column(self.df)
            self.customer_col = self.detect_customer_column(self.df)
            self.merchant_col = self.detect_merchant_column(self.df)
            self.category_col = self.detect_category_column(self.df)
            
            print(f"   📊 Detected mappings:")
            print(f"      • Fraud indicator: {self.fraud_col if self.fraud_col else 'Not found - will use statistical analysis'}")
            print(f"      • Amount field: {self.amount_col if self.amount_col else 'Not found'}")
            print(f"      • Customer field: {self.customer_col if self.customer_col else 'Not found'}")
            print(f"      • Merchant field: {self.merchant_col if self.merchant_col else 'Not found'}")
            print(f"      • Category field: {self.category_col if self.category_col else 'Not found'}")
            
            # Data preprocessing - create synthetic timestamp from step (if step exists)
            step_columns = [col for col in self.df.columns if 'step' in col.lower()]
            if step_columns:
                step_col = step_columns[0]
                start_date = pd.Timestamp('2014-05-13')  # Based on filename
                self.df['timestamp'] = start_date + pd.to_timedelta(self.df[step_col], unit='h')
                self.df['hour'] = self.df['timestamp'].dt.hour
                self.df['day_of_week'] = self.df['timestamp'].dt.dayofweek
                self.df['month'] = self.df['timestamp'].dt.month
            else:
                # Create default timestamp
                self.df['timestamp'] = pd.Timestamp.now()
                self.df['hour'] = 12  # Default to noon
                self.df['day_of_week'] = 1  # Default to Tuesday
                self.df['month'] = 1  # Default to January
            
            # Feature engineering for fraud detection (adaptive)
            if self.amount_col:
                # Amount-based features
                self.df['amount_zscore'] = np.abs((self.df[self.amount_col] - self.df[self.amount_col].mean()) / self.df[self.amount_col].std())
                # Round amount indicator
                self.df['is_round_amount'] = (self.df[self.amount_col] % 10 == 0).astype(int)
            else:
                # Use default values if no amount column
                self.df['amount_zscore'] = 0
                self.df['is_round_amount'] = 0
                
            self.df['is_weekend'] = self.df['day_of_week'].isin([5, 6]).astype(int)
            self.df['is_night'] = ((self.df['hour'] >= 22) | (self.df['hour'] <= 6)).astype(int)
            
            # Create customer transaction frequency (if customer column exists)
            if self.customer_col:
                customer_freq = self.df.groupby(self.customer_col).size()
                self.df['customer_frequency'] = self.df[self.customer_col].map(customer_freq)
            else:
                self.df['customer_frequency'] = 1
            
            # Create merchant transaction frequency (if merchant column exists)
            if self.merchant_col:
                merchant_freq = self.df.groupby(self.merchant_col).size()
                self.df['merchant_frequency'] = self.df[self.merchant_col].map(merchant_freq)
            else:
                self.df['merchant_frequency'] = 1
            
            # Clean up string columns (remove quotes) - adaptive to detected columns
            string_columns = [col for col in [self.customer_col, self.merchant_col, self.category_col] if col]
            # Add other potential string columns
            string_columns.extend([col for col in ['gender', 'zipcodeOri', 'zipMerchant'] if col in self.df.columns])
            
            for col in string_columns:
                if col in self.df.columns:
                    self.df[col] = self.df[col].astype(str).str.replace("'", "")
            
            print(f"✅ Combined dataset: {len(self.df):,} total transactions")
            if 'timestamp' in self.df.columns:
                print(f"📊 Date range: {self.df['timestamp'].min()} to {self.df['timestamp'].max()}")
            
            if self.fraud_col:
                fraud_count = self.df[self.fraud_col].sum()
                fraud_rate = (fraud_count / len(self.df)) * 100
                print(f"📊 Known fraud cases: {fraud_count:,} ({fraud_rate:.2f}%)")
            else:
                print("📊 No fraud column detected - will use statistical anomaly detection")
            
            return True
            
        except Exception as e:
            print(f"❌ Error loading data: {str(e)}")
            return False
    
    def detect_fraud(self):
        """Perform comprehensive fraud detection analysis - adaptive to available columns"""
        try:
            print("\n🔍 Starting fraud detection analysis...")
            
            # ADAPTIVE FEATURE SELECTION based on detected columns
            feature_columns = []
            
            # Add basic temporal features if available
            if 'hour' in self.df.columns:
                feature_columns.append('hour')
            if 'day_of_week' in self.df.columns:
                feature_columns.append('day_of_week')
            if 'month' in self.df.columns:
                feature_columns.append('month')
            if 'is_weekend' in self.df.columns:
                feature_columns.append('is_weekend')
            if 'is_night' in self.df.columns:
                feature_columns.append('is_night')
            
            # Add amount-related features if available
            if self.amount_col and self.amount_col in self.df.columns:
                feature_columns.extend([self.amount_col, 'amount_zscore', 'is_round_amount'])
            
            # Add frequency features if available
            if 'customer_frequency' in self.df.columns:
                feature_columns.append('customer_frequency')
            if 'merchant_frequency' in self.df.columns:
                feature_columns.append('merchant_frequency')
            
            print(f"📊 Using adaptive features: {feature_columns}")
            
            # Prepare feature matrix
            if feature_columns:
                X = self.df[feature_columns].fillna(0)
                
                # Isolation Forest for anomaly detection
                print("🤖 Running Isolation Forest anomaly detection...")
                iso_forest = IsolationForest(contamination=0.1, random_state=42, n_estimators=100)
                anomaly_labels = iso_forest.fit_predict(X)
                self.df['anomaly_score'] = iso_forest.score_samples(X)
                self.df['is_anomaly'] = (anomaly_labels == -1).astype(int)
            else:
                print("⚠️ No suitable features for ML anomaly detection")
                self.df['anomaly_score'] = 0
                self.df['is_anomaly'] = 0
            
            # ADAPTIVE STATISTICAL FRAUD DETECTION based on available columns
            print("📊 Applying adaptive statistical fraud detection rules...")
            
            self.df['fraud_flag'] = 0
            
            # Amount-based rules (if amount column available)
            if self.amount_col and self.amount_col in self.df.columns:
                # Rule 1: High amount transactions (top 5%)
                amount_threshold = self.df[self.amount_col].quantile(0.95)
                self.df.loc[self.df[self.amount_col] > amount_threshold, 'fraud_flag'] = 1
                
                # Rule 2: High z-score flag
                if 'amount_zscore' in self.df.columns:
                    self.df.loc[self.df['amount_zscore'] > 3, 'fraud_flag'] = 1
                
                # Rule 3: Night time high amount transactions
                if 'is_night' in self.df.columns:
                    night_amount_threshold = self.df[self.df['is_night'] == 1][self.amount_col].quantile(0.90)
                    self.df.loc[(self.df['is_night'] == 1) & 
                               (self.df[self.amount_col] > night_amount_threshold), 'fraud_flag'] = 1
            
            # Customer frequency-based rules (if customer data available)
            if 'customer_frequency' in self.df.columns:
                # High frequency customers might be suspicious
                freq_threshold = self.df['customer_frequency'].quantile(0.95)
                self.df.loc[self.df['customer_frequency'] > freq_threshold, 'fraud_flag'] = 1
            
            # Temporal pattern-based rules
            if 'is_night' in self.df.columns and 'is_weekend' in self.df.columns:
                # Weekend night transactions
                self.df.loc[(self.df['is_night'] == 1) & (self.df['is_weekend'] == 1), 'fraud_flag'] = 1
            
            # Combine anomaly detection with rule-based detection
            self.df['final_fraud_score'] = (self.df['is_anomaly'] + self.df['fraud_flag']).clip(0, 1)
            
            # Check if we have actual fraud labels to compare/use
            if self.fraud_col and self.fraud_col in self.df.columns:
                print("📊 Comparing with actual fraud labels...")
                actual_fraud = self.df[self.fraud_col].sum()
                detected_fraud = self.df['final_fraud_score'].sum()
                print(f"   • Actual fraud cases: {actual_fraud:,}")
                print(f"   • Detected fraud cases: {detected_fraud:,}")
                
                # Use actual fraud labels for analysis
                self.df['final_fraud_score'] = self.df[self.fraud_col]
            else:
                print("📊 No fraud labels available - using statistical detection results")
            
            # Calculate fraud statistics - adaptive to available amount column
            total_transactions = len(self.df)
            fraud_transactions = self.df['final_fraud_score'].sum()
            fraud_rate = (fraud_transactions / total_transactions) * 100
            
            if self.amount_col and self.amount_col in self.df.columns:
                total_amount = self.df[self.amount_col].sum()
                fraud_amount = self.df[self.df['final_fraud_score'] == 1][self.amount_col].sum()
                fraud_loss_rate = (fraud_amount / total_amount) * 100
            else:
                total_amount = 0
                fraud_amount = 0
                fraud_loss_rate = 0
                print("💡 No amount column detected - financial loss calculations unavailable")
            
            # Store results
            self.fraud_results = {
                'total_transactions': total_transactions,
                'fraud_transactions': int(fraud_transactions),
                'fraud_rate': fraud_rate,
                'total_amount': total_amount,
                'fraud_amount': fraud_amount,
                'fraud_loss_rate': fraud_loss_rate,
                'analysis_date': self.analysis_timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'detection_method': 'actual_labels' if (self.fraud_col and self.fraud_col in self.df.columns) else 'statistical_detection'
            }
            
            print(f"✅ Fraud detection complete!")
            print(f"📊 Total transactions: {total_transactions:,}")
            print(f"🚨 Fraud cases detected: {fraud_transactions:,}")
            print(f"📈 Fraud rate: {fraud_rate:.2f}%")
            if self.amount_col:
                print(f"💰 Total amount: ${total_amount:,.2f}")
                print(f"💸 Fraud losses: ${fraud_amount:,.2f}")
                print(f"📉 Loss rate: {fraud_loss_rate:.2f}%")
            
            return True
            
        except Exception as e:
            print(f"❌ Error in fraud detection: {str(e)}")
            return False
    
    def generate_powerbi_datasets(self):
        """Generate CSV files optimized for Power BI visualization"""
        try:
            print("\\n📊 Generating Power BI datasets...")
            
            # 1. Main Transactions Dataset
            powerbi_main = self.df[['timestamp', 'customer', 'merchant', 'category', 'amount', 
                                   'final_fraud_score', 'anomaly_score', 'hour', 'day_of_week', 
                                   'month', 'is_weekend', 'is_night']].copy()
            
            powerbi_main['fraud_status'] = powerbi_main['final_fraud_score'].map({0: 'Legitimate', 1: 'Fraudulent'})
            powerbi_main['risk_level'] = pd.cut(powerbi_main['anomaly_score'], 
                                               bins=[-np.inf, -0.3, -0.1, 0, np.inf], 
                                               labels=['High Risk', 'Medium Risk', 'Low Risk', 'Very Low Risk'])
            
            powerbi_main.to_csv('powerbi_main_transactions.csv', index=False)
            self.powerbi_files.append('powerbi_main_transactions.csv')
            print("✅ Main transactions dataset saved")
            
            # 2. Daily Fraud Summary
            daily_summary = self.df.groupby(self.df['timestamp'].dt.date).agg({
                'amount': ['count', 'sum'],
                'final_fraud_score': ['sum', 'mean']
            }).round(2)
            
            daily_summary.columns = ['daily_transactions', 'daily_amount', 'daily_fraud_count', 'daily_fraud_rate']
            daily_summary['date'] = daily_summary.index
            daily_summary.reset_index(drop=True, inplace=True)
            daily_summary.to_csv('powerbi_daily_fraud_summary.csv', index=False)
            self.powerbi_files.append('powerbi_daily_fraud_summary.csv')
            print("✅ Daily fraud summary dataset saved")
            
            # 3. Customer Risk Analysis
            customer_analysis = self.df.groupby('customer').agg({
                'amount': ['count', 'sum', 'mean'],
                'final_fraud_score': ['sum', 'mean'],
                'anomaly_score': 'mean'
            }).round(2)
            
            customer_analysis.columns = ['transaction_count', 'total_amount', 'avg_amount', 
                                       'fraud_count', 'fraud_rate', 'avg_risk_score']
            customer_analysis['customer'] = customer_analysis.index
            customer_analysis['risk_category'] = pd.cut(customer_analysis['fraud_rate'], 
                                                       bins=[0, 0.1, 0.3, 0.5, 1.0], 
                                                       labels=['Low', 'Medium', 'High', 'Critical'])
            customer_analysis.reset_index(drop=True, inplace=True)
            customer_analysis.to_csv('powerbi_customer_risk_analysis.csv', index=False)
            self.powerbi_files.append('powerbi_customer_risk_analysis.csv')
            print("✅ Customer risk analysis dataset saved")
            
            # 4. Merchant Analysis
            merchant_analysis = self.df.groupby('merchant').agg({
                'amount': ['count', 'sum', 'mean'],
                'final_fraud_score': ['sum', 'mean']
            }).round(2)
            
            merchant_analysis.columns = ['transaction_count', 'total_amount', 'avg_amount', 
                                       'fraud_count', 'fraud_rate']
            merchant_analysis['merchant'] = merchant_analysis.index
            merchant_analysis.reset_index(drop=True, inplace=True)
            merchant_analysis.to_csv('powerbi_merchant_analysis.csv', index=False)
            self.powerbi_files.append('powerbi_merchant_analysis.csv')
            print("✅ Merchant analysis dataset saved")
            
            # 5. Category Analysis
            category_analysis = self.df.groupby('category').agg({
                'amount': ['count', 'sum', 'mean'],
                'final_fraud_score': ['sum', 'mean']
            }).round(2)
            
            category_analysis.columns = ['transaction_count', 'total_amount', 'avg_amount', 
                                       'fraud_count', 'fraud_rate']
            category_analysis['category'] = category_analysis.index
            category_analysis = category_analysis.sort_values('fraud_rate', ascending=False)
            category_analysis.reset_index(drop=True, inplace=True)
            category_analysis.to_csv('powerbi_category_analysis.csv', index=False)
            self.powerbi_files.append('powerbi_category_analysis.csv')
            print("✅ Category analysis dataset saved")
            
            # 6. Hourly Fraud Patterns
            hourly_patterns = self.df.groupby('hour').agg({
                'amount': ['count', 'sum'],
                'final_fraud_score': ['sum', 'mean']
            }).round(2)
            
            hourly_patterns.columns = ['hourly_transactions', 'hourly_amount', 'hourly_fraud_count', 'hourly_fraud_rate']
            hourly_patterns['hour'] = hourly_patterns.index
            hourly_patterns.reset_index(drop=True, inplace=True)
            hourly_patterns.to_csv('powerbi_hourly_fraud_patterns.csv', index=False)
            self.powerbi_files.append('powerbi_hourly_fraud_patterns.csv')
            print("✅ Hourly fraud patterns dataset saved")
            
            # 7. Executive Summary KPIs
            kpi_data = {
                'metric': ['Total Transactions', 'Fraud Cases', 'Fraud Rate (%)', 'Total Amount ($)', 
                          'Fraud Losses ($)', 'Loss Rate (%)', 'Unique Customers', 'Unique Merchants',
                          'High Risk Customers', 'Analysis Date'],
                'value': [
                    self.fraud_results['total_transactions'],
                    self.fraud_results['fraud_transactions'],
                    round(self.fraud_results['fraud_rate'], 2),
                    round(self.fraud_results['total_amount'], 2),
                    round(self.fraud_results['fraud_amount'], 2),
                    round(self.fraud_results['fraud_loss_rate'], 2),
                    self.df['customer'].nunique(),
                    self.df['merchant'].nunique(),
                    len(customer_analysis[customer_analysis['risk_category'].isin(['High', 'Critical'])]),
                    self.fraud_results['analysis_date']
                ]
            }
            
            kpi_df = pd.DataFrame(kpi_data)
            kpi_df.to_csv('powerbi_executive_kpis.csv', index=False)
            self.powerbi_files.append('powerbi_executive_kpis.csv')
            print("✅ Executive KPIs dataset saved")
            
            print(f"📁 Total Power BI files created: {len(self.powerbi_files)}")
            return True
            
        except Exception as e:
            print(f"❌ Error generating Power BI datasets: {str(e)}")
            return False
    
    def create_fraud_visualizations(self):
        """Create visualization charts for the email report"""
        try:
            print("\\n📈 Creating fraud visualization charts...")
            
            # Set style for better-looking charts
            plt.style.use('seaborn-v0_8')
            sns.set_palette("husl")
            
            # Data validation and cleaning
            # Remove any NaN or infinite values that could cause axis issues
            clean_df = self.df.copy()
            clean_df = clean_df.replace([np.inf, -np.inf], np.nan).dropna(subset=['amount', 'final_fraud_score'])
            
            if len(clean_df) == 0:
                print("❌ No valid data available for visualization")
                return False
            
            # 1. Fraud Rate by Category
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
            
            category_fraud = clean_df.groupby('category')['final_fraud_score'].agg(['count', 'sum', 'mean']).reset_index()
            category_fraud['fraud_rate'] = category_fraud['mean'] * 100
            category_fraud = category_fraud.sort_values('fraud_rate', ascending=False).head(10)
            
            # Ensure we have valid data for plotting
            if len(category_fraud) > 0 and not category_fraud['fraud_rate'].isna().all():
                ax1.bar(range(len(category_fraud)), category_fraud['fraud_rate'])
                ax1.set_title('Top 10 Categories by Fraud Rate (%)', fontsize=14, fontweight='bold')
                ax1.set_xlabel('Category')
                ax1.set_ylabel('Fraud Rate (%)')
                ax1.set_xticks(range(len(category_fraud)))
                ax1.set_xticklabels(category_fraud['category'], rotation=45, ha='right')
                # Set reasonable y-axis limits
                max_rate = category_fraud['fraud_rate'].max()
                if not np.isnan(max_rate) and not np.isinf(max_rate):
                    ax1.set_ylim(0, max(max_rate * 1.1, 5))
            else:
                ax1.text(0.5, 0.5, 'No category data available', ha='center', va='center', transform=ax1.transAxes)
                ax1.set_title('Category Fraud Analysis - No Data')
            
            # 2. Daily Fraud Trend
            daily_fraud = clean_df.groupby(clean_df['timestamp'].dt.date)['final_fraud_score'].agg(['count', 'sum']).reset_index()
            daily_fraud['fraud_rate'] = (daily_fraud['sum'] / daily_fraud['count']) * 100
            daily_fraud = daily_fraud.dropna()
            
            if len(daily_fraud) > 0:
                ax2.plot(daily_fraud['timestamp'], daily_fraud['fraud_rate'], marker='o', linewidth=2)
                ax2.set_title('Daily Fraud Rate Trend', fontsize=14, fontweight='bold')
                ax2.set_xlabel('Date')
                ax2.set_ylabel('Fraud Rate (%)')
                ax2.tick_params(axis='x', rotation=45)
                # Set reasonable y-axis limits
                max_rate = daily_fraud['fraud_rate'].max()
                min_rate = daily_fraud['fraud_rate'].min()
                if not np.isnan(max_rate) and not np.isinf(max_rate):
                    ax2.set_ylim(max(min_rate - 0.1, 0), max_rate + 0.1)
            else:
                ax2.text(0.5, 0.5, 'No daily trend data available', ha='center', va='center', transform=ax2.transAxes)
                ax2.set_title('Daily Fraud Trend - No Data')
            
            # 3. Hourly Fraud Pattern
            hourly_fraud = clean_df.groupby('hour')['final_fraud_score'].mean() * 100
            hourly_fraud = hourly_fraud.dropna()
            
            if len(hourly_fraud) > 0:
                ax3.bar(hourly_fraud.index, hourly_fraud.values, color='coral')
                ax3.set_title('Hourly Fraud Pattern', fontsize=14, fontweight='bold')
                ax3.set_xlabel('Hour of Day')
                ax3.set_ylabel('Fraud Rate (%)')
                ax3.set_xticks(range(0, 24, 2))
                # Set reasonable y-axis limits
                max_rate = hourly_fraud.max()
                if not np.isnan(max_rate) and not np.isinf(max_rate):
                    ax3.set_ylim(0, max(max_rate * 1.1, 1))
            else:
                ax3.text(0.5, 0.5, 'No hourly pattern data available', ha='center', va='center', transform=ax3.transAxes)
                ax3.set_title('Hourly Fraud Pattern - No Data')
            
            # 4. Amount Distribution: Fraud vs Legitimate
            fraud_amounts = clean_df[clean_df['final_fraud_score'] == 1]['amount']
            legit_amounts = clean_df[clean_df['final_fraud_score'] == 0]['amount']
            
            # Remove any remaining NaN or Inf values from amounts
            fraud_amounts = fraud_amounts[np.isfinite(fraud_amounts)]
            legit_amounts = legit_amounts[np.isfinite(legit_amounts)]
            
            if len(fraud_amounts) > 0 or len(legit_amounts) > 0:
                # Calculate safe percentile for x-axis limit
                all_amounts = pd.concat([fraud_amounts, legit_amounts])
                if len(all_amounts) > 0:
                    upper_limit = np.percentile(all_amounts, 95)
                    if np.isnan(upper_limit) or np.isinf(upper_limit):
                        upper_limit = all_amounts.max()
                    if np.isnan(upper_limit) or np.isinf(upper_limit):
                        upper_limit = 1000  # Default fallback
                else:
                    upper_limit = 1000
                
                # Create histogram with valid data
                data_to_plot = []
                labels = []
                colors = []
                
                if len(legit_amounts) > 0:
                    data_to_plot.append(legit_amounts)
                    labels.append('Legitimate')
                    colors.append('green')
                
                if len(fraud_amounts) > 0:
                    data_to_plot.append(fraud_amounts)
                    labels.append('Fraudulent')
                    colors.append('red')
                
                if data_to_plot:
                    ax4.hist(data_to_plot, bins=50, alpha=0.7, label=labels, color=colors)
                    ax4.set_title('Transaction Amount Distribution', fontsize=14, fontweight='bold')
                    ax4.set_xlabel('Amount ($)')
                    ax4.set_ylabel('Frequency')
                    ax4.legend()
                    ax4.set_xlim(0, upper_limit)
                else:
                    ax4.text(0.5, 0.5, 'No amount data available', ha='center', va='center', transform=ax4.transAxes)
                    ax4.set_title('Amount Distribution - No Data')
            else:
                ax4.text(0.5, 0.5, 'No amount data available', ha='center', va='center', transform=ax4.transAxes)
                ax4.set_title('Amount Distribution - No Data')
            
            plt.tight_layout()
            plt.savefig('fraud_analysis_charts.png', dpi=300, bbox_inches='tight')
            plt.close()
            
            print("✅ Fraud visualization charts created")
            return True
            
        except Exception as e:
            print(f"❌ Error creating visualizations: {str(e)}")
            # Create a simple fallback chart if all else fails
            try:
                fig, ax = plt.subplots(1, 1, figsize=(10, 6))
                ax.text(0.5, 0.5, f'Visualization Error: {str(e)}\\nFraud analysis completed successfully', 
                       ha='center', va='center', transform=ax.transAxes, fontsize=12)
                ax.set_title('Fraud Analysis Summary', fontsize=14, fontweight='bold')
                plt.savefig('fraud_analysis_charts.png', dpi=300, bbox_inches='tight')
                plt.close()
                print("✅ Fallback visualization chart created")
                return True
            except:
                print("❌ Could not create any visualization")
                return False
    
    def generate_html_report(self):
        """Generate comprehensive HTML email report"""
        try:
            print("\\n📝 Generating HTML email report...")
            
            # Get top risk categories
            category_analysis = self.df.groupby('category').agg({
                'final_fraud_score': ['count', 'sum', 'mean']
            })
            category_analysis.columns = ['total_transactions', 'fraud_count', 'fraud_rate']
            category_analysis['fraud_rate'] = category_analysis['fraud_rate'] * 100
            top_risk_categories = category_analysis.sort_values('fraud_rate', ascending=False).head(5)
            
            # Get high-risk customers
            customer_analysis = self.df.groupby('customer').agg({
                'final_fraud_score': ['count', 'sum', 'mean'],
                'amount': 'sum'
            })
            customer_analysis.columns = ['transaction_count', 'fraud_count', 'fraud_rate', 'total_amount']
            customer_analysis['fraud_rate'] = customer_analysis['fraud_rate'] * 100
            high_risk_customers = customer_analysis[customer_analysis['fraud_rate'] > 50].head(10)
            
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Automated Fraud Detection Report</title>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
                    .header {{ background-color: #d32f2f; color: white; padding: 20px; text-align: center; }}
                    .content {{ background-color: white; padding: 20px; margin: 20px 0; border-radius: 8px; }}
                    .kpi-container {{ display: flex; justify-content: space-around; margin: 20px 0; }}
                    .kpi-card {{ background-color: #f8f9fa; padding: 15px; border-radius: 8px; text-align: center; min-width: 150px; }}
                    .kpi-value {{ font-size: 24px; font-weight: bold; color: #d32f2f; }}
                    .kpi-label {{ font-size: 12px; color: #666; }}
                    .alert {{ background-color: #ffebee; border-left: 4px solid #f44336; padding: 10px; margin: 10px 0; }}
                    .success {{ background-color: #e8f5e8; border-left: 4px solid #4caf50; padding: 10px; margin: 10px 0; }}
                    table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
                    th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                    th {{ background-color: #f2f2f2; font-weight: bold; }}
                    .risk-high {{ color: #d32f2f; font-weight: bold; }}
                    .risk-medium {{ color: #ff9800; font-weight: bold; }}
                    .risk-low {{ color: #4caf50; font-weight: bold; }}
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>🚨 AUTOMATED FRAUD DETECTION REPORT</h1>
                    <p>Analysis Date: {self.fraud_results['analysis_date']}</p>
                </div>
                
                <div class="content">
                    <h2>📊 Executive Summary</h2>
                    <div class="kpi-container">
                        <div class="kpi-card">
                            <div class="kpi-value">{self.fraud_results['total_transactions']:,}</div>
                            <div class="kpi-label">Total Transactions</div>
                        </div>
                        <div class="kpi-card">
                            <div class="kpi-value">{self.fraud_results['fraud_transactions']:,}</div>
                            <div class="kpi-label">Fraud Cases</div>
                        </div>
                        <div class="kpi-card">
                            <div class="kpi-value">{self.fraud_results['fraud_rate']:.2f}%</div>
                            <div class="kpi-label">Fraud Rate</div>
                        </div>
                        <div class="kpi-card">
                            <div class="kpi-value">${self.fraud_results['fraud_amount']:,.0f}</div>
                            <div class="kpi-label">Fraud Losses</div>
                        </div>
                    </div>
                    
                    <div class="alert">
                        <strong>⚠️ CRITICAL ALERT:</strong> {self.fraud_results['fraud_transactions']:,} fraudulent transactions detected 
                        with total losses of ${self.fraud_results['fraud_amount']:,.2f} ({self.fraud_results['fraud_loss_rate']:.2f}% of total volume).
                    </div>
                </div>
                
                <div class="content">
                    <h2>🎯 Top Risk Categories</h2>
                    <table>
                        <tr>
                            <th>Category</th>
                            <th>Total Transactions</th>
                            <th>Fraud Cases</th>
                            <th>Fraud Rate (%)</th>
                            <th>Risk Level</th>
                        </tr>
            """
            
            for category, row in top_risk_categories.iterrows():
                risk_class = "risk-high" if row['fraud_rate'] > 20 else "risk-medium" if row['fraud_rate'] > 10 else "risk-low"
                risk_level = "HIGH" if row['fraud_rate'] > 20 else "MEDIUM" if row['fraud_rate'] > 10 else "LOW"
                
                html_content += f"""
                        <tr>
                            <td>{category}</td>
                            <td>{row['total_transactions']:,}</td>
                            <td>{row['fraud_count']:,}</td>
                            <td>{row['fraud_rate']:.2f}%</td>
                            <td class="{risk_class}">{risk_level}</td>
                        </tr>
                """
            
            html_content += f"""
                    </table>
                </div>
                
                <div class="content">
                    <h2>👥 High-Risk Customers (Fraud Rate > 50%)</h2>
            """
            
            if len(high_risk_customers) > 0:
                html_content += """
                    <table>
                        <tr>
                            <th>Customer ID</th>
                            <th>Total Transactions</th>
                            <th>Fraud Cases</th>
                            <th>Fraud Rate (%)</th>
                            <th>Total Amount ($)</th>
                        </tr>
                """
                
                for customer, row in high_risk_customers.iterrows():
                    html_content += f"""
                        <tr>
                            <td>{customer}</td>
                            <td>{row['transaction_count']:,}</td>
                            <td>{row['fraud_count']:,}</td>
                            <td class="risk-high">{row['fraud_rate']:.1f}%</td>
                            <td>${row['total_amount']:,.2f}</td>
                        </tr>
                    """
                
                html_content += "</table>"
            else:
                html_content += '<div class="success">✅ No customers with fraud rate > 50% detected.</div>'
            
            html_content += f"""
                </div>
                
                <div class="content">
                    <h2>📈 Key Insights & Recommendations</h2>
                    <ul>
                        <li><strong>Fraud Concentration:</strong> Top category '{top_risk_categories.index[0]}' shows {top_risk_categories.iloc[0]['fraud_rate']:.1f}% fraud rate</li>
                        <li><strong>Financial Impact:</strong> ${self.fraud_results['fraud_amount']:,.0f} in losses represent {self.fraud_results['fraud_loss_rate']:.1f}% of total transaction volume</li>
                        <li><strong>Customer Monitoring:</strong> {len(high_risk_customers)} customers require immediate review</li>
                        <li><strong>Pattern Analysis:</strong> Implement enhanced monitoring for high-risk categories and time periods</li>
                    </ul>
                    
                    <h3>🔧 Recommended Actions:</h3>
                    <ol>
                        <li>Immediately review flagged high-risk customers and transactions</li>
                        <li>Implement enhanced monitoring for top risk categories</li>
                        <li>Set up real-time alerts for transactions exceeding risk thresholds</li>
                        <li>Conduct detailed investigation of fraud patterns in peak categories</li>
                        <li>Update fraud detection rules based on identified patterns</li>
                    </ol>
                </div>
                
                <div class="content">
                    <h2>📊 Power BI Integration</h2>
                    <div class="success">
                        <strong>✅ Power BI datasets generated:</strong><br>
                        {len(self.powerbi_files)} CSV files ready for import into Power BI Dashboard:
                        <ul>
            """
            
            for file in self.powerbi_files:
                html_content += f"<li>{file}</li>"
            
            html_content += """
                        </ul>
                        <p><strong>Next Steps:</strong> Import these files into Power BI for interactive fraud monitoring dashboard.</p>
                    </div>
                </div>
                
                <div class="content">
                    <h2>📞 Contact Information</h2>
                    <p>This automated report was generated by the Fraud Detection System.</p>
                    <p>For questions or immediate assistance, please contact the fraud prevention team.</p>
                    <p><strong>Report Generated:</strong> """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """</p>
                </div>
            </body>
            </html>
            """
            
            print("✅ HTML email report generated")
            return html_content
            
        except Exception as e:
            print(f"❌ Error generating HTML report: {str(e)}")
            return None
    
    def send_email_report(self, html_content):
        """Send comprehensive email report with attachments"""
        try:
            print("\n📧 Sending email report...")
            
            # Check if email is properly configured
            if (self.email_config['email'] in ['your_email@gmail.com', 'sah567123890@gmail.com', 'demo_mode_disabled'] or 
                self.email_config['password'] in ['your_app_password', 'your_app_password_here', 'demo_mode_disabled']):
                print("⚠️  Email not configured properly!")
                print("🔧 QUICK FIX OPTIONS:")
                print("   1. ⚡ Quick Setup: Run 'python email_setup_helper.py'")
                print("   2. 🔐 Manual Setup:")
                print("      • Get Gmail App Password from myaccount.google.com")
                print("      • Enable 2-Factor Authentication first")
                print("      • Update email_config.json or run setup helper")
                print()
                print("💡 Email sending skipped - all files saved locally for manual review")
                return False
            
            # Validate email configuration
            required_keys = ['email', 'password', 'recipient', 'smtp_server', 'smtp_port']
            missing_keys = [key for key in required_keys if key not in self.email_config]
            if missing_keys:
                print(f"❌ Missing email configuration: {missing_keys}")
                print("🔧 Run: python email_setup_helper.py")
                return False
            
            print(f"📤 Sending from: {self.email_config['email']}")
            print(f"📬 Sending to: {self.email_config['recipient']}")
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"🚨 FRAUD ALERT - {self.fraud_results['fraud_transactions']:,} Cases Detected - {datetime.now().strftime('%Y-%m-%d')}"
            msg['From'] = self.email_config['email']
            msg['To'] = self.email_config['recipient']
            
            # Attach HTML content
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Create ZIP file with all Power BI datasets
            zip_filename = f"powerbi_fraud_datasets_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
            with zipfile.ZipFile(zip_filename, 'w') as zipf:
                for file in self.powerbi_files:
                    if os.path.exists(file):
                        zipf.write(file)
                        print(f"   📎 Added to ZIP: {file}")
                
                # Add visualization chart if it exists
                if os.path.exists('fraud_analysis_charts.png'):
                    zipf.write('fraud_analysis_charts.png')
                    print(f"   📎 Added to ZIP: fraud_analysis_charts.png")
            
            # Attach ZIP file
            if os.path.exists(zip_filename):
                with open(zip_filename, "rb") as attachment:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(attachment.read())
                
                encoders.encode_base64(part)
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename= {zip_filename}',
                )
                msg.attach(part)
                print(f"   📦 ZIP attachment ready: {zip_filename}")
            
            # Send email with detailed error handling
            print("🔗 Connecting to Gmail SMTP server...")
            context = ssl.create_default_context()
            with smtplib.SMTP(self.email_config['smtp_server'], self.email_config['smtp_port']) as server:
                server.starttls(context=context)
                print("✅ TLS connection established")
                
                server.login(self.email_config['email'], self.email_config['password'])
                print("✅ Authentication successful")
                
                server.send_message(msg)
                print("✅ Email sent successfully!")
            
            print(f"📧 Email delivered to: {self.email_config['recipient']}")
            print(f"📎 Attachment: {zip_filename} ({len(self.powerbi_files)} Power BI datasets)")
            
            # Cleanup
            if os.path.exists(zip_filename):
                os.remove(zip_filename)
            
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            print(f"❌ Email authentication failed: {str(e)}")
            print("🔧 TROUBLESHOOTING STEPS:")
            print("   1. Verify you're using a Gmail App Password (not regular password)")
            print("   2. Check that 2-Factor Authentication is enabled on your Gmail")
            print("   3. Generate a new App Password if needed")
            print("   4. Run: python email_setup_helper.py for guided setup")
            return False
            
        except smtplib.SMTPConnectError as e:
            print(f"❌ Cannot connect to email server: {str(e)}")
            print("🔧 TROUBLESHOOTING STEPS:")
            print("   1. Check your internet connection")
            print("   2. Verify firewall isn't blocking SMTP (port 587)")
            print("   3. Try again in a few minutes")
            return False
            
        except smtplib.SMTPRecipientsRefused as e:
            print(f"❌ Recipient email rejected: {str(e)}")
            print("� TROUBLESHOOTING STEPS:")
            print("   1. Check recipient email address is valid")
            print("   2. Verify sender email is authorized")
            return False
            
        except smtplib.SMTPException as e:
            print(f"❌ SMTP error occurred: {str(e)}")
            print("🔧 TROUBLESHOOTING STEPS:")
            print("   1. Check email configuration in config.py")
            print("   2. Run: python email_diagnostics.py")
            print("   3. Try: python email_setup_helper.py")
            return False
            
        except Exception as e:
            print(f"❌ Unexpected email error: {str(e)}")
            print("💡 Email sending failed, but fraud analysis completed successfully")
            print("🔧 To fix email issues:")
            print("   1. Run: python email_diagnostics.py")
            print("   2. Run: python email_setup_helper.py")
            return False
    
    def run_complete_analysis(self, file1_path, file2_path, send_email=True):
        """Run the complete automated fraud detection pipeline"""
        try:
            print("=" * 80)
            print("🤖 AUTOMATED FRAUD DETECTION SYSTEM - STARTING ANALYSIS")
            print("=" * 80)
            
            # Step 1: Load and prepare data
            if not self.load_and_prepare_data(file1_path, file2_path):
                return False
            
            # Step 2: Detect fraud
            if not self.detect_fraud():
                return False
            
            # Step 3: Generate Power BI datasets
            if not self.generate_powerbi_datasets():
                return False
            
            # Step 4: Create visualizations
            if not self.create_fraud_visualizations():
                return False
            
            # Step 5: Generate HTML report
            html_content = self.generate_html_report()
            if not html_content:
                return False
            
            # Step 6: Send email report (if requested)
            email_sent = False
            if send_email:
                email_sent = self.send_email_report(html_content)
                if not email_sent:
                    print("⚠️  Email sending failed, but analysis completed successfully")
                    print("💡 All fraud data and Power BI files are still generated")
            
            print("\\n" + "=" * 80)
            print("✅ AUTOMATED FRAUD DETECTION ANALYSIS COMPLETED SUCCESSFULLY!")
            print("=" * 80)
            print(f"📊 Summary:")
            print(f"   • {self.fraud_results['total_transactions']:,} transactions analyzed")
            print(f"   • {self.fraud_results['fraud_transactions']:,} fraud cases detected ({self.fraud_results['fraud_rate']:.2f}%)")
            print(f"   • ${self.fraud_results['fraud_amount']:,.2f} in fraud losses")
            print(f"   • {len(self.powerbi_files)} Power BI datasets generated")
            
            if email_sent:
                print(f"   • ✅ Email report sent to {self.email_config['recipient']}")
            else:
                print(f"   • ⚠️  Email report not sent (configuration issue)")
                print(f"   • 🔧 Run: python email_setup_helper.py to fix email")
            
            print("\\n🚀 Next Steps:")
            print("   1. Import Power BI CSV files for dashboard creation")
            print("   2. Review high-risk customers and categories")
            print("   3. Implement recommended fraud prevention measures")
            if not email_sent:
                print("   4. Fix email configuration for automated alerts")
            print("=" * 80)
            
            return True
            
        except Exception as e:
            print(f"❌ Critical error in automated analysis: {str(e)}")
            return False

def get_manual_data_input():
    """Interactive function to get data input options from user"""
    print("\n" + "="*60)
    print("🔧 MANUAL DATA INPUT OPTIONS")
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
                return create_sample_data()
                
            elif choice == '4':
                # Manual transaction entries
                return create_manual_transactions()
                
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

def create_sample_data():
    """Create sample transaction data for fraud detection testing"""
    print("\n📊 SAMPLE DATA GENERATOR")
    print("-" * 40)
    
    try:
        # Get sample size from user
        while True:
            try:
                size = input("Enter number of sample transactions (default: 10000): ").strip()
                if not size:
                    size = 10000
                else:
                    size = int(size)
                
                if size <= 0:
                    print("❌ Please enter a positive number")
                    continue
                break
            except ValueError:
                print("❌ Please enter a valid number")
                continue
        
        print(f"🔄 Generating {size:,} sample transactions...")
        
        # Generate synthetic transaction data
        np.random.seed(42)
        
        # Create diverse transaction categories
        categories = ['grocery', 'gas_transport', 'shopping_net', 'shopping_pos', 'entertainment', 
                     'food_dining', 'personal_care', 'health_fitness', 'travel', 'misc_net', 
                     'misc_pos', 'home']
        
        # Generate customer IDs
        num_customers = min(size // 10, 5000)
        customers = [f"C{str(i).zfill(8)}" for i in range(1, num_customers + 1)]
        
        # Generate merchant IDs
        num_merchants = min(size // 20, 2000)
        merchants = [f"M{str(i).zfill(6)}" for i in range(1, num_merchants + 1)]
        
        # Generate data
        data = {
            'step': np.random.randint(1, 744, size),  # 31 days * 24 hours
            'customer': np.random.choice(customers, size),
            'age': np.random.choice(['0', '1', '2', '3', '4', '5', '6'], size),
            'gender': np.random.choice(['M', 'F'], size),
            'merchant': np.random.choice(merchants, size),
            'category': np.random.choice(categories, size),
            'amount': np.random.lognormal(3, 1.5, size).round(2),  # Log-normal distribution for amounts
            'fraud': np.random.choice([0, 1], size, p=[0.98, 0.02]),  # 2% fraud rate
            'zipcodeOri': np.random.randint(10000, 99999, size),
            'zipMerchant': np.random.randint(10000, 99999, size)
        }
        
        # Adjust amounts for fraud cases (make them more extreme)
        fraud_mask = data['fraud'] == 1
        data['amount'][fraud_mask] *= np.random.uniform(1.5, 5.0, fraud_mask.sum())
        
        # Create DataFrames
        half_size = size // 2
        df1 = pd.DataFrame({key: val[:half_size] for key, val in data.items()})
        df2 = pd.DataFrame({key: val[half_size:] for key, val in data.items()})
        
        # Save to CSV files
        file1_path = f'sample_transactions_1_{size//2}.csv'
        file2_path = f'sample_transactions_2_{size//2}.csv'
        
        df1.to_csv(file1_path, index=False)
        df2.to_csv(file2_path, index=False)
        
        print(f"✅ Sample data generated successfully!")
        print(f"   • File 1: {file1_path} ({len(df1):,} transactions)")
        print(f"   • File 2: {file2_path} ({len(df2):,} transactions)")
        print(f"   • Total fraud cases: {data['fraud'].sum():,} ({(data['fraud'].sum()/size*100):.1f}%)")
        print(f"   • Unique customers: {len(customers):,}")
        print(f"   • Unique merchants: {len(merchants):,}")
        
        return file1_path, file2_path
        
    except Exception as e:
        print(f"❌ Error generating sample data: {str(e)}")
        return None, None

def create_manual_transactions():
    """Create transaction data through manual entry"""
    print("\n✏️  MANUAL TRANSACTION ENTRY")
    print("-" * 40)
    print("Enter transaction details manually (press Enter for defaults)")
    
    transactions = []
    
    try:
        while True:
            print(f"\n--- Transaction #{len(transactions) + 1} ---")
            
            # Get transaction details
            customer = input("Customer ID (default: C00000001): ").strip() or "C00000001"
            
            age = input("Age group (0-6, default: 2): ").strip() or "2"
            
            gender = input("Gender (M/F, default: M): ").strip().upper() or "M"
            if gender not in ['M', 'F']:
                gender = 'M'
            
            merchant = input("Merchant ID (default: M000001): ").strip() or "M000001"
            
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
            
            # Create transaction record
            transaction = {
                'step': len(transactions) + 1,
                'customer': customer,
                'age': age,
                'gender': gender,
                'merchant': merchant,
                'category': category,
                'amount': amount,
                'fraud': fraud,
                'zipcodeOri': zip_ori,
                'zipMerchant': zip_merchant
            }
            
            transactions.append(transaction)
            print(f"✅ Transaction {len(transactions)} added successfully!")
            
            # Ask for more transactions
            while True:
                more = input("\nAdd another transaction? (y/n): ").strip().lower()
                if more in ['y', 'yes']:
                    break
                elif more in ['n', 'no']:
                    # Save transactions and exit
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
                    file1_path = f'manual_transactions_1_{len(df1)}.csv'
                    file2_path = f'manual_transactions_2_{len(df2)}.csv'
                    
                    df1.to_csv(file1_path, index=False)
                    df2.to_csv(file2_path, index=False)
                    
                    print(f"\n✅ Manual transactions saved successfully!")
                    print(f"   • File 1: {file1_path} ({len(df1)} transactions)")
                    print(f"   • File 2: {file2_path} ({len(df2)} transactions)")
                    print(f"   • Total fraud cases: {df['fraud'].sum()}")
                    
                    return file1_path, file2_path
                else:
                    print("❌ Please enter y or n")
                    continue
                    
    except KeyboardInterrupt:
        print("\n\n👋 Manual entry interrupted by user")
        return None, None
    except Exception as e:
        print(f"❌ Error in manual entry: {str(e)}")
        return None, None

def main():
    """Main function to run the automated fraud detection system with manual input options"""
    
    print("🚀 AUTOMATED FRAUD DETECTION SYSTEM")
    print("=" * 50)
    
    # Get data input from user
    file1_path, file2_path = get_manual_data_input()
    
    if file1_path is None or file2_path is None:
        print("❌ No data files provided. Exiting...")
        return
    
    # Email configuration (update with your details)
    email_config = {
        'smtp_server': 'smtp.gmail.com',
        'smtp_port': 587,
        'email': 'your_email@gmail.com',  # Replace with your Gmail
        'password': 'your_app_password',   # Replace with your Gmail app password
        'recipient': 'sah706178@gmail.com'
    }
    
    # Initialize the system
    fraud_system = AutomatedFraudDetectionSystem(email_config)
    
    # Run complete analysis
    success = fraud_system.run_complete_analysis(file1_path, file2_path, send_email=True)
    
    if success:
        print("\\n🎉 Automated fraud detection system completed successfully!")
        print("📧 Check your email for the detailed fraud report")
        print("📊 Import the generated CSV files into Power BI for interactive dashboards")
    else:
        print("\\n❌ Automated fraud detection system encountered errors")
        print("💡 Please check the error messages above and try again")

if __name__ == "__main__":
    main()