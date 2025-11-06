"""
Adaptive Email Sender for Fraud Reports
Works with ANY CSV structure - automatically detects columns
Run this script to send fraud report to sah706178@gmail.com
"""

import smtplib
import pandas as pd
import numpy as np
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os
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

def load_email_config():
    """Load email configuration from JSON file"""
    try:
        if os.path.exists('email_config.json'):
            with open('email_config.json', 'r') as f:
                config = json.load(f)
            return config['email'], config['password'], config['recipient']
        else:
            return None, None, None
    except Exception:
        return None, None, None

def send_fraud_report_email(csv_file='bs140513_032310.csv', sender_email=None, sender_password=None):
    """
    Send adaptive fraud report to sah706178@gmail.com
    Works with ANY CSV structure - automatically detects columns
    
    Args:
        csv_file: Path to CSV file (defaults to bs140513_032310.csv)
        sender_email: Gmail address (auto-loaded from config if not provided)
        sender_password: Gmail App Password (auto-loaded from config if not provided)
    """
    
    # Load email config if not provided
    if not sender_email or not sender_password:
        config_email, config_password, recipient_email = load_email_config()
        sender_email = sender_email or config_email
        sender_password = sender_password or config_password
        recipient_email = recipient_email or "sah706178@gmail.com"
    else:
        recipient_email = "sah706178@gmail.com"
    
    if not sender_email or not sender_password:
        print("❌ Email credentials not found. Please provide or configure email_config.json")
        return False
    
    try:
        print("📊 Generating adaptive fraud report...")
        print(f"📁 Loading file: {csv_file}")
        
        # Load and analyze data
        df = pd.read_csv(csv_file)
        
        print(f"\n🔍 AUTO-DETECTING COLUMN STRUCTURE...")
        
        # Auto-detect columns
        fraud_col = detect_fraud_column(df)
        amount_col = detect_amount_column(df)
        customer_col = detect_customer_column(df)
        category_col = detect_category_column(df)
        
        print(f"\n📊 Column Mapping Results:")
        print(f"   • Fraud indicator: {fraud_col or 'Statistical detection'}")
        print(f"   • Amount field: {amount_col or 'None found'}")
        print(f"   • Customer field: {customer_col or 'None found'}")
        print(f"   • Category field: {category_col or 'None found'}")
        
        # Create fraud indicators if no fraud column exists
        if fraud_col is None:
            df['fraud'] = create_statistical_fraud_indicators(df, amount_col)
            fraud_col = 'fraud'
        
        # Clean string columns if they exist
        for col in df.columns:
            if df[col].dtype == 'object':
                df[col] = df[col].astype(str).str.strip("'")
        
        # Basic statistics
        total_transactions = len(df)
        fraud_transactions = df[fraud_col].sum()
        fraud_rate = (fraud_transactions / total_transactions) * 100
        
        # Amount analysis (if amount column exists)
        total_fraud_amount = 0
        avg_fraud_amount = 0
        if amount_col:
            fraud_df = df[df[fraud_col] == 1]
            total_fraud_amount = fraud_df[amount_col].sum()
            avg_fraud_amount = fraud_df[amount_col].mean()
        
        # Top fraud categories (if category column exists)
        top_categories = None
        if category_col:
            fraud_df = df[df[fraud_col] == 1]
            top_categories = fraud_df[category_col].value_counts().head(5)
        
        # Top risky customers (if customer column exists)
        top_customers = None
        if customer_col:
            fraud_df = df[df[fraud_col] == 1]
            top_customers = fraud_df[customer_col].value_counts().head(5)
        
        print("📧 Creating adaptive email content...")
        
        # Create email content
        subject = f"🚨 FRAUD ALERT: Adaptive Report - {datetime.now().strftime('%Y-%m-%d %H:%M')} - {fraud_rate:.1f}% Fraud Rate"
        
        # HTML email body with adaptive content
        html_body = f"""
        <html>
        <body style="font-family: Arial, sans-serif;">
            <div style="background-color: #f8d7da; padding: 20px; border-radius: 8px; margin-bottom: 20px;">
                <h1 style="color: #721c24;">🚨 ADAPTIVE FRAUD ALERT</h1>
                <p><strong>Report Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p><strong>Data Source:</strong> {csv_file}</p>
                <p><strong>Analysis Type:</strong> {'Statistical Detection' if fraud_col == 'fraud' else 'Column-Based Detection'}</p>
            </div>
            
            <h2>📊 Executive Summary</h2>
            <ul>
                <li><strong>Total Transactions:</strong> {total_transactions:,}</li>
                <li><strong>Fraudulent Transactions:</strong> {fraud_transactions:,}</li>
                <li><strong>Fraud Rate:</strong> <span style="color: red; font-size: 18px;">{fraud_rate:.2f}%</span></li>
        """
        
        if amount_col:
            html_body += f"""
                <li><strong>Total Fraud Losses:</strong> <span style="color: red; font-size: 18px;">${total_fraud_amount:,.2f}</span></li>
                <li><strong>Average Fraud Amount:</strong> ${avg_fraud_amount:.2f}</li>
            """
        
        html_body += """
            </ul>
            
            <h2>🔍 Column Detection Results</h2>
            <ul>
        """
        
        html_body += f"<li><strong>Fraud Detection:</strong> {fraud_col or 'Statistical anomaly detection'}</li>"
        if amount_col:
            html_body += f"<li><strong>Amount Field:</strong> {amount_col}</li>"
        if customer_col:
            html_body += f"<li><strong>Customer Field:</strong> {customer_col}</li>"
        if category_col:
            html_body += f"<li><strong>Category Field:</strong> {category_col}</li>"
        
        html_body += "</ul>"
        
        # Add category analysis if available
        if top_categories is not None:
            html_body += """
                <h2>🎯 Top Fraud Categories</h2>
                <ol>
            """
            for category, count in top_categories.items():
                html_body += f"<li>{category}: {count:,} fraud cases</li>"
            html_body += "</ol>"
        
        # Add customer analysis if available
        if top_customers is not None:
            html_body += """
                <h2>⚠️ High-Risk Customers</h2>
                <ol>
            """
            for customer, count in top_customers.items():
                if customer_col:
                    customer_total = len(df[df[customer_col] == customer])
                    fraud_rate_cust = (count / customer_total) * 100
                    html_body += f"<li>{customer}: {count}/{customer_total} transactions ({fraud_rate_cust:.1f}% fraud rate)</li>"
            html_body += "</ol>"
        
        # Risk assessment based on fraud rate
        risk_level = "CRITICAL" if fraud_rate > 5 else "HIGH" if fraud_rate > 2 else "MODERATE" if fraud_rate > 1 else "LOW"
        risk_color = "#dc3545" if fraud_rate > 5 else "#fd7e14" if fraud_rate > 2 else "#ffc107" if fraud_rate > 1 else "#28a745"
        
        html_body += f"""
            <div style="background-color: #fff3cd; padding: 15px; border-radius: 8px; margin: 20px 0;">
                <h2 style="color: {risk_color};">🚨 RISK LEVEL: {risk_level}</h2>
                <ul>
        """
        
        if fraud_rate > 5:
            html_body += "<li><strong>IMMEDIATE ACTION:</strong> Fraud rate exceeds 5% - emergency response required</li>"
        if amount_col and fraud_rate > 2:
            q95 = df[amount_col].quantile(0.95)
            html_body += f"<li>Monitor transactions above ${q95:.2f} (95th percentile)</li>"
        if customer_col and top_customers is not None:
            html_body += "<li>Block or review customers with >50% fraud rate</li>"
        if category_col and top_categories is not None:
            html_body += f"<li>Enhanced screening for {top_categories.index[0]} category</li>"
        
        html_body += """
                    <li>Implement real-time fraud monitoring</li>
                </ul>
            </div>
        """
        
        # Business impact
        if amount_col:
            html_body += f"""
                <p><strong>📈 Business Impact:</strong></p>
                <ul>
                    <li>Current Loss: ${total_fraud_amount:,.2f}</li>
                    <li>Monthly Risk Estimate: ${total_fraud_amount * 4:,.2f}</li>
                    <li>Annual Risk Exposure: ${total_fraud_amount * 48:,.2f}</li>
                </ul>
            """
        
        html_body += f"""
            <div style="background-color: #d1ecf1; padding: 15px; border-radius: 8px; margin: 20px 0;">
                <h3>✅ Adaptive Analysis Features</h3>
                <ul>
                    <li>Works with ANY CSV structure</li>
                    <li>Auto-detects fraud, amount, customer, category columns</li>
                    <li>Statistical fallbacks when columns not found</li>
                    <li>No manual configuration required</li>
                </ul>
            </div>
            
            <hr>
            <p style="color: #666; font-size: 12px;">
                Adaptive Fraud Detection System | File: {csv_file} | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            </p>
        </body>
        </html>
        """
        
        # Create email message
        msg = MIMEMultipart('alternative')
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg['Subject'] = subject
        
        # Attach HTML content
        html_part = MIMEText(html_body, 'html')
        msg.attach(html_part)
        
        print("📤 Sending adaptive fraud report email...")
        
        # Send email
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, [recipient_email], msg.as_string())
        server.quit()
        
        print(f"✅ Adaptive fraud report sent successfully to {recipient_email}")
        print(f"📊 Summary: {fraud_rate:.2f}% fraud rate from {csv_file}")
        if amount_col:
            print(f"💰 Financial Impact: ${total_fraud_amount:,.2f} total losses")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def main():
    """Main function with adaptive instructions"""
    print("="*70)
    print("ADAPTIVE FRAUD REPORT EMAIL SENDER")
    print("="*70)
    print("✨ Works with ANY CSV structure - automatically detects columns!")
    
    # Try to load configuration
    sender_email, sender_password, recipient_email = load_email_config()
    
    if sender_email and sender_password:
        print(f"\n✅ Email configuration loaded for: {sender_email}")
        print(f"📧 Will send to: {recipient_email}")
        
        # Ask for CSV file
        csv_file = input("\n📁 Enter CSV file path (or press Enter for default): ").strip()
        if not csv_file:
            csv_file = 'bs140513_032310.csv'
        
        print(f"\n� Sending adaptive fraud report for: {csv_file}")
        success = send_fraud_report_email(csv_file)
        
        if success:
            print("\n🎉 SUCCESS! Adaptive fraud report sent!")
        else:
            print("\n❌ Failed to send report. Check the error above.")
    else:
        print("\n❌ Email configuration not found!")
        print("\n🔐 Setup Required:")
        print("1. Create email_config.json with your Gmail credentials")
        print("2. Or set GMAIL_USER and GMAIL_PASSWORD environment variables")
        print("3. Use Gmail App Password (not regular password)")
        
        print("\n� Manual Usage:")
        print("send_fraud_report_email('file.csv', 'your_email@gmail.com', 'app_password')")
    
    print(f"\n📋 Features:")
    print(f"   • ✅ Works with ANY CSV structure")
    print(f"   • ✅ Auto-detects fraud, amount, customer, category columns")
    print(f"   • ✅ Statistical fallbacks when columns not found")
    print(f"   • ✅ Professional HTML email reports")
    print(f"   • ✅ Adaptive risk assessment")

if __name__ == "__main__":
    main()