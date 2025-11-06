import smtplib
import pandas as pd
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from datetime import datetime
import tempfile
import io

class FraudReportEmailer:
    def __init__(self, sender_email, sender_password, recipient_email="sah706178@gmail.com"):
        """
        Initialize the email sender for fraud reports
        
        Args:
            sender_email (str): Gmail address to send from
            sender_password (str): App password for Gmail account
            recipient_email (str): Email to send reports to
        """
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.recipient_email = recipient_email
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        
    def generate_fraud_report(self):
        """Generate the fraud report data"""
        print("Generating fraud report data...")
        
        # Load and clean data
        df = pd.read_csv('bs140513_032310.csv')
        
        # Clean the data by removing quotes
        for col in ['customer', 'age', 'gender', 'zipcodeOri', 'merchant', 'zipMerchant', 'category']:
            df[col] = df[col].str.strip("'")
        
        # Convert age to numeric
        df['age'] = pd.to_numeric(df['age'], errors='coerce')
        
        # Generate report data
        total_transactions = len(df)
        fraud_transactions = df['fraud'].sum()
        fraud_rate = (fraud_transactions / total_transactions) * 100
        total_fraud_amount = df[df['fraud'] == 1]['amount'].sum()
        avg_fraud_amount = df[df['fraud'] == 1]['amount'].mean()
        
        fraud_df = df[df['fraud'] == 1]
        
        # Category analysis
        category_analysis = []
        for category in df['category'].unique():
            cat_data = df[df['category'] == category]
            cat_fraud = cat_data['fraud'].sum()
            cat_total = len(cat_data)
            cat_rate = (cat_fraud / cat_total) * 100 if cat_total > 0 else 0
            category_analysis.append((category, cat_fraud, cat_rate, cat_total))
        
        category_analysis.sort(key=lambda x: x[1], reverse=True)
        
        # High-risk customers
        customer_fraud = fraud_df['customer'].value_counts().head(10)
        high_risk_customers = []
        for customer, fraud_count in customer_fraud.items():
            customer_data = df[df['customer'] == customer]
            total_txns = len(customer_data)
            fraud_amount = fraud_df[fraud_df['customer'] == customer]['amount'].sum()
            fraud_rate_cust = (fraud_count / total_txns) * 100
            high_risk_customers.append((customer, fraud_count, total_txns, fraud_rate_cust, fraud_amount))
        
        # High-risk merchants
        merchant_fraud = fraud_df['merchant'].value_counts().head(10)
        high_risk_merchants = []
        for merchant, fraud_count in merchant_fraud.items():
            merchant_data = df[df['merchant'] == merchant]
            total_txns = len(merchant_data)
            fraud_rate_merch = (fraud_count / total_txns) * 100
            high_risk_merchants.append((merchant, fraud_count, total_txns, fraud_rate_merch))
        
        return {
            'total_transactions': total_transactions,
            'fraud_transactions': fraud_transactions,
            'fraud_rate': fraud_rate,
            'total_fraud_amount': total_fraud_amount,
            'avg_fraud_amount': avg_fraud_amount,
            'category_analysis': category_analysis[:5],
            'high_risk_customers': high_risk_customers,
            'high_risk_merchants': high_risk_merchants,
            'report_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    def create_html_report(self, report_data):
        """Create HTML formatted email report"""
        
        # Determine risk level
        fraud_rate = report_data['fraud_rate']
        if fraud_rate > 1.0:
            risk_level = "🔴 CRITICAL"
            risk_color = "#dc3545"
        elif fraud_rate > 0.5:
            risk_level = "🟡 HIGH"
            risk_color = "#ffc107"
        else:
            risk_level = "🟢 MODERATE"
            risk_color = "#28a745"
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f8f9fa; padding: 20px; border-radius: 8px; margin-bottom: 20px; }}
                .alert {{ background-color: #fff3cd; border: 1px solid #ffeaa7; border-radius: 4px; padding: 15px; margin: 10px 0; }}
                .critical {{ background-color: #f8d7da; border-color: #f5c6cb; }}
                .table {{ width: 100%; border-collapse: collapse; margin: 10px 0; }}
                .table th, .table td {{ border: 1px solid #dee2e6; padding: 8px; text-align: left; }}
                .table th {{ background-color: #e9ecef; }}
                .metric {{ display: inline-block; margin: 10px; padding: 15px; background-color: #f8f9fa; border-radius: 8px; }}
                .risk-level {{ color: {risk_color}; font-weight: bold; font-size: 18px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🚨 Fraud Detection Report</h1>
                <p><strong>Report Generated:</strong> {report_data['report_date']}</p>
                <p><strong>Risk Level:</strong> <span class="risk-level">{risk_level}</span></p>
            </div>
            
            <div class="alert critical">
                <h2>⚠️ IMMEDIATE ATTENTION REQUIRED</h2>
                <p>This report contains critical fraud findings that require immediate action.</p>
            </div>
            
            <h2>📊 Executive Summary</h2>
            <div style="display: flex; flex-wrap: wrap;">
                <div class="metric">
                    <h3>Total Transactions</h3>
                    <p style="font-size: 24px; margin: 0;">{report_data['total_transactions']:,}</p>
                </div>
                <div class="metric">
                    <h3>Fraudulent Transactions</h3>
                    <p style="font-size: 24px; margin: 0; color: #dc3545;">{report_data['fraud_transactions']:,}</p>
                </div>
                <div class="metric">
                    <h3>Fraud Rate</h3>
                    <p style="font-size: 24px; margin: 0; color: {risk_color};">{report_data['fraud_rate']:.2f}%</p>
                </div>
                <div class="metric">
                    <h3>Total Fraud Losses</h3>
                    <p style="font-size: 24px; margin: 0; color: #dc3545;">${report_data['total_fraud_amount']:,.2f}</p>
                </div>
            </div>
            
            <h2>🎯 High-Risk Categories</h2>
            <table class="table">
                <tr>
                    <th>Category</th>
                    <th>Fraud Cases</th>
                    <th>Fraud Rate</th>
                    <th>Total Transactions</th>
                </tr>
        """
        
        for category, fraud_count, fraud_rate_cat, total in report_data['category_analysis']:
            html += f"""
                <tr>
                    <td>{category}</td>
                    <td>{fraud_count:,}</td>
                    <td style="color: {'#dc3545' if fraud_rate_cat > 10 else '#ffc107' if fraud_rate_cat > 5 else '#28a745'};">{fraud_rate_cat:.1f}%</td>
                    <td>{total:,}</td>
                </tr>
            """
        
        html += """
            </table>
            
            <h2>⚠️ High-Risk Customers (Top 10)</h2>
            <table class="table">
                <tr>
                    <th>Customer ID</th>
                    <th>Fraud Cases</th>
                    <th>Total Transactions</th>
                    <th>Fraud Rate</th>
                    <th>Fraud Amount</th>
                </tr>
        """
        
        for customer, fraud_count, total_txns, fraud_rate_cust, fraud_amount in report_data['high_risk_customers']:
            html += f"""
                <tr>
                    <td>{customer}</td>
                    <td>{fraud_count}</td>
                    <td>{total_txns}</td>
                    <td style="color: {'#dc3545' if fraud_rate_cust > 50 else '#ffc107' if fraud_rate_cust > 20 else '#28a745'};">{fraud_rate_cust:.1f}%</td>
                    <td>${fraud_amount:,.2f}</td>
                </tr>
            """
        
        html += """
            </table>
            
            <h2>🏪 High-Risk Merchants (Top 10)</h2>
            <table class="table">
                <tr>
                    <th>Merchant ID</th>
                    <th>Fraud Cases</th>
                    <th>Total Transactions</th>
                    <th>Fraud Rate</th>
                </tr>
        """
        
        for merchant, fraud_count, total_txns, fraud_rate_merch in report_data['high_risk_merchants']:
            html += f"""
                <tr>
                    <td>{merchant}</td>
                    <td>{fraud_count:,}</td>
                    <td>{total_txns:,}</td>
                    <td style="color: {'#dc3545' if fraud_rate_merch > 50 else '#ffc107' if fraud_rate_merch > 20 else '#28a745'};">{fraud_rate_merch:.1f}%</td>
                </tr>
            """
        
        html += f"""
            </table>
            
            <h2>🚨 Immediate Action Items</h2>
            <div class="alert critical">
                <ul>
                    <li><strong>BLOCK:</strong> Customers with >70% fraud rate</li>
                    <li><strong>INVESTIGATE:</strong> Merchants with >50% fraud rate</li>
                    <li><strong>ALERT:</strong> All transactions >$237 (99th percentile)</li>
                    <li><strong>MONITOR:</strong> Sports/toys and travel categories</li>
                    <li><strong>REVIEW:</strong> Customer transaction patterns daily</li>
                </ul>
            </div>
            
            <h2>📈 Business Impact</h2>
            <p><strong>Monthly Loss Estimate:</strong> ${report_data['total_fraud_amount']:,.2f}</p>
            <p><strong>Annual Risk Exposure:</strong> ${report_data['total_fraud_amount'] * 12:,.2f}</p>
            <p><strong>Average Loss per Fraud:</strong> ${report_data['avg_fraud_amount']:,.2f}</p>
            
            <div class="alert">
                <p><strong>Note:</strong> This automated report is generated from transaction analysis. 
                Please review findings and implement recommended actions immediately.</p>
            </div>
            
            <hr>
            <p style="color: #6c757d; font-size: 12px;">
                Fraud Detection System v1.0 | Generated: {report_data['report_date']} | 
                For support contact: System Administrator
            </p>
        </body>
        </html>
        """
        
        return html
    
    def create_csv_attachment(self, report_data):
        """Create CSV attachment with detailed data"""
        
        # Create a summary CSV
        summary_data = {
            'Metric': [
                'Total Transactions',
                'Fraudulent Transactions', 
                'Fraud Rate (%)',
                'Total Fraud Amount ($)',
                'Average Fraud Amount ($)'
            ],
            'Value': [
                report_data['total_transactions'],
                report_data['fraud_transactions'],
                f"{report_data['fraud_rate']:.2f}",
                f"{report_data['total_fraud_amount']:.2f}",
                f"{report_data['avg_fraud_amount']:.2f}"
            ]
        }
        
        df_summary = pd.DataFrame(summary_data)
        
        # Create CSV content
        csv_buffer = io.StringIO()
        csv_buffer.write("FRAUD DETECTION SUMMARY REPORT\\n")
        csv_buffer.write(f"Generated: {report_data['report_date']}\\n\\n")
        
        # Write summary
        df_summary.to_csv(csv_buffer, index=False)
        csv_buffer.write("\\n\\nTOP FRAUD CATEGORIES\\n")
        
        # Categories data
        categories_df = pd.DataFrame(report_data['category_analysis'], 
                                   columns=['Category', 'Fraud_Cases', 'Fraud_Rate_%', 'Total_Transactions'])
        categories_df.to_csv(csv_buffer, index=False)
        
        csv_buffer.write("\\n\\nHIGH-RISK CUSTOMERS\\n")
        
        # Customers data  
        customers_df = pd.DataFrame(report_data['high_risk_customers'],
                                  columns=['Customer_ID', 'Fraud_Cases', 'Total_Transactions', 'Fraud_Rate_%', 'Fraud_Amount_$'])
        customers_df.to_csv(csv_buffer, index=False)
        
        return csv_buffer.getvalue()
    
    def send_report(self, sender_email=None, sender_password=None):
        """
        Send the fraud report via email
        
        Args:
            sender_email (str): Override sender email if provided
            sender_password (str): Override sender password if provided
        """
        
        if sender_email:
            self.sender_email = sender_email
        if sender_password:
            self.sender_password = sender_password
            
        if not self.sender_email or not self.sender_password:
            print("❌ Error: Email credentials not provided!")
            print("📧 Setup Instructions:")
            print("1. Enable 2-factor authentication on your Gmail account")
            print("2. Generate an App Password: https://myaccount.google.com/apppasswords")
            print("3. Use the App Password (not your regular password)")
            print("\\nExample usage:")
            print('emailer.send_report("your_email@gmail.com", "your_app_password")')
            return False
        
        try:
            print("📊 Generating fraud report...")
            report_data = self.generate_fraud_report()
            
            print("📧 Preparing email...")
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.sender_email
            msg['To'] = self.recipient_email
            msg['Subject'] = f"🚨 CRITICAL: Fraud Detection Report - {report_data['report_date']}"
            
            # Create HTML content
            html_content = self.create_html_report(report_data)
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Create CSV attachment
            csv_content = self.create_csv_attachment(report_data)
            csv_attachment = MIMEText(csv_content, 'csv')
            csv_attachment.add_header('Content-Disposition', 
                                    f'attachment; filename="fraud_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"')
            msg.attach(csv_attachment)
            
            # Send email
            print("📤 Sending email...")
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            
            text = msg.as_string()
            server.sendmail(self.sender_email, [self.recipient_email], text)
            server.quit()
            
            print(f"✅ Fraud report sent successfully to {self.recipient_email}")
            print(f"📊 Report Summary:")
            print(f"   • Fraud Rate: {report_data['fraud_rate']:.2f}%")
            print(f"   • Total Losses: ${report_data['total_fraud_amount']:,.2f}")
            print(f"   • High-Risk Customers: {len(report_data['high_risk_customers'])}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error sending email: {str(e)}")
            print("\\n🔧 Troubleshooting:")
            print("1. Check your Gmail credentials")
            print("2. Ensure you're using an App Password, not regular password")
            print("3. Verify Gmail SMTP settings")
            print("4. Check internet connection")
            return False

def main():
    """Main function to send fraud report"""
    print("="*60)
    print("FRAUD REPORT EMAIL SENDER")
    print("="*60)
    
    # Initialize emailer
    emailer = FraudReportEmailer(
        sender_email="",  # Will be provided at runtime
        sender_password="",  # Will be provided at runtime
        recipient_email="sah706178@gmail.com"
    )
    
    print("\\n📧 To send the fraud report, you need Gmail credentials:")
    print("\\n🔐 Setup Gmail App Password:")
    print("1. Go to Google Account settings")
    print("2. Enable 2-factor authentication")
    print("3. Generate App Password: https://myaccount.google.com/apppasswords")
    print("4. Use the 16-character App Password")
    
    print("\\n💡 Usage Examples:")
    print('# Option 1: Provide credentials directly')
    print('emailer.send_report("your_email@gmail.com", "your_app_password")')
    print()
    print('# Option 2: Set environment variables')
    print('# Set GMAIL_USER and GMAIL_PASSWORD environment variables')
    print('# Then: emailer.send_report()')
    
    # Check for environment variables
    gmail_user = os.getenv('GMAIL_USER')
    gmail_password = os.getenv('GMAIL_PASSWORD')
    
    if gmail_user and gmail_password:
        print(f"\\n🔑 Found credentials in environment variables for: {gmail_user}")
        confirm = input("Send report now? (y/n): ").lower().strip()
        if confirm == 'y':
            emailer.send_report(gmail_user, gmail_password)
    else:
        print("\\n⚠️  No environment variables found.")
        print("Set GMAIL_USER and GMAIL_PASSWORD environment variables or provide credentials manually.")
    
    return emailer

if __name__ == "__main__":
    emailer = main()