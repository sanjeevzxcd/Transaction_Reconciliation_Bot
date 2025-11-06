"""
Email Test and Troubleshooting Script
Tests Gmail connection and sends fraud report
"""

import smtplib
import pandas as pd
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import sys

def test_gmail_connection(sender_email, sender_password):
    """Test Gmail SMTP connection"""
    try:
        print("🔧 Testing Gmail SMTP connection...")
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.quit()
        print("✅ Gmail connection successful!")
        return True
    except smtplib.SMTPAuthenticationError as e:
        print("❌ Authentication failed!")
        print("🔐 Common issues:")
        print("  1. Using regular password instead of App Password")
        print("  2. 2-factor authentication not enabled")
        print("  3. App Password not generated correctly")
        print(f"Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return False

def send_test_email(sender_email, sender_password, recipient_email="sah706178@gmail.com"):
    """Send a simple test email"""
    try:
        print("📧 Sending test email...")
        
        msg = MIMEText("Test email from fraud detection system. If you receive this, email setup is working!")
        msg['Subject'] = f"Test Email - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        msg['From'] = sender_email
        msg['To'] = recipient_email
        
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, [recipient_email], msg.as_string())
        server.quit()
        
        print(f"✅ Test email sent successfully to {recipient_email}")
        return True
        
    except Exception as e:
        print(f"❌ Failed to send test email: {e}")
        return False

def send_fraud_report(sender_email, sender_password, recipient_email="sah706178@gmail.com"):
    """Send the actual fraud report"""
    try:
        print("📊 Loading fraud data...")
        
        # Check if CSV file exists
        try:
            df = pd.read_csv('bs140513_032310.csv')
        except FileNotFoundError:
            print("❌ Error: bs140513_032310.csv not found!")
            print("Make sure you're running this script from the correct directory.")
            return False
        
        # Clean data
        for col in ['customer', 'age', 'gender', 'zipcodeOri', 'merchant', 'zipMerchant', 'category']:
            if col in df.columns:
                df[col] = df[col].str.strip("'")
        
        # Calculate statistics
        total_transactions = len(df)
        fraud_transactions = df['fraud'].sum()
        fraud_rate = (fraud_transactions / total_transactions) * 100
        total_fraud_amount = df[df['fraud'] == 1]['amount'].sum()
        
        print("📧 Creating fraud report email...")
        
        # Create email
        msg = MIMEMultipart('alternative')
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg['Subject'] = f"🚨 URGENT: Fraud Detection Report - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
        # Create HTML content
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .alert {{ background-color: #f8d7da; border: 1px solid #f5c6cb; padding: 15px; border-radius: 5px; margin: 10px 0; }}
                .metric {{ background-color: #f8f9fa; padding: 10px; margin: 5px; border-radius: 5px; display: inline-block; }}
                .critical {{ color: #dc3545; font-weight: bold; font-size: 18px; }}
            </style>
        </head>
        <body>
            <div class="alert">
                <h1>🚨 CRITICAL FRAUD ALERT</h1>
                <p><strong>Report Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            
            <h2>📊 FRAUD DETECTION SUMMARY</h2>
            
            <div class="metric">
                <h3>Total Transactions</h3>
                <p style="font-size: 24px; margin: 0;">{total_transactions:,}</p>
            </div>
            
            <div class="metric">
                <h3>Fraudulent Transactions</h3>
                <p style="font-size: 24px; margin: 0; color: #dc3545;">{fraud_transactions:,}</p>
            </div>
            
            <div class="metric">
                <h3>Fraud Rate</h3>
                <p class="critical">{fraud_rate:.2f}%</p>
            </div>
            
            <div class="metric">
                <h3>Total Fraud Losses</h3>
                <p class="critical">${total_fraud_amount:,.2f}</p>
            </div>
            
            <div class="alert">
                <h2>🚨 IMMEDIATE ACTIONS REQUIRED:</h2>
                <ul>
                    <li><strong>CRITICAL:</strong> Fraud rate is {fraud_rate:.2f}% - Above 1% threshold</li>
                    <li><strong>BLOCK:</strong> High-risk customers immediately</li>
                    <li><strong>INVESTIGATE:</strong> Suspicious merchants</li>
                    <li><strong>MONITOR:</strong> High-value transactions closely</li>
                </ul>
            </div>
            
            <h2>📈 Business Impact</h2>
            <ul>
                <li><strong>Current Monthly Loss:</strong> ${total_fraud_amount:,.2f}</li>
                <li><strong>Projected Annual Impact:</strong> ${total_fraud_amount * 12:,.2f}</li>
                <li><strong>Risk Level:</strong> <span class="critical">CRITICAL</span></li>
            </ul>
            
            <p><em>This is an automated fraud detection alert. Please take immediate action to prevent further losses.</em></p>
            
            <hr>
            <p style="color: #666; font-size: 12px;">
                Fraud Detection System | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            </p>
        </body>
        </html>
        """
        
        # Attach HTML content
        html_part = MIMEText(html_content, 'html')
        msg.attach(html_part)
        
        print("📤 Sending fraud report...")
        
        # Send email
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, [recipient_email], msg.as_string())
        server.quit()
        
        print(f"✅ Fraud report sent successfully to {recipient_email}")
        print(f"📊 Report Summary:")
        print(f"   • Fraud Rate: {fraud_rate:.2f}%")
        print(f"   • Total Losses: ${total_fraud_amount:,.2f}")
        print(f"   • Risk Level: {'🔴 CRITICAL' if fraud_rate > 1 else '🟡 HIGH' if fraud_rate > 0.5 else '🟢 MODERATE'}")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to send fraud report: {e}")
        print("🔧 Troubleshooting tips:")
        print("  1. Check your Gmail credentials")
        print("  2. Ensure you're using App Password")
        print("  3. Verify CSV file exists")
        return False

def main():
    """Main troubleshooting and sending function"""
    print("="*60)
    print("GMAIL FRAUD REPORT SENDER - TROUBLESHOOTING")
    print("="*60)
    
    print("\\n🔐 Gmail Setup Instructions:")
    print("1. Go to: https://myaccount.google.com/security")
    print("2. Enable 2-Step Verification")
    print("3. Go to: https://myaccount.google.com/apppasswords")
    print("4. Generate App Password for 'Mail'")
    print("5. Use the 16-character App Password (spaces included)")
    
    print("\\n📧 Enter your Gmail credentials:")
    sender_email = input("Your Gmail address: ").strip()
    sender_password = input("Your Gmail App Password: ").strip()
    
    if not sender_email or not sender_password:
        print("❌ Email and password are required!")
        return
    
    print(f"\\n🔧 Testing connection for: {sender_email}")
    
    # Test connection
    if not test_gmail_connection(sender_email, sender_password):
        print("\\n❌ Connection test failed. Please check your credentials.")
        return
    
    # Send test email
    print("\\n📧 Sending test email...")
    if not send_test_email(sender_email, sender_password):
        print("\\n❌ Test email failed.")
        return
    
    # Send fraud report
    print("\\n📊 Sending fraud report...")
    if send_fraud_report(sender_email, sender_password):
        print("\\n✅ SUCCESS! Fraud report sent to sah706178@gmail.com")
    else:
        print("\\n❌ Failed to send fraud report.")

# Quick function for direct use
def quick_send(sender_email, sender_password):
    """Quick send function for direct use"""
    print(f"🚀 Quick sending fraud report from {sender_email} to sah706178@gmail.com")
    return send_fraud_report(sender_email, sender_password)

if __name__ == "__main__":
    main()